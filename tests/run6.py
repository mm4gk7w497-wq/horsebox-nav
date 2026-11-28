import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
import asyncio,json,copy
exec(open('run.py').read().split('async def main')[0])
r2=copy.deepcopy(route); sec=r2['routes'][0]['sections'][0]
sec['summary']['duration']=1200; sec['incidents']=[{"type":"construction","criticality":"minor","description":"Roadworks on Exeter Road, temporary lights"},{"type":"roadClosure","criticality":"critical","description":"Bicton Lane closed","roadClosed":True}]
sec['spans']=sec['spans']+[{"offset":8,"incidents":[0]},{"offset":30,"incidents":[1]}]
sec['spans'].sort(key=lambda x:x['offset'])
faster=copy.deepcopy(route); faster['routes'][0]['sections'][0]['summary']['duration']=60
traffic={"results":[{"location":{"shape":{"links":[{"points":[{"lat":pts[25][0],"lng":pts[25][1]}]}]}},"incidentDetails":{"id":"t1","type":"accident","criticality":"major","description":{"value":"Accident, one lane blocked"}}}]}
calls={'route':0}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx=await b.new_context(service_workers='block',viewport={'width':390,'height':844},geolocation={'latitude':50.6195,'longitude':-3.4137},permissions=['geolocation'])
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        tiles=[]
        async def h(r):
            u=r.request.url
            if u.startswith('https://app.test/'): return await r.fulfill(path=APP+'/'+(u.split('/')[-1] or 'index.html'))
            if 'leaflet-rotate' in u: return await r.fulfill(path='node_modules/leaflet-rotate/dist/leaflet-rotate.js')
            if 'unpkg.com/leaflet' in u: return await r.fulfill(path='node_modules/leaflet/dist/'+u.split('/')[-1])
            if 'autosuggest' in u: return await r.fulfill(json=sug)
            if 'traffic.maps.hereapi.com' in u: tiles.append(u); return await r.fulfill(status=204,body='')
            if 'data.traffic.hereapi.com' in u: return await r.fulfill(json=traffic)
            if 'router.hereapi.com' in u:
                if 'transportMode=car' in u: return await r.fulfill(json=car)
                calls['route']+=1
                if calls['route']<=2 or 'transportMode=car' in u: return await r.fulfill(json=r2)
                return await r.fulfill(json=faster)
            return await r.fulfill(status=204,body='')
        await pg.route('**/*',h)
        await pg.add_init_script("localStorage.setItem('hbnav.v1',JSON.stringify({apiKey:'k',mapStyle:'here',truck:{h:3.5,w:2.5,l:8.2,axles:2,gross:12000,horses:0}}))")
        await pg.goto('https://app.test/index.html'); await pg.wait_for_timeout(500)
        print('TRAFFIC TILES requested:',len(tiles)>0, tiles[0][:70] if tiles else '')
        await pg.fill('#toIn','Bicton'); await pg.wait_for_selector('#toSug button'); await pg.click('#toSug button')
        await pg.click('#routeBtn'); await pg.click('#lsOk'); await pg.wait_for_selector('.rt')
        print('ROUTE CARD:',(await pg.inner_text('#routes')).replace('\n',' | ')[:500])
        await pg.screenshot(path='traffic_plan.png',full_page=True)
        await pg.click('#simBtn'); await pg.wait_for_timeout(300); await pg.evaluate('clearInterval(simT)')
        await pg.evaluate("N.along=N.r.cum[3];update()"); await pg.wait_for_timeout(300)
        print("ALERT near roadworks:",(await pg.inner_text("#alertbox")).replace("\n"," | ")); await pg.evaluate("N.along=N.r.cum[3]+1;update()"); print("2nd ALERT:",(await pg.inner_text("#alertbox")).replace("\n"," | "))
        await pg.evaluate("N.last=[50.6195,-3.4137];N.sim=false"); await pg.evaluate("checkIncidents()"); await pg.wait_for_timeout(500)
        print('INCIDENTS now:',await pg.evaluate("N.incidents.map(x=>x.label+'@'+Math.round(x.at))"))
        await pg.evaluate("checkFaster()"); await pg.wait_for_timeout(800)
        print('FASTER:',(await pg.inner_text('#alertbox')).replace('\n',' | '))
        await pg.screenshot(path='traffic_drive.png')
        await pg.click('#aBtns button:first-child'); await pg.wait_for_timeout(300)
        print('SWITCHED dur:',await pg.evaluate("N.r.dur"),'feed:',await pg.evaluate("S.feed.map(f=>f.t).join(', ')"))
        await pg.click('#trafBtn'); await pg.wait_for_timeout(200)
        print('TOGGLE off:',await pg.evaluate("!dmap._hbTraffic&&S.prefs.traffic===false"))
        print('ERRORS:',errs); await b.close()
asyncio.run(main())
