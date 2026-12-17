import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
# ChatGPT review of PR #25 (76ef5c0): load confirmation, stale plans and fuel with via points,
# neutral restriction wording, quota on the import fallback, arrive-by and labels.
exec(open('run35.py').read().split("\nasync def main")[0])
def vurls(): return [urllib.parse.unquote(u) for u in M['urls'] if 'router.hereapi.com' in u and 'transportMode=truck' in u and '&via=' in u and 'passThrough' in u]
def nurls(): return [u for u in M['urls'] if 'router.hereapi.com' in u and 'transportMode=truck' in u and 'passThrough' not in urllib.parse.unquote(u)]
async def lp(pg,a,b,wait=1800):
    await pg.evaluate("([a,b])=>pmap.fire('contextmenu',{latlng:L.latLng(a,b)})",[a,b]); await pg.wait_for_timeout(wait)
async def sheet(pg): return await pg.evaluate("getComputedStyle($('loadSheet')).display")!='none'
async def pick(pg):
    await pg.fill('#toIn','Bicton'); await pg.wait_for_selector('#toSug button'); await pg.click('#toSug button')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        M.update(via='ok',urls=[],n400=False,dimp=0,drt=0,imp400=False)
        ctx,pg,errs=await mk(b)
        # A: first long-press with no plan yet does nothing
        await pick(pg); await lp(pg,50.625,-3.41,600)
        chk('A long-press before any plan is refused',await pg.evaluate("planVia.length")==0 and not vurls())
        # B: loaded trip -> clear -> new destination -> long-press: load must be confirmed again
        await pg.click('#routeBtn'); await pg.click('#lsOk'); await pg.wait_for_selector('.rt'); await pg.wait_for_timeout(400)
        await pg.evaluate("clearPlan()"); await pick(pg); await lp(pg,50.625,-3.41,600)
        chk('B after clearing, a long-press does not plan',await pg.evaluate("planVia.length")==0 and not vurls())
        await pg.click('#routeBtn'); await pg.wait_for_timeout(200)
        chk('B new trip asks for the load',await sheet(pg))
        await pg.click('#lsOk'); await pg.wait_for_selector('.rt'); await pg.wait_for_timeout(400)
        # C: same trip, unchanged load: via edit doesn't ask; changed load does
        M['urls']=[]; await lp(pg,50.625,-3.41)
        chk('C same trip via edit: load not asked again',not await sheet(pg) and len(vurls())==1)
        await pg.evaluate("()=>{S.truck.cur+=600;save()}"); M['urls']=[]; await lp(pg,50.626,-3.405)
        chk('C changed load: asked again, nothing planned until confirmed',await sheet(pg) and not vurls())
        await pg.click('#lsOk'); await pg.wait_for_timeout(1200)
        chk('C after confirming, plans with the new load',len(vurls())==1)
        # D: rapid edits make one request; unchanged comparison routes are reused
        await pg.click('#viaClear'); await pg.wait_for_timeout(1800); M['urls']=[]
        for q in [(50.621,-3.412),(50.623,-3.411),(50.625,-3.410)]: await lp(pg,q[0],q[1],150)
        chk('D during the pause the old plan is gone (no Start)',await pg.evaluate("routes.length===0&&$('startBtn').style.display==='none'"))
        await pg.wait_for_timeout(1800); v=vurls()
        chk('D three quick edits -> one request with three points',len(v)==1 and v[0].count('passThrough')==3,len(v))
        chk('D comparison routes reused (no extra normal or car request)',not nurls() and not any('transportMode=car' in u for u in M['urls']),len(nurls()))
        # E: a late car-route check can't bring back the old plan
        await pg.click('#viaClear'); await pg.wait_for_timeout(1800)
        M['dimp']=2.5; await pg.evaluate("clearPlan()"); await pick(pg); await pg.click('#routeBtn'); await pg.click('#lsOk'); await pg.wait_for_selector('.rt'); await pg.wait_for_timeout(200)
        await lp(pg,50.625,-3.41,3500); M['dimp']=0
        st=await pg.evaluate("({mine:!!(routes[selIdx]&&routes[selIdx].mine),start:$('startBtn').textContent,vis:$('startBtn').style.display!=='none',n:routes.length})")
        chk('E late car-route answer leaves exactly the latest plan',st['mine'] and st['vis'] and st['start']=='Start drive',st)
        # I: wording is neutral; a disagreement is flagged
        txt=await pg.inner_text('#routes')
        chk('I no "Avoids" claim on route cards','Avoids' not in txt,txt[:80])
        chk('I car card says HERE reports it on the car route','HERE reports on the car route' in txt)
        await pg.click('#viaClear'); await pg.wait_for_timeout(1800); M['via']='near'; await lp(pg,50.6240,-3.4050)
        chk("I your way passes the car-route restriction place: HERE's data differs",'HERE\'s data differs' in await pg.inner_text('#routes'))
        M['via']='ok'
        # K: arrive by a time your way can't make
        k=await pg.evaluate("(()=>{routes.arriveBy=new Date(Date.now()+100e3);routes.late=false;drawRoutes(true);return $('routes').textContent})()")
        chk('K arrive-by too soon for this route says late','late: leave now' in k)
        # L: recommended label kept when your way is first
        chk('L recommended still labelled',await pg.evaluate("routes.length>1&&routes[1].rec===true&&!routes[0].rec"))
        # F: fuel stop keeps your way
        M['urls']=[]; await pg.evaluate("setFuelStop({lat:50.626,lng:-3.406,name:'Esso 140.9p'})"); await pg.wait_for_timeout(1200)
        v=vurls(); st=await pg.evaluate("({mine:!!routes[0].mine,fp:fuelPending,stop:!!fuelStop})")
        chk('F fuel stop with via points keeps your way',st['mine'] and st['fp'] is None and st['stop'] and v and 'stopDuration=600' in v[-1],st)
        # G: plan changes while the fuel request is out: fuelPending not left stuck
        M['drt']=1.5; await pg.evaluate("()=>{setFuelStop(null);}"); await pg.wait_for_timeout(200); await lp(pg,50.627,-3.404,200); await pg.wait_for_timeout(5000); M['drt']=0
        chk('G fuel change overtaken by a via edit: not stuck',await pg.evaluate("fuelPending===null&&routes.length>0&&!!routes[0].mine"))
        # H: saved plan keeps the via points
        r=await pg.evaluate("(()=>{savePlan();const p=JSON.parse(JSON.stringify(S.plan));planVia=[];useSavedPlan(p);return [p.via.length,document.querySelector('.rt').textContent.slice(0,40)]})()")
        chk('H saved plan restores your way with its points',r[0]>=1 and r[1].startswith('YOUR WAY · VIA'),r)
        chk('H restored plan is a new trip: a via edit asks for the load',await pg.evaluate("(()=>{const ok=loadOk&&loadOk.to===toSel;return !ok})()"))
        # J: import fallback checks the free allowance before the second request
        M['imp400']=True; M['imports']=0
        n=await pg.evaluate("(async()=>{const u=usageNow();u.c.truck=usageLimit('truck')-1;const a=await carViolations([[50.6195,-3.4137],[50.629,-3.4]]);return a.length})()")
        await pg.wait_for_timeout(200)
        chk('J import 400 at the free limit: no second request',M['imports']==1,M['imports'])
        chk('errors',not errs,errs); await ctx.close(); await b.close()
asyncio.run(main())
