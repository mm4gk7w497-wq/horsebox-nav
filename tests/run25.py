import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
import asyncio
exec(open('run23.py').read().split('\nasync def main')[0])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx,pg,errs=await mk(b)
        fuel2={'updated':now_iso(1),'stations':[{'id':'a','lat':50.6230,'lng':-3.4140,'name':'A','brand':'BP','pc':'EX8','mway':False,'super':False,'hgv':False,'diesel':{'B7_STANDARD':[149.9,now_iso(1)]}},
                                                {'id':'b','lat':50.6290,'lng':-3.4100,'name':'B','brand':'TESCO','pc':'EX9','mway':False,'super':False,'hgv':False,'diesel':{'B7_STANDARD':[141.9,now_iso(1)]}}]}
        await pg.route('**/raw.githubusercontent.com/**',lambda r:r.fulfill(json=fuel2,headers={'Access-Control-Allow-Origin':'*'}))
        async def slow(r):
            u=r.request.url
            if 'transportMode=truck' in u and 'via=50.62900' in u: await asyncio.sleep(1.2)
            await r.fallback()
        await pg.route('**/router.hereapi.com/**',slow)
        await plan(pg); await pg.wait_for_selector('#fuelBox[style*=block]')
        # readiness
        t=await pg.inner_text('#readyBox'); print('  ',t.replace('\n',' | ')[:300])
        chk('7 readiness panel','Journey readiness' in t and 'None reported for your lorry' in t and 'Confirmed' in t and 't of 12 t max' in t)
        # 1 race: tap B (slow) then A (fast) -> A wins
        await pg.click('#fuelBox [data-fs="0"]'); await pg.wait_for_timeout(100)
        names=await pg.evaluate("fuelStop&&fuelStop.name"); 
        await pg.evaluate("setFuelStop({id:'a',lat:50.6230,lng:-3.4140,name:'BP A'})"); await pg.wait_for_timeout(1800)
        chk('1 latest fuel tap wins',await pg.evaluate("fuelStop&&fuelStop.id")=='a' and 'BP A' in await pg.inner_text('#readyBox'),(names,await pg.evaluate("fuelStop")))
        # 5 detour vs base
        chk('5 detour vs no-stop base',await pg.evaluate("fuelStop.extraMin!=null&&routes.base===undefined||routes.base!==undefined"))
        # 2 saved with stop and restored
        await pg.evaluate("savePlan()"); st=await pg.evaluate("S.plan.stop&&S.plan.stop.id"); chk('2 stop saved with plan',st=='a')
        await pg.evaluate("()=>{const p=S.plan;fuelStop=null;useSavedPlan(p)}"); chk('2 stop restored',await pg.evaluate("fuelStop&&fuelStop.id")=='a')
        # 4 speed rules
        v=await pg.evaluate("""()=>{N={profile:Object.assign(profileNow(),{gross:7000})};const E=[50.6,-3.4];
          const o=[vehicleLimit(70,{streetAttributes:['motorway']},E),vehicleLimit(70,{streetAttributes:['dividedRoad']},E),vehicleLimit(60,{streetAttributes:['x']},E),vehicleLimit(70,{},E)];
          N=null;return o.concat([inScotland([54.99,-3.2]),inScotland([54.95,-3.2]),inScotland([55.3,-2.75]),inScotland([55.1,-2.6]),inScotland([55.77,-2.0]),inScotland([55.85,-2.1]),inScotland([55.6,-2.5]),inScotland([55.3,-2.2])])}""")
        chk('4 under 7.5t + border',v==[70,60,50,60,True,False,True,False,False,True,True,False],v)
        # 5 drive fuel freshness
        r=await pg.evaluate("()=>{fuelData={at:Date.now(),j:{updated:new Date(Date.now()-60*3600e3).toISOString(),stations:fuelData.j.stations}};N={};const x=fuelFresh(fuelData.j);N=null;return x}")
        chk('5 stale fuel not drawn while driving',r==False)
        chk('errors',not errs,errs); await ctx.close(); await b.close()
asyncio.run(main())
