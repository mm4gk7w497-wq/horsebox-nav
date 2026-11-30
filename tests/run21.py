import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
import asyncio,json
exec(open('run17.py').read().split('\nasync def main')[0])
# Use runtime UTC timestamp for fresh data (within 48h freshness window)
from datetime import datetime, timezone, timedelta
now=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
fuel={'updated':now,'stations':[
 {'id':'a','lat':50.6230,'lng':-3.4140,'name':'Exmouth Rd','brand':'BP','pc':'EX8','mway':False,'super':False,'hgv':False,'diesel':{'B7_STANDARD':[149.9,now],'B7_PREMIUM':[159.9,now]}},
 {'id':'b','lat':50.6290,'lng':-3.4100,'name':'Lane Garage','brand':'TESCO','pc':'EX9','mway':False,'super':True,'hgv':True,'diesel':{'B7_STANDARD':[141.9,now]}},
 {'id':'c','lat':50.70,'lng':-3.50,'name':'Far away','brand':'ESSO','pc':'EX1','mway':False,'super':False,'hgv':False,'diesel':{'B7_STANDARD':[120.9,now]}}]}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx,pg,errs=await mk(b)
        await pg.route('**/raw.githubusercontent.com/**',lambda r:r.fulfill(json=fuel,headers={'Access-Control-Allow-Origin':'*'}))
        await plan(pg); await pg.wait_for_selector('#fuelBox[style*=block]')
        t=await pg.inner_text('#fuelBox'); print(t.replace('\n',' | ')[:400])
        chk('cheapest first, far one excluded','141.9' in t and '149.9' in t and t.index('141.9')<t.index('149.9') and '120.9' not in t and '159.9' not in t)
        await pg.screenshot(path='v7_fuel.png',full_page=True)
        MODE['urls']=[]
        await pg.click('#fuelBox [data-fs="0"]'); await pg.wait_for_timeout(500)
        rq=[u for u in MODE['urls'] if 'transportMode=truck' in u]
        chk('stop added to route',rq and 'stopDuration' in rq[-1] and 'Remove stop' in await pg.inner_text('#fuelBox'),rq[-1][-120:] if rq else '')
        await pg.click('#fuelBox [data-fs="0"]'); await pg.wait_for_timeout(500)
        chk('stop removed','Add stop' in await pg.inner_text('#fuelBox') and await pg.evaluate('fuelStop===null'))
        await pg.click('#simBtn'); await pg.wait_for_timeout(600); chk('drive fuel markers',await pg.evaluate('!!dFuel&&dFuel.getLayers().length===2'))
        await pg.click('#endBtn'); chk('errors',not errs,errs); await ctx.close()
        # Stale data test: timestamp older than 48h
        ctx,pg,errs=await mk(b)
        stale_ts=(datetime.now(timezone.utc)-timedelta(hours=50)).strftime('%Y-%m-%dT%H:%M:%SZ')
        stale_fuel={'updated':stale_ts,'stations':fuel['stations']}
        await pg.route('**/raw.githubusercontent.com/**',lambda r:r.fulfill(json=stale_fuel,headers={'Access-Control-Allow-Origin':'*'}))
        await plan(pg); await pg.wait_for_selector('#fuelBox[style*=block]')
        t=await pg.inner_text('#fuelBox')
        # When data is stale, prices are hidden and warning shown
        # Avoid str.index exceptions: use 'in' for presence, 'index' only for ordered comparison
        chk('stale warning shown','more than 2 days old' in t and 'hidden' in t)
        chk('no prices for stale data',not any(p in t for p in ['141.9','149.9','159.9','120.9']))
        chk('no fuel-stop controls for stale','Add stop' not in t and 'Remove stop' not in t)
        await pg.screenshot(path='v7_fuel_stale.png',full_page=True)
        # No need to click endBtn - we're not in simulation mode, just checking display
        chk('stale errors',not errs,errs); await ctx.close()
        # Missing data test: fuel endpoint returns 404
        ctx,pg,errs=await mk(b); await pg.route('**/raw.githubusercontent.com/**',lambda r:r.fulfill(status=404,body=''))
        await plan(pg); await pg.wait_for_timeout(500); chk('no data yet -> hidden quietly',not await pg.is_visible('#fuelBox') and not errs,errs); await ctx.close()
        await b.close()
asyncio.run(main())
