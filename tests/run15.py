import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
import asyncio
exec(open('run.py').read().split('async def main')[0])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx=await b.new_context(service_workers='block',viewport={'width':844,'height':390},geolocation={'latitude':50.6195,'longitude':-3.4137},permissions=['geolocation'])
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
        # simulate iPhone 13 Pro landscape safe areas (47 pt each side, 21 bottom)
        await pg.add_init_script("localStorage.setItem('hbnav.v1',JSON.stringify({apiKey:'k',mapStyle:'osm',truck:{h:3.2,w:2.55,l:8.2,axles:2,gross:12000,empty:7600}}));document.addEventListener('DOMContentLoaded',()=>{const st=document.createElement('style');st.textContent=':root{--sat:0px;--sab:21px}html.land{--sl:calc(47px * .35)!important;--sr:47px!important}';document.head.appendChild(st);});")
        await pg.goto('https://app.test/index.html'); await pg.wait_for_timeout(700)
        bb=lambda i: pg.evaluate("(()=>{const b=$('%s').getBoundingClientRect();return [Math.round(b.left),Math.round(b.right),Math.round(b.top),Math.round(b.bottom)]})()"%i)
        print('rail(tabs):',await pg.evaluate("(()=>{const b=document.querySelector('.tabs').getBoundingClientRect();return [Math.round(b.left),Math.round(b.right)]})()"),'| v-plan:',await bb('v-plan'),'| map:',await bb('pmapWrap'))
        print('traffic:',await bb('trafRound'),'| layers:',await bb('layBtn'),'| me:',await bb('pMeBtn'),'(screen 844 wide, safe edge 797)')
        print('Find button:',await bb('routeBtn'),'visible:',await pg.is_visible('#routeBtn'))
        await pg.screenshot(path='land_safe.png')
        print('ERRORS:',errs); await b.close()
asyncio.run(main())
