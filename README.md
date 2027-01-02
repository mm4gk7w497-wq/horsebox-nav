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
- **Go your way (via points):** once a route is planned, if it isn't the way you'd go, long-press the map on the road you want (up to 3 points, in order). The old route is removed at once and, after a short pause (so several quick presses make one request), the route is planned through your points and shown first as **Your way**, with the recommended route still there to compare. The load isn't asked again for the same trip if it was confirmed in the last hour and nothing changed; a new trip, a cleared plan or a changed truck or load asks again. Remove a point with its **✕** button under the map, or **Clear all**; changing the destination clears them. Your way is still checked for your lorry: if HERE reports a restriction on it, it's marked **Test drive only** and **Start drive** is held. Via points shape the planned route only: if you leave the route while driving, the automatic re-route doesn't keep them. **Save route** stores an approximation of the route (points sampled along it), not your exact via points.
- **Where HERE reports restrictions:** a red tag on the map (for example **↕ 3.0 m** for a height limit, **↔** width, **t** weight) marks the approximate place where HERE reports a restriction on the selected route. A white tag marks one HERE reports on the car route; it isn't a check of the route you've selected. If your way passes close to a white tag but the lorry check found nothing, the app says **HERE's data differs** and to follow road signs. If you know a tag is wrong (for example a height limit where there is no bridge), the app still won't plan a real drive through a reported restriction; report it to HERE so the map gets corrected.
- **Road letters:** each route card shows how much of it is motorway, A road, B road or has **No letter**, and stretches of the selected route with no M, A or B number are drawn **pink** on the planning map. It helps you see what to check before you go (for example on Street View). The letter shows how important a road is, not how wide it is, and short links such as roundabouts may show as No letter. Nothing is shown if HERE sends no road data.
- **Usual routes:** tap **Save route** (below the route cards, or on the bar over the map in landscape) to save your favourite way to a venue. Next time it's used if it's still clear for your lorry and not much slower. Otherwise you get the best route at that moment, with a note explaining why.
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

## 7. Diesel prices (from your Windows PC; the Mac as a backup)
Prices come free from the government's **Fuel Finder** service. It refuses requests from GitHub's servers and from web apps on the phone, so a small job on a computer at home downloads South West diesel prices and uploads them for the app. It can only do that while that computer is on, you are signed in and it has internet.

You need, once: a Fuel Finder account (developer.fuel-finder.service.gov.uk) with its Client ID and Client Secret, and a **new** GitHub fine-grained token used only for this: repository **horsebox-nav** only, permission **Contents: Read and write**, nothing else, with an expiry date. Don't reuse a token from anything else. GitHub can't limit a token to some branches. The program itself only ever writes the `fuel-data` and `fuel-status` branches, and `main` (the live app) is protected by the **Protect main** rule (changes only through a pull request, no force-push or deletion). That token can't open pull requests, but if it leaked it could still change a pull request's branch and merge a pull request that is already open. So keep it only on the PC, give it a short expiry (for example 90 days) and delete it on GitHub straight away if the PC is lost or you suspect a problem.

**Windows PC (primary)**
- **Set up, or update to a new version**, in PowerShell. Use the exact commit and SHA-256 given for the approved version (never `main`, never `| iex`). The download goes to a separate file and is checked before anything uses it; the program the task runs is only replaced after every check has passed:
  <!-- fuel-win-steps:start -->
  ```
  $d="$env:LOCALAPPDATA\HorseboxFuel"; mkdir $d -Force | Out-Null; cd $d
  Remove-Item fuel_win.py.new -ErrorAction SilentlyContinue
  curl.exe -fsSLo fuel_win.py.new https://raw.githubusercontent.com/mm4gk7w497-wq/horsebox-nav/<COMMIT>/tools/windows/fuel_win.py
  if ($LASTEXITCODE -ne 0) { Remove-Item fuel_win.py.new -ErrorAction SilentlyContinue; throw 'Download failed - nothing changed' }
  if ((Get-FileHash fuel_win.py.new -Algorithm SHA256).Hash -ne '<SHA256>') { Remove-Item fuel_win.py.new; throw 'Wrong file - nothing changed' }
  py fuel_win.py.new --install <COMMIT>
  ```
  <!-- fuel-win-steps:end -->
  If `py` isn't found, install Python first: `winget install -e --id Python.Python.3.12`, then open PowerShell again. `--install` waits for any running update, fetches `fuel_sync.py` from the same commit and refuses it unless it matches the checked version, then puts the new program in place, asks for the three keys (first time only), creates or updates the task **Horsebox Nav fuel prices** and runs a download. If anything fails, the previous version stays as it was. Nothing updates itself.
- **What runs:** every 2 hours and 3 minutes after you sign in, without a window. A run missed while the PC was off or asleep normally starts once it is back on and you're signed in, but that isn't guaranteed to be immediate. Only one update runs at a time.
- **Keys:** saved in that folder, encrypted for your Windows user (DPAPI), never in the repository. DPAPI stops other users and copied files from reading them, not programs running as you.
- **Update now:** `schtasks /Run /TN "Horsebox Nav fuel prices"` · **Log:** `%LOCALAPPDATA%\HorseboxFuel\fuel.log` · **New keys:** `py fuel_win.py --keys` in that folder.
- **Remove:** `cd $env:LOCALAPPDATA; py HorseboxFuel\fuel_win.py --uninstall` (run it from outside the folder, so the folder itself can go too). It removes the task, the keys and its files. It doesn't cancel the GitHub token: delete it on GitHub (Settings → Developer settings → Fine-grained tokens) if you no longer need it.
- **If prices stop updating:** the app shows when diesel prices were last updated and hides them once they are more than 2 days old. `fuel.log` says what happened: exit 1 = the download from Fuel Finder failed (the failure is still reported in the published status, and the last prices stay); exit 2 = an upload to GitHub failed. Usually nothing new was published, but if the log says *Prices were published, but the status upload failed*, the new prices are live and only the published status still describes an earlier run.

**One computer at a time.** Use the Windows PC as the active one, and keep the Mac paused while the PC is in use (each upload replaces the last one; the PC skips an upload when newer prices are already there, but that check is best effort, not a guarantee, and the Mac job has no such check). Each switch is done by you:
- **Switch to the PC:** first pause the Mac so it stays paused after restarts and sign-ins, in Terminal:
  `launchctl disable gui/$(id -u)/uk.horsebox.fuel; launchctl bootout gui/$(id -u)/uk.horsebox.fuel`
  Check after the next sign-in: `launchctl print-disabled gui/$(id -u) | grep uk.horsebox.fuel` must show `disabled` (or `=> true`), and `launchctl print gui/$(id -u)/uk.horsebox.fuel` must say it can't find the service. Then set up the PC as above and check `fuel.log` shows *Published*.
- **Switch back to the Mac** (for example if the PC is replaced): first pause the PC, in PowerShell: `schtasks /Change /TN "Horsebox Nav fuel prices" /DISABLE`. Then on the Mac:
  `launchctl enable gui/$(id -u)/uk.horsebox.fuel; launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/uk.horsebox.fuel.plist`
  To use the PC again later: pause the Mac as above, then `schtasks /Change /TN "Horsebox Nav fuel prices" /ENABLE`.

**Mac**
- **Set up once:** run this in Terminal:
  `bash <(curl -fsSL https://raw.githubusercontent.com/mm4gk7w497-wq/horsebox-nav/main/tools/mac/install.sh)`
  Your keys are stored in the Mac's Keychain.
- **Update now:** `/usr/bin/python3 ~/Library/Application\ Support/HorseboxFuel/fuel_mac.py`
- **Remove:** `bash <(curl -fsSL https://raw.githubusercontent.com/mm4gk7w497-wq/horsebox-nav/main/tools/mac/uninstall.sh)`

**No computer needs to be on while you drive.** Prices are as fresh as the last time one of them ran.

The GitHub "Fuel prices" job is kept, but its schedule is paused, because Fuel Finder blocks GitHub's servers.

## 8. Backup
**Truck → Back up settings → Save to Files** saves your truck, horses, venues, shows and (if you choose) your HERE key. **Restore settings** brings them back.

## 9. For developers
- The whole app is `index.html` (HTML, CSS and JavaScript), with `sw.js` for offline use and `manifest.webmanifest`. It's hosted as static files on GitHub Pages.
- `tests/` holds browser tests (Playwright + Chrome) that use fake HERE and Fuel Finder replies. The **Tests** workflow runs them on every change. To run them locally:
  `cd tests && npm install leaflet@1.9.4 leaflet-rotate@0.6.2 && ./run_all.sh`
- `tools/fuel_sync.py` is the Fuel Finder download. `tools/windows/` and `tools/mac/` hold the Windows and Mac installers.
- Still to be checked by hand: a supervised road test covering
  - low bridges and weight limits
  - airplane mode
  - GPS loss
  - a fuel stop with a re-route
  - a 2-hour session
  - portrait and landscape layouts
