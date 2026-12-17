import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
# Follow-up ChatGPT review of PR #25 (ec9221c): load-estimate inputs, restored plans, failing fuel requests,
# Find during the via pause, end-of-span notices.
exec(open('run36.py').read().split("\nasync def main")[0])
async def tab(pg,v): await pg.click('.tabs button[data-v='+v+']'); await pg.wait_for_timeout(300)
async def planned(pg):
    await pick(pg); await pg.click('#routeBtn'); await pg.click('#lsOk'); await pg.wait_for_selector('.rt'); await pg.wait_for_timeout(400)
async def vplan(pg,a=50.625,b=-3.41):
    await lp(pg,a,b); chk_ok=await pg.evaluate("!!(routes[0]&&routes[0].mine)"); return chk_ok
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        M.update(via='ok',urls=[],n400=False,dimp=0,drt=0,imp400=False,fuelfail=False)
        ctx,pg,errs=await mk(b); await planned(pg)
        chk('0 same trip via edit without a new sheet',await vplan(pg) and not await sheet(pg))
        # 1 Truck tab: change empty weight and average horse weight, save, back to Plan, long-press
        await tab(pg,'truck')
        e=int(await pg.input_value('#tE') or 7600); await pg.fill('#tE',str(e+500)); await pg.fill('#tHW','600'); await pg.click('#saveTruck'); await pg.wait_for_timeout(300)
        await tab(pg,'plan'); M['urls']=[]
        await lp(pg,50.626,-3.406,600)
        chk('1 Truck save (empty / horse weight): plan and via points gone, long-press plans nothing',await pg.evaluate("routes.length===0&&planVia.length===0") and not vurls() and not await sheet(pg))
        await pg.click('#routeBtn'); await pg.wait_for_timeout(300); s1=await sheet(pg)
        await pg.click('#lsOk'); await pg.wait_for_selector('.rt'); await pg.wait_for_timeout(300); await lp(pg,50.626,-3.406)
        chk('1 planning again asks for the load, then via edits work',s1 and len(vurls())==1 and not await sheet(pg))
        # 2 a named horse added on the Truck tab
        await tab(pg,'truck'); await pg.fill('#hName','Roland'); await pg.fill('#hKg','625'); await pg.click('#hAdd'); await pg.wait_for_timeout(200)
        await tab(pg,'plan'); M['urls']=[]; await lp(pg,50.627,-3.404)
        chk('2 horse added: load asked again',await sheet(pg) and not vurls())
        await pg.click('#lsOk'); await pg.wait_for_timeout(1500)
        # 3 restored saved plan, then a real via edit
        await pg.evaluate("(()=>{savePlan();const p=JSON.parse(JSON.stringify(S.plan));useSavedPlan(p);})()"); await pg.wait_for_timeout(200)
        M['urls']=[]; n=await pg.evaluate("planVia.length"); await pg.click('#viaBar .viaRm[data-i="0"]'); await pg.wait_for_timeout(1800)
        chk('3 restored plan: a via edit asks for the load',n>=1 and await sheet(pg) and not vurls(),n)
        await pg.click('#lsOk'); await pg.wait_for_timeout(1500)
        chk('3 and plans after confirming',len(vurls())==1)
        # 4 failing fuel request overtaken by a via edit, then by Clear
        M['fuelfail']=True; await pg.evaluate("toast('')")
        await pg.evaluate("()=>{setFuelStop({lat:50.626,lng:-3.406,name:'Esso 140.9p'});}"); await pg.wait_for_timeout(200)
        await pg.click('#viaBar .viaRm[data-i="0"]'); await pg.wait_for_timeout(3500)
        st=await pg.evaluate("({fp:fuelPending,n:routes.length,mine:!!(routes[0]&&routes[0].mine),v:planVia.length,t:$('toast').textContent})")
        chk('4 failed fuel request overtaken by a via edit: no error, no stale message, latest plan kept',not errs and st['fp'] is None and st['n']>0 and st['mine']==(st['v']>0) and "fuel stop" not in st['t'],st)
        await pg.evaluate("()=>{setFuelStop({lat:50.626,lng:-3.406,name:'Esso 140.9p'});}"); await pg.wait_for_timeout(200)
        await pg.evaluate("clearPlan()"); await pg.wait_for_timeout(2500); M['fuelfail']=False
        st=await pg.evaluate("({fp:fuelPending,n:routes.length,t:$('toast').textContent})")
        chk('4 failed fuel request overtaken by Clear: nothing comes back',not errs and st['fp'] is None and st['n']==0 and "fuel stop" not in st['t'],st)
        # 5 Find lorry route during the via pause, with a load change needing confirmation
        await planned(pg); await vplan(pg)
        await pg.evaluate("()=>{S.truck.extras=(S.truck.extras||0)+200;save()}")
        await lp(pg,50.626,-3.405,250); await pg.click('#routeBtn'); await pg.wait_for_timeout(300)
        chk('5 Find during the pause: one load sheet, queued replan cancelled',await sheet(pg) and await pg.evaluate("viaT===null"))
        await pg.click('#lsOk'); await pg.wait_for_timeout(2500)
        st=await pg.evaluate("({run:planRunning,dis:$('routeBtn').disabled,txt:$('routeBtn').textContent,n:routes.length,mine:!!(routes[0]&&routes[0].mine),sheet:getComputedStyle($('loadSheet')).display})")
        chk('5 nothing stuck: button back, plan made with your way',st['run']==0 and not st['dis'] and st['txt']=='Find lorry route' and st['n']>0 and st['mine'] and st['sheet']=='none',st)
        # 6 notice places: end of span for a turn restriction, middle for a height limit, bad offsets skipped
        r=await pg.evaluate("""(()=>{const pl=[[0,0],[0,1],[0,2],[0,3],[0,4]];
          const t=spanMarks({spans:[{offset:0,notices:[0]},{offset:4}],notices:[{code:'violatedTurnRestriction',title:'Turn restriction'}]},pl,()=>true)[0].i;
          const h=spanMarks({spans:[{offset:0,notices:[0]},{offset:4}],notices:[{code:'violatedVehicleRestriction',details:[{maxHeight:300}]}]},pl,()=>true)[0].i;
          const bad=spanMarks({spans:[{offset:'2',notices:[0]},{offset:1.5,notices:[0]},{offset:9,notices:[0]},{offset:1,notices:[5]}],notices:[{code:'x'}]},pl,()=>true).length;
          return [t,h,bad]})()""")
        chk('6 turn restriction at span end, height in the middle, bad offsets/indices skipped',r==[4,2,0],r)
        chk('errors',not errs,errs); await ctx.close()
        # 7-10 (review of 0f5d519): load-estimate change on Truck Save invalidates the planned and saved route
        ctx,pg,errs=await mk(b); await planned(pg)
        cur0=await pg.evaluate("S.truck.cur")
        await tab(pg,'truck'); e=int(await pg.input_value('#tE') or 7600); await pg.fill('#tE',str(e+300)); await pg.click('#saveTruck'); await pg.wait_for_timeout(300); await tab(pg,'plan')
        st=await pg.evaluate("({cur:S.truck.cur,n:routes.length,start:$('startBtn').style.display,plan:!!S.plan,err:$('planErr').textContent})")
        chk('7 empty weight changed (current weight kept): planned route removed, no direct Start',st['n']==0 and st['start']=='none' and not st['plan'] and 'plan again' in st['err'],(cur0,st))
        M['urls']=[]; await pg.evaluate("()=>{setFuelStop({lat:50.626,lng:-3.406,name:'Esso'});}"); await pg.wait_for_timeout(500)
        chk('7 no fuel replan with the old weight',not [u for u in M['urls'] if 'router.hereapi.com' in u])
        await pg.click('#routeBtn'); await pg.wait_for_timeout(300)
        chk('7 planning again asks for the load',await sheet(pg)); await pg.click('#lsOk'); await pg.wait_for_selector('.rt'); await pg.wait_for_timeout(300)
        # 8 Save with nothing that affects the weight: the trip stays
        await tab(pg,'truck'); await pg.click('#saveTruck'); await pg.wait_for_timeout(300); await tab(pg,'plan')
        chk('8 Truck save without weight changes keeps the planned route',await pg.evaluate("routes.length>0&&$('startBtn').style.display!=='none'"))
        # 9 deleting a horse that isn't aboard keeps the trip
        await tab(pg,'truck'); await pg.fill('#hName','Orlando'); await pg.fill('#hKg','575'); await pg.click('#hAdd'); await pg.wait_for_timeout(200)
        await pg.click('#horseList [data-del]'); await pg.wait_for_timeout(300); await tab(pg,'plan')
        chk('9 adding / removing a horse not aboard keeps the trip',await pg.evaluate("routes.length>0"))
        # 10 saved plan after a reload is removed by a load-estimate change
        await pg.evaluate("savePlan()"); await pg.reload(); await pg.wait_for_timeout(800)
        had=await pg.evaluate("!!S.plan")
        await tab(pg,'truck'); await pg.fill('#tHW','650'); await pg.click('#saveTruck'); await pg.wait_for_timeout(300); await tab(pg,'plan')
        st=await pg.evaluate("({plan:!!S.plan,note:$('savedNote').style.display})")
        chk('10 saved route after reload removed when the load estimate changes',had and not st['plan'] and st['note']=='none',(had,st))
        chk('7-10 errors',not errs,errs); await ctx.close(); await b.close()
asyncio.run(main())
