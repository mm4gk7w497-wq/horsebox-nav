---
name: visual-self-critique
description: Visual self-critique and regression testing for Horsebox Nav iPhone PWA - screenshot capture, diff against baseline, day/night/portrait/landscape verification, and accessibility checks.
---

# Visual Self-Critique (Horsebox Nav)

Every UI change to Horsebox Nav must be rendered, inspected, and verified before considering it done.

## 1. Render targets (all must be checked)

| Target | Size | Context |
|--------|------|---------|
| iPhone 14 Pro portrait | 390×844 | Primary use (mounted in cab) |
| iPhone 14 Pro landscape | 844×390 | Guidance screen |
| iPhone SE portrait | 375×667 | Minimum supported |
| iPhone SE landscape | 667×377 | Minimum supported |
| **Day mode** | All above | High contrast for glare |
| **Night mode** | All above | Low luminance, red warnings only |

## 2. Capture procedure

**Playwright (automated):**
```bash
cd tests
npm install leaflet@1.9.4 leaflet-rotate@0.6.2
# Add visual capture to run_all.sh or run separately
```

**Manual (Safari Web Inspector):**
1. Connect iPhone to Mac
2. Safari → Develop → iPhone → index.html
3. Console → Screenshot or Elements → Capture node screenshot

## 3. Critique checklist (minimum 5 concrete flaws per change)

### Layout & Hierarchy
- [ ] Information priority respected (safety > nav > speed > vehicle > rest)
- [ ] Fixed positions stable across visits
- [ ] Glanceability: lead element readable in < 2 seconds
- [ ] Safe area respected (notch, home indicator, Dynamic Island)

### Typography & Readability
- [ ] Body text ≥ 17 pt, dynamic numbers tabular numerals
- [ ] Contrast ≥ 4.5:1 (text), ≥ 3:1 (large text/icons) — both day/night
- [ ] No thin hairlines, no low-contrast tints in day mode
- [ ] No large white areas in night mode

### Touch & Interaction
- [ ] Targets ≥ 44 pt, gaps ≥ 8 pt
- [ ] Tap feedback < 100 ms (visual press state)
- [ ] Transitions 150-300 ms ease-out, no overshoot
- [ ] No hover-dependent UI (touch only)

### Visual Polish
- [ ] Single accent colour, no AI palettes/gradients/neon
- [ ] No glassmorphism, frosted panels, bordered boxes around everything
- [ ] No SaaS card grids, nested cards, gratuitous shadows
- [ ] Inline SVG only, no emoji/Unicode icons
- [ ] Depth from tone steps, not shadows

### Day/Night
- [ ] Day: high contrast, no glare issues
- [ ] Night: low luminance, red/orange only for warnings
- [ ] Transitions ~300 ms fade, no flash

### iPhone/PWA Specific
- [ ] Viewport-fit=cover works, safe area insets applied
- [ ] Touch-action: manipulation on controls
- [ ] PWA manifest valid, icons 180/512px present
- [ ] Service worker registers, offline works

## 4. Visual regression

**Against baseline (git ref):**
```bash
# Compare screenshots at each target size/mode
# Flag: pixel differences > 0.1% (anti-aliasing tolerance)
# Report: new/changed/removed elements
```

**Key screens to baseline:**
- Guidance screen (day/night, portrait/landscape)
- Route planning screen
- Fuel prices screen
- Settings screen
- Map free-drive mode
- Offline indicator state

## 5. Accessibility (iOS)

- [ ] VoiceOver labels on all controls
- [ ] Dynamic Type respected (text scales with system setting)
- [ ] Reduce Motion respected (transitions disabled)
- [ ] High contrast mode compatible
- [ ] Tap targets work with Switch Control

## 6. Reporting

For every UI change, report:
- Screenshots at all 8 render targets (4 sizes × 2 modes)
- At least 5 concrete flaws found and fixed
- Visual regression diff summary vs baseline
- Accessibility check results
- "Definition of done" confirmation

## Review gate

No UI change merged without: screenshots at all targets, 5+ flaws fixed, regression clean, accessibility pass.