#!/usr/bin/env python3
"""Horsebox Nav - fuel prices from this Windows PC (UK connection).

Same job as tools/mac/fuel_mac.py: downloads South West diesel prices from gov.uk Fuel Finder and publishes
fuel.json to the fuel-data branch (one commit, replaced each time) and status.json to fuel-status.

The Fuel Finder keys and the GitHub token are kept in keys.bin next to this script, encrypted with Windows
DPAPI for the signed-in Windows user (only that user on this PC can read them). Nothing is stored in the repo.

  python fuel_win.py --setup    ask for the keys and save them (used by install.ps1)
  python fuel_win.py            download and publish (what the scheduled task runs)
"""
import base64, ctypes, ctypes.wintypes as wt, datetime, getpass, json, os, sys, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
REPO = 'mm4gk7w497-wq/horsebox-nav'
KEYS = os.path.join(HERE, 'keys.bin')
LOGF = os.path.join(HERE, 'fuel.log')
NAMES = ('client_id', 'client_secret', 'github_token')


class _Blob(ctypes.Structure):
    _fields_ = [('cbData', wt.DWORD), ('pbData', ctypes.POINTER(ctypes.c_char))]


def _dpapi(data: bytes, protect: bool) -> bytes:
    c32, k32 = ctypes.windll.crypt32, ctypes.windll.kernel32
    buf = ctypes.create_string_buffer(data, len(data))
    src, out = _Blob(len(data), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char))), _Blob()
    fn = c32.CryptProtectData if protect else c32.CryptUnprotectData
    # flag 1 = CRYPTPROTECT_UI_FORBIDDEN (never show a prompt; the task runs unattended)
    if not fn(ctypes.byref(src), None, None, None, None, 1, ctypes.byref(out)):
        raise SystemExit('Windows could not ' + ('encrypt' if protect else 'decrypt') + ' the keys - run install.ps1 again')
    try: return ctypes.string_at(out.pbData, out.cbData)
    finally: k32.LocalFree(out.pbData)


def setup():
    print('Paste each value and press Enter (nothing shows while you paste - that is normal).')
    vals = {}
    for n, label in zip(NAMES, ('Fuel Finder Client ID', 'Fuel Finder Client Secret', 'GitHub token')):
        v = ''
        while not v: v = getpass.getpass(label + ': ').strip()
        vals[n] = v
    with open(KEYS, 'wb') as f: f.write(_dpapi(json.dumps(vals).encode(), True))
    print('Saved, encrypted for your Windows user.')


def keys():
    if not os.path.exists(KEYS): raise SystemExit('Keys missing - run install.ps1 again')
    v = json.loads(_dpapi(open(KEYS, 'rb').read(), False))
    if any(not v.get(n) for n in NAMES): raise SystemExit('Keys incomplete - run install.ps1 again')
    return v


def gh(method, path, body, tok):
    r = urllib.request.Request('https://api.github.com/repos/' + REPO + path, data=json.dumps(body).encode() if body is not None else None, method=method,
        headers={'Authorization': 'Bearer ' + tok, 'Accept': 'application/vnd.github+json', 'User-Agent': 'horsebox-fuel-windows', 'Content-Type': 'application/json'})
    try: return json.loads(urllib.request.urlopen(r, timeout=60).read() or b'{}')
    except urllib.error.HTTPError as e:
        if e.code in (404, 422) and method == 'PATCH': return None
        raise SystemExit(f'GitHub {method} {path}: HTTP {e.code} {e.read()[:200]!r}')


def publish(branch, fname, tok):
    blob = gh('POST', '/git/blobs', {'content': base64.b64encode(open(fname, 'rb').read()).decode(), 'encoding': 'base64'}, tok)['sha']
    tree = gh('POST', '/git/trees', {'tree': [{'path': fname, 'mode': '100644', 'type': 'blob', 'sha': blob}]}, tok)['sha']
    commit = gh('POST', '/git/commits', {'message': fname + ' from Windows', 'tree': tree, 'parents': []}, tok)['sha']
    if gh('PATCH', '/git/refs/heads/' + branch, {'sha': commit, 'force': True}, tok) is None:
        gh('POST', '/git/refs', {'ref': 'refs/heads/' + branch, 'sha': commit}, tok)


def run():
    k = keys()
    os.environ['FUEL_FINDER_CLIENT_ID'] = k['client_id']
    os.environ['FUEL_FINDER_CLIENT_SECRET'] = k['client_secret']
    import fuel_sync
    ok = fuel_sync.run('windows')
    if ok: publish('fuel-data', 'fuel.json', k['github_token']); print('Published', len(json.load(open('fuel.json'))['stations']), 'forecourts')
    publish('fuel-status', 'status.json', k['github_token'])
    return ok


if __name__ == '__main__':
    if '--setup' in sys.argv: setup(); sys.exit(0)
    # the scheduled task runs pythonw (no window), so keep a short log next to the script (last ~200 KB)
    if sys.stdout is None or '--log' in sys.argv:
        if os.path.exists(LOGF) and os.path.getsize(LOGF) > 200_000:
            os.replace(LOGF, LOGF + '.old')
        sys.stdout = sys.stderr = open(LOGF, 'a', encoding='utf-8', buffering=1)
    print('==', datetime.datetime.now().isoformat(timespec='seconds'))
    try: ok = run()
    except SystemExit as e: print('Stopped:', e); ok = False
    except Exception as e: print('Error:', type(e).__name__, e); ok = False
    sys.exit(0 if ok else 1)
