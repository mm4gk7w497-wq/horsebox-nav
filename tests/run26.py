import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
import asyncio,copy,sys
exec(open('run17.py').read().split('\nasync def main')[0])
# long wiggly route ~45 km
import math
pts=[];la,lo=50.62,-3.41
for i in range(400):
    lo+=0.0025; la+=0.0006*math.sin(i/15); pts.append((round(la,5),round(lo,5)))
longr=copy.deepcopy(route); sec=longr['routes'][0]['sections'][0]; sec['polyline']=enc(pts); sec['summary']={'duration':3000,'length':45000}
sec['actions']=[{"action":"depart","instruction":"Head east.","offset":0},{"action":"arrive","instruction":"Arrive.","offset":399}]; sec['spans']=[{"offset":0,"speedLimit":26.8}]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx,pg,errs=await mk(b,theme='day',style='here')
        async def h(r):
            if 'transportMode=truck' in r.request.url: return await r.fulfill(json=longr)
            await r.fallback()
        await pg.route('**/router.hereapi.com/**',h)
        await plan(pg); await pg.wait_for_timeout(500)
        await pg.screenshot(path=(sys.argv[1] if len(sys.argv)>1 else "/tmp/r26")+'_fit.png')
        await pg.evaluate("pmap.setView(routes[0].coords[200],14)"); await pg.wait_for_timeout(400)
        await pg.evaluate("pmap.panBy([300,0])"); await pg.wait_for_timeout(400)
        # count visible path length in svg vs expected
        n=await pg.evaluate("[...document.querySelectorAll('#pmap path.leaflet-interactive, #pmap path')].map(p=>p.getAttribute('d')?p.getAttribute('d').length:0)")
        print('  path d lengths',n[:6])
        el=await pg.query_selector('#pmapWrap'); await el.screenshot(path=(sys.argv[1] if len(sys.argv)>1 else "/tmp/r26")+'_zoom.png')
        print('  errs',errs); await ctx.close(); await b.close()
asyncio.run(main())
