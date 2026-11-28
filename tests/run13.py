import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
import asyncio,copy
exec(open('run.py').read().split('async def main')[0])
r2=copy.deepcopy(route); sec=r2['routes'][0]['sections'][0]
sec['incidents']=[{"type":"construction","criticality":"minor","description":"Roadworks, temporary lights"}]
sec['spans']=sorted(sec['spans']+[{"offset":10,"incidents":[0]}],key=lambda x:x['offset'])
async def run(pg,ctx,tag):
    await pg.goto('https://app.test/index.html'); await pg.wait_for_timeout(700)
    print(tag,'land class:',await pg.evaluate("isLand()"))
    await pg.screenshot(path=tag+'_empty.png')
    if await pg.evaluate("isLand()"):
        await pg.click('#tripPlus'); await pg.click('#tripPlus'); await pg.wait_for_timeout(100)
        print(tag,'trip:',(await pg.inner_text('#tripCard')).replace('\n',' | '))
    await pg.fill('#toIn','Bicton'); await pg.wait_for_selector('#toSug button'); await pg.click('#toSug button')
    await pg.click('#routeBtn')
    if not await pg.evaluate("isLand()"): await pg.click('#lsOk')
    await pg.wait_for_selector('.rt'); await pg.wait_for_timeout(500)
    await pg.screenshot(path=tag+'_route.png')
    if await pg.evaluate("isLand()"):
        print(tag,'sumbar:',(await pg.inner_text('#sumBar')).replace('\n',' | '))
        await pg.click('#sbHz'); await pg.wait_for_timeout(200); await pg.screenshot(path=tag+'_hz.png'); print(tag,'hazards:',(await pg.inner_text('#lstBody'))[:100].replace('\n',' | ')); await pg.click('#lstClose')
        await pg.click('#sbDet'); await pg.wait_for_timeout(100); print(tag,'details:',(await pg.inner_text('#lstBody'))[:100].replace('\n',' | ')); await pg.click('#lstClose')
        await pg.click('#sbGo')
    else:
        await pg.click('#startBtn')
    await pg.wait_for_timeout(1200); await pg.screenshot(path=tag+'_drive.png'); await pg.click('#endBtn'); await pg.wait_for_timeout(300)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        for tag,vp in [('port',{'width':390,'height':844}),('land',{'width':844,'height':390})]:
            ctx=await b.new_context(service_workers='block',viewport=vp,geolocation={'latitude':50.6195,'longitude':-3.4137},permissions=['geolocation'])
            pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
            async def h(r):
                u=r.request.url
                if u.startswith('https://app.test/'): return await r.fulfill(path=APP+'/'+(u.split('/')[-1] or 'index.html'))
                if 'leaflet-rotate' in u: return await r.fulfill(path='node_modules/leaflet-rotate/dist/leaflet-rotate.js')
                if 'unpkg.com/leaflet' in u: return await r.fulfill(path='node_modules/leaflet/dist/'+u.split('/')[-1])
                if 'autosuggest' in u: return await r.fulfill(json=sug)
                if 'router.hereapi.com' in u: return await r.fulfill(json=car if 'transportMode=car' in u else r2)
                return await r.fulfill(status=204,body='')
            await pg.route('**/*',h)
            await pg.add_init_script("localStorage.setItem('hbnav.v1',JSON.stringify({apiKey:'k',mapStyle:'osm',truck:{h:3.2,w:2.55,l:8.2,axles:2,gross:12000,empty:7600,horseKg:550,extras:300},venues:[{id:'v1',name:'Westpoint',lat:50.71,lng:-3.44,notes:''}]}))")
            await run(pg,ctx,tag)
            print(tag,'ERRORS:',errs); await ctx.close()
        await b.close()
asyncio.run(main())
