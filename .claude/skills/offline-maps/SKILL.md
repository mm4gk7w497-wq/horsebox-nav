---
name: offline-maps
description: Offline map tile caching and route storage for Horsebox Nav - service worker, IndexedDB, 7-day retention, stale-while-revalidate, and offline-first navigation patterns.
---

# Offline Maps (Horsebox Nav)

Horsebox Nav must work without signal in a moving horsebox. This skill covers the offline map architecture.

## 1. Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    index.html (PWA)                          │
├─────────────────────────────────────────────────────────────┤
│  Service Worker (sw.js)          │  IndexedDB               │
│  ├── Cache: app shell            │  ├── routes (geometry)   │
│  ├── Cache: map tiles (7 days)   │  ├── fuel prices         │
│  ├── Fetch handler               │  ├── truck profiles      │
│  └── Background sync (fuel)      │  └── settings            │
└─────────────────────────────────────────────────────────────┘
```

## 2. Service Worker (`sw.js`)

- **CACHE identifier:** Bump when shell files change (`index.html`, `sw.js`, `manifest.webmanifest`)
- **Install:** Cache app shell (HTML, CSS, JS, icons)
- **Activate:** Clean old caches, claim clients
- **Fetch handler:**
  - App shell: `cache-first` (network only for updates)
  - Map tiles: `stale-while-revalidate` (serve cached, update in background)
  - HERE API: `network-first` with offline fallback (cached route)
  - Fuel prices: `network-first` with offline fallback (IndexedDB)
- **Background sync:** Fuel price sync when online (owner's Mac → `fuel-data` branch)

## 3. Map Tile Caching

- **Source:** HERE vector tiles (or OSM fallback)
- **Storage:** Service worker cache + IndexedDB (for metadata)
- **Retention:** 7 days maximum (per CLAUDE.md, AI-COLLABORATION.md §13)
- **Eviction:** LRU when quota approached (50 MB iOS PWA limit)
- **Pre-fetch:** Current route corridor + 5 km buffer when route planned

## 4. Route Storage (IndexedDB)

- **Schema:** `routes` object store
  - `id`: UUID
  - `geometry`: GeoJSON LineString (simplified to ≤ 1000 points)
  - `manoeuvres`: Array of turn instructions
  - `notices`: HERE restriction notices
  - `truckProfile`: Dimensions/weights at planning time
  - `timestamp`: Planning time
  - `fuelStops`: Planned fuel stops
- **Retrieval:** By ID, or latest valid for current truck profile
- **Offline guidance:** Full turn-by-turn works from stored geometry

## 5. Fuel Price Storage (IndexedDB)

- **Schema:** `fuel` object store
  - `stationId`: Unique identifier
  - `price`: pence/litre
  - `coordinates`: [lon, lat]
  - `brand`: Station brand
  - `lorryAccess`: "unknown" | "yes" | "no"
  - `timestamp`: Last update
- **Source:** `tools/fuel_sync.py` → `fuel-data` branch → fetched at startup
- **Retention:** 30 days (prices change)

## 6. Offline-First Patterns

- **Never block UI on network** — show cached data immediately, update when response arrives
- **Skeleton screens** for initial load (map, route list, fuel list)
- **Stale-while-revalidate** for all cached resources
- **Explicit offline indicator** in status bar (wifi-slash icon)
- **Guidance continues** from stored route geometry when offline
- **Rerouting requires network** — if offline and off-route: "Follow road signs"

## 7. Quota Management

- **iOS PWA limit:** ~50 MB total (Cache + IndexedDB)
- **Priorities:**
  1. App shell (immutable, ~2 MB)
  2. Current route geometry (~500 KB)
  3. Map tiles for route corridor (~10-20 MB)
  4. Fuel prices (~1 MB)
  5. Older routes/tiles (evicted first)
- **Monitor:** `navigator.storage.estimate()` at startup, log if > 80%

## 8. Testing Offline Behaviour

- **DevTools:** Network → Offline checkbox
- **Tests:** `tests/run_all.sh` includes offline scenarios
- **Verify:** Route guidance works, map tiles render, fuel prices show, no console errors

## Review Checklist

- [ ] Service worker `CACHE` bumped when shell files change
- [ ] App shell: cache-first, map tiles: stale-while-revalidate
- [ ] Map tile retention ≤ 7 days, LRU eviction
- [ ] Route geometry stored in IndexedDB, works offline
- [ ] Fuel prices in IndexedDB, 30-day retention
- [ ] Never blocks UI on network — skeleton screens, stale-while-revalidate
- [ ] Explicit offline indicator shown
- [ ] Guidance works offline from stored route
- [ ] Rerouting requires network, graceful fallback
- [ ] Quota monitored, < 50 MB total