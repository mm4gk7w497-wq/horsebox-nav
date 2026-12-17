# Windows fuel publisher (tools/windows/fuel_win.py) - offline checks with fake keys, a fake GitHub and a fake
# Task Scheduler. No browser, no real credentials, no real publishing. (Real Windows DPAPI / Task Scheduler runs
# are checked by hand on the owner's PC; see the PR.)
import base64, http.server, json, os, shutil, subprocess, sys, tempfile, threading, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SRC = os.path.join(ROOT, 'tools', 'windows', 'fuel_win.py'); SYNC = open(os.path.join(ROOT, 'tools', 'fuel_sync.py'), 'rb').read()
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
T = tempfile.mkdtemp(); D = os.path.join(T, 'HorseboxFuel'); os.makedirs(D); shutil.copy(SRC, D)
SCH = os.path.join(T, 'schtasks.py'); SCHLOG = os.path.join(T, 'sch.log'); SCHFAIL = os.path.join(T, 'sch.fail')
open(SCH, 'w').write(f'''import sys,os,shutil
a=sys.argv[1:]; open({SCHLOG!r},'a').write(repr(a)+'\\n')
if '/XML' in a: shutil.copy(a[a.index('/XML')+1], {os.path.join(T, 'task.xml')!r})
fail=open({SCHFAIL!r}).read() if os.path.exists({SCHFAIL!r}) else ''
sys.exit(1 if a and a[0] in fail else 0)
''')
SCHW = os.path.join(T, 'schtasks'); open(SCHW, 'w').write(f'#!/bin/sh\nexec {sys.executable} {SCH} "$@"\n'); os.chmod(SCHW, 0o755)
STUB = '''import json, os, datetime
def run(where):
    mode = open(os.environ['STUB_MODE']).read().strip()
    sec, cid = os.environ['FUEL_FINDER_CLIENT_SECRET'], os.environ['FUEL_FINDER_CLIENT_ID']
    now = datetime.datetime.utcnow().replace(microsecond=0).isoformat() + 'Z'
    if mode == 'ok': json.dump({'updated': now, 'stations': [{'id': 1}, {'id': 2}]}, open('fuel.json', 'w'))
    json.dump({'at': now, 'from': where, 'ok': mode == 'ok', 'error': '' if mode == 'ok' else 'HTTP 500 for x with ' + sec,
               'log': ['token ok', 'id ' + cid + ' secret ' + sec]}, open('status.json', 'w'))
    return mode == 'ok'
'''
MODE = os.path.join(T, 'mode'); open(MODE, 'w').write('ok')
ENV = dict(os.environ, HBF_DIR=D, HBF_FAKE_DPAPI='1', HBF_API=URL, HBF_RAW=URL + '/raw', HBF_SCHTASKS=SCHW, STUB_MODE=MODE, PYTHONDONTWRITEBYTECODE='1')
KEYIN = 'CID-123456\nSECRET-abcdef\nghp_TOKEN-xyz\n'
def fw(*a, inp='', env=None):
    p = subprocess.run([sys.executable, os.path.join(D, 'fuel_win.py'), *a], input=inp, capture_output=True, text=True, env=env or ENV, timeout=60)
    return p.returncode, p.stdout + p.stderr
def stub(): open(os.path.join(D, 'fuel_sync.py'), 'w').write(STUB)
def log(): return open(os.path.join(D, 'fuel.log')).read() if os.path.exists(os.path.join(D, 'fuel.log')) else ''
def writes(): return [(m, p) for m, p, a, b in G['reqs'] if m in ('POST', 'PATCH')]

# 1 bad commit / tampered fuel_sync: nothing installed
rc, out = fw('--install', 'main'); chk('1 install refuses a branch name (needs an exact commit)', rc == 4 and not G['reqs'], out[-200:])
G['sync'] = SYNC + b'\n# changed'; rc, out = fw('--install', REF, inp=KEYIN)
chk('1 changed fuel_sync.py refused: no keys asked, no task, nothing published', rc == 4 and 'does not match' in out and not os.path.exists(os.path.join(D, 'keys.bin')) and not os.path.exists(SCHLOG) and not writes(), out[-300:])
# 2 good install: keys encrypted, task registered, first run publishes to the fuel branches only
G['sync'] = SYNC; real_sync_seen = []
orig = H._do
rc, out = fw('--install', REF, inp=KEYIN, env=dict(ENV, https_proxy='http://127.0.0.1:9', HTTPS_PROXY='http://127.0.0.1:9', no_proxy='127.0.0.1', NO_PROXY='127.0.0.1'))
chk('2 install fetched fuel_sync.py from the exact commit', any(p == f'/raw/mm4gk7w497-wq/horsebox-nav/{REF}/tools/fuel_sync.py' for m, p, a, b in G['reqs']), out[-300:])
kb = open(os.path.join(D, 'keys.bin'), 'rb').read() if os.path.exists(os.path.join(D, 'keys.bin')) else b''
chk('2 keys saved, not readable as plain text', kb and b'SECRET-abcdef' not in kb and b'ghp_TOKEN' not in kb)
sch = open(SCHLOG).read() if os.path.exists(SCHLOG) else ''; x = open(os.path.join(T, 'task.xml'), encoding='utf-16').read() if os.path.exists(os.path.join(T, 'task.xml')) else ''
chk('2 task created from XML: every 2 h, at sign-in, catch-up, one at a time, 15 min limit, network, no admin',
    "'/Create'" in sch and all(s in x for s in ('<Interval>PT2H</Interval>', '<LogonTrigger>', '<StartWhenAvailable>true', '<MultipleInstancesPolicy>IgnoreNew', 'PT15M', '<RunOnlyIfNetworkAvailable>true', 'LeastPrivilege', '--run')), sch + x[:200])
# the real fuel_sync tries gov.uk (no network here) -> first run is a download failure, status still published, no data
chk('2 first run (real fuel_sync, no network): download failure reported, fuel-data untouched', rc == 1 and ('fuel-data', 'fuel.json') not in G['files'] and ('fuel-status', 'status.json') in G['files'], (rc, out[-300:]))
chk('2 only fuel-status/fuel-data refs were touched', all(p.endswith(('/git/blobs', '/git/trees', '/git/commits', '/git/refs', '/git/refs/heads/fuel-status', '/git/refs/heads/fuel-data')) for m, p in writes()), writes())
# 3 a good run: refs missing -> created; next run -> PATCH, never POST /git/refs again
stub(); G['refs'].clear(); G['files'].clear(); G['reqs'].clear()
rc, out = fw('--run'); fj = json.loads(G['files'].get(('fuel-data', 'fuel.json'), b'{}'))
chk('3 run publishes prices and status; absent branches created', rc == 0 and len(fj.get('stations', [])) == 2 and ('fuel-status', 'status.json') in G['files'] and [p for m, p in writes() if p.endswith('/git/refs')] == ['/repos/mm4gk7w497-wq/horsebox-nav/git/refs'] * 2, (rc, out[-300:], writes()))
st = G['files'][('fuel-status', 'status.json')].decode()
chk('3 published status hides the secret, client id and token', 'SECRET-abcdef' not in st and 'CID-123456' not in st and 'ghp_TOKEN' not in st and '***' in st, st[:300])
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
G['fail'] = {'POST /repos/mm4gk7w497-wq/horsebox-nav/git/blobs': (401, 'Bad credentials ghp_TOKEN-xyz')}; G['reqs'].clear(); rc, out = fw('--run')
chk('6 token refused: exit 2 with a hint, nothing else written', rc == 2 and 'token refused' in out and len(writes()) == 1, (rc, out[-300:]))
chk('6 token never written to the log, even when GitHub echoes it', 'ghp_TOKEN-xyz' not in log() and 'ghp_TOKEN-xyz' not in out)
# 7 422 / 500 on the ref: error kept, no "create branch" guess
G['fail'] = {'GET /repos/mm4gk7w497-wq/horsebox-nav/git/ref/heads/fuel-data': (500, 'oops')}; G['reqs'].clear(); rc, out = fw('--run')
chk('7 ref lookup error: exit 2, no create, no update', rc == 2 and not [p for m, p in writes() if '/git/refs' in p] and 'HTTP 500' in out, (rc, writes()))
G['fail'] = {'PATCH /repos/mm4gk7w497-wq/horsebox-nav/git/refs/heads/fuel-data': (422, 'Reference update failed')}; G['reqs'].clear(); rc, out = fw('--run')
chk('7 422 on update: exit 2, original error kept, no POST /git/refs, status not published', rc == 2 and 'HTTP 422 Reference update failed' in out and not [p for m, p in writes() if p.endswith('/git/refs')] and not any('fuel-status' in p for m, p in writes()), (rc, out[-200:], writes()))
G['fail'] = {}
# 8 one run at a time (manual run while the task runs)
import fcntl
lf = open(os.path.join(D, 'run.lock'), 'a+'); fcntl.flock(lf.fileno(), fcntl.LOCK_EX); G['reqs'].clear()
rc, out = fw('--run'); rc2, out2 = fw('--keys', inp=KEYIN)
chk('8 second run while one is running: exit 3, nothing published or changed', rc == 3 and rc2 == 3 and not G['reqs'] and 'Another fuel update' in out, (rc, rc2))
fcntl.flock(lf.fileno(), fcntl.LOCK_UN); lf.close()
# 9 encryption failure keeps the old keys
before = open(os.path.join(D, 'keys.bin'), 'rb').read(); rc, out = fw('--keys', inp='a\nb\nc\n', env=dict(ENV, HBF_FAKE_DPAPI='fail'))
chk('9 encryption fails: exit 4, saved keys unchanged', rc == 4 and open(os.path.join(D, 'keys.bin'), 'rb').read() == before, (rc, out[-200:]))
rc, out = fw('--keys', inp='CID-2\nSEC-2\nTOK-2\n'); G['reqs'].clear(); rc, out = fw('--run')
chk('9 new keys are used', rc == 0 and any(a == 'Bearer TOK-2' for m, p, a, b in G['reqs']), rc)
# 10 publisher refuses any branch but the fuel ones
sys.path.insert(0, D); os.environ.update(HBF_DIR=D, HBF_API=URL)
import importlib.util; spec = importlib.util.spec_from_file_location('fwm', os.path.join(D, 'fuel_win.py')); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
G['reqs'].clear()
try: m.publish('main', 'index.html', b'x', 'TOK'); refused = False
except m.Stop as e: refused = 'Refusing' in str(e)
chk('10 writing to main (or any other branch) is refused before any request', refused and not G['reqs'])
# 11 uninstall: task stopped and removed, files removed, failure reported honestly
open(SCHFAIL, 'w').write('/Delete'); rc, out = fw('--uninstall')
chk('11 task removal fails: reported, exit 4, nothing else removed', rc == 4 and 'scheduled task' in out and os.path.exists(os.path.join(D, 'keys.bin')) and os.path.exists(os.path.join(D, 'fuel_win.py')), out[-200:])
os.remove(SCHFAIL); open(SCHLOG, 'w').close(); rc, out = fw('--uninstall') if os.path.exists(os.path.join(D, 'fuel_win.py')) else (0, '')
s = open(SCHLOG).read()
chk('11 uninstall: task ended and deleted, folder removed, token revocation explained', "'/End'" in s and "'/Delete'" in s and not os.path.exists(D) and 'GitHub token still works' in out, (rc, s, out[-200:]))
srv.shutdown(); shutil.rmtree(T, ignore_errors=True)
print('ALL OK' if not fails else f'{fails} FAILED'); sys.exit(1 if fails else 0)
