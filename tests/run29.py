import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
import asyncio
exec(open('run28.py').read().split('\nasync def main')[0])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx,pg,errs=await mk(b,theme='day',style='here')
        await pg.evaluate("()=>{S.recents=[{name:'Chard, England, United Kingdom',lat:50.87,lng:-2.96},{name:'EX5 2PF Saundercroft Road, Exeter, United Kingdom',lat:50.74,lng:-3.43},{name:'Bicton Arena',lat:50.65,lng:-3.30}];save();renderFavs()}")
        chk('recents in one box',await pg.locator('#recentSel option').count()==4 and await pg.locator('#favChips button[data-i]').count()==0)
        await pg.select_option('#recentSel','2'); await pg.wait_for_timeout(100)
        chk('picking a recent sets destination',await pg.input_value('#toIn')=='Bicton Arena' and await pg.input_value('#recentSel')=='')
        await pg.screenshot(path='v13_plan.png')
        async def h(r):
            if 'transportMode=truck' in r.request.url: return await r.fulfill(json=longr)
            await r.fallback()
        await pg.route('**/router.hereapi.com/**',h)
        await pg.route('**/raw.githubusercontent.com/**',lambda r:r.fulfill(json=fuel,headers={'Access-Control-Allow-Origin':'*'}))
        await pg.click('#routeBtn'); await pg.click('#lsOk'); await pg.wait_for_selector('#fuelBox[style*=block]')
        tops=await pg.evaluate("[...document.querySelectorAll('[data-fsort]')].map(b=>Math.round(b.getBoundingClientRect().top))")
        chk('sort buttons on one line',len(set(tops))==1,tops)
        await pg.locator('#fuelBox').screenshot(path='v13_fuel.png')
        chk('errors',not errs,errs); await ctx.close(); await b.close()
asyncio.run(main())
