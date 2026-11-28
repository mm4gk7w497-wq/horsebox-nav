import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
import asyncio,copy
exec(open('run28.py').read().split('\nasync def main')[0])
closedr=copy.deepcopy(longr); closedr['routes'][0]['sections'][0]['incidents']=[{"type":"roadClosure","criticality":"critical","description":"Road closed","roadClosed":True}]
closedr['routes'][0]['sections'][0]['spans']=[{"offset":0,"speedLimit":26.8,"incidents":[0]}]
MODEF={'fuel':'ok'}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx,pg,errs=await mk(b,theme='day')
        async def h(r):
            u=r.request.url
            if 'transportMode=truck' in u and 'stopDuration' in u:
                if MODEF['fuel']=='fail': return await r.fulfill(status=500,body='')
                await asyncio.sleep(0.8); return await r.fulfill(json=longr)
            if 'transportMode=truck' in u: return await r.fulfill(json=closedr if MODEF.get('closed') else longr)
            await r.fallback()
        await pg.route('**/router.hereapi.com/**',h)
        await pg.route('**/raw.githubusercontent.com/**',lambda r:r.fulfill(json=fuel,headers={'Access-Control-Allow-Origin':'*'}))
        await plan(pg); await pg.wait_for_selector('#fuelBox[style*=block]')
        # 1 atomic fuel stop
        await pg.click('#fuelBox [data-fs="0"]'); await pg.wait_for_timeout(200)
        mid=await pg.evaluate("[fuelStop, !!fuelPending, canDrive(routes[selIdx])]")
        chk('1 stop not switched until route arrives; start held',mid[0] is None and mid[1] and 'Updating' in (mid[2] or ''),mid)
        await pg.wait_for_timeout(1200); chk('1 stop committed with route',await pg.evaluate("!!fuelStop&&!fuelPending&&!canDrive(routes[selIdx])"))
        before=await pg.evaluate("[fuelStop.id,routes[0].calcAt]"); MODEF['fuel']='fail'
        await pg.click('#fuelBox [data-fs="1"]'); await pg.wait_for_timeout(800)
        after=await pg.evaluate("[fuelStop&&fuelStop.id,routes[0].calcAt,!!fuelPending]")
        chk('1 failed change keeps previous stop and route',after[0]==before[0] and after[1]==before[1] and not after[2],(before,after))
        MODEF['fuel']='ok'
        # 3 dedupe by geometry
        d=await pg.evaluate("""()=>{const a=routes[0];const b=JSON.parse(JSON.stringify(a));b.coords=b.coords.map(c=>[c[0]+0.01,c[1]]);const c=JSON.parse(JSON.stringify(a));return [sameRoads(a,b),sameRoads(a,c)]}""")
        chk('3 same time/distance on different roads kept apart',d==[False,True],d)
        # 2 closure blocks start
        MODEF['closed']=True; await pg.evaluate('clearPlan()'); await plan(pg); await pg.wait_for_timeout(300)
        w=await pg.evaluate("canDrive(routes[selIdx])"); chk('2 closure blocks start','closure' in (w or ''),w)
        chk('2 readiness not ready','Not ready' in await pg.inner_text('#readyBox'))
        MODEF['closed']=False
        # fuel log
        await pg.click('.tabs button[data-v=truck]')
        async def add(date,l,ppl,odo,full=True):
            await pg.fill('#flDate',date); await pg.fill('#flL',str(l)); await pg.fill('#flPpl',str(ppl)); await pg.fill('#flOdo',str(odo) if odo else '')
            if (await pg.is_checked('#flFull'))!=full: await pg.click('#flFull')
            await pg.click('#flAdd'); await pg.wait_for_timeout(100)
        import datetime; t=datetime.date.today()
        d0=(t.replace(day=1)).isoformat()
        await add(d0,100,150.0,10000); await add(t.isoformat(),90,160.0,10300)
        st=await pg.evaluate("fuelStats(fuelPeriods().month[0])")
        print('  ',{k:round(v,2) for k,v in st.items()})
        exp_mpg=300/(90/4.54609)
        chk('fuel log totals + MPG',abs(st['cost']-294)<0.01 and abs(st['litres']-190)<0.01 and abs(st['mpg']-exp_mpg)<0.05 and abs(st['cpm']-144/300)<0.001)
        t2=await pg.inner_text('#flSum'); chk('fuel log summary shown','£294.00' in t2 and 'miles per gallon' in t2,t2[:200])
        await pg.locator('#fuelLogBox').screenshot(path='v14_fuellog.png')
        chk('errors',not errs,errs); await ctx.close(); await b.close()
asyncio.run(main())
