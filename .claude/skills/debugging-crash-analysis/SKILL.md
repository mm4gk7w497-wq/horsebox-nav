---
name: debugging-crash-analysis
description: Systematic debugging and crash analysis for Horsebox Nav iPhone PWA - log collection, root cause isolation, reproduction, and fix verification. Use when investigating crashes, freezes, service worker failures, or unexplained behaviour on iPhone.
---

# Debugging & Crash Analysis (Horsebox Nav)

Horsebox Nav runs on an iPhone in a moving vehicle. Debugging must work with limited tooling — no adb, no direct filesystem access, Safari Web Inspector only when connected to Mac.

## 1. Evidence hierarchy (most to least reliable)

1. **Safari Web Inspector** (iPhone connected to Mac) — Console, Network, Storage, Sources, Timeline
2. **Console logs from owner** — Screenshots or copy-paste of `console.error`/`console.log` output
3. **Test suite output** (`tests/run_all.sh`) — Playwright/Chrome test failures with stack traces
4. **Owner description** — "it froze", "map disappeared", "route vanished" — treat as symptom, not diagnosis
5. **GitHub Actions logs** — CI test runs, fuel sync workflow

## 2. Common failure categories on iPhone PWA

| Category | Typical Cause | Investigation |
|----------|---------------|---------------|
| **Service worker failure** | `install`/`activate` error, cache quota exceeded | Check `sw.js` registration, `caches.open()`, quota limits (50 MB) |
| **IndexedDB corruption** | Quota exceeded, schema mismatch, private browsing | Check `IDBTransaction.onerror`, `indexedDB.deleteDatabase()` recovery |
| **HERE routing error** | Invalid params, API limit, network timeout | Check request params (`transportMode=truck`, dims), response `notices`, `error` |
| **Map tile load failure** | Offline, tile server error, CORS | Check service worker `fetch` handler, `caches.match()`, IndexedDB tile store |
| **Geolocation loss** | GPS timeout, permission denied, background tab | Check `watchPosition` errorCallback, `enableHighAccuracy`, timeout |
| **Fuel sync failure** | Owner's Mac offline, Fuel Finder blocks, GitHub API limit | Check `tools/fuel_sync.py` logs, `fuel-data` branch commits |
| **Memory pressure** | Large route geometry, many map tiles, long session | Check Safari memory, simplify geometries, clear old tiles |

## 3. Reproduction protocol

1. **Collect exact steps** from owner (what screen, what action, iOS version, online/offline)
2. **Check test suite** — run `cd tests && ./run_all.sh` locally and in CI
3. **Reproduce in desktop Chrome** with device emulation (iPhone 14 Pro, 390x844)
4. **If Safari-specific:** Use Safari Web Inspector on real iPhone connected to Mac
5. **If offline-related:** Disable network in DevTools, test service worker + IndexedDB
6. **If HERE-related:** Use fake HERE replies in `tests/` (mock responses)

## 4. Root cause isolation

- **Binary search the change:** `git bisect` between last-known-good and failing commit
- **Disable subsystems:** Comment out routing, fuel, map, geolocation init one at a time
- **Minimal reproduction:** Strip `index.html` to smallest failing case (single function)
- **Check console errors:** Zero tolerance — every `console.error` must be explained or fixed
- **Check test coverage:** New bug → add test case in `tests/`

## 5. Fix verification

- Test suite passes: `cd tests && ./run_all.sh` (zero FAIL, zero crash, zero timeout)
- GitHub Actions Tests workflow passes
- Zero console errors in manual test on iPhone (Safari Web Inspector)
- Offline behaviour verified (network disabled, cached route/map works)
- Safety invariants hold: `canDrive` logic, restriction wording, speed limits
- No new unsafe patterns in diff

## 6. Debugging tools available

| Tool | Purpose |
|------|---------|
| Safari Web Inspector | Live debugging on iPhone (Console, Network, Storage, Timeline) |
| `tests/run_all.sh` | Playwright + Chrome browser tests with fake HERE/Fuel replies |
| `tools/fuel_sync.py` | Diesel price sync from gov.uk (run on owner's Mac) |
| GitHub Actions Tests workflow | CI validation on every push/PR |
| `console.log` / `console.error` | Structured logging with subsystem prefixes |
| `performance.mark` / `measure` | Timing critical paths (routing, tile load) |

## 7. Owner communication

When reporting a debugging investigation:
- Exact commit SHA investigated
- Evidence source (Web Inspector, test output, owner description, CI logs)
- Root cause hypothesis with supporting evidence
- Fix applied and validation results
- Physical iPhone/vehicle testing still required (never claim "fixed on iPhone" without owner confirmation)