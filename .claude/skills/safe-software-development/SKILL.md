---
name: safe-software-development
description: Safety-oriented development practices for Horsebox Nav - defensive coding, error containment, offline resilience, and crash prevention for a lorry sat-nav web app.
---

# Safe Software Development

Horsebox Nav runs on an iPhone in a moving 12-tonne horsebox. A crash, hang, or data loss distracts the driver and can compromise navigation safety. Every change must be defensive by default.

## 1. Fail-soft principles

- **Never crash the app.** Wrap every risky operation (HERE API, Fuel Finder, IndexedDB, service worker, geolocation) in try/catch. Log the failure, continue running, show a plain message if user-visible.
- **Offline-first.** Every feature works without network. Network is a progressive enhancement — cache HERE responses, fuel prices, map tiles. Never block on a fetch.
- **Resource bounds.** Every cache (map tiles, routes, fuel prices) has a hard cap (7 days for maps per CLAUDE.md). When full, drop the oldest — never grow unbounded.
- **Time bounds.** Every async operation has a timeout. HERE routing, fuel sync, geolocation — if it doesn't return in budget, abort, use cached data, show "waiting for signal".

## 2. Error containment

- **Isolate subsystems.** Routing, fuel, map rendering, geolocation, offline storage — each in its own module with explicit error boundaries. A failure in one never stops another.
- **Restart, don't propagate.** On unexpected state (null route, corrupted IndexedDB, service worker registration failed), tear down that subsystem cleanly and reinitialize from known-good state. Do not throw up the stack.
- **State machine discipline.** Routing has explicit states (IDLE, PLANNING, ROUTING, GUIDING, SUSPENDED, ERROR). Transitions are logged. No implicit "it should be routed by now" assumptions.

## 3. Crash prevention checklist

- [ ] No optional chaining on critical paths without fallback (`route?.legs?.[0] ?? fallbackRoute`)
- [ ] No unhandled promise rejections — every `fetch`/async has `.catch()` or `try/catch`
- [ ] IndexedDB operations wrapped in transaction error handlers
- [ ] Service worker registration/install/activate all have error handlers
- [ ] Geolocation `watchPosition` has `errorCallback` and timeout
- [ ] HERE API responses validated before use (check `routes.length`, `notices`, `canDrive`)
- [ ] Fuel price data validated (price > 0, station has coordinates, timestamp recent)

## 4. Logging and observability

- **Console logging:** Structured, prefixed by subsystem (`[ROUTING]`, `[FUEL]`, `[MAP]`, `[OFFLINE]`, `[GEO]`)
- **Error reporting:** `console.error('[SUBSYSTEM]', error, { context: {...} })` — context has key values (route ID, station ID, tile coords)
- **State transitions:** `console.log('[ROUTING] STATE planning -> routing routeId=...')`
- **Performance marks:** `performance.mark('routing-start')`, `performance.measure('routing', 'routing-start', 'routing-end')`

## 5. Testing safety

- Unit tests for every pure function (routing parameters, speed limit logic, fuel calculations, date handling)
- Browser tests in `tests/` with fake HERE / Fuel Finder replies (`tests/run_all.sh`)
- Offline simulation: service worker + IndexedDB mocked, network disabled
- Stress tests: rapid re-routes, 1000 map tile requests, fuel price sync with 500 stations

## 6. Safety-critical invariants (never weaken)

- `canDrive` blocks real drives for: critical HERE notices, route > 36h, different truck/load, road closure, pending fuel-stop
- Missing restriction data → "None reported for your lorry" (NEVER "safe")
- Fuel access unknown → "Lorry access: unknown" (NEVER "accessible")
- Speed sign shows legal goods vehicle limit (GB/Scotland), never exceeds signed limit
- HERE `transportMode=truck` with configured dimensions, axles, gross/current weight

## Review gate

Before PR: `cd tests && ./run_all.sh` passes, zero console errors in test run, no new unsafe patterns in diff.