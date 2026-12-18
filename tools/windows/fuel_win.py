#!/usr/bin/env python3
"""Horsebox Nav - diesel prices from this Windows PC (UK connection).

Same job as tools/mac/fuel_mac.py: downloads South West diesel prices with tools/fuel_sync.py (gov.uk Fuel Finder)
and publishes fuel.json to the fuel-data branch and status.json to the fuel-status branch. Nothing else is ever written.

Keys (Fuel Finder Client ID and Secret, GitHub token) live in keys.bin in %LOCALAPPDATA%\\HorseboxFuel, encrypted
with Windows DPAPI for the signed-in Windows user. DPAPI protects them at rest; any program running as that user can
still read them, so only run copies of this file you have checked (README section 7). Nothing is stored in the repo.

Endpoints, folder, encryption and Task Scheduler are fixed. There are no environment settings: if any HBF_* variable
is set, the program stops before touching keys or the network. Tests replace parts only from inside the test harness.

Commands (run from %LOCALAPPDATA%\\HorseboxFuel):
  py fuel_win.py.new --install <commit>
                                      (README 7: the download is saved as fuel_win.py.new and checked first) fetch
                                      fuel_sync.py from that commit (checked against the SHA-256 below), then replace
                                      fuel_win.py, ask for the keys if none are saved, register the task, run once
  py fuel_win.py --keys               replace the saved keys
  py fuel_win.py --run                download and publish once (what the task runs)
  py HorseboxFuel\\fuel_win.py --uninstall   (from %LOCALAPPDATA%) remove the task, the keys and the tool's files
Exit codes: 0 published (or newer data already there), 1 download failed, 2 publish failed, 3 another run is busy,
4 set-up problem.
"""
import base64, ctypes, datetime, getpass, hashlib, io, json, os, re, shutil, subprocess, sys, tempfile
import urllib.error, urllib.request

REPO = 'mm4gk7w497-wq/horsebox-nav'
BRANCHES = ('fuel-data', 'fuel-status')            # the only branches this tool may write
FUEL_SYNC_SHA256 = 'f1fda1e9633930053498d1b483f604754c8a60bcd9f5e4c700ea99fc3b9eb738'
TASK = 'Horsebox Nav fuel prices'
NAMES = ('client_id', 'client_secret', 'github_token')
LABELS = ('Fuel Finder Client ID', 'Fuel Finder Client Secret', 'GitHub token')
OK, DOWNLOAD_FAILED, PUBLISH_FAILED, BUSY, SETUP = 0, 1, 2, 3, 4
OWN_FILES = ('fuel_sync.py', 'fuel_sync.py.tmp', 'keys.bin', 'keys.bin.tmp', 'fuel.log', 'fuel.log.old', 'task.xml', 'fuel_win.py', 'fuel_win.py.new', 'fuel_win.py.tmp')
API = 'https://api.github.com'
RAW = 'https://raw.githubusercontent.com'
TESTING = False                                      # set only by tests/fuel_win_harness.py, never by settings
DIR = os.path.join(os.environ.get('LOCALAPPDATA') or '', 'HorseboxFuel')
SECRETS = []                                         # values hidden from every log line and from status.json


def p(name): return os.path.join(DIR, name)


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
        if os.path.exists(p('fuel.log')) and os.path.getsize(p('fuel.log')) > 200_000: os.replace(p('fuel.log'), p('fuel.log.old'))
        with open(p('fuel.log'), 'a', encoding='utf-8') as f: f.write(datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S ') + m + '\n')
    except OSError: pass
    out = sys.__stdout__
    if out is not None:
        try: out.write(m + '\n'); out.flush()
        except Exception: pass


class _Hidden(io.TextIOBase):
    """Catches everything fuel_sync prints, hides the secrets, and passes it to the log line by line."""
    def __init__(self): self.buf = ''
    def write(self, s):
        self.buf += s
        while '\n' in self.buf:
            line, self.buf = self.buf.split('\n', 1)
            if line.strip(): say('  ' + hide(line)[:300])     # hide first, then shorten
        return len(s)
    def flush(self):
        if self.buf.strip(): say('  ' + hide(self.buf)[:300])
        self.buf = ''


# ---------- DPAPI (explicit, pointer-sized declarations) ----------
class _Blob(ctypes.Structure):
    _fields_ = [('cbData', ctypes.c_uint32), ('pbData', ctypes.POINTER(ctypes.c_ubyte))]


def dpapi(data, protect):
    from ctypes import wintypes as wt
    c32, k32 = ctypes.WinDLL('crypt32', use_last_error=True), ctypes.WinDLL('kernel32', use_last_error=True)
    fn = c32.CryptProtectData if protect else c32.CryptUnprotectData
    fn.argtypes = [ctypes.POINTER(_Blob), ctypes.c_void_p if protect else ctypes.POINTER(wt.LPWSTR), ctypes.c_void_p,
                   ctypes.c_void_p, ctypes.c_void_p, wt.DWORD, ctypes.POINTER(_Blob)]
    fn.restype = wt.BOOL
    k32.LocalFree.argtypes, k32.LocalFree.restype = [ctypes.c_void_p], ctypes.c_void_p
    buf = (ctypes.c_ubyte * max(1, len(data))).from_buffer_copy(data or b'\0')
    src, out = _Blob(len(data), buf), _Blob()
    if not fn(ctypes.byref(src), None, None, None, None, 1, ctypes.byref(out)):   # 1 = never show a prompt
        raise Stop(SETUP, 'Windows could not ' + ('encrypt' if protect else 'decrypt') + ' the keys (error %d) - run --keys again' % ctypes.get_last_error())
    try: return ctypes.string_at(out.pbData, out.cbData)
    finally: k32.LocalFree(ctypes.cast(out.pbData, ctypes.c_void_p))


def save_keys(vals):
    blob = dpapi(json.dumps(vals).encode(), True)   # encrypt first: a failure leaves the old keys.bin untouched
    with open(p('keys.bin.tmp'), 'wb') as f: f.write(blob); f.flush(); os.fsync(f.fileno())
    os.replace(p('keys.bin.tmp'), p('keys.bin'))


def ask_keys():
    print('Paste each value and press Enter (nothing shows while you paste - that is normal).')
    vals = {}
    for n, label in zip(NAMES, LABELS):
        v = ''
        while not v: v = getpass.getpass(label + ': ').strip()
        vals[n] = v
    SECRETS.extend(vals.values())
    save_keys(vals)
    say('Keys saved, encrypted for this Windows user.')


def load_keys():
    if not os.path.exists(p('keys.bin')): raise Stop(SETUP, 'No keys saved - run: py fuel_win.py --keys')
    try: v = json.loads(dpapi(open(p('keys.bin'), 'rb').read(), False))
    except ValueError: raise Stop(SETUP, 'Saved keys are damaged - run: py fuel_win.py --keys')
    if any(not v.get(n) for n in NAMES): raise Stop(SETUP, 'Saved keys are incomplete - run: py fuel_win.py --keys')
    SECRETS.extend(v[n] for n in NAMES)
    return v


# ---------- one run at a time (task, manual run, install, keys, uninstall) ----------
class Lock:
    def __enter__(self):
        os.makedirs(DIR, exist_ok=True)
        self.f = open(p('run.lock'), 'a+')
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
    where = f'GitHub {method} {path.split("?")[0]}'
    try:
        d = urllib.request.urlopen(r, timeout=60).read()
        return d if raw else json.loads(d or b'{}')
    except urllib.error.HTTPError as e:
        if missing_ok and e.code == 404: return None
        hint = {401: ' - the token was refused or has expired: make a new one and run --keys',
                403: ' - the token is not allowed to do this (it needs Contents: Read and write on this repository)',
                422: ' - GitHub would not accept the change'}.get(e.code, '')
        raise Stop(PUBLISH_FAILED, f'{where}: HTTP {e.code}{hint}')   # GitHub's own reply text is not logged
    except urllib.error.URLError as e:
        raise Stop(PUBLISH_FAILED, f'{where}: no connection ({type(e.reason).__name__})')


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
    """True when what is already published is newer than this run's. Best effort only: another computer can still
    publish between this check and the upload, so only one computer should be the active publisher (README 7)."""
    try: return bool(remote and remote.get(key) and remote[key][:19] > mine[:19])
    except Exception: return False


# ---------- the job ----------
def run_once():
    k = load_keys()
    os.environ['FUEL_FINDER_CLIENT_ID'], os.environ['FUEL_FINDER_CLIENT_SECRET'] = k['client_id'], k['client_secret']
    if not os.path.exists(p('fuel_sync.py')): raise Stop(SETUP, 'fuel_sync.py missing - run --install again')
    if DIR not in sys.path: sys.path.insert(0, DIR)
    import fuel_sync
    work, home = tempfile.mkdtemp(prefix='run-', dir=DIR), os.getcwd()   # each run writes its own files
    so, se = sys.stdout, sys.stderr
    try:
        os.chdir(work)
        say('Downloading from Fuel Finder...')
        sys.stdout = sys.stderr = _Hidden()
        try: ok = fuel_sync.run('windows')
        finally: sys.stdout.flush(); sys.stdout, sys.stderr = so, se
        st = json.load(open('status.json'))
        st['error'] = hide(st.get('error', '')); st['log'] = [hide(l) for l in st.get('log', [])]
        status = json.dumps(st, indent=1).encode()
        tok = k['github_token']
        if ok:
            fuel = open('fuel.json', 'rb').read(); mine = json.loads(fuel)['updated']
            if newer(remote_json('fuel-data', 'fuel.json', tok), 'updated', mine):
                say('Newer prices are already published - nothing replaced.'); return OK
            publish('fuel-data', 'fuel.json', fuel, tok)
            say('Published', len(json.loads(fuel)['stations']), 'forecourts')
        else:
            say('Download failed:', st.get('error') or '?', '- the last published prices stay in place.')
        if newer(remote_json('fuel-status', 'status.json', tok), 'at', st['at']):
            say('A newer status is already published - status not replaced.')
        else:
            try: publish('fuel-status', 'status.json', status, tok)
            except Stop as e:
                if ok: raise Stop(PUBLISH_FAILED, 'Prices were published, but the status upload failed: ' + str(e))
                raise
            say('Status published (' + ('prices updated' if ok else 'download failure reported') + ').')
        return OK if ok else DOWNLOAD_FAILED
    finally:
        os.chdir(home); shutil.rmtree(work, ignore_errors=True)


# ---------- scheduled task ----------
def task_xml(command, arguments, workdir):
    user = (os.environ.get('USERDOMAIN', '') + '\\' if os.environ.get('USERDOMAIN') else '') + os.environ.get('USERNAME', '')
    esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')
    # element order follows the Task Scheduler schema (triggerBaseType is a sequence: Enabled, StartBoundary, ..., Repetition)
    return f'''<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo><Description>Horsebox Nav: diesel prices from Fuel Finder every 2 hours</Description></RegistrationInfo>
  <Triggers>
    <CalendarTrigger>
      <Enabled>true</Enabled>
      <StartBoundary>2026-01-01T00:05:00</StartBoundary>
      <Repetition><Interval>PT2H</Interval><Duration>P1D</Duration><StopAtDurationEnd>false</StopAtDurationEnd></Repetition>
      <ScheduleByDay><DaysInterval>1</DaysInterval></ScheduleByDay>
    </CalendarTrigger>
    <LogonTrigger><Enabled>true</Enabled><UserId>{esc(user)}</UserId><Delay>PT3M</Delay></LogonTrigger>
  </Triggers>
  <Principals><Principal id="Author"><UserId>{esc(user)}</UserId><LogonType>InteractiveToken</LogonType><RunLevel>LeastPrivilege</RunLevel></Principal></Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <StartWhenAvailable>true</StartWhenAvailable>
    <RunOnlyIfNetworkAvailable>true</RunOnlyIfNetworkAvailable>
    <Enabled>true</Enabled>
    <ExecutionTimeLimit>PT15M</ExecutionTimeLimit>
  </Settings>
  <Actions Context="Author"><Exec><Command>{esc(command)}</Command><Arguments>{esc(arguments)}</Arguments><WorkingDirectory>{esc(workdir)}</WorkingDirectory></Exec></Actions>
</Task>
'''


def schtasks(*args):
    r = subprocess.run(['schtasks', *args], capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def task_state(name):
    """'present', 'absent' or ('error', text). Anything but a clear 'not found' counts as an error."""
    rc, out = schtasks('/Query', '/TN', name)
    if rc == 0: return 'present'
    if re.search(r'cannot find|does not exist|no se puede encontrar|no existe', out, re.I): return 'absent'
    return ('error', out)


def windowless_python():
    w = os.path.join(os.path.dirname(sys.executable), 'pythonw.exe')
    return (w, True) if os.path.exists(w) else (sys.executable, False)


def in_install_dir():
    here = os.path.normcase(os.path.realpath(os.path.dirname(os.path.abspath(__file__))))
    return here == os.path.normcase(os.path.realpath(DIR)) and os.path.basename(os.path.normpath(DIR)).lower() == 'horseboxfuel'


def install(ref):
    if not re.fullmatch(r'[0-9a-f]{40}', ref or ''): raise Stop(SETUP, 'Give the full 40-character commit, e.g. --install 0123abcd...')
    if not in_install_dir(): raise Stop(SETUP, 'This file must be in %LOCALAPPDATA%\\HorseboxFuel (see README section 7)')
    me = os.path.abspath(__file__)
    with Lock():                                     # the scheduled task can't run while this installs or updates
        say('Fetching fuel_sync.py from commit', ref[:12], '...')
        try: data = urllib.request.urlopen(f'{RAW}/{REPO}/{ref}/tools/fuel_sync.py', timeout=60).read()
        except Exception as e: raise Stop(SETUP, f'Could not download fuel_sync.py ({type(e).__name__})')
        if hashlib.sha256(data).hexdigest() != FUEL_SYNC_SHA256:
            raise Stop(SETUP, 'fuel_sync.py from that commit does not match the checked version - nothing installed')
        with open(p('fuel_sync.py.tmp'), 'wb') as f: f.write(data)
        os.replace(p('fuel_sync.py.tmp'), p('fuel_sync.py'))
        if os.path.normcase(me) != os.path.normcase(p('fuel_win.py')):
            # an update downloaded as fuel_win.py.new (already checked by its SHA-256): only now replace the program
            # the task runs, in one step, while holding the lock; the old copy stays until this point
            shutil.copyfile(me, p('fuel_win.py.tmp')); os.replace(p('fuel_win.py.tmp'), p('fuel_win.py')); os.remove(me)
            say('Program updated to commit', ref[:12])
        if not os.path.exists(p('keys.bin')): ask_keys()
        else: say('Using the keys already saved (run --keys to replace them).')
        pyw, hidden = windowless_python()
        if not hidden: say('pythonw.exe not found: the task will use', pyw, '(a window may flash each run; the log still works).')
        with open(p('task.xml'), 'w', encoding='utf-16') as f: f.write(task_xml(pyw, '"' + p('fuel_win.py') + '" --run', DIR))
        rc, out = schtasks('/Create', '/TN', TASK, '/XML', p('task.xml'), '/F')
        os.remove(p('task.xml'))
        if rc != 0: raise Stop(SETUP, 'Could not create the scheduled task: ' + out)
        say(f'Scheduled task "{TASK}" created: every 2 hours and 3 minutes after you sign in, while you are signed in.')
        say('Running a first download now (about 1-2 minutes)...')
        return run_once()


def uninstall():
    if not in_install_dir(): raise Stop(SETUP, 'This file must be in %LOCALAPPDATA%\\HorseboxFuel - nothing removed')
    with Lock():                                     # stops here if an update is running: nothing removed
        st = task_state(TASK)
        if isinstance(st, tuple): raise Stop(SETUP, 'Could not check the scheduled task, so nothing was removed: ' + st[1])
        if st == 'present':
            rc, out = schtasks('/Delete', '/TN', TASK, '/F')
            if rc != 0 or task_state(TASK) != 'absent':
                raise Stop(SETUP, 'Could not remove the scheduled task, so nothing else was removed: ' + out)
            say('Scheduled task removed.')
        else: say('No scheduled task found.')
        problems = []
        for n in OWN_FILES:
            if os.path.exists(p(n)):
                try: os.remove(p(n))
                except OSError as e: problems.append(f'{n}: {e.strerror}')
        for n in os.listdir(DIR):
            if (n.startswith('run-') or n == '__pycache__') and os.path.isdir(p(n)):
                try: shutil.rmtree(p(n))
                except OSError as e: problems.append(f'{n}: {e.strerror}')
    try: os.remove(p('run.lock'))
    except OSError: pass
    if problems: raise Stop(SETUP, 'Not everything was removed: ' + '; '.join(problems))
    left = os.listdir(DIR) if os.path.isdir(DIR) else []
    if left: print('Removed this tool\'s files; other files in', DIR, 'were left:', ', '.join(left))
    elif os.path.isdir(DIR):
        if os.path.normcase(os.path.realpath(os.getcwd())).startswith(os.path.normcase(os.path.realpath(DIR))): os.chdir(os.path.dirname(DIR))
        try: os.rmdir(DIR)
        except OSError: print('All files removed. The empty folder', DIR, 'is still open in a window (for example PowerShell): leave it with "cd .." and delete it, or just leave it.')
    print('Removed. Your GitHub token still works until you delete it on GitHub (Settings > Developer settings > Fine-grained tokens).')
    return OK


def main(argv):
    cmd = argv[1] if len(argv) > 1 else '--run'
    try:
        if not TESTING:
            odd = sorted(k for k in os.environ if k.upper().startswith('HBF_'))
            if odd: raise Stop(SETUP, 'Unexpected settings in the environment (' + ', '.join(odd) + ') - remove them; nothing was done')
            if os.name != 'nt': raise Stop(SETUP, 'This program is for Windows')
            if not os.environ.get('LOCALAPPDATA'): raise Stop(SETUP, 'LOCALAPPDATA is not set')
        if cmd == '--install': return install(argv[2] if len(argv) > 2 else '')
        if cmd == '--keys':
            if not in_install_dir(): raise Stop(SETUP, 'This file must be in %LOCALAPPDATA%\\HorseboxFuel')
            with Lock(): ask_keys(); return OK
        if cmd == '--uninstall': return uninstall()
        if cmd == '--run':
            with Lock(): return run_once()
        print(__doc__); return SETUP
    except Stop as e:
        say('Stopped:', e); return e.code
    except Exception as e:
        say('Error:', type(e).__name__); return DOWNLOAD_FAILED


if __name__ == '__main__':
    rc = main(sys.argv)
    if os.path.isdir(DIR) and not (rc == OK and '--uninstall' in sys.argv): say('Finished with exit code', rc)
    sys.exit(rc)
