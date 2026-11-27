# Horsebox Nav: iPhone setup

The app is in four files. They go together in one folder on your website:
`index.html`, `manifest.webmanifest`, `icon-180.png` and `icon-512.png`.

## 1. Get a free HERE key (about 10 minutes)
HERE provides the lorry routing, which checks height, width, length, weight and axles, plus the map and the place search.
1. Go to https://platform.here.com and create a free account. It may ask for a card. Check the free monthly allowance shown when you sign up. Light personal use should stay inside it.
2. Go to **Access Manager → Apps → Create app**, then open the app and choose **Create API key**.
3. Copy the key. You'll paste it into the app later (step 4).

## 2. Upload to your IONOS webspace
1. In IONOS, open **Hosting → Webspace** (or connect by FTP/SFTP).
2. Make a folder, for example `horsebox-nav`, and upload the four files into it.
3. Make sure the domain has SSL switched on, so the address starts with **https://**. Without it, the iPhone won't let the app use GPS.

## 3. Put it on your iPhone
1. Open `https://YOUR-DOMAIN/horsebox-nav/` in **Safari**.
2. Tap **Share → Add to Home Screen**. It then opens full screen like an ordinary app.
3. When it asks to use your location, tap **Allow**.

## 4. First run
1. Open the **Truck** tab and enter the things that never change: your **real measured** height (to the highest point, roof vents included), width with mirrors out, length, axles, max gross weight, empty weight and average horse weight. Paste in your HERE key and tap **Save**.
   Each time you plan a trip, a **Confirm this trip** sheet asks for horses on board and extra load (tack, hay, water, people), works out today's weight, and routes with it.
2. On **Plan**, type a venue or postcode, pick it from the list and tap **Find lorry-safe route**.
3. Tap **Test drive (simulated)** at home first. It drives the route on screen with voice, so you can check everything works.

## Backup
On the **Truck** tab, tap **Back up settings**, then **Save to Files**. This saves your HERE key, truck, venues and competitions. If the app is ever reset, tap **Restore settings** and pick that file.

## Competitions (Shows tab)
1. At the yard, tap **Set home here** once. Competition routes start from there.
2. Tap **New competition**, pick a venue (or find a new one), and enter the date, your first class time, how long you need on site and a buffer. Tap **Work out when to leave**. It checks the lorry route there and back and gives you a leave time.
3. **Save competition**. **Add to calendar** puts the leave time in your iPhone calendar, with alerts 45 minutes before and at the leave time.
4. On the day, tap **Drive there**. About a mile out, it reads your venue note aloud.
5. Venue tips: when you're at the lorry gate, tap **Save entrance at my location**. Routes to that venue then end at the gate instead of the postal address. Add notes like where to park, and they're read out as you arrive.
6. Each drive time is saved. The next time you plan that venue, the leave time uses your real drive time if it was longer than the estimate.

## When driving
- Mount the phone and keep it on charge. The screen stays on while you navigate. If the screen locks or you switch to another app, GPS stops until you come back. That's a limit of web apps, and the CarPlay version will fix it.
- Turn the ringer switch off silent, or the voice may not play.
- The speed sign shows the road's signed limit. Your lower lorry limits (over 7.5 t) still apply.
- Routing avoids **signed** restrictions (low bridges, weight, width and length limits). It can't know about every narrow lane that has no sign, so always follow the road signs.
- If you go off the route, it reroutes automatically.
