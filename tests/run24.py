import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
import asyncio
exec(open('run17.py').read().split('\nasync def main')[0])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx=await b.new_context(viewport={'width':390,'height':844},geolocation={'latitude':50.6195,'longitude':-3.4137},permissions=['geolocation'])
        tiles={'n':0}; global FAILT; FAILT={'on':False,'every':0,'n':0}
        async def h(r):
            u=r.request.url
            if u.startswith('https://app.test/') and 'favicon' in u: return await r.fulfill(status=404,body='')
            if u.startswith('https://app.test/'): return await r.fulfill(path=APP+'/'+(u.split('?')[0].split('/')[-1] or 'index.html'))
            if 'leaflet-rotate' in u: return await r.fulfill(path='node_modules/leaflet-rotate/dist/leaflet-rotate.js')
            if 'unpkg.com/leaflet' in u: return await r.fulfill(path='node_modules/leaflet/dist/'+u.split('/')[-1])
            if 'autosuggest' in u: return await r.fulfill(json=sug)
            if 'router.hereapi.com' in u: return await r.fulfill(json=car if 'transportMode=car' in u else route)
            if 'maps.hereapi.com' in u and FAILT['on']: return await r.fulfill(status=500,body='')
            if 'maps.hereapi.com' in u and FAILT['every']:
                FAILT['n']+=1
                if FAILT['n']%FAILT['every']==0: return await r.fulfill(status=500,body='')
            if 'maps.hereapi.com' in u: tiles['n']+=1; return await r.fulfill(path=''+APP+'/icon-180.png',headers={'Access-Control-Allow-Origin':'*'})
            return await r.fulfill(status=204,body='')
        await ctx.route('**/*',h)
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        await pg.add_init_script("if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('hbnav.v1',JSON.stringify({apiKey:'k',mapStyle:'osm',truck:{h:3.2,w:2.55,l:8.2,axles:2,gross:12000,empty:7600,horseKg:550}}))}")
        await pg.goto('https://app.test/index.html'); await pg.wait_for_function("navigator.serviceWorker&&navigator.serviceWorker.controller||(location.reload(),false)",timeout=15000) if False else None
        await pg.wait_for_timeout(1500); await pg.reload(); await pg.wait_for_timeout(1500)
        chk('SW controls page',await pg.evaluate("!!navigator.serviceWorker.controller"))
        await plan(pg); await pg.wait_for_selector('#offBox[style*=block]'); t=await pg.inner_text('#offBox'); print('  ',t.replace('\n',' | ')[:220])
        chk('ready box: app ✓ route ✓, map not yet','✓ App' in t and '✓ Route' in t and '○ Map' in t)
        before=tiles['n']; await pg.click('#offBtn'); await pg.wait_for_function("!!S.offline",timeout=60000)
        n=await pg.evaluate("S.offline.tiles"); print('   tiles',n,'fetched',tiles['n']-before)
        try: await pg.wait_for_function("document.getElementById('offBox').innerText.includes('✓ Map')",timeout=8000)
        except Exception: pass
        chk('map downloaded','✓ Map' in await pg.inner_text('#offBox') and n>20)
        await pg.screenshot(path='v9_offline.png',full_page=True)
        await ctx.set_offline(True)
        ok=await pg.evaluate("fetch('https://maps.hereapi.com/v3/base/mc/'+tilesFor(routes[0])[5].join('/')+'/png8?style=explore.night&size=512&apiKey=k').then(r=>r.status).catch(e=>'ERR '+e)")
        chk('saved tile served offline',ok==200,ok)
        await pg.click('#simBtn'); await pg.wait_for_timeout(800)
        chk('drive map uses saved HERE map',await pg.evaluate("/hereapi/.test(dmap._hbTiles._url)"))
        await pg.click('#endBtn'); await pg.wait_for_timeout(200)
        await pg.reload(); await pg.wait_for_timeout(1500)
        chk('app opens offline',await pg.evaluate("typeof L!=='undefined'&&!!document.getElementById('routeBtn')"))
        await ctx.set_offline(False)
        await pg.evaluate("clearPlan()"); await plan(pg); await pg.wait_for_selector('#offBox[style*=block]')
        # failed re-download keeps the old map
        old=await pg.evaluate("S.offline.cache"); FAILT['on']=True
        await pg.evaluate("downloadTrip({coords:[[51.0,-4.0],[51.01,-4.0]],cum:[0,1100],total:1100,calcAt:1})"); await pg.wait_for_timeout(300)
        chk('failed download keeps old map',await pg.evaluate("S.offline.cache")==old and await pg.evaluate("caches.has(S.offline.cache)"))
        FAILT['on']=False
        # explicit download never reuses saved copies
        await pg.evaluate("downloadTrip(routes[0])"); c1=await pg.evaluate("S.offline.cache"); FAILT['on']=True
        await pg.evaluate("downloadTrip(routes[0])"); c2=await pg.evaluate("S.offline.cache"); FAILT['on']=False
        chk('failed fresh download not filled from old copies',c1==c2)
        # partial download shows Partial, never a green tick
        FAILT['every']=15; await pg.evaluate("downloadTrip(routes[0])"); FAILT['every']=0; await pg.evaluate("renderOffline()"); await pg.wait_for_timeout(300)
        t=await pg.inner_text('#offBox'); chk('partial shown as Partial','Partial' in t and '◐ Map' in t,t[:120])
        # phone cleared the store
        await pg.evaluate("downloadTrip(routes[0])")
        await pg.evaluate("caches.delete(S.offline.cache)"); await pg.evaluate("renderOffline()"); await pg.wait_for_timeout(300)
        t=await pg.inner_text('#offBox'); chk('cleared store detected','cleared by the phone' in t and 'Unavailable' in await pg.inner_text('#readyBox'),t[:120])
        # SW refuses pieces older than 7 days
        await pg.evaluate("caches.open('hbnav-trip-1').then(c=>c.put('https://hbnav.trip/9/1/1',new Response('x',{headers:{'X-Saved-At':String(Date.now()-8*864e5)}})))")
        await ctx.set_offline(True)
        st=await pg.evaluate("fetch('https://maps.hereapi.com/v3/base/mc/9/1/1/png8?style=x').then(r=>r.text()).then(t=>t.length).catch(e=>-1)")
        chk('expired piece refused',st!=1 and not await pg.evaluate("caches.has('hbnav-trip-1')"),st)
        await ctx.set_offline(False)
        chk('errors',not [e for e in errs if 'Failed to fetch' not in e],errs)
        await ctx.close(); await b.close()
asyncio.run(main())
