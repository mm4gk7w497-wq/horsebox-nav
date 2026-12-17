import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
import datetime; FUT=(datetime.date.today()+datetime.timedelta(days=10)).isoformat()  # future date: fixed dates expire
import asyncio,copy,json
exec(open('run17.py').read().split('\nasync def main')[0])
now_iso=lambda h=0: __import__('datetime').datetime.utcfromtimestamp(__import__('time').time()-h*3600).strftime('%Y-%m-%dT%H:%M:%SZ')
def fuel(h=1): return {'updated':now_iso(h),'stations':[{'id':'a','lat':50.6230,'lng':-3.4140,'name':'Exmouth Rd','brand':'BP','pc':'EX8','mway':False,'super':False,'hgv':False,'diesel':{'B7_STANDARD':[149.9,now_iso(h)]}}]}
DELAY={'s':0}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx,pg,errs=await mk(b)
        await pg.route('**/raw.githubusercontent.com/**',lambda r:r.fulfill(json=fuel(),headers={'Access-Control-Allow-Origin':'*'}))
        async def slow(r):
            if DELAY['s'] and 'transportMode=truck' in r.request.url: await asyncio.sleep(DELAY['s'])
            await r.fallback()
        await pg.route('**/router.hereapi.com/**',slow)
        # 1 race
        await pg.fill('#toIn','Bicton'); await pg.wait_for_selector('#toSug button'); await pg.click('#toSug button')
        DELAY['s']=1.5; await pg.click('#routeBtn'); await pg.click('#lsOk'); await pg.wait_for_timeout(300)
        await pg.evaluate("()=>{toSel={name:'Elsewhere',lat:50.7,lng:-3.5};$('toIn').value='Elsewhere';invalidateRoute()}")
        await pg.wait_for_timeout(2000); DELAY['s']=0
        n=await pg.evaluate('routes.length'); t=await pg.inner_text('#planErr')
        chk('1 stale route discarded',n==0 and 'Trip changed' in t,(n,t))
        chk('1 button usable again',await pg.is_enabled('#routeBtn'))
        await pg.fill('#toIn','Bicton'); await pg.wait_for_selector('#toSug button'); await pg.click('#toSug button')
        await pg.click('#routeBtn'); await pg.click('#lsOk'); await pg.wait_for_selector('.rt')
        # 8 comfort
        chk('8 comfort badge','Comfort' in await pg.inner_text('.rt.sel'),await pg.inner_text('.rt.sel'))
        # 4 fuel card
        await pg.wait_for_selector('#fuelBox[style*=block]'); t=await pg.inner_text('#fuelBox')
        chk('4 access unknown + straight line','Lorry access: unknown' in t and 'straight' in t)
        await pg.click('#fuelBox [data-fs="0"]'); await pg.wait_for_timeout(600); t=await pg.inner_text('#fuelBox')
        chk('4 detour shown after add','Detour: +' in t,t[:200])
        # 3 fuel stop kept in reroute
        MODE['urls']=[]; await pg.click('#simBtn'); await pg.wait_for_timeout(500)
        await pg.evaluate("()=>{N.lastReroute=0;return reroute([50.62,-3.41])}"); await pg.wait_for_timeout(400)
        rq=[u for u in MODE['urls'] if 'transportMode=truck' in u]
        chk('3 reroute keeps fuel stop',rq and 'stopDuration' in rq[-1])
        await pg.evaluate("()=>{N.stop.done=true;N.lastReroute=0;N.rerouting=false;return reroute([50.62,-3.41])}"); await pg.wait_for_timeout(400)
        rq=[u for u in MODE['urls'] if 'transportMode=truck' in u]
        chk('3 passed stop not re-added','stopDuration' not in rq[-1])
        await pg.click('#endBtn'); await pg.wait_for_timeout(200)
        # 2 leave/arrive switch
        await pg.evaluate("clearPlan()"); await pg.fill('#toIn','Bicton'); await pg.wait_for_selector('#toSug button'); await pg.click('#toSug button'); await pg.click('#timeBtn'); await pg.fill('#depIn','2026-12-05T07:30'); await pg.dispatch_event('#depIn','change')
        await pg.click('#routeBtn'); await pg.wait_for_timeout(500); print('   dbg',await pg.inner_text('#planErr'),await pg.evaluate('curView'))
        await pg.click('#lsOk'); await pg.wait_for_selector('.rt')
        await pg.click('#modeArrive'); await pg.wait_for_timeout(100)
        chk('2 leave/arrive switch cancels route',await pg.evaluate('routes.length')==0)
        await pg.click('#timeNow')
        # 6 estimated label
        e=await pg.evaluate("()=>{N={profile:profileNow()};const v=vehicleLimit(60,{},[50.6,-3.4]),est=vehicleLimit.est;const v2=vehicleLimit(60,{streetAttributes:['x']},[50.6,-3.4]),e2=vehicleLimit.est;N=null;return[v,est,v2,e2]}")
        chk('6 estimated flag',e==[50,True,50,False],e)
        # 4 old prices hidden
        await pg.unroute('**/raw.githubusercontent.com/**'); await pg.route('**/raw.githubusercontent.com/**',lambda r:r.fulfill(json=fuel(60),headers={'Access-Control-Allow-Origin':'*'}))
        await pg.evaluate("()=>{fuelData=null;localStorage.removeItem('hbnav.fuel')}")
        await pg.evaluate("clearPlan()"); await pg.fill('#toIn','Bicton'); await pg.wait_for_selector('#toSug button'); await pg.click('#toSug button'); await pg.click('#routeBtn'); await pg.click('#lsOk'); await pg.wait_for_selector('.rt'); await pg.wait_for_timeout(500)
        t=await pg.inner_text('#fuelBox'); chk('4 stale prices hidden','more than 2 days old' in t,t[:100])
        chk('1-8 errors',not errs,errs); await ctx.close()
        # 5 comp route home restricted
        ctx,pg,errs=await mk(b)
        async def h(r):
            u=r.request.url
            if 'transportMode=truck' in u and 'origin=50.65' in u: return await r.fulfill(json=crit)
            await r.fallback()
        await pg.route('**/router.hereapi.com/**',h)
        await pg.evaluate("()=>{S.home={lat:50.6195,lng:-3.4137};S.venues=[{id:'v1',name:'Bicton',lat:50.65,lng:-3.30}];save()}")
        await pg.click('.tabs button[data-v=shows]'); await pg.click('#newCompBtn'); await pg.select_option('#cVenue','v1')
        await pg.fill('#cDate',FUT); await pg.fill('#cTime','10:30'); await pg.click('#calcBtn'); await pg.click('#lsOk'); await pg.wait_for_selector('.leave')
        t=await pg.inner_text('#compResult'); chk('5 route home not ready','Route home not ready' in t,t[-200:])
        await pg.click('#saveComp'); await pg.wait_for_timeout(200)
        chk('5 saved card warns','Plan it on the day' in await pg.inner_text('#v-shows'))
        chk('5 errors',not errs,errs); await ctx.close()
        await b.close()
asyncio.run(main())
