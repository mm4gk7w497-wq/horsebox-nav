import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
import asyncio,copy
exec(open('run17.py').read().split('\nasync def main')[0])
slowr=copy.deepcopy(route); slowr['routes'][0]['sections'][0]['summary']['duration']=2000
VIA={'m':'ok'}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx,pg,errs=await mk(b)
        async def h(r):
            u=r.request.url; MODE['urls'].append(u)
            if 'transportMode=truck' in u and 'via=' in u:
                return await r.fulfill(json={'ok':route,'crit':crit,'slow':slowr}[VIA['m']])
            return await r.fallback()
        await pg.route('**/router.hereapi.com/**',h)
        await plan(pg)
        chk('remember button',await pg.is_visible('#remBtn') and (await pg.inner_text('#remBtn')).strip()=='Save route',await pg.inner_text('#remBtn'))
        await pg.click('#remBtn'); await pg.wait_for_timeout(200)
        v=await pg.evaluate("S.venues.map(v=>({n:v.name,r:v.route}))"); print('  ',v)
        chk('venue + route saved',len(v)==1 and len(v[0]['r']['via'])>=1)
        chk('card says usual','YOUR USUAL ROUTE' in await pg.inner_text('.rt.sel'))
        await pg.evaluate('clearPlan()'); MODE['urls']=[]; await plan(pg)
        vu=[u for u in MODE['urls'] if 'via=' in u]
        chk('next plan asks via + passThrough',vu and 'passThrough%3Dtrue' in vu[0] or (vu and 'passThrough=true' in vu[0]))
        chk('usual selected first','YOUR USUAL ROUTE' in await pg.inner_text('.rt.sel'))
        VIA['m']='crit'; await pg.evaluate('clearPlan()'); await plan(pg)
        t=await pg.inner_text('#routes'); chk('restricted usual -> best shown','restriction for your lorry' in t and 'YOUR USUAL ROUTE' not in await pg.inner_text('.rt.sel'),t[:160])
        await pg.screenshot(path='v5_usual_bad.png',full_page=True)
        VIA['m']='slow'; await pg.evaluate('clearPlan()'); await plan(pg)
        t=await pg.inner_text('#routes'); chk('slow usual -> best shown','min slower' in t,t[:120])
        VIA['m']='ok'; await pg.evaluate('clearPlan()')
        await pg.evaluate("()=>{fromSel={name:'Far',lat:50.9,lng:-3.9};$('fromIn').value='Far'}")
        await plan(pg); t=await pg.inner_text('#routes'); chk('different start skips usual','different place' in t)
        await pg.evaluate("()=>{fromSel=null;$('fromIn').value=''}"); await pg.evaluate('clearPlan()'); await plan(pg)
        await pg.click('#remBtn'); await pg.wait_for_timeout(200)
        chk('forget',await pg.evaluate("!S.venues[0].route"))
        # comp uses usual
        await pg.evaluate("()=>{const r=routes[selIdx];S.venues[0].route={via:viaFrom(r),from:routes.from,savedAt:Date.now()};S.home={lat:50.6195,lng:-3.4137};save()}")
        MODE['urls']=[]
        await pg.click('.tabs button[data-v=shows]'); await pg.click('#newCompBtn'); await pg.select_option('#cVenue',index=0)
        await pg.fill('#cDate','2026-12-05'); await pg.fill('#cTime','10:30'); await pg.click('#calcBtn'); await pg.click('#lsOk'); await pg.wait_for_selector('.leave')
        chk('comp uses usual route',any('via=' in u for u in MODE['urls']))
        chk('errors',not errs,errs); await ctx.close()
        ctx,pg,errs=await mk(b,land=True); await plan(pg) if False else None
        await pg.fill('#toIn','Bicton'); await pg.wait_for_selector('#toSug button'); await pg.click('#toSug button'); await pg.click('#routeBtn'); await pg.wait_for_selector('#sbSave')
        chk('landscape shows one save button',await pg.is_visible('#sbSave') and not await pg.is_visible('#remBtn'))
        await pg.click('#sbSave'); await pg.wait_for_timeout(200)
        chk('landscape save route',await pg.evaluate("S.venues.length===1&&!!S.venues[0].route") and 'Forget' in await pg.inner_text('#sbSave'))
        await pg.screenshot(path='v5_land.png'); chk('land errors',not errs,errs); await ctx.close()
        await b.close()
asyncio.run(main())
