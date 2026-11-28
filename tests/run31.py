import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
import asyncio
exec(open('run28.py').read().split('\nasync def main')[0])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        for th in ('day','night'):
            ctx,pg,errs=await mk(b,theme=th)
            async def h(r):
                if 'transportMode=truck' in r.request.url: return await r.fulfill(json=longr)
                await r.fallback()
            await pg.route('**/router.hereapi.com/**',h)
            await plan(pg); await pg.evaluate("startDrive(true)"); await pg.wait_for_timeout(800)
            c=await pg.evaluate("[getComputedStyle(document.getElementById('nDist')).color,getComputedStyle(document.getElementById('nIns')).color]")
            chk(th+' drive banner text is light on the green banner',all(x.startswith('rgb(242, 244, 247') for x in c),c)
            chk(th+' errors',not errs,errs); await ctx.close()
        await b.close()
asyncio.run(main())
