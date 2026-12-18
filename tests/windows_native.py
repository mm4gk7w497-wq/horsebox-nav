"""Native Windows checks for tools/windows/fuel_win.py (run by the Tests workflow on windows-latest).
Uses dummy keys only, a local fake GitHub on 127.0.0.1, and a separate test task name. Nothing is published,
no real credentials exist here, and the test task is removed at the end.

  python tests/windows_native.py
"""
import json, os, shutil, subprocess, sys, tempfile, threading, time, http.server

if os.name != 'nt': print('SKIP windows_native.py: not Windows'); sys.exit(0)
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
HARN = os.path.join(ROOT, 'tests', 'fuel_win_harness.py')
fails = 0
def chk(name, cond, info=''):
    global fails; print(('PASS ' if cond else 'FAIL ') + name, '' if cond else info, flush=True); fails += 0 if cond else 1

REQS = []
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self): REQS.append(self.path); self.send_response(404); self.end_headers()
    do_POST = do_PATCH = do_GET
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:%d' % srv.server_port

T = tempfile.mkdtemp(); D = os.path.join(T, 'HorseboxFuel'); os.makedirs(D)
shutil.copy(os.path.join(ROOT, 'tools', 'windows', 'fuel_win.py'), D)
FW = os.path.join(D, 'fuel_win.py'); TASK = 'Horsebox Nav fuel TEST %d' % os.getpid()
def cfgf(**c):
    f = os.path.join(T, 'c%d.json' % len(os.listdir(T))); json.dump(dict({'api': URL, 'raw': URL, 'dpapi': 'real', 'real_schtasks': True, 'task': TASK}, **c), open(f, 'w')); return f
def harn(*a, cfg=None, inp=''):
    r = subprocess.run([sys.executable, HARN, FW, cfg or cfgf(), *a], input=inp, capture_output=True, text=True, timeout=120)
    return r.returncode, r.stdout + r.stderr

# 1 the real program refuses test-looking settings before doing anything
r = subprocess.run([sys.executable, FW, '--run'], capture_output=True, text=True, timeout=60, env=dict(os.environ, HBF_API=URL, LOCALAPPDATA=T))
chk('1 HBF_ variable set: refused (exit 4), no request, no keys read', r.returncode == 4 and 'Unexpected settings' in r.stdout + r.stderr and not REQS, r.stdout + r.stderr)

# 2 real DPAPI round trip with dummy keys, through the program's own save/load
code = f'''
import importlib.util, json, sys
s = importlib.util.spec_from_file_location("fw", r"{FW}"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
m.DIR = r"{D}"
m.save_keys({{"client_id": "dummy-id", "client_secret": "dummy-secret", "github_token": "dummy-token"}})
raw = open(m.p("keys.bin"), "rb").read()
v = m.load_keys()
print(json.dumps({{"plain": b"dummy-secret" in raw, "len": len(raw), "back": v}}))
'''
r = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True, timeout=60)
try: j = json.loads(r.stdout.strip().splitlines()[-1])
except Exception: j = {}
chk('2 real DPAPI: keys encrypted (not plain text) and read back exactly', j.get('back') == {'client_id': 'dummy-id', 'client_secret': 'dummy-secret', 'github_token': 'dummy-token'} and j.get('plain') is False, r.stdout + r.stderr)
code2 = f'''
import importlib.util
s = importlib.util.spec_from_file_location("fw", r"{FW}"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
m.DIR = r"{D}"
print(m.load_keys())
'''
r = subprocess.run([sys.executable, '-c', code2], capture_output=True, text=True, timeout=60)
chk('2 a fresh process (same user) reads the same keys', "'dummy-token'" in r.stdout, r.stdout + r.stderr)

# 3 msvcrt lock: a second run is refused while the first holds the lock
holder = subprocess.Popen([sys.executable, HARN, FW, cfgf(hold=6)])
for _ in range(80):
    if os.path.exists(os.path.join(D, 'holding')): break
    time.sleep(0.1)
rc, out = harn('--run')
chk('3 msvcrt lock: second run exits 3 while another holds the lock', rc == 3 and 'Another fuel update' in out, (rc, out[-300:]))
holder.wait(); os.remove(os.path.join(D, 'holding'))

# 4 the task XML registers with the real Task Scheduler; triggers and settings survive; then removed
code = f'''
import importlib.util, sys
s = importlib.util.spec_from_file_location("fw", r"{FW}"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
m.DIR = r"{D}"
pyw, hidden = m.windowless_python()
marker = r"{os.path.join(D, 'ran.txt')}"
open(m.p("task.xml"), "w", encoding="utf-16").write(m.task_xml(pyw, '-c "open(r\\'' + marker + '\\', \\'w\\').write(\\'ran\\')"', m.DIR))
print("HIDDEN", hidden, pyw)
print(m.schtasks("/Create", "/TN", r"{TASK}", "/XML", m.p("task.xml"), "/F"))
'''
r = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True, timeout=60)
chk('4 pythonw.exe found for a windowless task', 'HIDDEN True' in r.stdout, r.stdout + r.stderr)
chk('4 task XML accepted by the real Task Scheduler', "(0, 'SUCCESS" in r.stdout, r.stdout + r.stderr)
q = subprocess.run(['schtasks', '/Query', '/TN', TASK, '/XML'], capture_output=True, text=True)
x = q.stdout
want = ('<Interval>PT2H</Interval>', '<LogonTrigger>', '<Delay>PT3M</Delay>', '<StartWhenAvailable>true</StartWhenAvailable>',
        '<MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>', '<ExecutionTimeLimit>PT15M</ExecutionTimeLimit>',
        '<RunOnlyIfNetworkAvailable>true</RunOnlyIfNetworkAvailable>')
missing = [w for w in want if w not in x] + (['not least privilege'] if 'HighestAvailable' in x else [])   # Windows omits the default LeastPrivilege
print('INFO registered task XML:'); print(x)
chk('4 registered task keeps 2-hour repetition, sign-in trigger, catch-up, one instance, 15-minute limit, network, least privilege', not missing, missing)
subprocess.run(['schtasks', '/Run', '/TN', TASK], capture_output=True, text=True)
for _ in range(60):
    if os.path.exists(os.path.join(D, 'ran.txt')): break
    time.sleep(0.5)
# informational: a CI runner may have no interactive session for an InteractiveToken task
print('INFO 4 task started by Task Scheduler and ran pythonw: ' + ('yes' if os.path.exists(os.path.join(D, 'ran.txt')) else 'no (no interactive session on this runner)'))

# 5 uninstall with the real scheduler: present -> deleted -> confirmed absent, files removed
try: os.remove(os.path.join(D, 'ran.txt'))
except OSError: pass
open(os.path.join(D, 'fuel_sync.py'), 'w').write('# placeholder')
rc, out = harn('--uninstall')
q = subprocess.run(['schtasks', '/Query', '/TN', TASK], capture_output=True, text=True)
chk('5 uninstall removes the real task and confirms it is gone', rc == 0 and q.returncode != 0 and 'Scheduled task removed' in out, (rc, out[-400:]))
chk('5 uninstall removes the folder', not os.path.exists(D), os.listdir(D) if os.path.exists(D) else '')

# 6 "not found" from the real scheduler is recognised as absent, not as an error
sys.path.insert(0, os.path.join(ROOT, 'tools', 'windows'))
import fuel_win
st = fuel_win.task_state('Horsebox Nav fuel TEST does-not-exist %d' % os.getpid())
chk('6 real "task not found" message recognised as absent', st == 'absent', st)

subprocess.run(['schtasks', '/Delete', '/TN', TASK, '/F'], capture_output=True)
srv.shutdown(); shutil.rmtree(T, ignore_errors=True)
print('ALL OK' if not fails else f'{fails} FAILED'); sys.exit(1 if fails else 0)
