#!/usr/bin/env python3
"""Horsebox Nav - diesel prices from this Windows PC (UK connection).

Same job as tools/mac/fuel_mac.py: downloads South West diesel prices with tools/fuel_sync.py (gov.uk Fuel Finder)
and publishes fuel.json to the fuel-data branch and status.json to the fuel-status branch. Nothing else is ever written.

Keys (Fuel Finder Client ID and Secret, GitHub token) live in keys.bin next to this file, encrypted with Windows
DPAPI for the signed-in Windows user. DPAPI protects them at rest; any program running as that user can still read
them, so only run copies of this file you have checked (see README section 7). Nothing is stored in the repository.

Commands (run with py or python from the HorseboxFuel folder):
  fuel_win.py --install <commit>   fetch fuel_sync.py from that exact commit (checked against the SHA-256 below),
                                   ask for the keys if none are saved, register the scheduled task, run once
  fuel_win.py --keys               replace the saved keys
  fuel_win.py --run                download and publish once (what the task runs)
  fuel_win.py --uninstall          remove the task, the keys and the files this tool made
Exit codes: 0 published (or nothing newer to publish), 1 download failed, 2 publish failed, 3 another run is busy,
4 set-up problem.
"""
import base64, ctypes, datetime, getpass, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time
import urllib.error, urllib.request

REPO = 'mm4gk7w497-wq/horsebox-nav'
BRANCHES = ('fuel-data', 'fuel-status')            # the only branches this tool may write
FUEL_SYNC_SHA256 = 'f1fda1e9633930053498d1b483f604754c8a60bcd9f5e4c700ea99fc3b9eb738'
TASK = 'Horsebox Nav fuel prices'
NAMES = ('client_id', 'client_secret', 'github_token')
LABELS = ('Fuel Finder Client ID', 'Fuel Finder Client Secret', 'GitHub token')
OK, DOWNLOAD_FAILED, PUBLISH_FAILED, BUSY, SETUP = 0, 1, 2, 3, 4
OWN_FILES = ('fuel_sync.py', 'keys.bin', 'keys.bin.tmp', 'fuel.log', 'fuel.log.old', 'run.lock', 'task.xml', 'fuel_win.py')

DIR = os.environ.get('HBF_DIR') or os.path.dirname(os.path.abspath(__file__))
KEYS, LOGF, LOCKF = (os.path.join(DIR, n) for n in ('keys.bin', 'fuel.log', 'run.lock'))
API = os.environ.get('HBF_API', 'https://api.github.com')
RAW = os.environ.get('HBF_RAW', 'https://raw.githubusercontent.com')
SECRETS = []                                         # values hidden from every log line and from status.json


class Stop(Exception):
    def __init__(self, code, msg): super().__init__(msg); self.code = code


def hide(t):
    t = str(t)
    for s in SECRETS:
        if s: t = t.replace(s, '***')
    return t


def say(*a):
    m = hide(' '.join(str(x) for x in a))
    try:
        if os.path.exists(LOGF) and os.path.getsize(LOGF) > 200_000: os.replace(LOGF, LOGF + '.old')
        with open(LOGF, 'a', encoding='utf-8') as f: f.write(datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S ') + m + '\n')
    except OSError: pass
    if sys.stdout is not None:
        try: print(m, flush=True)
        except Exception: pass


# ---------- DPAPI (explicit 64-bit-safe declarations) ----------
class _Blob(ctypes.Structure):
    _fields_ = [('cbData', ctypes.c_uint32), ('pbData', ctypes.POINTER(ctypes.c_ubyte))]


def _dpapi(data, protect):
    if os.environ.get('HBF_FAKE_DPAPI'):              # tests only: reversible, never used on a real PC
        if os.environ['HBF_FAKE_DPAPI'] == 'fail': raise Stop(SETUP, 'Windows could not encrypt the keys')
        return bytes(b ^ 0x5A for b in data)
    from ctypes import wintypes as wt
    c32, k32 = ctypes.WinDLL('crypt32', use_last_error=True), ctypes.WinDLL('kernel32', use_last_error=True)
    fn = c32.CryptProtectData if protect else c32.CryptUnprotectData
    fn.argtypes = [ctypes.POINTER(_Blob), ctypes.c_void_p if protect else ctypes.POINTER(wt.LPWSTR), ctypes.c_void_p,
                   ctypes.c_void_p, ctypes.c_void_p, wt.DWORD, ctypes.POINTER(_Blob)]
    fn.restype = wt.BOOL
    k32.LocalFree.argtypes, k32.LocalFree.restype = [ctypes.c_void_p], ctypes.c_void_p
    buf = (ctypes.c_ubyte * len(data)).from_buffer_copy(data)
    src, out = _Blob(len(data), buf), _Blob()
    if not fn(ctypes.byref(src), None, None, None, None, 1, ctypes.byref(out)):   # 1 = never show a prompt
        raise Stop(SETUP, 'Windows could not ' + ('encrypt' if protect else 'decrypt') + ' the keys (error %d) - run --keys again' % ctypes.get_last_error())
    try: return ctypes.string_at(out.pbData, out.cbData)
    finally: k32.LocalFree(ctypes.cast(out.pbData, ctypes.c_void_p))


def save_keys(vals):
    blob = _dpapi(json.dumps(vals).encode(), True)  # encrypt first: a failure leaves the old keys.bin untouched
    with open(KEYS + '.tmp', 'wb') as f: f.write(blob); f.flush(); os.fsync(f.fileno())
    os.replace(KEYS + '.tmp', KEYS)


def ask_keys():
    print('Paste each value and press Enter (nothing shows while you paste - that is normal).')
    vals = {}
    for n, label in zip(NAMES, LABELS):
        v = ''
        while not v: v = getpass.getpass(label + ': ').strip()
        vals[n] = v
    save_keys(vals)
    say('Keys saved, encrypted for this Windows user.')


def load_keys():
    if not os.path.exists(KEYS): raise Stop(SETUP, 'No keys saved - run: fuel_win.py --keys')
    try: v = json.loads(_dpapi(open(KEYS, 'rb').read(), False))
    except ValueError: raise Stop(SETUP, 'Saved keys are damaged - run: fuel_win.py --keys')
    if any(not v.get(n) for n in NAMES): raise Stop(SETUP, 'Saved keys are incomplete - run: fuel_win.py --keys')
    SECRETS.extend(v[n] for n in NAMES)
    return v


# ---------- one run at a time (task, manual run, install, uninstall) ----------
class Lock:
    def __enter__(self):
        os.makedirs(DIR, exist_ok=True)
        self.f = open(LOCKF, 'a+')
        try:
            if os.name == 'nt':
                import msvcrt; self.f.seek(0); msvcrt.locking(self.f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl; fcntl.flock(self.f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            self.f.close(); raise Stop(BUSY, 'Another fuel update is running - try again in a few minutes')
        return self

    def __exit__(self, *a):
        try:
            if os.name == 'nt':
                import msvcrt; self.f.seek(0); msvcrt.locking(self.f.fileno(), msvcrt.LK_UNLCK, 1)
        except OSError: pass
        self.f.close()


# ---------- GitHub (fuel branches only) ----------
def gh(method, path, body, tok, raw=False, missing_ok=False):
    h = {'Authorization': 'Bearer ' + tok, 'Accept': 'application/vnd.github.raw' if raw else 'application/vnd.github+json',
         'User-Agent': 'horsebox-fuel-windows', 'Content-Type': 'application/json'}
    r = urllib.request.Request(API + '/repos/' + REPO + path, method=method, headers=h,
                               data=json.dumps(body).encode() if body is not None else None)
    try:
        d = urllib.request.urlopen(r, timeout=60).read()
        return d if raw else json.loads(d or b'{}')
    except urllib.error.HTTPError as e:
        if missing_ok and e.code == 404: return None
        try: msg = json.loads(e.read() or b'{}').get('message', '')
        except Exception: msg = ''
        hint = ' (token refused, expired or missing Contents: Read and write - make a new one and run --keys)' if e.code in (401, 403) else ''
        raise Stop(PUBLISH_FAILED, hide(f'GitHub {method} {path.split("?")[0]}: HTTP {e.code} {str(msg)[:150]}{hint}'))
    except urllib.error.URLError as e:
        raise Stop(PUBLISH_FAILED, hide(f'GitHub {method} {path.split("?")[0]}: no connection ({e.reason})'))


def remote_json(branch, fname, tok):
    d = gh('GET', f'/contents/{fname}?ref={branch}', None, tok, raw=True, missing_ok=True)
    try: return json.loads(d) if d else None
    except ValueError: return None


def publish(branch, fname, data, tok):
    if branch not in BRANCHES: raise Stop(PUBLISH_FAILED, f'Refusing to write to branch {branch!r}')
    blob = gh('POST', '/git/blobs', {'content': base64.b64encode(data).decode(), 'encoding': 'base64'}, tok)['sha']
    tree = gh('POST', '/git/trees', {'tree': [{'path': fname, 'mode': '100644', 'type': 'blob', 'sha': blob}]}, tok)['sha']
    commit = gh('POST', '/git/commits', {'message': fname + ' from Windows', 'tree': tree, 'parents': []}, tok)['sha']
    if gh('GET', '/git/ref/heads/' + branch, None, tok, missing_ok=True) is None:   # create only when it really is absent
        gh('POST', '/git/refs', {'ref': 'refs/heads/' + branch, 'sha': commit}, tok)
    else:
        gh('PATCH', '/git/refs/heads/' + branch, {'sha': commit, 'force': True}, tok)


def newer(remote, key, mine):
    """True when what is already published (from this PC or the Mac) is newer than this run's."""
    try: return bool(remote and remote.get(key) and remote[key][:19] > mine[:19])
    except Exception: return False


# ---------- the job ----------
def run_once():
    k = load_keys()
    os.environ['FUEL_FINDER_CLIENT_ID'], os.environ['FUEL_FINDER_CLIENT_SECRET'] = k['client_id'], k['client_secret']
    if DIR not in sys.path: sys.path.insert(0, DIR)
    if not os.path.exists(os.path.join(DIR, 'fuel_sync.py')): raise Stop(SETUP, 'fuel_sync.py missing - run --install again')
    import fuel_sync
    work, home = tempfile.mkdtemp(prefix='run-', dir=DIR), os.getcwd()   # each run writes its own files
    try:
        os.chdir(work)
        say('Downloading from Fuel Finder...')
        ok = fuel_sync.run('windows')
        st = json.load(open('status.json'))
        st['error'] = hide(st.get('error', '')); st['log'] = [hide(l) for l in st.get('log', [])]
        status = json.dumps(st, indent=1).encode()
        tok = k['github_token']
        if ok:
            fuel = open('fuel.json', 'rb').read(); mine = json.loads(fuel)['updated']
            if newer(remote_json('fuel-data', 'fuel.json', tok), 'updated', mine):
                say('Newer prices are already published (from the Mac or an earlier run) - nothing replaced.'); return OK
            publish('fuel-data', 'fuel.json', fuel, tok)
            say('Published', len(json.loads(fuel)['stations']), 'forecourts')
        else:
            say('Download failed:', st.get('error') or '?', '- the last published prices stay in place.')
        if newer(remote_json('fuel-status', 'status.json', tok), 'at', st['at']):
            say('A newer status is already published - status not replaced.')
        else:
            publish('fuel-status', 'status.json', status, tok)
        return OK if ok else DOWNLOAD_FAILED
    finally:
        os.chdir(home); shutil.rmtree(work, ignore_errors=True)


# ---------- scheduled task ----------
def task_xml(pyw):
    user = (os.environ.get('USERDOMAIN', '') + '\\' if os.environ.get('USERDOMAIN') else '') + os.environ.get('USERNAME', '')
    me = os.path.join(DIR, 'fuel_win.py')
    esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')
    return f'''<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo><Description>Horsebox Nav: diesel prices from Fuel Finder every 2 hours</Description></RegistrationInfo>
  <Triggers>
    <CalendarTrigger><StartBoundary>2026-01-01T00:05:00</StartBoundary><Enabled>true</Enabled>
      <Repetition><Interval>PT2H</Interval><Duration>P1D</Duration><StopAtDurationEnd>false</StopAtDurationEnd></Repetition>
      <ScheduleByDay><DaysInterval>1</DaysInterval></ScheduleByDay></CalendarTrigger>
    <LogonTrigger><Enabled>true</Enabled><UserId>{esc(user)}</UserId><Delay>PT3M</Delay></LogonTrigger>
  </Triggers>
  <Principals><Principal id="Author"><UserId>{esc(user)}</UserId><LogonType>InteractiveToken</LogonType><RunLevel>LeastPrivilege</RunLevel></Principal></Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries><StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <StartWhenAvailable>true</StartWhenAvailable><RunOnlyIfNetworkAvailable>true</RunOnlyIfNetworkAvailable>
    <ExecutionTimeLimit>PT15M</ExecutionTimeLimit><Enabled>true</Enabled><Hidden>false</Hidden>
  </Settings>
  <Actions Context="Author"><Exec><Command>{esc(pyw)}</Command><Arguments>"{esc(me)}" --run</Arguments><WorkingDirectory>{esc(DIR)}</WorkingDirectory></Exec></Actions>
</Task>
'''


def schtasks(*args):
    exe = os.environ.get('HBF_SCHTASKS', 'schtasks')
    p = subprocess.run([exe, *args], capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip()


def windowless_python():
    w = os.path.join(os.path.dirname(sys.executable), 'pythonw.exe')
    if os.path.exists(w): return w, True
    return sys.executable, False


def install(ref):
    if not re.fullmatch(r'[0-9a-f]{40}', ref or ''): raise Stop(SETUP, 'Give the full 40-character commit, e.g. --install 0123abcd...')
    if os.path.normcase(os.path.dirname(os.path.abspath(__file__))) != os.path.normcase(os.path.abspath(DIR)):
        raise Stop(SETUP, 'Run this from the HorseboxFuel folder it was downloaded to')
    with Lock():
        say('Fetching fuel_sync.py from commit', ref[:12], '...')
        try: data = urllib.request.urlopen(f'{RAW}/{REPO}/{ref}/tools/fuel_sync.py', timeout=60).read()
        except Exception as e: raise Stop(SETUP, f'Could not download fuel_sync.py: {e}')
        if hashlib.sha256(data).hexdigest() != FUEL_SYNC_SHA256:
            raise Stop(SETUP, 'fuel_sync.py from that commit does not match the checked version - nothing installed')
        with open(os.path.join(DIR, 'fuel_sync.py.tmp'), 'wb') as f: f.write(data)
        os.replace(os.path.join(DIR, 'fuel_sync.py.tmp'), os.path.join(DIR, 'fuel_sync.py'))
        if not os.path.exists(KEYS): ask_keys()
        else: say('Using the keys already saved (run --keys to replace them).')
        pyw, hidden = windowless_python()
        if not hidden: say('pythonw.exe not found: the task will use', pyw, '(a window may flash each run; the log still works).')
        xml = os.path.join(DIR, 'task.xml')
        with open(xml, 'w', encoding='utf-16') as f: f.write(task_xml(pyw))
        rc, out = schtasks('/Create', '/TN', TASK, '/XML', xml, '/F')
        os.remove(xml)
        if rc != 0: raise Stop(SETUP, 'Could not create the scheduled task: ' + out)
        say(f'Scheduled task "{TASK}" created: every 2 hours and 3 minutes after you sign in, while you are signed in.')
        say('Running a first download now (about 1-2 minutes)...')
        return run_once()


def uninstall():
    if os.path.basename(os.path.normpath(DIR)).lower() != 'horseboxfuel': raise Stop(SETUP, 'Not in the HorseboxFuel folder - nothing removed')
    problems = []
    rc, out = schtasks('/Query', '/TN', TASK)
    if rc == 0:
        schtasks('/End', '/TN', TASK)
        rc, out = schtasks('/Delete', '/TN', TASK, '/F')
        if rc != 0: raise Stop(SETUP, 'Could not remove the scheduled task, so nothing else was removed: ' + out)
        say('Scheduled task removed.')
    else: say('No scheduled task found.')
    with Lock():                                     # waits for nobody: fails if a run is still going
        for n in OWN_FILES:
            p = os.path.join(DIR, n)
            if n == 'run.lock' or not os.path.exists(p): continue
            try: os.remove(p)
            except OSError as e: problems.append(f'{n}: {e.strerror}')
        for n in os.listdir(DIR):
            if n.startswith('run-') or n == '__pycache__': shutil.rmtree(os.path.join(DIR, n), ignore_errors=True)
    try: os.remove(LOCKF); os.rmdir(DIR)
    except OSError: pass
    if problems: raise Stop(SETUP, 'Not everything was removed: ' + '; '.join(problems))
    print('Removed. Your GitHub token still works until you delete it on GitHub (Settings > Developer settings > Fine-grained tokens).')
    return OK


def main(argv):
    cmd = argv[1] if len(argv) > 1 else '--run'
    try:
        if cmd == '--install': return install(argv[2] if len(argv) > 2 else '')
        if cmd == '--keys':
            with Lock(): ask_keys(); return OK
        if cmd == '--uninstall': return uninstall()
        if cmd == '--run':
            with Lock(): return run_once()
        print(__doc__); return SETUP
    except Stop as e:
        say('Stopped:', e); return e.code
    except Exception as e:
        say('Error:', type(e).__name__, hide(e)); return PUBLISH_FAILED if 'GitHub' in str(e) else DOWNLOAD_FAILED


if __name__ == '__main__':
    rc = main(sys.argv)
    say('Finished with exit code', rc)
    sys.exit(rc)
