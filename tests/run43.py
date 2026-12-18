# Windows fuel publisher (tools/windows/fuel_win.py) - offline checks through tests/fuel_win_harness.py with fake keys,
# a fake GitHub, a fake Task Scheduler and a stub fuel_sync. No browser, no real credentials, no network beyond
# 127.0.0.1, no real publishing. Native Windows checks (real DPAPI, msvcrt lock, real Task Scheduler) are in
# tests/windows_native.py, run by the Tests workflow on a Windows runner.
import base64, http.server, json, os, shutil, subprocess, sys, tempfile, threading, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SRC = os.path.join(ROOT, 'tools', 'windows', 'fuel_win.py'); SYNC = open(os.path.join(ROOT, 'tools', 'fuel_sync.py'), 'rb').read().replace(b'\r\n', b'\n')  # as served by GitHub (a Windows checkout may have CRLF)
fails = 0
def chk(name, cond, info=''):
    global fails; print(('PASS ' if cond else 'FAIL ') + name, '' if cond else info, flush=True); fails += 0 if cond else 1
REF = 'a' * 40
G = {'reqs': [], 'refs': {}, 'files': {}, 'fail': {}, 'sync': SYNC}
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, code, body, raw=False):
        b = body if raw else json.dumps(body).encode(); self.send_response(code); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
    def _do(self):
        n = int(self.headers.get('Content-Length') or 0); body = json.loads(self.rfile.read(n) or b'null') if n else None
        p = self.path; G['reqs'].append((self.command, p, self.headers.get('Authorization'), body))
        for k, (code, msg) in G['fail'].items():
            if k in self.command + ' ' + p: return self._send(code, {'message': msg})
        if p.startswith('/raw/'): return self._send(200, G['sync'], raw=True) if p.endswith('/tools/fuel_sync.py') else self._send(404, {})
        if p.startswith('/repos/mm4gk7w497-wq/horsebox-nav/contents/'):
            f, br = p.split('/contents/')[1].split('?ref='); d = G['files'].get((br, f))
            return self._send(200, d, raw=True) if d else self._send(404, {'message': 'Not Found'})
        if p.endswith('/git/blobs'): G['last_blob'] = base64.b64decode(body['content']); return self._send(201, {'sha': 'blob1'})
        if p.endswith('/git/trees'): G['last_name'] = body['tree'][0]['path']; return self._send(201, {'sha': 'tree1'})
        if p.endswith('/git/commits'): return self._send(201, {'sha': 'c%d' % len(G['reqs'])})
        if '/git/ref/heads/' in p and self.command == 'GET':
            br = p.split('/git/ref/heads/')[1]; return self._send(200, {'ref': br}) if br in G['refs'] else self._send(404, {'message': 'Not Found'})
        if p.endswith('/git/refs') and self.command == 'POST':
            br = body['ref'].split('refs/heads/')[1]; G['refs'][br] = 1; G['files'][(br, G['last_name'])] = G['last_blob']; return self._send(201, {})
        if '/git/refs/heads/' in p and self.command == 'PATCH':
            br = p.split('/git/refs/heads/')[1]; G['files'][(br, G['last_name'])] = G['last_blob']; return self._send(200, {})
        self._send(404, {'message': 'unexpected'})
    do_GET = do_POST = do_PATCH = _do
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:%d' % srv.server_port
T = tempfile.mkdtemp(); D = os.path.join(T, 'HorseboxFuel'); os.makedirs(D); shutil.copy(SRC, os.path.join(D, 'fuel_win.py.new'))   # README: downloaded as .new, checked, then --install
SCHLOG = os.path.join(T, 'sch.log'); SCHFAIL = os.path.join(T, 'sch.fail'); MODE = os.path.join(T, 'mode'); open(MODE, 'w').write('ok')
HARN = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fuel_win_harness.py')
BASE = {'api': URL, 'raw': URL + '/raw', 'dpapi': 'fake', 'schtasks_log': SCHLOG, 'schtasks_fail': SCHFAIL, 'stub_mode': MODE}
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
KEYIN = 'CID-123456\nSECRET-abcdef\nghp_TOKEN-xyz\n'
def fw(*a, inp='', prog='fuel_win.py', cwd=None, **over):
    c = dict(BASE, **over); cf = os.path.join(T, 'cfg.json'); json.dump(c, open(cf, 'w'))
    r = subprocess.run([sys.executable, HARN, os.path.join(D, prog), cf, *a], input=inp, capture_output=True, text=True, env=ENV, timeout=60, cwd=cwd)
    return r.returncode, r.stdout + r.stderr
def log(): return open(os.path.join(D, 'fuel.log')).read() if os.path.exists(os.path.join(D, 'fuel.log')) else ''
def writes(): return [(m, p) for m, p, a, b in G['reqs'] if m in ('POST', 'PATCH')]

# 1 bad commit / tampered fuel_sync: nothing installed
rc, out = fw('--install', 'main', prog='fuel_win.py.new'); chk('1 install refuses a branch name (needs an exact commit)', rc == 4 and not G['reqs'], out[-200:])
G['sync'] = SYNC + b'\n# changed'; rc, out = fw('--install', REF, inp=KEYIN, prog='fuel_win.py.new')
chk('1 changed fuel_sync.py refused: no keys asked, no task, nothing published', rc == 4 and 'does not match' in out and not os.path.exists(os.path.join(D, 'keys.bin')) and not os.path.exists(SCHLOG) and not writes(), out[-300:])
# 2 good install: keys encrypted, task registered, first run publishes to the fuel branches only
G['sync'] = SYNC; real_sync_seen = []
orig = H._do
open(MODE, 'w').write('fail'); rc, out = fw('--install', REF, inp=KEYIN, prog='fuel_win.py.new')
chk('2 first install put the checked program in place (fuel_win.py), .new gone', os.path.exists(os.path.join(D, 'fuel_win.py')) and not os.path.exists(os.path.join(D, 'fuel_win.py.new')), os.listdir(D))
chk('2 install fetched fuel_sync.py from the exact commit', any(p == f'/raw/mm4gk7w497-wq/horsebox-nav/{REF}/tools/fuel_sync.py' for m, p, a, b in G['reqs']), out[-300:])
kb = open(os.path.join(D, 'keys.bin'), 'rb').read() if os.path.exists(os.path.join(D, 'keys.bin')) else b''
chk('2 keys saved, not readable as plain text', kb and b'SECRET-abcdef' not in kb and b'ghp_TOKEN' not in kb)
sch = open(SCHLOG).read() if os.path.exists(SCHLOG) else ''; x = open(SCHLOG + '.xml', encoding='utf-16').read() if os.path.exists(SCHLOG + '.xml') else ''
import re as _re
trig = _re.search(r'<CalendarTrigger>(.*?)</CalendarTrigger>', x, _re.S); tb = trig.group(1) if trig else ''
chk('2 trigger elements in schema order (Enabled, StartBoundary, Repetition, ScheduleByDay)', tb and tb.index('<Enabled>') < tb.index('<StartBoundary>') < tb.index('<Repetition>') < tb.index('<ScheduleByDay>'), tb)
chk('2 task created from XML: every 2 h, at sign-in, catch-up, one at a time, 15 min limit, network, no admin',
    "'/Create'" in sch and all(s in x for s in ('<Interval>PT2H</Interval>', '<LogonTrigger>', '<StartWhenAvailable>true', '<MultipleInstancesPolicy>IgnoreNew', 'PT15M', '<RunOnlyIfNetworkAvailable>true', 'LeastPrivilege', '--run')), sch + x[:200])
# first run with a failing (stub) download: failure status published, no data
chk('2 first run, download failing: failure reported, fuel-data untouched', rc == 1 and ('fuel-data', 'fuel.json') not in G['files'] and ('fuel-status', 'status.json') in G['files'], (rc, out[-300:]))
chk('2 only fuel-status/fuel-data refs were touched', all(p.endswith(('/git/blobs', '/git/trees', '/git/commits', '/git/refs', '/git/refs/heads/fuel-status', '/git/refs/heads/fuel-data')) for m, p in writes()), writes())
# 3 a good run: refs missing -> created; next run -> PATCH, never POST /git/refs again
open(MODE, 'w').write('ok'); G['refs'].clear(); G['files'].clear(); G['reqs'].clear()
rc, out = fw('--run'); fj = json.loads(G['files'].get(('fuel-data', 'fuel.json'), b'{}'))
chk('3 run publishes prices and status; absent branches created', rc == 0 and len(fj.get('stations', [])) == 2 and ('fuel-status', 'status.json') in G['files'] and [p for m, p in writes() if p.endswith('/git/refs')] == ['/repos/mm4gk7w497-wq/horsebox-nav/git/refs'] * 2, (rc, out[-300:], writes()))
st = G['files'][('fuel-status', 'status.json')].decode()
chk('3 published status hides the secret, client id and token', 'SECRET-abcdef' not in st and 'CID-123456' not in st and 'ghp_TOKEN' not in st and '***' in st, st[:300])
chk('3 what fuel_sync prints is logged with the secrets hidden', 'debug: client *** secret ***' in log() and 'SECRET-abcdef' not in log() + out and 'CID-123456' not in log() + out, log()[-300:])
chk('3 a secret at the 300-character cut is hidden, not partly kept', 'SECRET-a' not in log() and 'SECRET' not in log(), log()[-400:])
time.sleep(1.1); G['reqs'].clear(); rc, out = fw('--run')
chk('3 next run updates the branches (PATCH), no create', rc == 0 and not [p for m, p in writes() if p.endswith('/git/refs')] and len([p for m, p in writes() if m == 'PATCH']) == 2, writes())
# 4 a newer publish (e.g. the Mac) is never replaced by an older snapshot
G['files'][('fuel-data', 'fuel.json')] = json.dumps({'updated': '2099-01-01T00:00:00Z', 'stations': [{'id': 9}]}).encode()
G['files'][('fuel-status', 'status.json')] = json.dumps({'at': '2099-01-01T00:00:00Z', 'from': 'mac', 'ok': True}).encode()
G['reqs'].clear(); rc, out = fw('--run')
chk('4 newer prices already published: nothing replaced, exit 0', rc == 0 and not writes() and json.loads(G['files'][('fuel-data', 'fuel.json')])['stations'] == [{'id': 9}], (rc, writes()))
G['files'].clear(); G['refs'].update({'fuel-data': 1, 'fuel-status': 1})
# 5 download failure: last good prices kept, failure status published, exit 1
G['files'][('fuel-data', 'fuel.json')] = b'{"updated":"2000-01-01T00:00:00Z","stations":[{"id":7}]}'
open(MODE, 'w').write('fail'); G['reqs'].clear(); rc, out = fw('--run')
chk('5 download failed: prices kept, failure status published, exit 1', rc == 1 and json.loads(G['files'][('fuel-data', 'fuel.json')])['stations'] == [{'id': 7}] and json.loads(G['files'][('fuel-status', 'status.json')])['ok'] is False, (rc, out[-200:]))
chk('5 secret not in the log or the published error', 'SECRET-abcdef' not in log() and 'SECRET-abcdef' not in G['files'][('fuel-status', 'status.json')].decode())
open(MODE, 'w').write('ok')
# 6 GitHub refuses the token: exit 2, clear hint, nothing created, token never logged
G['fail'] = {'POST /repos/mm4gk7w497-wq/horsebox-nav/git/blobs': (401, 'Bad credentials ghp_TOKEN-xyz NOTE-FROM-SERVER')}; G['reqs'].clear(); rc, out = fw('--run')
chk('6 token refused: exit 2 with a hint, nothing else written', rc == 2 and 'token was refused' in out and len(writes()) == 1, (rc, out[-300:]))
chk('6 GitHub reply text not logged; token never written', 'NOTE-FROM-SERVER' not in log() + out and 'ghp_TOKEN-xyz' not in log() + out)
# 7 422 / 500 on the ref: error kept, no "create branch" guess
G['fail'] = {'GET /repos/mm4gk7w497-wq/horsebox-nav/git/ref/heads/fuel-data': (500, 'oops')}; G['reqs'].clear(); rc, out = fw('--run')
chk('7 ref lookup error: exit 2, no create, no update', rc == 2 and not [p for m, p in writes() if '/git/refs' in p] and 'HTTP 500' in out, (rc, writes()))
G['fail'] = {'PATCH /repos/mm4gk7w497-wq/horsebox-nav/git/refs/heads/fuel-data': (422, 'Reference update failed')}; G['reqs'].clear(); rc, out = fw('--run')
chk('7 422 on update: exit 2, error kept, no POST /git/refs, status not published', rc == 2 and 'HTTP 422' in out and not [p for m, p in writes() if p.endswith('/git/refs')] and not any('fuel-status' in p for m, p in writes()), (rc, out[-200:], writes()))
G['fail'] = {}
# 8 one run at a time (manual run while the task runs; keys/uninstall too)
hc = dict(BASE, hold=4); hf = os.path.join(T, 'hold.json'); json.dump(hc, open(hf, 'w'))
holder = subprocess.Popen([sys.executable, HARN, os.path.join(D, 'fuel_win.py'), hf], env=ENV)
for _ in range(50):
    if os.path.exists(os.path.join(D, 'holding')): break
    time.sleep(0.1)
G['reqs'].clear(); rc, out = fw('--run'); rc2, out2 = fw('--keys', inp=KEYIN); rc3, out3 = fw('--uninstall')
chk('8 while a run holds the lock: --run, --keys and --uninstall all exit 3, nothing published or removed', (rc, rc2, rc3) == (3, 3, 3) and not G['reqs'] and os.path.exists(os.path.join(D, 'keys.bin')) and 'Another fuel update' in out, (rc, rc2, rc3))
holder.wait(); os.remove(os.path.join(D, 'holding'))
# 9 encryption failure keeps the old keys
before = open(os.path.join(D, 'keys.bin'), 'rb').read(); rc, out = fw('--keys', inp='a\nb\nc\n', dpapi='fail')
chk('9 encryption fails: exit 4, saved keys unchanged', rc == 4 and open(os.path.join(D, 'keys.bin'), 'rb').read() == before, (rc, out[-200:]))
rc, out = fw('--keys', inp='CID-2\nSEC-2\nTOK-2\n'); G['reqs'].clear(); rc, out = fw('--run')
chk('9 new keys are used', rc == 0 and any(a == 'Bearer TOK-2' for m, p, a, b in G['reqs']), rc)
# 10 publisher refuses any branch but the fuel ones; the program itself takes no settings from the environment
import importlib.util; spec = importlib.util.spec_from_file_location('fwm', os.path.join(D, 'fuel_win.py')); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
m.API = URL; G['reqs'].clear()
try: m.publish('main', 'index.html', b'x', 'TOK'); refused = False
except m.Stop as e: refused = 'Refusing' in str(e)
chk('10 writing to main (or any other branch) is refused before any request', refused and not G['reqs'])
src = open(SRC).read()
chk('10 fuel_win.py reads no HBF_ settings (only rejects them)', src.count('HBF_') == 2 and "startswith('HBF_')" in src)
G['reqs'].clear()
r = subprocess.run([sys.executable, os.path.join(D, 'fuel_win.py'), '--run'], capture_output=True, text=True, timeout=30,
                   env=dict(ENV, HBF_API=URL, HBF_FAKE_DPAPI='1', HBF_DIR=D, LOCALAPPDATA=T))
chk('10 run directly with test-looking HBF_ variables: refused, exit 4, no request, keys untouched', r.returncode == 4 and 'Unexpected settings' in r.stdout + r.stderr and not G['reqs'], (r.returncode, r.stdout[-200:]))
r = subprocess.run([sys.executable, os.path.join(D, 'fuel_win.py'), '--run'], capture_output=True, text=True, timeout=30, env=dict(ENV, LOCALAPPDATA=T))
chk('10 not on Windows: refused (exit 4) before anything else', r.returncode == 4 and ('for Windows' in r.stdout + r.stderr or os.name == 'nt'), r.stdout[-200:])
# 10b the newer-data check is best effort: a publish landing between the check and the upload is not prevented
chk('10b documented: only one active publisher (README) - newer() says best effort', 'Best effort only' in src)
# 12 update to a new version: wrong fuel_sync -> the running program is untouched; good -> replaced in one step
open(MODE, 'w').write('ok'); old = open(os.path.join(D, 'fuel_win.py'), 'rb').read()
open(os.path.join(D, 'fuel_win.py.new'), 'wb').write(old + b'\n# version 2\n')
G['sync'] = SYNC + b'\n# tampered'; rc, out = fw('--install', REF, prog='fuel_win.py.new')
chk('12 update refused (fuel_sync mismatch): installed program unchanged, nothing published', rc == 4 and open(os.path.join(D, 'fuel_win.py'), 'rb').read() == old, (rc, out[-200:]))
G['sync'] = SYNC; open(SCHLOG, 'w').close(); rc, out = fw('--install', REF, prog='fuel_win.py.new')
chk('12 update accepted: program replaced, .new removed, keys kept (not asked), task re-registered', rc == 0 and open(os.path.join(D, 'fuel_win.py'), 'rb').read().endswith(b'# version 2\n') and not os.path.exists(os.path.join(D, 'fuel_win.py.new')) and 'already saved' in out and "'/Create'" in open(SCHLOG).read(), (rc, out[-300:]))
# 13 prices published but the status upload fails: exit 2 and says so
G['fail'] = {'PATCH /repos/mm4gk7w497-wq/horsebox-nav/git/refs/heads/fuel-status': (500, 'x')}; G['files'].pop(('fuel-data', 'fuel.json'), None); G['files'].pop(('fuel-status', 'status.json'), None)
G['refs'].update({'fuel-data': 1, 'fuel-status': 1}); time.sleep(1.1); rc, out = fw('--run'); G['fail'] = {}
chk('13 data published, status failed: exit 2, log says prices are live', rc == 2 and ('fuel-data', 'fuel.json') in G['files'] and 'Prices were published, but the status upload failed' in out, (rc, out[-300:]))
# 11 uninstall: query error / delete failure stop before anything is removed; success removes everything
rc, out = fw('--uninstall', schtasks_query_error=True)
chk('11 task check fails (not "not found"): exit 4, nothing removed', rc == 4 and 'Could not check' in out and os.path.exists(os.path.join(D, 'keys.bin')), out[-200:])
open(SCHFAIL, 'w').write('/Delete'); rc, out = fw('--uninstall')
chk('11 task removal fails: exit 4, nothing else removed', rc == 4 and 'Could not remove the scheduled task' in out and os.path.exists(os.path.join(D, 'keys.bin')) and os.path.exists(os.path.join(D, 'fuel_win.py')), out[-200:])
os.remove(SCHFAIL); open(SCHLOG, 'w').close(); os.makedirs(os.path.join(D, 'run-leftover'), exist_ok=True)
rc, out = fw('--uninstall', cwd=D); s2 = open(SCHLOG).read()
chk('11 uninstall (started from inside the folder): task deleted and confirmed gone, folder removed, token revocation explained', rc == 0 and "'/Delete'" in s2 and s2.count("'/Query'") == 2 and not os.path.exists(D) and 'GitHub token still works' in out, (rc, s2, out[-200:]))
srv.shutdown(); shutil.rmtree(T, ignore_errors=True)
print('ALL OK' if not fails else f'{fails} FAILED'); sys.exit(1 if fails else 0)
