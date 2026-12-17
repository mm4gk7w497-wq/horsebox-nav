import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
# Adversarial cases from the ChatGPT review of PR #23 (closures, avoid areas, no-route recovery, incidents).
# Uses the Chard -> A30 closed -> Exeter harness from run32.py.
import copy
exec(open('run32.py').read().split("if __name__")[0])
def unq(u): return urllib.parse.unquote(u)
def south(o,dur=None,crit=False):
    j,_=mkroute([o,SOUTH,DEST])
    if dur: j['routes'][0]['sections'][0]['summary']['duration']=dur
    if crit: j['routes'][0]['sections'][0]['notices']=[{"title":"Violated vehicle restriction","code":"violatedVehicleRestriction","severity":"critical"}]
    return j
async def ev(pg,js,arg=None): return await pg.evaluate(js,arg) if arg is not None else await pg.evaluate(js)
async def st(pg): return await ev(pg,"({s:N.suspended,deg:N.degraded,ins:$('nIns').textContent,south:N.r.coords.some(c=>Math.abs(c[0]-50.80)<0.002&&Math.abs(c[1]+3.10)<0.002),feed:S.feed.map(f=>f.t),cl:N.closures.length,sk:N.skips.length,rr:N.rerouting})")
def inc(id,p,closed=False):
    d={"id":id,"type":"roadClosure" if closed else "construction","description":{"value":"roadworks "+id},"criticality":"major" if closed else "minor"}
    if closed: d["roadClosed"]=True
    return {"incidentDetails":d,"location":{"shape":{"links":[{"points":[{"lat":p[0],"lng":p[1]}]}]}}}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        # 1 closure marked while a reroute is on its way: guidance stops at once, the old answer is thrown away
        MODE.update(fn=None,delay=0,tfn=None)
        ctx,pg,errs=await mk(b); await drive_to_close(pg,400)
        MODE['delay']=1.2; n0=len(URLS)
        await ev(pg,"()=>{N.lastReroute=0;reroute(withCourse());}"); await pg.wait_for_timeout(300)
        await pg.click('#closedBtn'); await pg.wait_for_timeout(100); s=await st(pg)
        chk('1 marking a closure stops guidance at once',s['s'] and s['s']['reason']=='closed' and 'follow road signs' in s['ins'],s)
        await pg.wait_for_timeout(3800); MODE['delay']=0; s=await st(pg); urls=URLS[n0:]
        chk('1 stale answer discarded, new one uses the closure',len(urls)>=2 and not has_avoid(urls[0]) and has_avoid(urls[-1]) and s['south'] and not s['s'],(len(urls),s))
        chk('1 errors',not errs,errs); await ctx.close()
        # 2 HERE ignores the avoid area: route through the marked closure is refused
        ctx,pg,errs=await mk(b); await drive_to_close(pg,400)
        MODE['fn']=lambda u,o:{'json':mkroute([o,CLOSE,DEST])[0]}
        await pg.click('#closedBtn'); await pg.wait_for_timeout(800); s=await st(pg)
        chk('2 route through a marked closure refused',s['s'] and 'Reroute refused' in s['feed'] and 'follow road signs' in s['ins'],s)
        # 3 faster route through the closure is not offered; an offer made before a new closure can't be taken
        MODE['fn']=None; await ev(pg,"()=>{N.lastReroute=0;return reroute(withCourse(),'closed')}"); await pg.wait_for_timeout(500)
        s=await st(pg); chk('3 recovers with a route round the closure',s['south'] and not s['s'],s)
        here=await ev(pg,"N.r.coords[3]")
        await fix(pg,here,200)
        MODE['fn']=lambda u,o:{'json':(lambda j:(j['routes'][0]['sections'][0]['summary'].update(duration=100),j)[1])(mkroute([o,CLOSE,DEST])[0])}
        await ev(pg,"checkFaster()"); await pg.wait_for_timeout(300)
        chk('3 faster route through the closure not offered','Faster route found' not in (await st(pg))['feed'])
        MODE['fn']=lambda u,o:{'json':south(o,dur=100)}
        await ev(pg,"checkFaster()"); await pg.wait_for_timeout(300)
        offered='Faster route found' in (await st(pg))['feed']
        before=await ev(pg,"N.r.coords.length"); await ev(pg,"addAvoid([50.83,-3.30],60,'closed')")
        if offered: await pg.click('#aBtns button>>text=Switch')
        await pg.wait_for_timeout(200)
        chk('3 faster offer made before a new closure is ignored',offered and await ev(pg,"N.r.coords.length")==before and 'Switched route' not in (await st(pg))['feed'])
        chk('2/3 errors',not errs,errs); await ctx.close()
        # 4-8 no route, errors, restrictions, 400 fallbacks
        MODE.update(fn=None,delay=0); ctx,pg,errs=await mk(b); await drive_to_close(pg,400)
        await ev(pg,"()=>{addAvoid([50.84,-3.25],60,'closed');const k=boxAt([50.85,-3.20],45);k.why='skipped';N.skips=[k];N.avRev++}")
        MODE['fn']=lambda u,o:{'json':{"routes":[]}} if len(boxes(u))>=2 else None
        n0=len(URLS); await ev(pg,"()=>{N.lastReroute=0;return reroute(withCourse(),'closed')}"); await pg.wait_for_timeout(600); s=await st(pg)
        nb=[len(boxes(u)) for u in URLS[n0:]]
        chk('4 no route: inferred areas dropped, marked closure kept',nb[:2]==[2,1] and s['sk']==0 and s['cl']==1 and s['south'] and not s['s'],(nb,s))
        MODE['fn']=lambda u,o:{'status':500,'body':'x'}
        await ev(pg,"()=>{N.lastReroute=0;return reroute(withCourse())}"); await pg.wait_for_timeout(400); s=await st(pg)
        wait=await ev(pg,"rerouteGap()-(Date.now()-N.lastReroute)")
        chk('5 network error: suspended, retry in about 10 s',s['s'] and 'Reroute failed' in s['feed'] and 8000<wait<=10500,(wait,s['deg']))
        MODE['fn']=None; await ev(pg,"N.lastReroute=Date.now()-rerouteGap()-1000")
        last=await ev(pg,"N.last"); await fix(pg,[last[0]-0.0003,last[1]+0.0001],170); await pg.wait_for_timeout(500); s=await st(pg)
        chk('5 recovers on the next GPS fix',not s['s'],s)
        MODE['fn']=lambda u,o:{'json':south(o,crit=True)}
        await ev(pg,"()=>{N.lastReroute=0;return reroute(withCourse(),'closed')}"); await pg.wait_for_timeout(400); s=await st(pg)
        chk('6 every route restricted: follow road signs',s['s'] and 'follow road signs' in s['ins'] and 'Reroute refused' in s['feed'],s)
        MODE['fn']=lambda u,o:{'status':400,'json':{"title":"bad"}}
        await ev(pg,"()=>{N.lastReroute=0;return reroute(withCourse(),'closed')}"); await pg.wait_for_timeout(400)
        chk('6 refused request waits the normal time',await ev(pg,"Date.now()-N.lastReroute<3000"))
        MODE['fn']=lambda u,o:{'status':400,'json':{}} if 'streetAttributes' in u else None
        n0=len(URLS); await ev(pg,"()=>{N.gpsHd=200;N.gpsHdAt=Date.now();N.lastReroute=0;return reroute(withCourse(),'closed')}"); await pg.wait_for_timeout(600)
        lat=[unq(u) for u in URLS[n0:] if 'streetAttributes' not in u]
        chk('7 400 fallback keeps avoid area, course and truck details',lat and 'avoid[areas]' in lat[0] and ';course=200' in lat[0] and 'vehicle[height]=320' in lat[0] and 'vehicle[grossWeight]=12000' in lat[0],lat[:1])
        MODE['fn']=lambda u,o:{'status':400,'json':{}} if ';course=' in unq(u) else None
        n0=len(URLS); await ev(pg,"()=>{N.gpsHd=200;N.gpsHdAt=Date.now();N.lastReroute=0;return reroute(withCourse(),'closed')}"); await pg.wait_for_timeout(800); s=await st(pg)
        u2=[unq(u) for u in URLS[n0:]]
        chk('8 course refused: retried without course, avoid area kept',u2 and ';course=' in u2[0] and ';course=' not in u2[-1] and 'avoid[areas]' in u2[-1] and not s['s'],(len(u2),s['s']))
        chk('4-8 errors',not errs,errs); await ctx.close()
        # 9-13 boxes, heading, back-off
        MODE.update(fn=None); ctx,pg,errs=await mk(b); await drive_to_close(pg,2000)
        P=await ev(pg,"(()=>{const p=ptAlong(N.r,N.along+600);addAvoid(p,60,'closed');return p})()")
        await fix(pg,P,240); n0=len(URLS); await ev(pg,"()=>{N.lastReroute=0;return reroute(withCourse(),'closed')}"); await pg.wait_for_timeout(500)
        bx=boxes(URLS[-1]) if len(URLS)>n0 else []
        chk('9 lorry inside an old closure: left out of the request, still kept',len(URLS)>n0 and not any(inside(P,x) for x in bx) and await ev(pg,"N.closures.length")==1,bx)
        r=await ev(pg,"""(()=>{const o={};o.dest=addAvoid([N.to.lat,N.to.lng],60,'closed');N.stop={lat:50.80,lng:-3.25,done:false,name:'x'};o.stop=addAvoid([50.80,-3.25],60,'closed');
          const k=boxAt([50.80,-3.25],60);k.why='closed';N.closures.push(k);o.usable=usableBoxes(N.last).includes(k);o.q=avoidQ(N.last).includes('50.79946');N.closures.pop();N.stop=null;return o})()""")
        chk('10 no area over the destination or a fuel stop',r=={'dest':False,'stop':False,'usable':False,'q':False},r)
        r=await ev(pg,"""(()=>{N.closures=[];N.skips=[];addAvoid([50.70,-3.6],60,'closed');addAvoid([50.71,-3.6],60,'closed');for(let i=0;i<7;i++)addAvoid([50.72+i*0.01,-3.6],45,'skipped');return[N.closures.length,N.skips.length]})()""")
        chk('11 marked closures kept when many areas are added',r==[2,4],r)
        r=await ev(pg,"(()=>{N.gpsHd=359.7;N.gpsHdAt=Date.now();const a=withCourse([50,-3]);N.gpsHdAt=Date.now()-9000;const b=withCourse([50,-3]);return[a,b]})()")
        chk('12 heading rounded 360 -> 0, stale heading not sent',r==[[50,-3,0],[50,-3]],r)
        r=await ev(pg,"(()=>{N.devStreak=3;return rerouteGap()})()")
        coords=await ev(pg,"N.r.coords.slice(1,18)")
        for i,q in enumerate(coords): await fix(pg,q,brg(coords[max(0,i-1)],q))
        chk('13 back-off 90 s, reset after a spell on route',r==90000 and await ev(pg,"N.devStreak")==0,(r,await ev(pg,"N.devStreak")))
        chk('9-13 errors',not errs,errs); await ctx.close()
        # 14-16 incidents
        MODE.update(fn=None,tfn=None); ctx,pg,errs=await mk(b)
        for i in range(1,11): await fix(pg,MAINLINE[i],brg(MAINLINE[i-1],MAINLINE[i]))
        a=MAINLINE[16]; c=(a[0]+0.0002,a[1]-0.0004)  # two different incidents ~35 m apart
        MODE['tfn']=lambda:{"results":[inc('x1',a),inc('x2',c)]}
        await ev(pg,"incCheck()"); await pg.wait_for_timeout(200)
        for i in range(11,13): await fix(pg,MAINLINE[i],brg(MAINLINE[i-1],MAINLINE[i]))
        f=(await st(pg))['feed']; chk('14 two nearby incidents both announced',f.count('Roadworks')==2,f)
        await ev(pg,"N.lastReroute=Date.now()"); n0=len(URLS)
        MODE['tfn']=lambda:{"results":[inc('x1',a,closed=True)]}
        await ev(pg,"incCheck()"); await pg.wait_for_timeout(200); await fix(pg,MAINLINE[13],brg(MAINLINE[12],MAINLINE[13]))
        f=(await st(pg))['feed']
        chk('15 severity upgrade announced again','Road closed' in f,f)
        chk('16 closure during cooldown waits',len(URLS)==n0)
        await ev(pg,"N.lastReroute=Date.now()-21000"); await fix(pg,MAINLINE[14],brg(MAINLINE[13],MAINLINE[14])); await pg.wait_for_timeout(500)
        chk('16 closure re-routes once the cooldown ends',len(URLS)>n0)
        chk('14-16 errors',not errs,errs); await ctx.close()
        await b.close()
asyncio.run(main())
