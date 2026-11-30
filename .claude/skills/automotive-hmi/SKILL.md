---
name: automotive-hmi
description: In-car human-machine interface principles for Horsebox Nav - information priority, glanceability, task length, lock-outs while moving, feedback and day/night for a lorry sat-nav on iPhone.
---

# Automotive HMI (Horsebox Nav)

The driver's primary task is driving a 12-tonne horsebox. Every screen is secondary and must be usable in short glances with one hand (often gloved). Pair this with `driver-distraction-guidelines` and `advanced-ui-ux-design`.

## 1. Information priority (highest first)

1. **Safety warnings:** Route blocked, critical restriction, road closure, height/weight warning. Interrupt, top-centre, red with icon and text, dismissable, never auto-hidden while condition persists.
2. **Navigation:** Next manoeuvre, distance, road name, lane guidance. Always visible when guiding.
3. **Speed limit:** Legal goods vehicle limit (GB/Scotland), never exceeds signed limit. Large, high-contrast.
4. **Vehicle status:** Fuel range, next fuel stop, current load vs gross weight. Quiet; promote only when out of range.
5. **Everything else** (fuel prices, map layers, settings): One tap away.

A lower priority never covers a higher one. Two alerts at once: show the most urgent, queue the rest.

## 2. Glanceability

- The answer to "what do I need now?" must be readable in one glance of under 2 seconds: one lead element per region, large numerals, short labels, no paragraphs.
- Fixed positions: The same information lives in the same place on every visit (spatial memory beats scanning).
- Text the driver must read while moving: A few words, not sentences. Numbers rounded to what is useful ("350 yd", "12 min", "40 mph"), never false precision.
- Icons always paired with a label on primary controls; label-only is fine, icon-only only for universal glyphs (play, pause, next, previous, volume, home).

## 3. Task design

- Common tasks take one tap from the guidance screen (zoom, mute, fuel stop, recenter). Nothing common is more than two steps deep.
- Every task can be paused and resumed: no time-outs that lose input, no modal that traps the driver.
- Text entry, long lists, video and settings pages are parked-only (see `driver-distraction-guidelines`).
- Destructive actions (clear route, forget truck profile, reset fuel data) need a confirmation that is quick to answer but hard to trigger by accident (separate button position, not a double tap).

## 4. Feedback

- Every tap gives visible feedback in under 100 ms (pressed tone/scale), and the result within about 250 ms or a progress state.
- System state is always shown, never implied: routing/guiding/suspended, online/offline, GPS accuracy, fuel stop planned.
- Errors say what happened and what to do, in plain words ("No lorry route found — follow road signs").

## 5. Day and night

- **Night:** Lower overall luminance, no large white areas, red/orange only for warnings; follows iOS system appearance.
- **Day:** High contrast for glare; avoid thin hairline text and low-contrast tints.
- **Transitions:** Fade over about 300 ms, never flash.

## 6. Physical context of this vehicle

- iPhone mounted in cab of 12-tonne horsebox (UK, right-hand drive).
- Driver reaches from right side: put primary guidance controls on right or bottom, not top-left.
- Gloved fingers: targets ≥ 44 pt (iOS HIG), ≥ 8 pt apart; no precise drags while moving (sliders get large thumbs, respond to track taps).
- Road vibration: large touch targets, no hover-dependent UI.
- Sun glare: high contrast, no glassmorphism/frosted panels that wash out.

## Review checklist

- [ ] Priority order respected; nothing lower covers anything higher.
- [ ] Each region readable in a 2-second glance; positions stable.
- [ ] Common tasks one tap away; parked-only content locked while moving.
- [ ] Every control gives immediate feedback and shows its state.
- [ ] Day and night both checked.
- [ ] Primary controls reachable from right-hand driver position.
- [ ] Targets ≥ 44 pt, gaps ≥ 8 pt, contrast ≥ 4.5:1.
- [ ] No glassmorphism, frosted panels, or hover-dependent UI.