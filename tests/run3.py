import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
import asyncio
exec(open('run.py').read().split('async def main')[0])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx=await b.new_context(service_workers='block',viewport={'width':390,'height':844})  # no geolocation permission
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        async def h(r):
            u=r.request.url
            if u.startswith('https://app.test/'): return await r.fulfill(path=APP+'/'+(u.split('/')[-1] or 'index.html'))
            if 'leaflet-rotate' in u: return await r.fulfill(path='node_modules/leaflet-rotate/dist/leaflet-rotate.js')
            if 'unpkg.com/leaflet' in u: return await r.fulfill(path='node_modules/leaflet/dist/'+u.split('/')[-1])
            if 'autosuggest' in u: return await r.fulfill(json=sug)
            if 'router.hereapi.com' in u: return await r.fulfill(json=car if 'transportMode=car' in u else route)
            return await r.fulfill(status=204,body='')
        await pg.route('**/*',h)
        await pg.add_init_script("localStorage.setItem('hbnav.v1',JSON.stringify({apiKey:'k',mapStyle:'osm',truck:{h:3.5,w:2.5,l:8.2,axles:2,gross:12000,horses:0}}))")
        await pg.goto('https://app.test/index.html')
        await pg.fill('#toIn','Bicton'); await pg.wait_for_selector('#toSug button'); await pg.click('#toSug button')
        await pg.click('#routeBtn'); await pg.click('#lsOk'); await pg.wait_for_timeout(1500)
        print('DENIED MSG:',await pg.inner_text('#planErr'))
        await pg.evaluate("S.home={name:'Home yard',lat:50.6195,lng:-3.4137};save()")
        await pg.click('#routeBtn'); await pg.click('#lsOk'); await pg.wait_for_selector('.rt',timeout=5000)
        print('HOME FALLBACK OK, toast:',await pg.inner_text('#toast'))
        await pg.screenshot(path='plan_fix.png')
        print('ERRORS:',errs); await b.close()
asyncio.run(main())
