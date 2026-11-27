#!/usr/bin/env python3
"""Horsebox Nav - fuel prices from this Mac (UK connection).
Reads the Fuel Finder keys and a GitHub token from the macOS Keychain, downloads South West diesel prices
and publishes fuel.json to the fuel-data branch (one commit, replaced each time) for the app."""
import base64, json, os, subprocess, sys, urllib.request, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
REPO = 'mm4gk7w497-wq/horsebox-nav'
def kc(account):
    try: return subprocess.check_output(['/usr/bin/security', 'find-generic-password', '-s', 'horsebox-fuel', '-a', account, '-w'], text=True).strip()
    except subprocess.CalledProcessError: sys.exit(f'Keychain item "{account}" missing - run the installer again')
def gh(method, path, body, tok):
    r = urllib.request.Request('https://api.github.com/repos/' + REPO + path, data=json.dumps(body).encode() if body is not None else None, method=method,
        headers={'Authorization': 'Bearer ' + tok, 'Accept': 'application/vnd.github+json', 'User-Agent': 'horsebox-fuel-mac', 'Content-Type': 'application/json'})
    try: return json.loads(urllib.request.urlopen(r, timeout=60).read() or b'{}')
    except urllib.error.HTTPError as e:
        if e.code in (404, 422) and method == 'PATCH': return None
        raise SystemExit(f'GitHub {method} {path}: HTTP {e.code} {e.read()[:200]!r}')
def publish(branch, fname, tok):
    blob = gh('POST', '/git/blobs', {'content': base64.b64encode(open(fname, 'rb').read()).decode(), 'encoding': 'base64'}, tok)['sha']
    tree = gh('POST', '/git/trees', {'tree': [{'path': fname, 'mode': '100644', 'type': 'blob', 'sha': blob}]}, tok)['sha']
    commit = gh('POST', '/git/commits', {'message': fname + ' from Mac', 'tree': tree, 'parents': []}, tok)['sha']
    if gh('PATCH', '/git/refs/heads/' + branch, {'sha': commit, 'force': True}, tok) is None:
        gh('POST', '/git/refs', {'ref': 'refs/heads/' + branch, 'sha': commit}, tok)
os.environ['FUEL_FINDER_CLIENT_ID'] = kc('client_id')
os.environ['FUEL_FINDER_CLIENT_SECRET'] = kc('client_secret')
tok = kc('github_token')
import fuel_sync
ok = fuel_sync.run('mac')
if ok: publish('fuel-data', 'fuel.json', tok); print('Published', len(json.load(open('fuel.json'))['stations']), 'forecourts')
publish('fuel-status', 'status.json', tok)
sys.exit(0 if ok else 1)
