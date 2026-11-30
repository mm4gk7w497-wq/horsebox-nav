# Horsebox Nav — Developer Handoff

Updated 30 Nov 2026 (current main branch). This document captures the project state for continuation.

## Key facts

- **Project:** Horsebox Nav — lorry sat-nav web app for 12-tonne horsebox (iPhone PWA, GitHub Pages)
- **Repository:** https://github.com/mm4gk7w497-wq/horsebox-nav
- **Live app:** https://mm4gk7w497-wq.github.io/horsebox-nav/ (GitHub Pages from `main`)
- **Architecture:** Single-file `index.html` (HTML, CSS, JS), `sw.js` service worker, `manifest.webmanifest` PWA
- **Routing:** HERE API `transportMode=truck` with vehicle dimensions, axles, gross/current weight
- **Fuel prices:** gov.uk Fuel Finder, synced from owner's Mac via `tools/fuel_sync.py` → `fuel-data` branch
- **Offline:** Service worker + IndexedDB for map tiles (7-day retention), routes, fuel prices
- **Testing:** `tests/` — Playwright + Chrome with fake HERE/Fuel replies (`./run_all.sh`)
- **No build step** — push to `main` = live release

## Confirmed working

- Truck routing with HERE (critical restrictions block `canDrive`)
- Offline map tiles (7-day retention, service worker + IndexedDB)
- Fuel price sync from owner's Mac (GitHub Actions paused, runs manually)
- Guidance screen: manoeuvre, lane guidance, distance countdown, speed limits
- `canDrive` logic: critical notices, 36h age, truck/load mismatch, road closure, pending fuel
- Safety wording: "None reported for your lorry", "Lorry access: unknown"
- UK/Scotland goods vehicle speed limits (never exceeds signed limit)
- Day/night themes (follows iOS), portrait/landscape
- PWA install, service worker offline shell
- Test suite passes in CI (GitHub Actions Tests workflow)

## Unverified / waiting for owner

- Real-vehicle testing with 12-tonne horsebox on restricted roads
- Height/weight restriction accuracy on specific UK routes
- Fuel price freshness in remote areas
- Offline guidance over long distances (> 100 miles without signal)
- iPhone battery/thermal behaviour on 8+ hour drives
- Voice guidance with iOS SpeechSynthesis in cab noise
- Dynamic Island / notch safe area on iPhone 14 Pro+

## Decisions

- **No native app** — PWA only, iPhone Safari/WebKit
- **No background sync for routing** — requires network, offline = "Follow road signs"
- **Fuel Finder blocks GitHub runners** — owner's Mac syncs, publishes to `fuel-data` branch
- **HERE usage:** "Keep it free" tier, pauses at monthly limit
- **Offline map retention:** 7 days maximum (AI-COLLABORATION.md §13)
- **Route age limit:** 36 hours for real drives
- **Keys never in repo:** HERE key, Fuel Finder credentials, GitHub tokens on owner's devices only

## Known issues / technical debt

- `index.html` is monolithic (4000+ lines) — consider module split if it grows
- Service worker cache quota management (50 MB iOS limit) — monitor at startup
- Leaflet + leaflet-rotate bundle size — consider lighter map lib if needed
- Fake HERE/Fuel replies in tests need maintenance as APIs evolve
- No automated visual regression — manual Safari Web Inspector screenshots only

## Next candidates (nothing approved)

- Visual regression automation (Playwright screenshot diff)
- Route replay/analysis from saved drives
- Multi-stop route planning with fuel optimization
- Apple Watch companion for glanceable next-turn
- CarPlay support (if unit supports it)
- Offline map pre-download by region (not just route corridor)

## Before sharing with anyone

- No API keys, credentials, tokens in repository (verify with `git log --all --full-history -- "*key*" "*secret*" "*token*"`)
- `main` is live — every merge is a release, owner authorisation required
- Safety invariants never weakened (`canDrive`, wording, speed limits)
- Test suite passes before any PR merge