"""One-off check: can GitHub's servers reach the public Fuel Finder CSV (no login)?"""
import json, re, urllib.request, urllib.error, urllib.parse
PAGE = 'https://www.developer.fuel-finder.service.gov.uk/fuel-finder/access-latest-fuelprices'
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15'
out = {}
def get(url, rng=None):
    h = {'User-Agent': UA, 'Accept': '*/*'}
    if rng: h['Range'] = 'bytes=0-1500'
    try:
        r = urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=60)
        return r.status, r.geturl(), dict(r.headers), r.read(400000 if not rng else 1600)
    except urllib.error.HTTPError as e:
        return e.code, url, dict(e.headers), e.read(300)
    except Exception as e:
        return 'ERR', url, {}, str(e).encode()
st, final, hd, body = get(PAGE)
out['page'] = {'status': st, 'final_url': final, 'server': hd.get('Server') or hd.get('server'), 'len': len(body)}
html = body.decode('utf-8', 'replace')
links = sorted(set(urllib.parse.urljoin(final, h) for h in re.findall(r'href="([^"]+)"', html) if 'csv' in h.lower() or 'download' in h.lower()))
out['links'] = links[:15]
for l in links[:4]:
    s2, f2, h2, b2 = get(l, rng=True)
    out.setdefault('downloads', []).append({'link': l, 'status': s2, 'final': f2[:200], 'type': h2.get('Content-Type') or h2.get('content-type'), 'size': h2.get('Content-Range') or h2.get('Content-Length') or h2.get('content-length'), 'start': b2[:600].decode('utf-8', 'replace')})
json.dump(out, open('csv_status.json', 'w'), indent=1); print(json.dumps(out, indent=1)[:3000])
