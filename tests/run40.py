import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
# ChatGPT review of PR #26: the difficultTurns fallback during a drive keeps closure areas, the
# direction of travel and every truck detail; a permanent 400 holds guidance ("follow road signs").
_s32=open('run32.py').read().split("if __name__")[0].replace("prefs:{}","prefs:{turns:true}")
exec(_s32)
exec('\n'.join(l for l in open('run33.py').read().split("async def main")[0].split('\n') if not l.startswith('exec(')))
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        MODE.update(fn=None,delay=0,tfn=None); ctx,pg,errs=await mk(b); await drive_to_close(pg,400)
        chk('0 drive planned with difficultTurns on',await ev(pg,"N.profile.turns===true"))
        MODE['fn']=lambda u,o:{'status':400,'json':{"title":"Invalid value for avoid[features]"}} if 'difficultTurns' in unq(u) else None
        await ev(pg,"()=>{addAvoid(ptAlong(N.r,N.along+200),60,'closed');N.gpsHd=240;N.gpsHdAt=Date.now()}")
        n0=len(URLS); await ev(pg,"()=>{N.lastReroute=0;return reroute(withCourse(),'closed')}"); await pg.wait_for_timeout(700); s=await st(pg)
        ok=[unq(u) for u in URLS[n0:] if 'difficultTurns' not in unq(u)]
        chk('1 reroute retried without difficultTurns only',ok and ';course=240' in ok[-1] and 'avoid[areas]' in ok[-1] and 'avoid[features]=uTurns' in ok[-1] and 'vehicle[height]=320' in ok[-1] and 'vehicle[currentWeight]' in ok[-1],ok[-1][:200] if ok else None)
        chk('1 new route round the closure, guidance on',s['south'] and not s['s'],s)
        n1=len(URLS); await ev(pg,"()=>{N.lastReroute=0;return reroute(withCourse(),'closed')}"); await pg.wait_for_timeout(500)
        chk('2 next reroute: not sent again',URLS[n1:] and 'difficultTurns' not in unq(URLS[n1]))
        MODE['fn']=lambda u,o:{'status':400,'json':{"title":"Malformed request"}}
        n3=len(URLS); await ev(pg,"()=>{N.lastReroute=0;return reroute(withCourse(),'closed')}"); await pg.wait_for_timeout(500); s=await st(pg)
        wait=await ev(pg,"Date.now()-N.lastReroute")
        chk('3 permanent 400 while driving: guidance held, follow road signs, normal back-off',s['s'] and 'follow road signs' in s['ins'] and 'Reroute failed' in s['feed'] and wait<3000,(s['deg'],wait))
        chk('3 generic 400: bounded number of requests',0<len(URLS)-n3<=16,len(URLS)-n3)
        await ctx.close()
        # course-only rejection: the preference is kept and nothing is concluded about difficultTurns
        MODE.update(fn=None,delay=0,tfn=None); ctx,pg,errs2=await mk(b); await drive_to_close(pg,400)
        MODE['fn']=lambda u,o:{'status':400,'json':{"title":"Invalid course"}} if ';course=' in unq(u) else None
        await ev(pg,"()=>{addAvoid(ptAlong(N.r,N.along+200),60,'closed');N.gpsHd=240;N.gpsHdAt=Date.now()}")
        n4=len(URLS); await ev(pg,"()=>{N.lastReroute=0;return reroute(withCourse(),'closed')}"); await pg.wait_for_timeout(700); s=await st(pg)
        okk=[unq(u) for u in URLS[n4:] if ';course=' not in unq(u)]
        chk('4 course refused: retried without course, difficultTurns kept',okk and 'difficultTurns' in okk[0] and await ev(pg,"dtRefused===false"),okk[:1])
        chk('4 new route, guidance on',s['south'] and not s['s'],s)
        n5=len(URLS); await ev(pg,"()=>{N.lastReroute=0;return reroute(withCourse(),'closed')}"); await pg.wait_for_timeout(500)
        chk('4 next reroute still asks for difficultTurns',any('difficultTurns' in unq(u) for u in URLS[n5:]))
        errs+=errs2
        chk('errors',not errs,errs); await ctx.close(); await b.close()
asyncio.run(main())
