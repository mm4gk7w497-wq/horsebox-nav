import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
import asyncio,copy
exec(open('run.py').read().split('async def main')[0])
crit=copy.deepcopy(route); crit['routes'][0]['sections'][0]['notices']=[{"title":"Violated vehicle restriction","code":"violatedVehicleRestriction","severity":"critical"}]
sa=copy.deepcopy(route); sa['routes'][0]['sections'][0]['spans']=[{"offset":0,"speedLimit":31.3,"streetAttributes":["dividedRoad"],"names":[{"value":"A30"}]},{"offset":19,"speedLimit":26.8,"names":[{"value":"Lane"}]}]
MODE={'r':'ok','urls':[]}
async def mk(b,land=False,theme=None,style='osm'):
    ctx=await b.new_context(service_workers='block',viewport={'width':844,'height':390} if land else {'width':390,'height':844},geolocation={'latitude':50.6195,'longitude':-3.4137},permissions=['geolocation'])
    pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
    async def h(r):
        u=r.request.url; MODE['urls'].append(u)
        if u.startswith('https://app.test/'): return await r.fulfill(path=APP+'/'+(u.split('/')[-1] or 'index.html'))
        if 'leaflet-rotate' in u: return await r.fulfill(path='node_modules/leaflet-rotate/dist/leaflet-rotate.js')
        if 'unpkg.com/leaflet' in u: return await r.fulfill(path='node_modules/leaflet/dist/'+u.split('/')[-1])
        if 'autosuggest' in u: return await r.fulfill(json=sug)
        if 'router.hereapi.com' in u:
            if 'transportMode=car' in u: return await r.fulfill(json=car)
            if MODE['r']=='fail': return await r.fulfill(status=500,body='x')
            if MODE['r']=='crit': return await r.fulfill(json=crit)
            if MODE['r']=='sa400' and 'streetAttributes' in u: return await r.fulfill(status=400,body='{}')
            if MODE['r']=='sa': return await r.fulfill(json=sa)
            return await r.fulfill(json=route)
        if 'maps.hereapi.com' in u: return await r.fulfill(path=''+APP+'/icon-180.png')
        return await r.fulfill(status=204,body='')
    await pg.route('**/*',h)
    pr="{theme:'%s'}"%theme if theme else "{}"
    await pg.add_init_script("if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('hbnav.v1',JSON.stringify({apiKey:'k',mapStyle:'%s',prefs:%s,truck:{h:3.2,w:2.55,l:8.2,axles:2,gross:12000,empty:7600,horseKg:550}}))}"%(style,pr))
    await pg.goto('https://app.test/index.html'); await pg.wait_for_timeout(500)
    return ctx,pg,errs
async def plan(pg):
    await pg.fill('#toIn','Bicton'); await pg.wait_for_selector('#toSug button'); await pg.click('#toSug button')
    await pg.click('#routeBtn'); await pg.click('#lsOk'); await pg.wait_for_selector('.rt'); await pg.wait_for_timeout(300)
def chk(name,ok,extra=''): print(('PASS ' if ok else 'FAIL ')+name,extra)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        # 1 journey change
        ctx,pg,errs=await mk(b); MODE['r']='ok'
        await plan(pg); chk('1 start visible',await pg.is_visible('#startBtn'))
        await pg.click('#swapBtn'); await pg.wait_for_timeout(200)
        chk('1 swap cancels route',not await pg.is_visible('#startBtn') and await pg.locator('.rt').count()==0, await pg.inner_text('#planErr'))
        await pg.click('#swapBtn'); await plan(pg)
        await pg.evaluate("()=>{S.prefs.rmode='fast';setRMode('smooth')}"); await pg.wait_for_timeout(100); chk('1 route mode cancels',await pg.locator('.rt').count()==0)
        await plan(pg); await pg.click('#timeBtn'); await pg.fill('#depIn','2026-12-05T07:30'); await pg.dispatch_event('#depIn','change'); chk('1 time cancels',await pg.locator('.rt').count()==0)
        await pg.click('#timeNow')
        # 3 age
        await plan(pg)
        msg=await pg.evaluate("()=>{const r=routes[selIdx];r.calcAt=Date.now()-37*3600e3;return canDrive(r)}")
        chk('3 old route rejected','36 hours' in (msg or ''),msg)
        at=await pg.evaluate("()=>{const r=routes[selIdx];r.calcAt=Date.now()-1000;savePlan();return S.plan.at===r.calcAt}")
        chk('3 saved plan uses calc time',at)
        # 2 suspended guidance
        await pg.evaluate("()=>{routes[selIdx].calcAt=Date.now()}"); await pg.click('#simBtn'); await pg.wait_for_timeout(800)
        MODE['r']='fail'
        await pg.evaluate("()=>{N.lastReroute=0;return reroute([50.63,-3.42])}"); await pg.wait_for_timeout(300)
        st=await pg.evaluate("()=>({s:N.suspended,ins:$('nIns').textContent,d:$('nDist').textContent})")
        chk('2 suspended after failed reroute',st['s'] is not None and 'follow road signs' in st['ins'],st)
        MODE['r']='ok'
        await pg.evaluate("()=>{N.lastReroute=0;return reroute([50.63,-3.42])}"); await pg.wait_for_timeout(300)
        st=await pg.evaluate("()=>({s:N.suspended,d:$('nDist').textContent})")
        chk('2 resumes after good reroute',st['s'] is None and st['d']!='Off route',st)
        await pg.evaluate("()=>{N.suspended={reason:'off'};N.backCount=0}")
        await pg.wait_for_timeout(5000)
        chk('2 sim back on route resumes',await pg.evaluate("()=>!N||N.suspended===null"))
        await pg.click('#endBtn'); await pg.wait_for_timeout(300)
        # 5 speed limits
        v=await pg.evaluate("""()=>{N={profile:profileNow()};const E=[50.6,-3.4],SC=[56.0,-3.9];
          const o={sgl70:vehicleLimit(70,{},E),dual70:vehicleLimit(70,{streetAttributes:['dividedRoad']},E),mway70:vehicleLimit(70,{streetAttributes:['motorway']},E),
            sgl60:vehicleLimit(60,{},E),sglAttr60:vehicleLimit(60,{streetAttributes:['x']},E),l30:vehicleLimit(30,{},E),
            scSgl:vehicleLimit(60,{streetAttributes:['x']},SC),scDual:vehicleLimit(70,{streetAttributes:['dividedRoad']},SC),scMway:vehicleLimit(70,{streetAttributes:['motorway']},SC),
            carlisle:inScotland([54.89,-2.93]),gretna:inScotland([55.0,-3.07]),berwick:inScotland([55.77,-2.0]),edin:inScotland([55.95,-3.19])};
          N.profile=Object.assign({},N.profile,{gross:7000});o.light=vehicleLimit(70,{},E);N=null;return o}""")
        exp={'sgl70':60,'dual70':60,'mway70':60,'sgl60':50,'sglAttr60':50,'l30':30,'scSgl':40,'scDual':50,'scMway':60,'carlisle':False,'gretna':True,'berwick':False,'edin':True,'light':60}
        chk('5 vehicle limits',all(v[k]==exp[k] for k in exp),{k:v[k] for k in exp if v[k]!=exp[k]})
        MODE['urls']=[]; MODE['r']='sa400'; await pg.evaluate('clearPlan()'); await plan(pg)
        rq=[u for u in MODE['urls'] if 'router.hereapi.com' in u and 'transportMode=truck' in u]
        chk('5 streetAttributes tier falls back on 400',any('streetAttributes' in u for u in rq) and any('streetAttributes' not in u for u in rq),len(rq))
        MODE['r']='sa'; await pg.evaluate('clearPlan()'); await plan(pg); await pg.click('#simBtn'); await pg.wait_for_timeout(1200)
        lbl=await pg.inner_text('#spdLbl'); print('   sign:',await pg.inner_text('#spdSign'),'|',lbl)
        chk('8 limiter label + speedCap','limiter 56' in lbl and any('vehicle[speedCap]=25' in u or 'vehicle%5BspeedCap%5D=25' in u for u in MODE['urls']))
        await pg.screenshot(path='v3_speed.png'); await pg.click('#endBtn'); await pg.wait_for_timeout(200)
        chk('1-5 errors',not errs,errs); await ctx.close()
        # 4 competitions critical
        ctx,pg,errs=await mk(b); MODE['r']='crit'
        await pg.click('.tabs button[data-v=shows]'); await pg.click('#newCompBtn'); await pg.select_option('#cVenue','new')
        await pg.fill('#cVenueIn','Bicton'); await pg.wait_for_selector('#cVenueSug button'); await pg.click('#cVenueSug button')
        await pg.fill('#cDate','2026-12-05'); await pg.fill('#cTime','10:30'); await pg.click('#calcBtn'); await pg.click('#lsOk'); await pg.wait_for_timeout(800)
        e=await pg.inner_text('#compErr'); chk('4 critical outbound refused','restriction' in e and not await pg.is_visible('#saveComp'),e)
        chk('4 errors',not errs,errs); await ctx.close()
        # 6 day/night
        ctx,pg,errs=await mk(b,theme='day',style='here')
        d=await pg.evaluate("()=>({day:document.documentElement.classList.contains('day'),bg:getComputedStyle(document.body).backgroundColor})")
        tiles=[u for u in MODE['urls'] if 'maps.hereapi.com/v3/base' in u]
        chk('6 day theme',d['day'] and tiles and 'explore.day' in tiles[-1],d)
        await pg.screenshot(path='v3_day_plan.png')
        MODE['urls']=[]
        await pg.click('.tabs button[data-v=truck]'); await pg.click('#themeSeg button[data-t=night]'); await pg.wait_for_timeout(400); print('   dbg',await pg.evaluate("[S.prefs.theme,isDay(),themeNow,document.documentElement.className,pmap._hbTiles._url.slice(0,90)]"))
        tiles=[u for u in MODE['urls'] if 'maps.hereapi.com/v3/base' in u]
        chk('6 night switch',not await pg.evaluate("document.documentElement.classList.contains('day')") and 'explore.night' in await pg.evaluate('pmap._hbTiles._url'))
        sun=await pg.evaluate("()=>[sunElev(Date.parse('2026-06-21T12:10:00Z'),50.62,-3.41),sunElev(Date.parse('2026-06-21T00:10:00Z'),50.62,-3.41),sunElev(Date.parse('2026-12-21T12:10:00Z'),50.62,-3.41),sunElev(Date.parse('2026-12-21T16:30:00Z'),50.62,-3.41)]")
        chk('6 solar elevation',58<sun[0]<64 and sun[1]<-10 and 13<sun[2]<18 and sun[3]<-3,[round(x,1) for x in sun])
        # 7 horses
        await pg.click('#themeSeg button[data-t=day]')
        for n,k in [('Luna','520'),('Rocco','610')]:
            await pg.fill('#hName',n); await pg.fill('#hKg',k); await pg.click('#hAdd'); await pg.wait_for_timeout(100)
        chk('7 horses listed','Luna' in await pg.inner_text('#horseList') and 'Rocco' in await pg.inner_text('#horseList'))
        await pg.screenshot(path='v3_day_truck.png',full_page=True)
        await pg.click('.tabs button[data-v=plan]'); await pg.click('#truckLine'); await pg.wait_for_timeout(200)
        await pg.click('#lsPick button[data-hid]>>nth=1'); await pg.wait_for_timeout(100)
        w1=await pg.input_value('#lsWeight'); await pg.click('#lsPick button>>nth=0'); w2=await pg.input_value('#lsWeight')
        chk('7 weight from named horses',w1=='8210' and w2=='8730',(w1,w2))
        await pg.screenshot(path='v3_day_sheet.png'); await pg.click('#lsOk'); await pg.wait_for_timeout(200)
        tl=await pg.inner_text('#truckLine'); chk('7 truck line names','Luna & Rocco' in tl or 'Rocco & Luna' in tl,tl)
        await pg.click('#lsEmpty') if await pg.is_visible('#lsEmpty') else None
        await pg.evaluate("clearPlan()"); chk('7 reset clears aboard',await pg.evaluate("S.truck.aboard.length===0&&S.truck.horses===0"))
        chk('6/7 errors',not errs,errs); await ctx.close()
        # landscape trip card + night
        ctx,pg,errs=await mk(b,land=True)
        await pg.evaluate("()=>{S.horses=[{id:'a',name:'Luna',kg:520},{id:'b',name:'Rocco',kg:610}];save();renderTrip()}")
        await pg.click('#tripPick button>>nth=0'); await pg.fill('#tripLoad','300'); await pg.dispatch_event('#tripLoad','input')
        tw=await pg.inner_text('#tripW'); chk('7 landscape picker',('8.42' in tw) and 'Luna' in await pg.inner_text('#tripState'),tw)
        await pg.screenshot(path='v3_land_night.png')
        await pg.evaluate("()=>{S.prefs.theme='day';themeNow=null;applyTheme(false)}"); await pg.wait_for_timeout(300); await pg.screenshot(path='v3_land_day.png')
        chk('land errors',not errs,errs); await ctx.close()
        await b.close()
asyncio.run(main())
