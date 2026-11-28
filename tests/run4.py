import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
import asyncio
exec(open('run.py').read().split('async def main')[0])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx=await b.new_context(service_workers='block',viewport={'width':390,'height':844},geolocation={'latitude':50.6195,'longitude':-3.4137},permissions=['geolocation'])
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        async def h(r):
            u=r.request.url
            if u.startswith('https://app.test/'): return await r.fulfill(path=APP+'/'+(u.split('/')[-1] or 'index.html'))
            if 'leaflet-rotate' in u: return await r.fulfill(path='node_modules/leaflet-rotate/dist/leaflet-rotate.js')
            if 'unpkg.com/leaflet' in u: return await r.fulfill(path='node_modules/leaflet/dist/'+u.split('/')[-1])
            if 'autosuggest' in u: return await r.fulfill(json=sug)
            if 'router.hereapi.com' in u: return await r.fulfill(json=car if 'transportMode=car' in u else route)
            return await r.fulfill(status=204,body='')
        await pg.route('**/*',h)
        await pg.add_init_script("if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('hbnav.v1',JSON.stringify({apiKey:'k',mapStyle:'osm',truck:{h:3.5,w:2.5,l:8.2,axles:2,gross:12000,horses:0}}))}")
        await pg.goto('https://app.test/index.html')
        async def plan():
            await pg.fill('#toIn','Bicton'); await pg.wait_for_selector('#toSug button'); await pg.click('#toSug button')
            await pg.click('#routeBtn'); await pg.click('#lsOk'); await pg.wait_for_selector('.rt')
        await plan(); await pg.click('#startBtn'); await pg.wait_for_timeout(800)
        await pg.click('#endBtn'); await pg.wait_for_timeout(400)
        print('AFTER END: drive on?',await pg.evaluate("$('drive').classList.contains('on')"),'routes',await pg.evaluate('routes.length'),'to=',repr(await pg.input_value('#toIn')),'plan view?',await pg.evaluate("$('v-plan').classList.contains('on')"))
        await pg.click('.tabs button[data-v=drive]'); await pg.wait_for_timeout(400)
        print('DRIVE TAB restarts?',await pg.evaluate("$('drive').classList.contains('on')"), await pg.inner_text('#toast'))
        await plan(); await pg.click('#clearBtn'); await pg.wait_for_timeout(200)
        print('CLEAR: routes',await pg.evaluate('routes.length'),'cards',await pg.inner_text('#routes')=='' )
        await pg.reload(); await pg.wait_for_timeout(500)
        print('RELOAD to=',repr(await pg.input_value('#toIn')))
        print('ERRORS:',errs); await b.close()
asyncio.run(main())
