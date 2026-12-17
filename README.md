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
- **Voice:** pick the voice you hear best in the cab and the speed (Slower, Normal, Faster); **▶ Test voice** plays a sample. By default a voice stored on the phone is used, so it should work without signal; voices marked “needs internet” may not. If your saved voice disappears from the phone, the app says which one it uses instead. For clearer voices, download an Enhanced or Premium English voice on the iPhone (Settings → Accessibility → Spoken Content → Voices) and reopen the app; some downloaded voices may not appear in web apps.
- **Avoid “difficult” turns** is off by default. It is an optional HERE preference based on junction angles, and HERE is retiring it; it can cause unwanted detours (it sent the lorry round a loop near home to avoid an ordinary junction). It is not a lorry restriction: height, width, length, weight and axles are always checked whatever you choose. If HERE refuses it, the app plans without it for the rest of the session and tells you once.
- **Fuel log:** add each fill-up (date, litres, price per litre or total, and optionally the odometer reading and where you filled up). It shows what you spent, litres and average price for this month, the last 3 months, this year or all time. If you add the odometer and tick **Filled to full** each time, it also shows miles per gallon and fuel cost per mile. After a fuel stop on a route, the station and price are filled in for you. **Export fuel log (CSV)** saves it for a spreadsheet.

## 4. Planning a trip (Plan tab)
1. Type a venue or postcode, or tap a saved venue. If a place doesn't come up, tap **🔍 Search more places** (HERE's place search, only when you tap). You can also paste the coordinates of the lorry entrance (for example after long-pressing it in Google Maps and copying the numbers, like 50.8806, -2.8946) or a Google Maps place link; the pin is shown on the map so you can check the entrance. Links that only show a map view, short links and directions links can't be used as a destination; the app says so. With no destination set, you can also long-press our map to drop a pin. Search results are not checked for lorry access: check the entrance before you go.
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
- **Go your way (via points):** once a route is planned, if it isn't the way you'd go, long-press the map on the road you want (up to 3 points, in order). The old route is removed at once and, after a short pause (so several quick presses make one request), the route is planned through your points and shown first as **Your way**, with the recommended route still there to compare. The load isn't asked again for the same trip if it was confirmed in the last hour and nothing changed; a new trip, a cleared plan or a changed truck or load asks again. Remove a point with its **✕** button under the map, or **Clear all**; changing the destination clears them. Your way is still checked for your lorry: if HERE reports a restriction on it, it's marked **Test drive only** and **Start drive** is held. Via points shape the planned route only: if you leave the route while driving, the automatic re-route doesn't keep them. **Remember this route** stores an approximation of the route (points sampled along it), not your exact via points.
- **Where HERE reports restrictions:** a red tag on the map (for example **↕ 3.0 m** for a height limit, **↔** width, **t** weight) marks the approximate place where HERE reports a restriction on the selected route. A white tag marks one HERE reports on the car route; it isn't a check of the route you've selected. If your way passes close to a white tag but the lorry check found nothing, the app says **HERE's data differs** and to follow road signs. If you know a tag is wrong (for example a height limit where there is no bridge), the app still won't plan a real drive through a reported restriction; report it to HERE so the map gets corrected.
- **Usual routes:** tap **Remember this route** to save your favourite way to a venue. Next time it's used if it's still clear for your lorry and not much slower. Otherwise you get the best route at that moment, with a note explaining why.
- **Diesel on your route:** shows the cheapest forecourts within about a mile of the route, with the price and when it was updated. **Lorry access is unknown**, so check before you go. **Add stop** replans the route through that forecourt and shows the real detour. Your old route stays until the new one arrives, and is kept if that fails. The stop is kept if you go off route. Prices more than 2 days old are hidden.
- **No signal:** tap **Download map for no signal**, ideally on Wi-Fi at home.
  - The map along the route is kept on the phone for 7 days.
  - Guidance and the speed sign work without signal. The voice does too when you pick a voice stored on the phone (voices marked "needs internet" may not work without signal). Traffic, re-routes and fuel prices need signal.
  - The box shows **Ready**, **Partial** (some areas missing) or **Unavailable**, with the download date and how many map pieces are saved. It also checks every app file is on the phone, and notices if iOS has cleared the saved map.
  - The map is saved in the day or night look that was showing when you downloaded it.
- **Changing the trip:** if you change the destination, start, time, or Leave at/Arrive by, the planned route is cancelled. Plan again after any change. Saving a change on the Truck tab that affects the weight (empty weight, average horse weight, or the weight of a horse on board) also cancels the planned and saved route, so you plan again and confirm the load.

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
- **Road closed button:** HERE doesn't always know about a closure (police closures often appear late or not at all). If the road ahead is closed, tap **Road closed** next to **End** (a passenger should do it, or the driver once stopped, ideally at the closure or diversion sign). Guidance stops at once and says **follow road signs** while the app asks HERE for a lorry route that avoids the next few hundred metres of that road. The marked stretch is kept for the rest of the drive. HERE treats avoid areas as a strong preference, not a guarantee, so the app also checks each new route itself and refuses one that goes through a marked closure; if it can't find another, it keeps saying **follow road signs** and keeps trying. If you're too close to the closure to mark it, it's marked as soon as you've moved away. If you find yourself driving inside a stretch you marked closed, it says **follow the diversion signs** and only offers a route once a GPS fix shows you're out of it. If your destination or a planned fuel stop is inside a road you marked closed, the app says so and keeps guidance paused rather than dropping the stop. A roadworks or accident alert also has a **Road closed? Avoid it** button.
- **Re-routes try to go forward:** a new route is asked for in the direction you're driving, so it shouldn't ask you to turn round. HERE treats this as a preference, so a turn-round can still happen where there's no other way.
- **Following your way:** if you leave the route, it re-routes. If you ignore the new route too, it says **Following your way**, avoids the road you turned away from (for up to 20 minutes) and re-routes less often: after 45 s, then 90 s. While waiting it shows **Off route · follow road signs** instead of old turn instructions. After a spell back on a route it returns to normal. If those avoided roads leave no lorry route, they're dropped first; roads you marked closed and your lorry's limits never are.
- **Traffic alerts:** closures, accidents and roadworks ahead are checked every 90 seconds while driving (about 40 checks an hour, counted in the Traffic meter; **Keep it free** still pauses traffic at the free amount). An incident is announced once, and again if HERE upgrades it (for example roadworks becoming a road closure). A reported closure ahead always triggers a re-route, whether or not it has already been announced.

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
