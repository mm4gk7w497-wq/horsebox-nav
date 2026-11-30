---
name: maps-navigation-ui
description: Turn-by-turn navigation UI patterns for lorry sat-nav - manoeuvre display, lane guidance, distance countdown, rerouting, and map/guidance integration. Use when implementing or reviewing the guidance screen or map view.
---

# Maps & Navigation UI (Horsebox Nav)

Patterns for the turn-by-turn guidance screen and map view in a lorry sat-nav iPhone PWA.

## 1. Guidance screen layout

```
┌─────────────────────────────────────┐
│  [Status bar]                       │
├─────────────────────────────────────┤
│  NEXT:  LEFT  onto  A14  (350 yd)  │  ← Large, high-contrast, one line
│  ┌───────────────────────────────┐  │
│  │      [Lane diagram SVG]       │  │  ← When available from HERE
│  └───────────────────────────────┘  │
├─────────────────────────────────────┤
│  [Full-screen map, heading-up]      │  ← Leaflet, leaflet-rotate
│                                     │
│  [Vehicle marker fixed center]      │
│                                     │
│  [Restriction icons on map]         │
├─────────────────────────────────────┤
│  SPEED LIMIT:  50 mph  (signed 50) │  ← Large, legal goods vehicle limit
│  FUEL RANGE:  180 mi  |  NEXT: 25 mi│
│  [Mute] [Recenter] [Fuel] [Layers] │  ← Bottom dock, right-side primary
└─────────────────────────────────────┘
```

## 2. Manoeuvre display

- **Format:** `DIRECTION onto ROAD (DISTANCE)`
- **Direction:** LEFT / RIGHT / STRAIGHT / ROUNDABOUT / MERGE / FORK / UTURN
- **Distance:** Rounded to 50 yd / 50 m increments
- **Road name:** From HERE `section.name` or `section.roadNumbers`
- **Advance notice:** Show next+1 manoeuvre in smaller text below (optional)

## 3. Lane guidance (when HERE provides)

- **SVG diagram:** 2-4 lanes, highlight correct lane(s) in accent colour
- **Arrow per lane:** Straight, left, right, slight left/right
- **Position:** Between manoeuvre text and map
- **Fallback:** Text description if no lane data ("Use left 2 lanes")

## 4. Distance countdown

- **Primary:** Distance to next manoeuvre (large, tabular numerals)
- **Updates:** Every 10 m / 10 yd while guiding
- **Audio cue points:** 400 yd, 200 yd, 50 yd (if voice enabled)
- **Final approach:** "Turn now" at < 20 m

## 5. Rerouting UX

- **Automatic:** On deviation > 50 m from route
- **Indicator:** "Recalculating..." with spinner (top of map)
- **Timeout:** 10 s max — if no route → "Follow road signs"
- **Preserve:** Destination, truck profile, fuel stops
- **Discard:** Late responses from previous routing requests

## 6. Map view

- **Default:** Heading-up (rotates with vehicle)
- **Free drive mode:** North-up, vehicle marker moves
- **Zoom:** Pinch + zoom buttons (52 px, 76 px touch area)
- **Offline tiles:** Service worker + IndexedDB (7-day retention)
- **Restriction overlay:** Red icons for critical notices on route

## 7. Guidance suspension

When `canDrive` becomes false during guidance:
- **Banner:** "Route restricted for your lorry — follow road signs"
- **Map:** Switches to north-up free drive
- **Audio:** "Guidance suspended"
- **Auto-resume:** When valid lorry route found

## 8. Day/night map styles

- **Day:** Standard HERE vector style (or OSM fallback), high contrast
- **Night:** Dark map style, reduced luminance, accent colours preserved
- **Switch:** Follows iOS system appearance + `prefers-color-scheme`

## Review Checklist

- [ ] Manoeuvre: DIRECTION onto ROAD (DISTANCE), rounded
- [ ] Lane guidance SVG when available, text fallback
- [ ] Distance countdown updates every 10 m, tabular numerals
- [ ] Rerouting: auto, 10 s timeout, "Follow road signs" fallback
- [ ] Map: heading-up in guidance, north-up free drive
- [ ] Offline tiles work (service worker + IndexedDB)
- [ ] Restriction overlay shows critical notices
- [ ] Guidance suspension shows banner, switches to free drive
- [ ] Day/night map styles both work
- [ ] Bottom dock controls on right (driver side)