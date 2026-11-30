---
name: release-security-audit
description: Security and integrity checks for Horsebox Nav releases - GitHub Pages deployment, API key handling, PWA integrity, and publication safeguards. Use before any merge to main (which is a live release).
---

# Release Security Audit (Horsebox Nav)

Every merge to `main` is a live release on GitHub Pages. These security checks must pass before any merge.

## 1. GitHub Pages deployment

- **Source:** `main` branch, root directory (`/`)
- **Live URL:** https://mm4gk7w497-wq.github.io/horsebox-nav/
- **Build:** None — static files served directly
- **Merge to main = immediate live release** — owner authorisation required for exact commit SHA

## 2. API key & credential handling

**NEVER in repository:**
- HERE API key (user enters in app, stored in localStorage)
- Fuel Finder credentials (owner's Mac Keychain only)
- GitHub tokens (owner's Mac Keychain, CI secrets only)
- OmniRoute keys (if used)

**Verification:**
```bash
git log --all --full-history -- "*key*" "*secret*" "*token*" "*password*" -- "*.html" "*.js" "*.py" "*.json" "*.yml"
```
Must return zero results for actual credentials.

## 3. PWA integrity

- **`manifest.webmanifest`:** Valid JSON, correct `start_url`, `display: standalone`, icons 180×180 and 512×512
- **`sw.js`:** Service worker registers, caches app shell, handles fetch correctly
- **`CACHE` identifier:** Bumped when shell files change (`index.html`, `sw.js`, `manifest.webmanifest`)
- **HTTPS only:** GitHub Pages enforces HTTPS — required for service worker, PWA, geolocation

## 4. Content Security

- **No inline scripts** — all JS in `<script>` blocks in `index.html` (single file architecture)
- **No `eval()` / `new Function()`** — dynamic code execution prohibited
- **External resources:** HERE tiles (HTTPS), OSM tiles (HTTPS), Leaflet CDN (HTTPS, pinned version)
- **No third-party trackers, analytics, or ads**

## 5. Offline data security

- **IndexedDB:** Routes, fuel prices, truck profiles, settings — all user data, no credentials
- **localStorage:** HERE key (user-entered), settings — no server-synced secrets
- **Service worker cache:** Map tiles, app shell — public resources only
- **Clear on uninstall:** iOS clears all PWA data on app removal

## 6. Dependency audit

- **Leaflet:** `1.9.4` (pinned in tests, loaded from CDN in production)
- **Leaflet-rotate:** `0.6.2` (pinned in tests)
- **No npm dependencies in production** — `index.html` is standalone
- **Test dependencies only:** `playwright`, `leaflet`, `leaflet-rotate` in `tests/`

## 7. Fuel sync security (`tools/fuel_sync.py`)

- **Runs on owner's Mac only** — not in CI (Fuel Finder blocks GitHub runners)
- **Credentials:** Fuel Finder API key + GitHub fine-grained token (Contents: Read/Write)
- **Stored in:** macOS Keychain (not in repo, not in script)
- **Publishes to:** `fuel-data` branch (public, prices only, no credentials)
- **GitHub Actions workflow:** Paused (manual only)

## 8. Pre-merge checklist

- [ ] `cd tests && ./run_all.sh` passes (zero FAIL, crash, timeout)
- [ ] GitHub Actions Tests workflow passes on PR
- [ ] Zero console errors in manual iPhone test (Safari Web Inspector)
- [ ] Safety invariants hold: `canDrive` logic, "None reported for your lorry", "Lorry access: unknown", speed limits
- [ ] `manifest.webmanifest` valid, icons present
- [ ] `sw.js` `CACHE` bumped if shell files changed
- [ ] No credentials in git history (run verification command above)
- [ ] Owner writes explicit authorisation: "merge [SHA] to main"
- [ ] Exact commit SHA authorised (fresh approval if commit changes)

## 9. Post-merge verification

- Live app loads at https://mm4gk7w497-wq.github.io/horsebox-nav/
- Service worker registers (DevTools → Application → Service Workers)
- PWA install prompt works (Share → Add to Home Screen)
- Offline mode works (DevTools → Network → Offline)
- No console errors on load

## 10. Rollback

**Controlled procedure — no direct push to main.**

If issue found post-merge:
1. **Create rollback branch:** `git checkout -b rollback/<issue-id> main`
2. **Revert on branch:** `git revert <merge-commit>` (creates revert commit)
3. **Open PR:** `task/rollback-<issue-id>` targeting `main` with full description
4. **Owner authorisation required:** Exact rollback commit SHA, "authorise rollback" command
5. **Merge after approval:** Only then merge PR — GitHub Pages deploys previous version
6. **Owner notified** immediately via PR and direct message
7. **Root cause investigated** on separate fix branch (`task/fix-<issue-id>`)

**Testing gates distinction:**
- **Application changes** (index.html, sw.js, manifest.webmanifest, tools/*, tests/*): Full test suite required — `cd tests && ./run_all.sh` (zero FAIL, crash, timeout), GitHub Actions Tests workflow passes on PR, manual iPhone Safari Web Inspector verification.
- **Documentation-only changes** (`.claude/skills/*`, `docs/*`, `README.md`, `AGENTS.md`, `CLAUDE.md`): Static validation only — `git diff --stat origin/main HEAD` shows only documented files, no application code modified, no CI/test runs required.

**No rollback without owner approval.** No direct push to `main` under any circumstance.