import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
import asyncio,datetime
exec(open('run.py').read().split('async def main')[0])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx=await b.new_context(service_workers='block',viewport={'width':390,'height':844},geolocation={'latitude':50.6195,'longitude':-3.4137},permissions=['geolocation'],timezone_id='Europe/London')
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); deps=[]
        async def h(r):
            u=r.request.url
            if u.startswith('https://app.test/'): return await r.fulfill(path=APP+'/'+(u.split('/')[-1] or 'index.html'))
            if 'leaflet-rotate' in u: return await r.fulfill(path='node_modules/leaflet-rotate/dist/leaflet-rotate.js')
            if 'unpkg.com/leaflet' in u: return await r.fulfill(path='node_modules/leaflet/dist/'+u.split('/')[-1])
            if 'autosuggest' in u: return await r.fulfill(json=sug)
            if 'router.hereapi.com' in u:
                if 'transportMode=truck' in u: deps.append(('departureTime' in u))
                return await r.fulfill(json=car if 'transportMode=car' in u else route)
            return await r.fulfill(status=204,body='')
        await pg.route('**/*',h)
        await pg.add_init_script("localStorage.setItem('hbnav.v1',JSON.stringify({apiKey:'k',mapStyle:'osm',truck:{h:3.5,w:2.5,l:8.2,axles:2,gross:12000}}))")
        await pg.goto('https://app.test/index.html')
        await pg.fill('#toIn','Bicton'); await pg.wait_for_selector('#toSug button'); await pg.click('#toSug button')
        await pg.click('#timeBtn'); await pg.click('#modeArrive')
        t=(datetime.datetime.now()+datetime.timedelta(days=1)).strftime('%Y-%m-%dT09:00')
        await pg.fill('#depIn',t)
        await pg.click('#routeBtn'); await pg.click('#lsOk'); await pg.wait_for_selector('.rt')
        print('ARRIVE CARD:',(await pg.inner_text('.rt')).replace('\n',' | '),'| truck calls w/ departure:',deps)
        await pg.screenshot(path='arrive.png')
        t2=(datetime.datetime.now()+datetime.timedelta(minutes=2)).strftime('%Y-%m-%dT%H:%M')
        await pg.fill('#depIn',t2); await pg.click('#routeBtn'); await pg.click('#lsOk'); await pg.wait_for_selector('.rt'); await pg.wait_for_timeout(300)
        print('LATE:',(await pg.inner_text('#routes'))[:160].replace('\n',' | '))
        await pg.click('#modeLeave'); await pg.fill('#depIn',t); await pg.click('#routeBtn'); await pg.click('#lsOk'); await pg.wait_for_selector('.rt'); await pg.wait_for_timeout(300)
        print('LEAVE CARD:',(await pg.inner_text('.rt')).replace('\n',' | '))
        print('ERRORS:',errs); await b.close()
asyncio.run(main())
