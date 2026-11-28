import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
import asyncio,json
exec(open('run17.py').read().split('\nasync def main')[0])
now='2026-11-27T21:00:00Z'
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
        chk('cheapest first, far one excluded',t.index('141.9')<t.index('149.9') and '120.9' not in t and '159.9' not in t)
        await pg.screenshot(path='v7_fuel.png',full_page=True)
        MODE['urls']=[]
        await pg.click('#fuelBox [data-fs="0"]'); await pg.wait_for_timeout(500)
        rq=[u for u in MODE['urls'] if 'transportMode=truck' in u]
        chk('stop added to route',rq and 'stopDuration' in rq[-1] and 'Remove stop' in await pg.inner_text('#fuelBox'),rq[-1][-120:] if rq else '')
        await pg.click('#fuelBox [data-fs="0"]'); await pg.wait_for_timeout(500)
        chk('stop removed','Add stop' in await pg.inner_text('#fuelBox') and await pg.evaluate('fuelStop===null'))
        await pg.click('#simBtn'); await pg.wait_for_timeout(600); chk('drive fuel markers',await pg.evaluate('!!dFuel&&dFuel.getLayers().length===2'))
        await pg.click('#endBtn'); chk('errors',not errs,errs); await ctx.close()
        ctx,pg,errs=await mk(b); await pg.route('**/raw.githubusercontent.com/**',lambda r:r.fulfill(status=404,body=''))
        await plan(pg); await pg.wait_for_timeout(500); chk('no data yet -> hidden quietly',not await pg.is_visible('#fuelBox') and not errs,errs); await ctx.close()
        await b.close()
asyncio.run(main())
