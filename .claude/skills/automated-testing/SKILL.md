---
name: automated-testing
description: Automated test execution patterns for Horsebox Nav - browser tests with fake HERE/Fuel replies, Playwright, CI validation. Use when running, adding, or reviewing tests.
---

# Automated Testing (Horsebox Nav)

All automated tests for Horsebox Nav. Pure browser tests with Playwright/Chrome, fake HERE routing and Fuel Finder replies. No build step required.

## 1. Test suite structure (`tests/`)

```
tests/
├── run_all.sh           # Main test runner
├── run.py               # Core test logic (Playwright + Python)
├── run21.py             # Additional test scenarios
├── run17.py             # Additional test scenarios
├── run11.py             # Additional test scenarios
├── fake_here.py         # Fake HERE API responses
├── fake_fuel.py         # Fake Fuel Finder responses
└── utils.py             # Shared test utilities
```

## 2. Running tests

**Local (authorised development environment):**
```bash
cd tests
npm install leaflet@1.9.4 leaflet-rotate@0.6.2
./run_all.sh
```

**CI (GitHub Actions Tests workflow):**
- Python 3.12, Playwright, Chrome
- Runs on every push/PR to `main`
- FAIL line, crash, timeout, or non-zero exit = failed run

## 3. Test layers

| Layer | Tool | Purpose |
|-------|------|---------|
| **Browser functional** | Playwright + Chrome | Full app flow: route planning, guidance, fuel, offline |
| **HERE API mocking** | `fake_here.py` | Truck routing responses with/without restrictions |
| **Fuel Finder mocking** | `fake_fuel.py` | Diesel price responses with lorry access flags |
| **Offline simulation** | Service worker + network disable | Cached routes, map tiles, fuel prices work offline |
| **Day/night layout** | Chrome device emulation | Light/dark mode, portrait/landscape |
| **iPhone emulation** | Playwright device descriptors | 390x844, safe area, touch targets |

## 4. Fake HERE responses (`tests/fake_here.py`)

- **Valid truck route:** `transportMode=truck`, dimensions respected, `notices` array
- **Critical restriction:** `severity: "critical"`, `code: "vehicleRestriction"` → blocks `canDrive`
- **Road closure:** `severity: "critical"`, `code: "roadClosed"` → blocks `canDrive`
- **No route found:** Empty `routes` array → guidance suspended
- **Stale response:** Late answer from superseded request → discarded

## 5. Fake Fuel Finder responses (`tests/fake_fuel.py`)

- **Standard station:** Price, coordinates, brand, `lorry_access: "unknown"`
- **Verified lorry access:** `lorry_access: "yes"` or `"no"`
- **Network error:** Simulates Fuel Finder blocking GitHub runners

## 6. Adding a new test

1. Add test function to `tests/run.py` (or new `runXX.py`) following existing patterns
2. Use `fake_here.py` / `fake_fuel.py` for realistic mock responses
3. Test both online and offline scenarios
4. Test day/night and portrait/landscape
5. Verify with `cd tests && ./run_all.sh` — must pass
6. Commit test with implementation change

## 7. Test data hygiene

- No hardcoded real API keys — all mocked
- Fake responses cover: success, restriction, closure, timeout, error, empty
- Offline-first: every feature tested with network disabled
- Safety invariants verified in tests: `canDrive` logic, wording, speed limits

## 8. CI integration (`.github/workflows/tests.yml`)

```yaml
- name: Run browser tests
  run: |
    cd tests
    npm install leaflet@1.9.4 leaflet-rotate@0.6.2
    ./run_all.sh
```
- Runs on every push/PR
- Must pass for merge (owner authorisation still required)

## 9. Validation commands for reviews

When authorised:
```bash
cd tests
npm install leaflet@1.9.4 leaflet-rotate@0.6.2
./run_all.sh
```

**For documentation-only changes:** Inspect diff, report browser tests not required (do not claim tests passed).

## Review gate

Before PR: `./run_all.sh` passes locally. CI runs same. No test disabled without owner authorisation.