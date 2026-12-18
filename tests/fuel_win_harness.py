"""Test harness for tools/windows/fuel_win.py. Loads an installed copy and replaces parts of it from inside this
process only (fuel_win.py itself reads no settings). Used by run43.py (offline, any OS) and windows_native.py.

  python fuel_win_harness.py <path to installed fuel_win.py> <config.json> <fuel_win arguments...>

config.json keys (all optional):
  api, raw         fake GitHub API / raw base URLs
  dpapi            "fake" (reversible, no Windows needed), "fail" (encryption fails) or "real" (Windows DPAPI)
  schtasks_log     fake Task Scheduler: append each call here; schtasks_fail: file whose text names failing verbs;
                   schtasks_query_error: true -> /Query fails with an unexpected error
  real_schtasks    use the real schtasks (Windows) with task name `task`
  stub_mode        file holding "ok" or "fail" for a stub fuel_sync (no Fuel Finder access)
  hold             seconds to hold the run lock and exit (to test "one run at a time")
"""
import importlib.util, json, os, sys, time, types

path, cfg = sys.argv[1], json.load(open(sys.argv[2]))
import importlib.machinery
ldr = importlib.machinery.SourceFileLoader('fuel_win', path)          # works for fuel_win.py.new too
spec = importlib.util.spec_from_loader('fuel_win', ldr); m = importlib.util.module_from_spec(spec); m.__file__ = path; ldr.exec_module(m)
m.TESTING = True
if not sys.stdin.isatty():                      # Windows getpass reads the console, not piped input
    m.getpass.getpass = lambda prompt='': sys.stdin.readline().rstrip('\r\n')
m.DIR = os.path.dirname(os.path.abspath(path))
if cfg.get('api'): m.API = cfg['api']
if cfg.get('raw'): m.RAW = cfg['raw']
if cfg.get('task'): m.TASK = cfg['task']

mode = cfg.get('dpapi', 'fake')
if mode in ('fake', 'fail'):
    def fake(data, protect):
        if mode == 'fail' and protect: raise m.Stop(m.SETUP, 'Windows could not encrypt the keys')
        return bytes(b ^ 0x5A for b in data)
    m.dpapi = fake

if not cfg.get('real_schtasks'):
    def fake_schtasks(*a):
        open(cfg['schtasks_log'], 'a').write(repr(list(a)) + '\n')
        if '/XML' in a: open(cfg['schtasks_log'] + '.xml', 'w', encoding='utf-16').write(open(a[a.index('/XML') + 1], encoding='utf-16').read())
        state = cfg['schtasks_log'] + '.state'
        fail = open(cfg['schtasks_fail']).read() if cfg.get('schtasks_fail') and os.path.exists(cfg['schtasks_fail']) else ''
        if a[0] in fail: return 1, 'ERROR: Access is denied.'
        if a[0] == '/Create': open(state, 'w').write('present'); return 0, 'SUCCESS'
        if a[0] == '/Delete': open(state, 'w').write('absent'); return 0, 'SUCCESS'
        if a[0] == '/Query':
            if cfg.get('schtasks_query_error'): return 1, 'ERROR: The RPC server is unavailable.'
            present = os.path.exists(state) and open(state).read() == 'present'
            return (0, 'Horsebox Nav fuel prices  Ready') if present else (1, 'ERROR: The system cannot find the file specified.')
        return 0, ''
    m.schtasks = fake_schtasks

if cfg.get('stub_mode'):
    stub = types.ModuleType('fuel_sync')
    def run(where):
        import datetime
        sm = open(cfg['stub_mode']).read().strip()
        sec, cid = os.environ['FUEL_FINDER_CLIENT_SECRET'], os.environ['FUEL_FINDER_CLIENT_ID']
        now = datetime.datetime.utcnow().replace(microsecond=0).isoformat() + 'Z'
        print('token ok'); print('debug: client', cid, 'secret', sec)          # fuel_sync prints; must be hidden
        print('x' * 290 + sec + ' tail')                                  # secret across the 300-character cut
        if sm == 'ok': json.dump({'updated': now, 'stations': [{'id': 1}, {'id': 2}]}, open('fuel.json', 'w'))
        json.dump({'at': now, 'from': where, 'ok': sm == 'ok', 'error': '' if sm == 'ok' else 'HTTP 500 for x with ' + sec,
                   'log': ['token ok', 'id ' + cid + ' secret ' + sec]}, open('status.json', 'w'))
        return sm == 'ok'
    stub.run = run
    sys.modules['fuel_sync'] = stub

if cfg.get('hold'):
    with m.Lock():
        open(os.path.join(m.DIR, 'holding'), 'w').close(); time.sleep(cfg['hold'])
    sys.exit(0)

rc = m.main([path] + sys.argv[3:])
if os.path.isdir(m.DIR) and not (rc == m.OK and '--uninstall' in sys.argv): m.say('Finished with exit code', rc)
sys.exit(rc)
