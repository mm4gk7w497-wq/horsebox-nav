# Horsebox Nav

A lorry sat-nav for a 12 t horsebox, made as an iPhone web app. Routes are checked against your height, width, length, axles and today's weight. It adds horse-comfort routing, show planning, diesel prices on the route and maps you can download for areas with no signal.

**App address:** https://mm4gk7w497-wq.github.io/horsebox-nav/

> Use it as a helper, not as your only guide. "No restrictions reported" means HERE found none for your lorry, not that every road is guaranteed. Always obey road signs and the real limits of your vehicle.

## 1. Install on the iPhone
1. Open the app address above in **Safari**.
2. Tap **Share → Add to Home Screen**. It then opens full screen like a normal app.
3. When it asks for your location, tap **Allow**. If you blocked it earlier, go to iPhone **Settings → Apps → Safari → Location** (or **Settings → Privacy → Location Services → Safari Websites**) and choose **While Using**.

Updates arrive by themselves: close the app and open it again while you have signal. After a big update, do this twice.

## 2. HERE key (free)
HERE provides the lorry routing, the map, traffic and place search.
1. Create a free account at https://platform.here.com.
2. Go to **Access Manager → Apps → Create app → Create API key**, and copy the key.
3. In the app, open **Truck**, paste the key and tap **Save**.

**Keeping it free:** the Truck tab shows **HERE usage this month** for each service. With **Keep it free** switched on (the default), a service pauses when it reaches its free monthly amount:
- the map switches to OpenStreetMap
- traffic turns off
- planning waits until the 1st

Re-routes while you're driving are always allowed. You can change the free amounts to match your HERE Usage page.

## 3. Truck tab (set once)
- **Measured height** (roof vents included), **width** (mirrors out), **length**, **axles**, **max gross weight** and **empty weight**.
- **Speed limiter** (default 56 mph). It caps route speeds so arrival times are realistic.
- **My horses:** name and weight for each horse. When you plan a trip, you tick who is travelling and the weight is worked out.
- **Day or night look:** Auto (changes at sunrise and sunset), Day or Night.
- **Fuel log:** add each fill-up (date, litres, price per litre or total, and optionally the odometer reading and where you filled up). It shows what you spent, litres and average price for this month, the last 3 months, this year or all time. If you add the odometer and tick **Filled to full** each time, it also shows miles per gallon and fuel cost per mile. After a fuel stop on a route, the station and price are filled in for you. **Export fuel log (CSV)** saves it for a spreadsheet.

## 4. Planning a trip (Plan tab)
1. Type a venue or postcode, or tap a saved venue.
2. Optionally set **Leave at** or **Arrive by**.
3. The app compares the fastest routes and the shortest route, and shows one **★ Recommended** route: the one with the fewest turns, roundabouts, slow-downs and sharp bends, as long as it is no more than 15% slower than the fastest.
   - Tap **Show other routes** to see the alternatives (marked Fastest or Shortest).
   - Each route card shows a **Comfort 0–100** score. It's a guide, not a welfare measure.
4. Tap **Find lorry route** and confirm who's on board and any extra load.
5. Read the **Journey readiness** box before you go. It covers:
   - the route and journey time
   - the comfort score
   - your weight against the maximum
   - whether today's load is confirmed
   - restrictions and road closures
   - whether the no-signal map is downloaded
   - your fuel stop

   **Start drive** is held if HERE reports a restriction or a road closure on the route, while a fuel stop is being added, or if the truck or load changed since planning. Test drive still works.

**Other things on the Plan tab:**
- **Usual routes:** tap **Remember this route** to save your favourite way to a venue. Next time it's used if it's still clear for your lorry and not much slower. Otherwise you get the best route at that moment, with a note explaining why.
- **Diesel on your route:** shows the cheapest forecourts within about a mile of the route, with the price and when it was updated. **Lorry access is unknown**, so check before you go. **Add stop** replans the route through that forecourt and shows the real detour. Your old route stays until the new one arrives, and is kept if that fails. The stop is kept if you go off route. Prices more than 2 days old are hidden.
- **No signal:** tap **Download map for no signal**, ideally on Wi-Fi at home.
  - The map along the route is kept on the phone for 7 days.
  - Guidance, voice and the speed sign work without signal. Traffic, re-routes and fuel prices need signal.
  - The box shows **Ready**, **Partial** (some areas missing) or **Unavailable**, with the download date and how many map pieces are saved. It also checks every app file is on the phone, and notices if iOS has cleared the saved map.
  - The map is saved in the day or night look that was showing when you downloaded it.
- **Changing the trip:** if you change the destination, start, time, or Leave at/Arrive by, the planned route is cancelled. Plan again after any change.

## 5. Driving
- Keep the phone mounted and on charge. The screen stays on while you navigate.
- If the screen locks or you switch to another app, GPS stops until you come back. That's a limit of web apps.
- **Speed sign:** it shows **your** limit as a goods vehicle, never higher than the road's limit:

  | Vehicle | Single carriageway | Dual carriageway | Motorway |
  |---|---|---|---|
  | Over 7.5 t, England & Wales | 50 | 60 | 60 |
  | Over 7.5 t, Scotland | 40 | 50 | 60 |
  | 7.5 t or less | 50 | 60 | 70 |

  - **EST. LIMIT** means the road type wasn't known, so the lower limit is shown.
  - A lower limit shown on road signs always applies.
  - Source: gov.uk/speed-limits.
- **If a re-route fails or every route has a restriction**, the app stops giving turn instructions and says **follow road signs**. It keeps trying, and resumes when a lorry route is found or you're back on the route.

## 6. Shows tab
1. Tap **Set home here** at the yard.
2. Tap **New competition** and enter the venue, the date, your first class time, how long you need on site and a buffer. Optionally add when you'll leave the venue.
3. Tap **Work out when to leave**.
   - If the route there has a restriction, no leave time is given.
   - If the route home isn't suitable, a red **Route home not ready to drive** warning appears. Plan the drive home on the day.
4. Tap **Add to calendar** to put the leave time in the iPhone calendar. On the day, tap **Drive there**.
5. Venue tips:
   - **Save entrance at my location** at the lorry gate, so routes end there instead of the postal address.
   - Venue notes are read out as you arrive.

## 7. Diesel prices (from your Mac)
Prices come free from the government's **Fuel Finder** service. It refuses requests from GitHub's servers and from web apps on the phone, so a small job on your Mac downloads South West diesel prices every 2 hours while the Mac is on, and uploads them for the app.

- **Set up once:** register at developer.fuel-finder.service.gov.uk, and make a GitHub fine-grained token for this repository with **Contents: Read and write**. Then run this in Terminal:
  `bash <(curl -fsSL https://raw.githubusercontent.com/mm4gk7w497-wq/horsebox-nav/main/tools/mac/install.sh)`
  Your keys are stored in the Mac's Keychain.
- **Update now:** `/usr/bin/python3 ~/Library/Application\ Support/HorseboxFuel/fuel_mac.py`
- **Remove:** `bash <(curl -fsSL https://raw.githubusercontent.com/mm4gk7w497-wq/horsebox-nav/main/tools/mac/uninstall.sh)`
- **The Mac doesn't need to be on while you drive.** Open it for a few minutes the evening before a show.

The GitHub "Fuel prices" job is kept, but its schedule is paused, because Fuel Finder blocks GitHub's servers.

## 8. Backup
**Truck → Back up settings → Save to Files** saves your truck, horses, venues, shows and (if you choose) your HERE key. **Restore settings** brings them back.

## 9. For developers
- The whole app is `index.html` (HTML, CSS and JavaScript), with `sw.js` for offline use and `manifest.webmanifest`. It's hosted as static files on GitHub Pages.
- `tests/` holds browser tests (Playwright + Chrome) that use fake HERE and Fuel Finder replies. The **Tests** workflow runs them on every change. To run them locally:
  `cd tests && npm install leaflet@1.9.4 leaflet-rotate@0.6.2 && ./run_all.sh`
- `tools/fuel_sync.py` is the Fuel Finder download. `tools/mac/` holds the Mac installer.
- Still to be checked by hand: a supervised road test covering
  - low bridges and weight limits
  - airplane mode
  - GPS loss
  - a fuel stop with a re-route
  - a 2-hour session
  - portrait and landscape layouts

## 10. How to run and test

### Prerequisites
- Node.js (includes npm) - installed on your system
- Python 3 - installed on your system
- Playwright and Chrome/Chromium - installed during setup

### Install test dependencies
```bash
cd tests && npm install leaflet@1.9.4 leaflet-rotate@0.6.2
```

### Run all browser tests
```bash
cd tests && ./run_all.sh
```

### Run individual tests
Los tests de navegador están en el archivo `tests/run.py` y se ejecutan con Playwright:
```bash
cd tests && python3 run.py
```

Para ver los resultados esperados, revisa el archivo `tests/run_all.sh` que ejecuta todos los tests de forma secuencial.

### Start a local development server
Since there is no build step, you can open `index.html` directly in a browser or serve it locally:

```bash
# Using npx (if available) or node's built-in server:
npx serve .
# Or:
python3 -m http.server
```

O visita `index.html` directamente desde tu sistema de archivos (requiere habilitar servicios locales en el navegador para que funcionen los service workers).

### Mac fuel price sync setup (optional)
Los scripts de sincronización de precios de combustible solo funcionan en macOS:
```bash
# Install
bash <(curl -fsSL https://raw.githubusercontent.com/mm4gk7w497-wq/horsebox-nav/main/tools/mac/install.sh)

# Update prices (ejecuta esta vez por día antes de usar el coche)
/usr/bin/python3 ~/Library/Application\ Support/HorseboxFuel/fuel_mac.py

# Uninstall
bash <(curl -fsSL https://raw.githubusercontent.com/mm4gk7w497-wq/horsebox-nav/main/tools/mac/uninstall.sh)
```

### Verify files exist
Los siguientes archivos deben existir en el repositorio:
- `index.html` - Main app (HTML, CSS, JS in one file)
- `sw.js` - Service worker for offline support
- `manifest.webmanifest` - PWA manifest
- `tests/run_all.sh` - Test runner script
- `tools/fuel_sync.py` - Fuel price sync script
- `tools/mac/install.sh` - Mac installer script
- `tools/mac/uninstall.sh` - Mac uninstaller script
- `tools/mac/fuel_mac.py` - Mac fuel sync script
