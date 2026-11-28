# Horsebox Nav tests

Browser tests (Playwright + Chrome) that load the app with fake HERE / Fuel Finder replies.

    pip install playwright && npm install leaflet@1.9.4 leaflet-rotate@0.6.2
    cd tests && python3 run.py        # any runNN.py; each prints PASS/FAIL lines

`run.py` holds the shared fixtures; later files reuse it (and `run17.py`). Set `APP_DIR` if the app is not in the folder above.
Real-world checks (low bridges, GPS loss, a 2-hour drive, airplane mode) still need a supervised road test.
