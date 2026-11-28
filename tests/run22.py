import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
import asyncio
exec(open('run17.py').read().split('\nasync def main')[0])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        for mode,expect in [('cors','CORS-BLOCKED'),('401','REACHED-KEYS-REFUSED'),('ok','DIRECT-OK')]:
            ctx,pg,errs=await mk(b)
            def mkh(mode):
             async def h(r,*_):
                 cors={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*'}
                 if mode=='cors': return await r.abort()
                 if r.request.method=='OPTIONS': return await r.fulfill(status=204,headers=cors)
                 if 'oauth' in r.request.url: return await r.fulfill(status=401 if mode=='401' else 200,json={'data':{'access_token':'t','expires_in':3600}},headers=cors)
                 return await r.fulfill(json=[{'node_id':'a'},{'node_id':'b'}],headers=cors)
             return h
            await pg.route('**/www.fuel-finder.service.gov.uk/**',mkh(mode))
            await pg.click('.tabs button[data-v=truck]'); await pg.fill('#ffId','id'); await pg.fill('#ffSec','sec'); await pg.click('#ffTest'); await pg.wait_for_timeout(600)
            t=await pg.inner_text('#ffRes'); chk('ff '+mode,expect in t,t)
            if mode=='ok': await pg.locator('#ffRes').scroll_into_view_if_needed(); await pg.screenshot(path='v8_fftest.png')
            await ctx.close()
        await b.close()
asyncio.run(main())
