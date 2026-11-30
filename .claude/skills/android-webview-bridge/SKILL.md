---
name: android-webview-bridge
description: Safe JavaScript bridge patterns for iPhone web apps - no Android WebView, but the same principles apply to native iOS bridges (WKWebView, Capacitor, PWA). Use when designing or reviewing any native-to-web communication in Horsebox Nav.
---

# WebView Bridge Patterns (iPhone Web App)

Horsebox Nav is an iPhone PWA — no Android WebView. However, the same safety principles apply to any native bridge (WKWebView, Capacitor, PWA service worker messaging).

## 1. Web → Native (iOS)

- **WKWebView:** `WKUserContentController` + `WKScriptMessageHandler`
- **Capacitor:** `Capacitor.Plugins.PluginName.method()`
- **PWA:** `navigator.serviceWorker.controller.postMessage()` for SW communication
- **All bridges:** Validate every input, sanitize strings, clamp numbers, whitelist actions
- **Threading:** Bridge handlers run on background queue — dispatch UI work to main thread

## 2. Native → Web

- **WKWebView:** `evaluateJavaScript(_:completionHandler:)` — call on main thread, after page load
- **Capacitor:** `WebView.eval()` or plugin event emission
- **PWA:** `clients.claim()` + `postMessage()` from service worker
- **Data:** Pass as JSON, escape U+2028/U+2029, never concatenate raw data into JS source

## 3. Desktop Preview / Testing

- Mock the bridge: `window.Native = { fn: (arg) => console.log('[mock]', fn, arg) }`
- Wrap calls: `try { if (window.Native && Native.fn) Native.fn(a) } catch (e) {}`
- This allows full desktop browser testing without native runtime

## 4. iPhone Safari / PWA Constraints

- **No `fetch` in service worker for opaque responses** — use `caches.match()` for offline map tiles
- **IndexedDB** for offline map pieces (7-day retention per CLAUDE.md)
- **localStorage** for settings, recent destinations
- **Service worker lifecycle:** Update `CACHE` identifier in `sw.js` when shell files change
- **iOS PWA limits:** No background sync, no push notifications, 50 MB storage quota

## 5. HERE SDK / Fuel Finder Integration

- **HERE routing:** Called from web via bridge — `transportMode=truck` with vehicle dimensions
- **Fuel Finder:** Owner's Mac syncs prices (`tools/fuel_sync.py`), publishes to `fuel-data` branch
- **Keys:** NEVER in repository — owner's devices only (HERE key, Fuel Finder credentials, GitHub tokens)

## Review Checklist

- [ ] Every bridge method validates input, posts UI work to main thread
- [ ] Web→Native calls wrapped for desktop preview compatibility
- [ ] Data passed as JSON, U+2028/9 escaped
- [ ] Offline map retention ≤ 7 days (IndexedDB + service worker)
- [ ] Service worker `CACHE` bumped when shell files change
- [ ] No API keys, credentials, or tokens in repository
- [ ] iPhone Safari compatibility verified (no unsupported APIs)