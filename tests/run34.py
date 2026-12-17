import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
# Follow-up ChatGPT review of PR #23 (442b14e): three remaining P1 edge cases.
# P1-1 endpoint exceptions vs local closure checks; P1-2 marked closures never dropped; P1-3 pending closures.
exec(open('run33.py').read().split("async def main")[0])
def line(a,b): return dens(a,b,40)+[b]
def jroute(pts):
    j,_=mkroute(pts); return j
def jraw(pts):
    j,_=mkroute(pts[:2]); sec=j['routes'][0]['sections'][0]; sec['polyline']=enc(pts)
    sec['actions']=[{"action":"depart","instruction":"Go.","offset":0},{"action":"arrive","instruction":"Arrive.","offset":len(pts)-1}]
    sec['spans']=[{"offset":0,"speedLimit":26.8,"names":[{"value":"A30"}]}]; sec.pop('incidents',None); return j
def off(p,dn,de): return (p[0]+dn/111320, p[1]+de/(111320*math.cos(math.radians(p[0]))))
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        # ---------- P1-1: lorry inside a marked closure; destination / fuel stop inside one
        MODE.update(fn=None,delay=0,tfn=None); ctx,pg,errs=await mk(b); await drive_to_close(pg,3000)
        Q=tuple(await ev(pg,"N.last")); Qc=off(Q,45,0)   # closure box (half-size 60 m) with the lorry 15 m inside its south edge
        await ev(pg,"([a,b])=>{const k=boxAt([a,b],60);k.why='closed';N.closures=[k];N.avRev++}",list(Qc))
        # a: lorry inside a marked closure: no route is accepted (not even one along the closed stretch)
        MODE['fn']=lambda u,o:{'json':jroute([o,off(o,400,0),DEST])}
        await ev(pg,"()=>{N.lastReroute=0;return reroute(withCourse(),'closed')}"); await pg.wait_for_timeout(500); s=await st(pg)
        msg=await ev(pg,"$('aS').textContent")
        chk('1a inside a closure: route along it refused, told to follow diversion signs',s['s'] and 'inside a road you marked closed' in msg and 'follow road signs' in s['ins'],(msg,s['ins']))
        # b: even a short way out is not trusted while the lorry is inside
        MODE['fn']=lambda u,o:{'json':jroute([o,off(o,-400,0),DEST])}
        await ev(pg,"()=>{N.lastReroute=0;return reroute(withCourse(),'closed')}"); await pg.wait_for_timeout(500); s=await st(pg)
        chk('1b inside a closure: short way out still held',s['s'] and 'Reroute refused' in s['feed'],s['deg'])
        # b2: origin inside, HERE snaps the first route point outside the box: still held
        MODE['fn']=lambda u,o:{'json':jraw([off(o,-60,0),off(o,-400,0),DEST])}
        await ev(pg,"()=>{N.lastReroute=0;return reroute(withCourse(),'closed')}"); await pg.wait_for_timeout(500); s=await st(pg)
        chk('1b2 origin inside, first point snapped outside: still held',s['s'] and 'follow road signs' in s['ins'],s['deg'])
        # b3: a fresh GPS fix outside the closure: the same route is accepted on the next retry, with no re-entry
        MODE['fn']=lambda u,o:{'json':jroute([o,off(o,-400,0),DEST])}
        await ev(pg,"N.lastReroute=Date.now()-60000"); await fix(pg,off(Q,-60,0),180); await pg.wait_for_timeout(600); s=await st(pg)
        chk('1b3 once a fix is outside, a route that stays out is accepted',not s['s'] and 'Rerouted' in s['feed'],s)
        # c: from outside, a route that goes into the closure is refused
        MODE['fn']=lambda u,o:{'json':jroute([o,off(o,-100,0),off(o,-100,30),off(Qc,0,30),off(Qc,0,600),DEST])}
        await ev(pg,"()=>{N.lastReroute=0;return reroute(withCourse(),'closed')}"); await pg.wait_for_timeout(500); s=await st(pg)
        chk('1c route into the closure from outside refused',s['s'] and 'Reroute refused' in s['feed'],s['deg'])
        # g: one long straight segment clips a corner of the closure by ~5 m, with no route point near it
        g0=tuple(await ev(pg,"N.last")); Bc=off(g0,445,-555)
        await ev(pg,"([a,b])=>{const k=boxAt([a,b],60);k.why='closed';N.closures=[k];N.avRev++}",list(Bc))
        A=off(Bc,-445,555); C=off(Bc,555,-445)   # line through (55 m N, 55 m E) of the centre: inside the NE corner
        MODE['fn']=lambda u,o:{'json':jraw([o,A,C])}
        await ev(pg,"()=>{N.lastReroute=0;return reroute(withCourse(),'closed')}"); await pg.wait_for_timeout(500); s=await st(pg)
        chk('1g segment clipping a corner between samples refused',s['s'] and 'Reroute refused' in s['feed'],s['deg'])
        MODE['fn']=lambda u,o:{'json':jraw([o,off(Bc,-445+30,555+30),off(Bc,555+30,-445+30)])}   # same line moved ~40 m clear of the corner
        await ev(pg,"()=>{N.lastReroute=0;return reroute(withCourse(),'closed')}"); await pg.wait_for_timeout(500); s=await st(pg)
        chk('1g same line clear of the corner accepted',not s['s'],s['deg'])
        # d: a route that crosses a closure HERE wasn't sent (lorry 1 m outside it is fine to send, so test geometry on its own)
        far=off(Q,-2000,-2000); await fix(pg,far,200)
        await ev(pg,"([a,b])=>{const k=boxAt([a,b],60);k.why='closed';N.closures=[k];N.avRev++}",list(off(far,-300,0)))
        MODE['fn']=lambda u,o:{'json':jroute([o,off(o,-600,0),DEST])}   # HERE ignores the avoid area
        n0=len(URLS); await ev(pg,"()=>{N.lastReroute=0;return reroute(withCourse(),'closed')}"); await pg.wait_for_timeout(500); s=await st(pg)
        chk('1d valid avoid request, but returned route crosses the closure: refused',has_avoid(URLS[n0]) and s['s'] and 'Reroute refused' in s['feed'],s)
        # e: destination inside a marked closure -> hold with a clear message
        MODE['fn']=lambda u,o:{'json':jroute([o,SOUTH,DEST])}
        await ev(pg,"()=>{const k=boxAt([N.to.lat,N.to.lng],60);k.why='closed';N.closures=[k];N.avRev++}")
        await ev(pg,"()=>{N.lastReroute=0;return reroute(withCourse(),'closed')}"); await pg.wait_for_timeout(500); s=await st(pg)
        msg=await ev(pg,"$('aS').textContent")
        chk('1e destination inside a closure: guidance held, says why',s['s'] and 'destination is inside a road you marked closed' in msg and 'follow road signs' in s['ins'],(msg,s['ins']))
        # f: pending fuel stop inside a marked closure -> hold, fuel stop not dropped
        await ev(pg,"()=>{N.stop={lat:50.79,lng:-3.2,done:false,name:'Esso 140.9p'};const k=boxAt([50.79,-3.2],60);k.why='closed';N.closures=[k];N.avRev++}")
        await ev(pg,"()=>{N.lastReroute=0;return reroute(withCourse(),'closed')}"); await pg.wait_for_timeout(500); s=await st(pg)
        msg=await ev(pg,"$('aS').textContent"); kept=await ev(pg,"!!N.stop&&!N.stop.done")
        chk('1f fuel stop inside a closure: guidance held, stop kept',s['s'] and 'fuel stop is inside' in msg and kept,(msg,kept))
        chk('P1-1 errors',not errs,errs); await ctx.close()
        # ---------- P1-2: more than 16 marked closures, plus inferred ones: none dropped, all checked
        MODE.update(fn=None); ctx,pg,errs=await mk(b); await drive_to_close(pg,3000)
        await ev(pg,"()=>{N.closures=[];N.skips=[];for(let i=0;i<18;i++)addAvoid([50.60-i*0.01,-3.80],60,'closed');for(let i=0;i<5;i++)addAvoid([50.95+i*0.01,-2.5],45,'skipped');}")
        cnt=await ev(pg,"[N.closures.length,N.skips.length]")
        chk('2 18 distinct closures all kept (skips capped at 4)',cnt==[18,4],cnt)
        oldest=(50.60,-3.80)
        MODE['fn']=lambda u,o:{'json':jroute([o,off(oldest,0,-300),off(oldest,0,300),DEST])}   # through the OLDEST closure
        n0=len(URLS); await ev(pg,"()=>{N.lastReroute=0;return reroute(withCourse(),'closed')}"); await pg.wait_for_timeout(500); s=await st(pg)
        nb=len(boxes(URLS[n0]))
        chk('2 request capped at 16 closures + 4 inferred',nb==20,nb)
        chk('2 oldest closure still refuses a route through it',s['s'] and 'Reroute refused' in s['feed'],s)
        ov=await ev(pg,"(()=>{const n=N.closures.length;addAvoid([50.6003,-3.8003],60,'closed');return [n,N.closures.length]})()")
        chk('2 overlapping closure merged, not added or dropped',ov[0]==ov[1]==18,ov)
        chk('P1-2 errors',not errs,errs); await ctx.close()
        # ---------- P1-3: closure too close to box while a reroute is in flight
        MODE.update(fn=None,delay=0); ctx,pg,errs=await mk(b); await drive_to_close(pg,400)
        MODE['delay']=1.2; n0=len(URLS)
        await ev(pg,"()=>{N.lastReroute=0;reroute(withCourse());}"); await pg.wait_for_timeout(300)
        rev0=await ev(pg,"N.avRev")
        await ev(pg,"()=>{window._aa=addAvoid;addAvoid=()=>false;markClosed();addAvoid=window._aa;}")   # nothing can be boxed -> pending
        s=await st(pg); pend=await ev(pg,"[N.pending.length,N.avRev]")
        chk('3 closure that cannot be boxed is pending and bumps the revision',pend[0]==1 and pend[1]>rev0 and s['s'],pend)
        MODE['fn']=lambda u,o:{'json':mkroute([o,CLOSE,DEST])[0]}   # HERE keeps sending the lorry through the closure
        await pg.wait_for_timeout(3500); MODE['delay']=0; s=await st(pg)
        chk('3 stale and through-closure answers never installed; guidance held',s['s'] and s['s']['reason']=='closed' and 'Road closed ahead' in s['ins'] and not any('Rerouted'==f for f in s['feed']),s)
        # pending point that can't be boxed (at the destination) stays pending, never lost
        await ev(pg,"()=>{N.pending.push([N.to.lat,N.to.lng]);N.avRev++}")
        lane=[(CLOSE[0]-0.0012*i,CLOSE[1]+0.0006*i) for i in range(1,8)]
        MODE['fn']=None
        for q in lane: await fix(pg,q,160)
        await pg.wait_for_timeout(300)
        pend=await ev(pg,"N.pending.map(p=>Math.abs(p[0]-N.to.lat)<1e-6?'dest':'close')")
        cl=await ev(pg,"N.closures.length")
        chk('3 pending closure boxed once the lorry moved away; unboxable one kept pending',pend==['dest'] and cl>=1,(pend,cl))
        await ev(pg,"()=>{N.pending=[];N.avRev++;N.lastReroute=0;return reroute(withCourse(),'closed')}"); await pg.wait_for_timeout(600); s=await st(pg)
        chk('3 recovers with a route round the boxed closure',not s['s'] and s['south'],s)
        chk('P1-3 errors',not errs,errs); await ctx.close()
        await b.close()
asyncio.run(main())
