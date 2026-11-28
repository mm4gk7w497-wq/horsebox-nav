import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
import asyncio
exec(open('run.py').read().split('async def main')[0])
async def case(b,truck,tag,land=True):
    ctx=await b.new_context(service_workers='block',viewport={'width':844,'height':390} if land else {'width':390,'height':844},geolocation={'latitude':50.6195,'longitude':-3.4137},permissions=['geolocation'])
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
    await pg.add_init_script("if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('hbnav.v1',JSON.stringify({apiKey:'k',mapStyle:'osm',truck:%s}))}"%truck)
    await pg.goto('https://app.test/index.html'); await pg.wait_for_timeout(500)
    card='#truckCard' if land else '#truckLine'
    print(tag,'START:',(await pg.inner_text(card)).replace('\n',' | '))
    if land:
        await pg.click('#tripPlus'); await pg.click('#tripPlus'); await pg.fill('#tripLoad','300'); await pg.dispatch_event('#tripLoad','input')
        print(tag,'2 HORSES:',(await pg.inner_text(card)).replace('\n',' | '),'|',(await pg.inner_text('#tripW')))
        await pg.fill('#toIn','Bicton'); await pg.wait_for_selector('#toSug button'); await pg.click('#toSug button')
        await pg.click('#routeBtn'); await pg.wait_for_selector('.rt'); await pg.click('#clearBtn'); await pg.wait_for_timeout(200)
        print(tag,'AFTER CLEAR:',(await pg.inner_text(card)).replace('\n',' | '))
        await pg.screenshot(path=tag+'.png')
    print(tag,'ERRORS:',errs); await ctx.close()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        await case(b,"{h:3.2,w:2.55,l:8.2,axles:2,gross:12000,horses:2,cur:12000}",'noEmpty')
        await case(b,"{h:3.2,w:2.55,l:8.2,axles:2,gross:12000,empty:7600,horses:3,extras:300,cur:9550}",'withEmpty')
        await case(b,"{h:3.2,w:2.55,l:8.2,axles:2,gross:12000,horses:2,cur:12000}",'portrait',land=False)
        await b.close()
asyncio.run(main())
