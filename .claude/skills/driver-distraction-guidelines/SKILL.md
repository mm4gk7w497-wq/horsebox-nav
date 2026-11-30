---
name: driver-distraction-guidelines
description: Driver distraction rules for Horsebox Nav iPhone PWA - NHTSA visual-manual guidelines, European Statement of Principles on HMI, and UK law applied to a lorry sat-nav on iPhone. Use when deciding what is available while driving, how much text to show, and what must lock out.
---

# Driver Distraction Guidelines (Horsebox Nav)

Horsebox Nav is a lorry sat-nav PWA running on iPhone in a 12-tonne horsebox. The same safety principles apply, adapted for iPhone/PWA context.

## 1. NHTSA Visual-Manual Driver Distraction Guidelines (USA, 2013)

Key numeric criteria:
- **Single glance:** ≤ 2.0 s; ≥ 85 % of glances ≤ 2.0 s
- **Total eyes-off-road time per task:** ≤ 12 s (occlusion test: task completable with 12 s shutter-open)
- **Per se lock-outs while moving (recommended disabled unless parked):**
  - Manual text entry (> ~6 button presses)
  - Reading > ~30 characters of non-numeric text per task; auto-scrolling text
  - Video, moving images, photos not related to driving
  - Lists requiring scrolling beyond one short page
- Displays near forward line of sight; one-hand operable

## 2. European Statement of Principles on HMI (ESoP, 2006)

- No sustained-attention content while driving
- Driver controls interaction pace (no forced timeouts, interruptible/resumable tasks)
- Timely, accurate, quickly understood; safety-relevant has priority
- No two-hands-off-wheel requirement; grouped/prioritised visual info
- System status/malfunctions always shown clearly

## 3. UK Law (Highway Code, Construction and Use Regulation 109)

- **Regulation 109:** Screen showing non-driving info must not be visible to driver while moving. Permitted: vehicle state/equipment, location/road (navigation), manoeuvring views, info helping driver drive.
  - Navigation, vehicle data, media status/controls: ✅ permitted
  - Video, photo galleries, web pages, long-text diaries: ❌ not permitted
- **Rule 148:** Avoid distraction (loud music, adjusting equipment)
- **Rule 149:** Illegal to hold/use phone while driving; hands-free must not distract
- **Rule 150:** Do not let in-vehicle systems distract; driver must be in control

## 4. iPhone/PWA-Specific Application

| Content | While Moving (≥ 5 km/h) | Parked |
|---------|-------------------------|--------|
| Next turn, map, ETA, lane guidance | ✅ Yes | ✅ Yes |
| Speed limits, restriction warnings | ✅ Yes | ✅ Yes |
| Fuel range, next fuel stop | ✅ Yes | ✅ Yes |
| Truck profile / load details | ✅ Short (≤ 30 chars) | ✅ Full |
| Route planning, destination entry | ❌ Lock (show "Parked only") | ✅ Yes |
| Settings, fuel sync, truck config | ❌ Lock | ✅ Yes |
| Long text (fuel brand notes, etc.) | ❌ No | ✅ Yes |

**Speed detection:** GPS (`navigator.geolocation.getCurrentPosition` speed, or HERE route speed). If speed ≥ 1.5 m/s (5.4 km/h) for > 3 s → "moving". Valid for 10 s after last reading.

**Implementation in `index.html`:**
- `isMoving()` function using GPS speed
- `applyMovingLock()` adds `data-moving-lock` to locked elements
- CSS: `[data-moving-lock] { pointer-events: none; opacity: 0.5; }`
- Locked elements show "Available when parked" tooltip
- Preview: `?moving=1` query parameter

**iPhone-specific:**
- PWA runs fullscreen (no Safari chrome) — `display: standalone`
- Safe area insets respected (notch, Dynamic Island, home indicator)
- Touch targets ≥ 44 pt (iOS minimum), ≥ 8 pt apart
- No hover-dependent UI (touch only)
- Voice guidance via SpeechSynthesis (hands-free)

## 5. What This Means for Horsebox Nav

### Always allowed while moving (glanceable, < 2 s):
- Next manoeuvre (one line: "LEFT onto A14 (350 yd)")
- Lane guidance SVG (2-4 lanes, highlight correct)
- Distance countdown (large, tabular numerals)
- Speed limit (large, legal goods vehicle limit)
- Fuel range / next fuel (short)
- Offline indicator (icon only)
- Mute / Recenter / Fuel / Layers (bottom dock, right-side primary)

### Allowed but brief (≤ 30 chars non-numeric):
- Next event title + time (Diary, if shown)
- Restriction notice banner (one line)

### Locked while moving ("Available when parked"):
- Destination entry / search
- Route planning / multi-stop
- Truck profile editor (dimensions, weights, axles)
- Fuel price sync / settings
- Fuel station detail view
- Settings screens
- Route replay / saved drives

### Never shown while moving:
- Long text (fuel brand notes, restriction details > 1 line)
- Video, animations, photo galleries
- Web views, browser content
- Scrolling lists > 1 screen

## 6. Review Checklist

- [ ] Each driving task fits in 2-second glances and 12 s total
- [ ] No > 30 characters non-numeric text per task while moving; no auto-scrolling text
- [ ] Parked-only content locks with clear "Available when parked" message
- [ ] Nothing forces a timed response; tasks can be paused/resumed
- [ ] No video or entertainment imagery visible while moving
- [ ] Touch targets ≥ 44 pt, gaps ≥ 8 pt
- [ ] Safe area insets applied (notch, Dynamic Island, home indicator)
- [ ] Voice guidance works hands-free
- [ ] Speed detection reliable (GPS fallback if HERE unavailable)

## Owner Decision

The CX-5 Launcher owner (21 Nov 2026) removed "Available when parked" lock-outs for that project. **Do not apply that decision to Horsebox Nav.** Horsebox Nav is a lorry sat-nav on iPhone — lock-outs are a legal requirement (Regulation 109) and must remain. The owner must explicitly authorise any change to lock-out behaviour for Horsebox Nav.