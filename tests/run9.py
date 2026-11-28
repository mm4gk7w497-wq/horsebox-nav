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
        await pg.add_init_script("localStorage.setItem('hbnav.v1',JSON.stringify({apiKey:'k',mapStyle:'osm',truck:{h:3.5,w:2.5,l:8.2,axles:2,gross:12000}}))")
        await pg.goto('https://app.test/index.html')
        print('rotate plugin:',await pg.evaluate("typeof L.Map.prototype.setBearing"))
        await pg.fill('#toIn','Bicton'); await pg.wait_for_selector('#toSug button'); await pg.click('#toSug button')
        await pg.click('#routeBtn'); await pg.click('#lsOk'); await pg.wait_for_selector('.rt')
        await pg.click('#simBtn'); await pg.wait_for_timeout(3500)
        js="""(()=>{const r=N.r,i=Math.min(N.idx+2,r.coords.length-1);const car=dmap.latLngToContainerPoint(N.shown),ah=dmap.latLngToContainerPoint(r.coords[i]);const sz=dmap.getSize();return {heading:Math.round(N.heading),bearing:Math.round(dmap.getBearing()),carY:Math.round(car.y/sz.y*100)+'%',carX:Math.round(car.x),aheadAboveCar:ah.y<car.y-5,aheadDx:Math.round(ah.x-car.x)}})()"""
        print('NORTH LEG:',await pg.evaluate(js))
        await pg.screenshot(path='rot1.png')
        await pg.evaluate("clearInterval(simT)")
        # jump to the east-going leg and feed positions
        await pg.evaluate("""(()=>{const r=N.r;let k=0;const go=()=>{const i=22+k;if(i>=r.coords.length-1)return;onPos({coords:{latitude:r.coords[i][0],longitude:r.coords[i][1],accuracy:5,speed:15,heading:90},timestamp:Date.now()+k*1000});k++;};for(let j=0;j<4;j++)go();})()""")
        await pg.wait_for_timeout(1200)
        print('EAST LEG:',await pg.evaluate(js))
        await pg.screenshot(path='rot2.png')
        # jitter: a fix slightly behind should not move arrow back
        a0=await pg.evaluate("N.along")
        await pg.evaluate("(()=>{const r=N.r;const i=23;onPos({coords:{latitude:r.coords[i][0],longitude:r.coords[i][1],accuracy:5,speed:15,heading:90},timestamp:Date.now()+9000});})()")
        print('BACKWARD fix ignored:',await pg.evaluate("N.along")>=a0)
        await pg.click('#compBtn'); await pg.wait_for_timeout(400)
        print('NORTH-UP:',await pg.evaluate("dmap.getBearing()"))
        print('ERRORS:',errs); await b.close()
asyncio.run(main())
