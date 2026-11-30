---
name: navigation-app-development
description: Specialist patterns for lorry sat-nav development - truck routing, vehicle restrictions, guidance UX, offline navigation, and safety-critical invariants. Use when implementing or reviewing any routing, guidance, or navigation feature.
---

# Navigation App Development (Lorry Sat-Nav)

Horsebox Nav is a specialist lorry sat-nav for a 12-tonne horsebox. This skill codifies the patterns that make it safe and usable for heavy goods vehicle navigation.

## 1. HERE Truck Routing

- **Always:** `transportMode=truck` with configured vehicle dimensions
- **Required parameters:**
  - `truck[height]` (cm), `truck[width]` (cm), `truck[length]` (cm)
  - `truck[axleCount]`, `truck[grossWeight]` (kg), `truck[weightPerAxle]` (kg)
  - `truck[limitedWeight]` (current load, kg), `truck[trailerCount]`
- **Response handling:**
  - `routes[0].sections[0].notices` — check every notice
  - `severity: "critical"` + `code: "vehicleRestriction"` or `"roadClosed"` → blocks `canDrive`
  - `severity: "warning"` → show to driver, allow drive with caution
  - Empty `routes` array → no valid lorry route → guidance suspended

## 2. Route Validation & `canDrive`

**`canDrive` blocks real driving when ANY true:**
- Critical restriction notice in route (`vehicleRestriction`, `roadClosed`)
- Route age > 36 hours (`route.timestamp < Date.now() - 36*60*60*1000`)
- Planned for different truck dimensions or load config
- Active road closure on route
- Pending fuel-stop update (route planned with fuel stop not yet confirmed)

**Wording invariants (NEVER change):**
- Missing restriction data → "None reported for your lorry" (NEVER "safe", "clear", "no restrictions")
- Fuel station lorry access unknown → "Lorry access: unknown" (NEVER "accessible", "suitable")
- Route blocked → "Route restricted for your lorry" with detail

## 3. Guidance UX

- **Next manoeuvre:** Large, high-contrast, readable at 70 mph in 1 second
- **Distance to turn:** Countdown in yards/metres, rounded (not "347 yd" → "350 yd")
- **Lane guidance:** Visual lane diagram when available from HERE
- **Speed limit:** Legal goods vehicle limit (GB/Scotland), never exceeds signed limit
- **Unknown road type:** "EST. LIMIT" with conservative lower limit
- **Rerouting:** Automatic on deviation, but if fails → "Follow road signs" until valid lorry route found
- **Voice:** iOS SpeechSynthesis (if enabled), concise instructions only

## 4. Route Invalidation

**Any change to trip cancels planned route:**
- Destination changed
- Start point changed
- Departure/arrival time changed
- Leave at / Arrive by mode changed
- Vehicle dimensions/weight changed

**Late responses from superseded requests are discarded** — check request ID/timestamp before applying

## 5. Offline Navigation

- **Route geometry stored locally** (IndexedDB) — works without signal
- **Map tiles cached** via service worker + IndexedDB (7-day retention)
- **Turn-by-turn instructions** work offline once route loaded
- **Rerouting requires network** — if offline and off-route → "Follow road signs"
- **Fuel prices** available offline (synced from owner's Mac)

## 6. Vehicle Configuration

- **Dimensions:** Height, width, length, axles — set in Settings, validated (positive numbers)
- **Weights:** Gross weight, current load — current load ≤ gross weight
- **Profile switching:** Multiple truck profiles supported, only one active
- **Validation:** Reject impossible configs (height > 5m, weight > 44t UK)

## 7. Speed Limits (UK Goods Vehicles)

| Road Type | England/Wales | Scotland |
|-----------|---------------|----------|
| Motorway | 60 mph | 60 mph |
| Dual carriageway | 50 mph | 50 mph |
| Single carriageway | 40 mph | 40 mph |
| Built-up area | 30 mph | 30 mph |
| **Signed limit** | **Never exceed** | **Never exceed** |
| Unknown type | EST. LIMIT (lower) | EST. LIMIT (lower) |

## 8. Map Rendering (Leaflet)

- **Full-screen default**, controls overlay
- **Vehicle marker:** Fixed center (guidance) or moving (free drive)
- **Map rotation:** `leaflet-rotate` plugin, heading-up in guidance
- **Offline tiles:** Service worker caches, IndexedDB stores (7 days)
- **Restriction overlay:** Critical notices shown on map with icon

## Review Checklist

- [ ] `transportMode=truck` with all configured dimensions/weights
- [ ] Every critical notice checked, `canDrive` blocks correctly
- [ ] "None reported for your lorry" wording preserved
- [ ] "Lorry access: unknown" wording preserved
- [ ] Route age > 36h blocks real drives
- [ ] Different truck/load blocks real drives
- [ ] Road closure / pending fuel blocks real drives
- [ ] Reroute failure → guidance suspended
- [ ] UK/Scotland speed limits correct, never exceed signed
- [ ] Route invalidated on any trip change
- [ ] Late superseded responses discarded
- [ ] Offline: route geometry, map tiles, fuel prices work
- [ ] Map: full-screen, heading-up in guidance, restriction overlay