---
name: advanced-ui-ux-design
description: Distinctive, intentional visual design for Horsebox Nav iPhone PWA - typography, colour, layout, motion, and mobile/lorry-specific principles. Use when designing or reviewing any screen, card, icon, or visual element the driver sees.
---

# Advanced UI/UX Design (Horsebox Nav)

This skill codifies Horsebox Nav's specific design language for an iPhone PWA used in a 12-tonne horsebox. It reflects deliberate choices for a lorry sat-nav, not generic mobile defaults.

## 1. Design DNA

- **Primary use case:** Lorry sat-nav for 12-tonne horsebox, iPhone mounted in cab
- **Visual priorities:** Glanceability at 70 mph, one-handed operation, daylight readability, night vision preservation
- **No hero image** — this is a tool, not a brand showcase
- **Accent colour:** Single accent (HERE green `#00A859` or owner-chosen), used sparingly for primary actions only
- **No:** gradient text, neon glows, purple/indigo/cyan "AI" palettes, decorative gradients

## 2. Typography

- **System fonts preferred** — San Francisco (iOS), no bundled fonts needed (online by default)
- **Tabular numerals** for dynamic numbers (speed, distance, ETA, fuel price): `font-variant-numeric: tabular-nums`
- **Type scale:** Intentional. Minimum body text 17 pt (iOS standard). Touch targets ≥ 44 pt (iOS HIG), ≥ 8 pt apart
- **Contrast:** ≥ 4.5:1 for text, ≥ 3:1 for large text/icons, measured on both light/dark backgrounds
- **No:** eyebrow labels, tracked ALL-CAPS rows, meta strings with middle dots, emoji as icons

## 3. Layout & Spatial Hierarchy (iPhone, portrait & landscape)

- **Information priority:**
  1. Safety warnings (route blocked, restriction critical, road closure)
  2. Navigation: next manoeuvre, distance, road name, lane guidance
  3. Speed limit (legal goods vehicle limit, never exceeds signed)
  4. Vehicle status: fuel range, next fuel stop, weight/height warnings
  5. Everything else (fuel prices, settings, map layers) — one tap away
- **Fixed positions:** Same information, same place, every visit
- **Glanceability:** Answer to "what do I need now?" in < 2 seconds. Large numerals, short labels
- **Safe area:** Respect iPhone notch/Dynamic Island, home indicator
- **Landscape:** Navigation map wider, controls on right (driver side in UK)

## 4. Visual Rules

- **No:** generic card grids, bordered boxes around everything, gratuitous shadows, nested cards
- **No:** glassmorphism, `backdrop-filter` blur, frosted translucent panels (cost legibility in sun)
- **Depth:** From tone steps and elevation, not shadows
- **Cards:** Large, separated targets for gloved fingers, not a grid of identical boxes
- **Map:** Full-screen default, controls overlay with semi-transparent background

## 5. Motion & Feedback

- **Crisp, deterministic:** Tap = immediate visual response < 100 ms. Transitions 150-300 ms ease-out
- **No:** bouncy/springy animations, parallax, decorative motion
- **Feedback:** Every control shows state (pressed, loading, success, error)
- **System state always shown:** Routing/guiding/suspended, online/offline, GPS accuracy

## 6. Light/Dark Themes

- **Auto:** Follows iOS system appearance
- **Day:** High contrast for glare, no thin hairlines, no low-contrast tints
- **Night:** Lower luminance, no large white areas, red/orange only for warnings
- **Transitions:** Fade ~300 ms, never flash

## 7. Icons & Inline SVG

- **All icons:** Inline SVG (Leaflet markers, UI controls, speed signs)
- **No:** icon fonts, emoji, Unicode glyphs as UI icons
- **Speed sign:** SVG ring + text, dynamically updated
- **Restriction icons:** Standard traffic sign shapes

## 8. iPhone Safari / PWA Constraints

- **Viewport:** `width=device-width, initial-scale=1, viewport-fit=cover`
- **Touch:** `touch-action: manipulation` on controls, no double-tap zoom on map
- **Scroll:** `-webkit-overflow-scrolling: touch` for momentum
- **PWA:** `manifest.webmanifest`, `sw.js` for offline shell, icons 180/512px
- **Service worker:** Update `CACHE` identifier when shell files change

## 9. Offline-First Design

- **Map tiles:** Cached via service worker + IndexedDB (7-day retention)
- **Routes:** Stored locally, work without signal
- **Fuel prices:** Synced from owner's Mac, available offline
- **UI never blocks on network** — skeleton screens, stale-while-revalidate

## Review Checklist

- [ ] Single accent, no AI palettes, no gradient text/neon
- [ ] System fonts, tabular numerals on all dynamic numbers
- [ ] Body ≥ 17 pt, targets ≥ 44 pt, gaps ≥ 8 pt, contrast ≥ 4.5:1
- [ ] Priority order respected, fixed positions, safe area honoured
- [ ] No SaaS cards, glassmorphism, bordered boxes, shadows
- [ ] Inline SVG only, no emoji/Unicode icons
- [ ] Tap feedback < 100 ms, transitions 150-300 ms ease-out
- [ ] Light/dark both checked, ~300 ms fade transitions
- [ ] iPhone Safari compatible, PWA manifest valid
- [ ] Offline-first: map tiles, routes, fuel prices cached
- [ ] Landscape layout works for UK driver position