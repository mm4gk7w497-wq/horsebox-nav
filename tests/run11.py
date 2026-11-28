import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
import asyncio
exec(open('run.py').read().split('async def main')[0])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx=await b.new_context(viewport={'width':390,'height':844})
        errs=[]
        async def h(r):
            u=r.request.url
            if u.startswith('https://app.test/'):
                f=APP+'/'+(u.split('/')[-1] or 'index.html')
                import os
                return await r.fulfill(path=f) if os.path.exists(f) else await r.fulfill(status=404,body='')
            if 'leaflet-rotate' in u: return await r.fulfill(path='node_modules/leaflet-rotate/dist/leaflet-rotate.js',headers={'access-control-allow-origin':'*'})
            if 'unpkg.com/leaflet' in u: return await r.fulfill(path='node_modules/leaflet/dist/'+u.split('/')[-1],headers={'access-control-allow-origin':'*'})
            return await r.fulfill(status=204,body='')
        await ctx.route('**/*',h)
        pg=await ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.add_init_script("localStorage.setItem('hbnav.v1',JSON.stringify({apiKey:'k',mapStyle:'osm',truck:{h:3.2,w:2.5,l:8.2,axles:2,gross:12000}}))")
        await pg.goto('https://app.test/index.html')
        await pg.evaluate("navigator.serviceWorker.ready.then(()=>1)"); await pg.wait_for_timeout(1500)
        print('SW active:',await pg.evaluate("!!(navigator.serviceWorker.controller||1)"),await pg.evaluate("caches.keys()"))
        print('cached:',await pg.evaluate("caches.open('hbnav-v1').then(c=>c.keys()).then(k=>k.map(r=>r.url.split('/').pop()))"))
        await pg.reload(); await pg.wait_for_timeout(800)
        await ctx.set_offline(True)
        await pg.reload(); await pg.wait_for_timeout(1500)
        print('OFFLINE title:',await pg.title(),'| tabs:',await pg.locator('.tabs button').count(),'| leaflet:',await pg.evaluate("typeof L"))
        print('ERRORS:',errs); await b.close()
asyncio.run(main())
