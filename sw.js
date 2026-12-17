// Horsebox Nav offline shell.
// The app page is fetched fresh whenever there is signal (so updates arrive straight away),
// and served from the phone when there is no signal. Icons and the map library are kept on the phone.
// Map pieces saved with "Download map for no signal" are served when the network can't be reached.
const CACHE = 'hbnav-v11';
const TRIP = 'hbnav-trip'; // prefix: each download is its own store, e.g. hbnav-trip-1764320000000
const MAX_AGE = 7 * 864e5;
const LOCAL = ['./', './index.html', './manifest.webmanifest', './icon-180.png', './icon-512.png'];
const CDN = [
  'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css',
  'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js',
  'https://unpkg.com/leaflet-rotate@0.6.2/dist/leaflet-rotate.js'
];

self.addEventListener('install', e => {
  // The app's own files must all arrive, or this update isn't installed (the old version keeps working).
  e.waitUntil(caches.open(CACHE).then(async c => {
    await c.addAll(LOCAL);
    await Promise.all(CDN.map(u => c.match(u).then(hit => hit || caches.match(u)).then(hit => hit ? c.put(u, hit) : c.add(u)).catch(() => {})));
  }).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE && !k.startsWith(TRIP)).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});

// Newest saved copy of a map piece, ignoring anything older than 7 days.
async function savedTile(key) {
  const names = (await caches.keys()).filter(k => k.startsWith(TRIP)).sort().reverse();
  for (const n of names) {
    const hit = await (await caches.open(n)).match(key);
    if (!hit) continue;
    const at = +hit.headers.get('X-Saved-At') || 0;
    if (Date.now() - at > MAX_AGE) { caches.delete(n); continue; }
    return hit;
  }
  return null;
}

function timeout(ms) { return new Promise((_, rej) => setTimeout(() => rej(new Error('timeout')), ms)); }

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  // HERE base map pieces: live when there's signal, the saved trip copy when there isn't.
  // Explicit "download for no signal" requests always go to the network, never to a saved copy.
  if (url.hostname === 'maps.hereapi.com' && url.searchParams.has('hbdl')) return;
  const m = url.hostname === 'maps.hereapi.com' && url.pathname.match(/^\/v3\/base\/mc\/(\d+)\/(\d+)\/(\d+)\//);
  if (m) {
    const key = 'https://hbnav.trip/' + m[1] + '/' + m[2] + '/' + m[3];
    e.respondWith(savedTile(key).then(saved => {
      if (!saved) return fetch(req);
      if (self.navigator && self.navigator.onLine === false) return saved;
      return Promise.race([fetch(req), timeout(4000)]).then(res => res.ok ? res : saved).catch(() => saved);
    }));
    return;
  }
  // Never cache other live map, traffic, search or routing data.
  if (url.hostname.endsWith('hereapi.com') || url.hostname.endsWith('openstreetmap.org')) return;

  const isPage = req.mode === 'navigate' || (url.origin === location.origin && /\/(index\.html)?$/.test(url.pathname));
  if (isPage) {
    // Network first; only a good page replaces the phone copy.
    e.respondWith(
      Promise.race([fetch(req), timeout(5000)])
        .then(res => {
          if (res.ok) { const copy = res.clone(); caches.open(CACHE).then(c => c.put('./index.html', copy)); return res; }
          return caches.match('./index.html').then(r => r || res);
        })
        .catch(() => caches.match('./index.html').then(r => r || caches.match('./')))
    );
    return;
  }
  if (url.origin === location.origin || url.hostname === 'unpkg.com') {
    e.respondWith(
      caches.match(req).then(hit => hit || fetch(req).then(res => {
        if (res.ok) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(req, copy)); }
        return res;
      }))
    );
  }
});
