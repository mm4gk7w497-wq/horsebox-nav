import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
# Real case from the 13 Dec 2026 road test: Chard -> Exeter on the A30, with the A30 closed by the police
# at Sandy's Lane / Stockland Hill. HERE did not know about the closure.
# Checks: "Road closed" button avoids the road ahead; rerouting carries the heading; ignoring the route
# twice stops the app sending the driver back; reroutes back off; one alert per incident.
import asyncio, json, math, re, urllib.parse
exec(open('run.py').read().split('route={')[0])  # polyline encoder (enc) and imports
START=(50.87366,-2.96006); CLOSE=(50.85864,-3.11603); SOUTH=(50.80,-3.10); DEST=(50.76315,-3.39882)
def dens(a,b,step=150):
    d=math.hypot((a[0]-b[0])*111320,(a[1]-b[1])*111320*math.cos(math.radians(a[0])))
    n=max(1,int(d/step)); return [(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n)]
def mkroute(pts,inc_at=None):
    line=[]
    for i in range(len(pts)-1): line+=dens(pts[i],pts[i+1])
    line.append(pts[-1]); n=len(line)-1
    spans=[{"offset":0,"speedLimit":26.8,"names":[{"value":"A30"}]}]
    sec={"polyline":enc(line),"summary":{"duration":2500,"length":44000},
         "actions":[{"action":"depart","instruction":"Head south-west on A30.","offset":0},{"action":"arrive","instruction":"Arrive at Saundercroft Road.","offset":n}],
         "notices":[]}
    if inc_at is not None:
        k=min(range(len(line)),key=lambda i:(line[i][0]-inc_at[0])**2+(line[i][1]-inc_at[1])**2)
        if k>0:
            spans.append({"offset":k,"speedLimit":26.8,"names":[{"value":"A30"}],"incidents":[0]})
            sec["incidents"]=[{"incidentDetails":{"id":"rw-a30","type":"construction","description":{"value":"roadworks"},"criticality":"minor"}}]
    sec["spans"]=spans
    return {"routes":[{"sections":[sec]}]},line
MAIN,MAINLINE=mkroute([START,CLOSE,DEST],CLOSE)
sug={"items":[{"title":"Saundercroft Road, Exeter","address":{"label":"EX5 2PF"},"position":{"lat":DEST[0],"lng":DEST[1]}}]}
URLS=[]; MODE={'fn':None,'delay':0,'tfn':None}
def origin_of(u):
    q=urllib.parse.parse_qs(urllib.parse.urlparse(u).query); o=q['origin'][0].split(';')[0].split(',')
    return (float(o[0]),float(o[1]))
def has_avoid(u): return 'avoid[areas]' in urllib.parse.unquote(u)
def boxes(u):
    m=re.search(r'avoid\[areas\]=([^&]+)',urllib.parse.unquote(u)); out=[]
    if m:
        for b in m.group(1).split('|'):
            w,s,e,n=[float(x) for x in b.replace('bbox:','').split(',')]; out.append((w,s,e,n))
    return out
def inside(p,b): return b[1]<=p[0]<=b[3] and b[0]<=p[1]<=b[2]
async def mk(b):
    ctx=await b.new_context(service_workers='block',viewport={'width':390,'height':844},geolocation={'latitude':START[0],'longitude':START[1]},permissions=['geolocation'])
    pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
    async def h(r):
        u=r.request.url
        if u.startswith('https://app.test/'): return await r.fulfill(path=APP+'/'+(u.split('/')[-1] or 'index.html'))
        if 'leaflet-rotate' in u: return await r.fulfill(path='node_modules/leaflet-rotate/dist/leaflet-rotate.js')
        if 'unpkg.com/leaflet' in u: return await r.fulfill(path='node_modules/leaflet/dist/'+u.split('/')[-1])
        if 'autosuggest' in u: return await r.fulfill(json=sug)
        if 'data.traffic.hereapi.com' in u: return await r.fulfill(json=MODE['tfn']() if MODE['tfn'] else {"results":[]})
        if 'router.hereapi.com' in u:
            if 'transportMode=car' in u: return await r.fulfill(json={"routes":[{"sections":[{"summary":{"duration":2000,"length":43000}}]}]})
            URLS.append(u); o=origin_of(u)
            if MODE['delay']: await asyncio.sleep(MODE['delay'])
            if MODE['fn']:
                x=MODE['fn'](u,o)
                if x is not None: return await r.fulfill(**x)
            if abs(o[0]-START[0])<1e-4 and abs(o[1]-START[1])<1e-4: return await r.fulfill(json=MAIN)
            # HERE answers from where the lorry is: back to the A30, unless that road is avoided
            j,_=mkroute([o,SOUTH,DEST]) if has_avoid(u) else mkroute([o,CLOSE,DEST],CLOSE)
            return await r.fulfill(json=j)
        if 'maps.hereapi.com' in u: return await r.fulfill(path=APP+'/icon-180.png')
        return await r.fulfill(status=204,body='')
    await pg.route('**/*',h)
    await pg.add_init_script("if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('hbnav.v1',JSON.stringify({apiKey:'k',mapStyle:'osm',prefs:{},truck:{h:3.2,w:2.5,l:9,axles:2,gross:12000,empty:7600,horseKg:550}}))}")
    await pg.goto('https://app.test/index.html'); await pg.wait_for_timeout(500)
    await pg.fill('#toIn','Saundercroft'); await pg.wait_for_selector('#toSug button'); await pg.click('#toSug button')
    await pg.click('#routeBtn'); await pg.click('#lsOk'); await pg.wait_for_selector('.rt'); await pg.wait_for_timeout(300)
    await pg.click('#startBtn'); await pg.wait_for_timeout(500)
    return ctx,pg,errs
def brg(a,b):
    y=math.sin(math.radians(b[1]-a[1]))*math.cos(math.radians(b[0])); x=math.cos(math.radians(a[0]))*math.sin(math.radians(b[0]))-math.sin(math.radians(a[0]))*math.cos(math.radians(b[0]))*math.cos(math.radians(b[1]-a[1]))
    return (math.degrees(math.atan2(y,x))+360)%360
async def fix(pg,p,h,spd=15):
    await pg.evaluate("([a,b,h,s])=>onPos({coords:{latitude:a,longitude:b,accuracy:5,speed:s,heading:h},timestamp:Date.now()})",[p[0],p[1],h,spd]); await pg.wait_for_timeout(40)
async def drive_to_close(pg,before_m):
    k=min(range(len(MAINLINE)),key=lambda i:(MAINLINE[i][0]-CLOSE[0])**2+(MAINLINE[i][1]-CLOSE[1])**2)
    stop=max(1,k-max(1,int(before_m/150)))
    for i in range(1,stop+1): await fix(pg,MAINLINE[i],brg(MAINLINE[i-1],MAINLINE[i]))
    return MAINLINE[stop]
def chk(name,ok,extra=''): print(('PASS ' if ok else 'FAIL ')+name,extra)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        # A. "Road closed" button at the closure
        ctx,pg,errs=await mk(b); chk('A drive started',await pg.evaluate("!!N&&!N.sim"))
        chk('A closed button visible',await pg.is_visible('#closedBtn'))
        here=await drive_to_close(pg,300); await pg.wait_for_timeout(200)
        feed=await pg.evaluate("S.feed.map(f=>f.t)"); btn=await pg.inner_text('#aBtns')
        chk('C roadworks announced once with Avoid button',feed.count('Roadworks')==1 and 'Avoid' in btn,(feed,btn))
        n0=len(URLS); await pg.click('#closedBtn'); await pg.wait_for_timeout(700)
        u=URLS[-1] if len(URLS)>n0 else ''
        bx=boxes(u); after=[q for q in MAINLINE if 0<= (CLOSE[0]-q[0])*111320 <=400 or q==CLOSE]
        chk('A reroute avoids an area',len(URLS)>n0 and len(bx)>=1,u[:160])
        chk('A avoided area covers the closed road',any(inside(CLOSE,x) or any(inside(q,x) for q in MAINLINE if abs(q[1]-CLOSE[1])<0.004) for x in bx),bx)
        chk('A avoided area does not cover the lorry',not any(inside(here,x) for x in bx))
        chk('A origin carries heading',';course=' in urllib.parse.unquote(u),urllib.parse.unquote(u)[:120])
        st=await pg.evaluate("({south:N.r.coords.some(c=>Math.abs(c[0]-50.80)<0.002&&Math.abs(c[1]+3.10)<0.002),feed:S.feed.map(f=>f.t),avoid:N.closures.map(x=>x.why)})")
        chk('A new route goes round',st['south'] and 'Road closed (you marked it)' in st['feed'] and 'Rerouted' in st['feed'],st)
        await pg.screenshot(path='v32_closed.png')
        chk('A errors',not errs,errs); await ctx.close()
        # B. driver turns left at the closure and keeps ignoring the route (the 15:09-15:12 loop)
        ctx,pg,errs=await mk(b)
        here=await drive_to_close(pg,150)
        lane=[(CLOSE[0]-0.0012*i,CLOSE[1]+0.0006*i) for i in range(1,30)]  # down Stockland Hill, off the A30
        hd=brg(lane[0],lane[1]); i=0
        async def off(n):
            nonlocal i
            for _ in range(n): await fix(pg,lane[i],hd); i+=1
            await pg.wait_for_timeout(400)
        n0=len(URLS); await off(4)
        r1=URLS[n0:]; chk('B first reroute when leaving the A30',len(r1)>=1)
        chk('B first reroute carries heading, no avoid yet',r1 and ';course=' in urllib.parse.unquote(r1[0]) and not has_avoid(r1[0]))
        await pg.evaluate("N.lastReroute=Date.now()-21000"); n1=len(URLS); await off(4)
        r2=URLS[n1:]; st=await pg.evaluate("({streak:N.devStreak,avoid:N.skips.map(x=>x.why),t:$('aT').textContent,south:N.r.coords.some(c=>Math.abs(c[0]-50.80)<0.002)})")
        chk('B second ignored reroute avoids the road turned away from',r2 and has_avoid(r2[0]) and 'skipped' in st['avoid'],st)
        chk('B says it follows your way',st['t']=='Following your way' and st['south'],st)
        # the new route goes south too; drive somewhere else again to check the back-off
        await pg.evaluate("N.lastReroute=Date.now()-25000"); n2=len(URLS)
        side=[(lane[i-1][0]+0.0001*k,lane[i-1][1]-0.0015*k) for k in range(1,8)]
        for q in side[:4]: await fix(pg,q,270)
        await pg.wait_for_timeout(300); chk('B backs off: no reroute 25 s after the last',len(URLS)==n2,len(URLS)-n2)
        await pg.evaluate("N.lastReroute=Date.now()-46000")
        for q in side[4:]: await fix(pg,q,270)
        await pg.wait_for_timeout(400); chk('B reroutes again after 45 s',len(URLS)>n2)
        feed=await pg.evaluate("S.feed.map(f=>f.t)")
        chk('C same roadworks not repeated after reroutes',feed.count('Roadworks')==1,feed)
        await pg.screenshot(path='v32_yourway.png')
        chk('B errors',not errs,errs); await ctx.close()
        await b.close()
if __name__=='__main__': asyncio.run(main())
