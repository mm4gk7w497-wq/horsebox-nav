"""Pull UK Fuel Finder prices (gov.uk, free) and keep diesel for the South West.
Writes fuel.json for the Horsebox Nav app. Needs FUEL_FINDER_CLIENT_ID / FUEL_FINDER_CLIENT_SECRET."""
import json, os, sys, time, urllib.request, urllib.parse, urllib.error, datetime
LOG = []
def log(*a):
    m = ' '.join(str(x) for x in a); LOG.append(m[:600]); print(m)
BASE = 'https://www.fuel-finder.service.gov.uk/api/v1'
BOX = (49.85, 51.75, -6.5, -1.6)  # Cornwall, Devon, Somerset, Dorset, Bristol area

def req(url, data=None, token=None):
    h = {'Accept': 'application/json', 'User-Agent': 'horsebox-nav-fuel/1.0'}
    if data is not None: h['Content-Type'] = 'application/json'
    if token: h['Authorization'] = 'Bearer ' + token
    for attempt in range(5):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, data=json.dumps(data).encode() if data is not None else None, headers=h), timeout=60)
            j = json.loads(r.read() or b'null')
            if isinstance(j, dict) and 'data' in j: j = j['data']
            return j
        except urllib.error.HTTPError as e:
            body = e.read()[:300]
            if e.code == 403: log('refused by server:', e.headers.get('server', '?'), '| via:', e.headers.get('via', '-'))
            if e.code == 404: return []
            if e.code in (429, 500, 502, 503, 504) and attempt < 4: time.sleep(5 * (attempt + 1)); continue
            sys.exit(f'HTTP {e.code} for {url.split("?")[0]}: {body!r}')
        except urllib.error.URLError as e:
            if attempt < 4: time.sleep(5); continue
            sys.exit(f'Network error for {url.split("?")[0]}: {e.reason}')
        except Exception as e:
            if attempt < 4: time.sleep(5); continue
            raise

def token():
    cid, sec = os.environ.get('FUEL_FINDER_CLIENT_ID'), os.environ.get('FUEL_FINDER_CLIENT_SECRET')
    if not cid or not sec: sys.exit('Missing FUEL_FINDER_CLIENT_ID / FUEL_FINDER_CLIENT_SECRET secrets')
    j = req(BASE + '/oauth/generate_access_token', {'client_id': cid.strip(), 'client_secret': sec.strip()})
    if not isinstance(j, dict) or 'access_token' not in j: sys.exit('Token reply without access_token, keys: ' + (', '.join(j.keys()) if isinstance(j, dict) else type(j).__name__))
    log('token ok')
    return j['access_token']

def batches(path, tok):
    out, n = [], 1
    while True:
        j = req(BASE + path + '?' + urllib.parse.urlencode({'batch-number': n}), token=tok)
        items = j.get('items', j) if isinstance(j, dict) else j
        if not items: break
        out += items
        if len(items) < 500: break
        n += 1; time.sleep(0.8)
    return out

def is_diesel(ft):
    f = (ft or '').upper()
    return 'B7' in f or 'DIESEL' in f or f in ('SDV', 'HVO')

def main():
    tok = token()
    sites = {s['node_id']: s for s in batches('/pfs', tok)}
    prices = batches('/pfs/fuel-prices', tok)
    log(f'{len(sites)} forecourts, {len(prices)} price records')
    if sites: log('sample site:', json.dumps(next(iter(sites.values())))[:500]); log('sample site keys:', sorted(next(iter(sites.values())).keys()))
    if prices: log('sample price:', json.dumps(prices[0])[:400])
    out = []
    for p in prices:
        s = sites.get(p.get('node_id'))
        if not s: continue
        loc = s.get('location') or {}
        try: la, lo = float(loc.get('latitude')), float(loc.get('longitude'))
        except (TypeError, ValueError): continue
        if not (BOX[0] < la < BOX[1] and BOX[2] < lo < BOX[3]): continue
        if s.get('permanent_closure') or s.get('temporary_closure'): continue
        fp = {}
        for f in p.get('fuel_prices') or []:
            if not is_diesel(f.get('fuel_type')) or f.get('price') in (None, ''): continue
            v = float(f['price']); v = v * 100 if v < 10 else v  # store pence per litre
            if not 80 < v < 300: continue
            fp[f['fuel_type']] = [round(v, 1), f.get('price_last_updated')]
        if not fp: continue
        am = [str(a) for a in (s.get('amenities') or [])]
        out.append({'id': s['node_id'], 'lat': round(la, 5), 'lng': round(lo, 5),
                    'name': s.get('trading_name') or '', 'brand': s.get('brand_name') or s.get('mft_organisation_name') or '',
                    'pc': loc.get('postcode') or '', 'mway': bool(s.get('is_motorway_service_station')),
                    'super': bool(s.get('is_supermarket_service_station')),
                    'hgv': any('hgv' in a.lower() or 'truck' in a.lower() or 'lorry' in a.lower() for a in am),
                    'diesel': fp})
    log(f'{len(out)} South West forecourts with diesel prices')
    if not out: sys.exit('No stations kept - check field names in the log above')
    json.dump({'updated': datetime.datetime.utcnow().replace(microsecond=0).isoformat() + 'Z', 'source': 'Fuel Finder (gov.uk), Open Government Licence v3.0',
               'stations': out}, open('fuel.json', 'w'), separators=(',', ':'))

def run(where='github'):
    ok, err = True, None
    try: main()
    except SystemExit as e: ok, err = False, str(e.code)
    except Exception as e: ok, err = False, f'{type(e).__name__}: {e}'
    sec = os.environ.get('FUEL_FINDER_CLIENT_SECRET') or '\0'
    clean = lambda t: (t or '').replace(sec, '***')
    json.dump({'at': datetime.datetime.utcnow().isoformat() + 'Z', 'from': where, 'ok': ok, 'error': clean(err)[:800], 'log': [clean(l) for l in LOG]}, open('status.json', 'w'), indent=1)
    if not ok: print('ERROR', clean(err))
    return ok

if __name__ == '__main__':
    sys.exit(0 if run() else 1)
