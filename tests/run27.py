import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
import asyncio,copy,sys,math
exec(open('run26.py').read().split('\nasync def main')[0])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx,pg,errs=await mk(b,land=True,theme='day',style='here')
        async def h(r):
            if 'transportMode=truck' in r.request.url: return await r.fulfill(json=longr)
            await r.fallback()
        await pg.route('**/router.hereapi.com/**',h)
        await pg.fill('#toIn','Bicton'); await pg.wait_for_selector('#toSug button'); await pg.click('#toSug button'); await pg.click('#routeBtn'); await pg.wait_for_timeout(800)
        for step in ['fit','zoom','pan']:
            if step=='zoom': await pg.evaluate("pmap.setView(routes[0].coords[120],14)")
            if step=='pan': await pg.evaluate("pmap.panBy([-400,0])")
            await pg.wait_for_timeout(500)
            info=await pg.evaluate("""()=>{const svg=document.querySelector('#pmap svg.leaflet-zoom-animated');const c=document.getElementById('pmap').getBoundingClientRect();const sb=svg.getBoundingClientRect();
              const r=routes[0];let vis=0,inSvg=0;r.coords.forEach(ll=>{const pt=pmap.latLngToContainerPoint(ll);if(pt.x>=0&&pt.y>=0&&pt.x<=c.width&&pt.y<=c.height){vis++;const X=pt.x+c.left,Y=pt.y+c.top;if(X>=sb.left&&X<=sb.right&&Y>=sb.top&&Y<=sb.bottom)inSvg++;}});
              const paths=[...svg.querySelectorAll('path')].map(p=>p.getAttribute('d').length);
              return {map:[Math.round(c.width),Math.round(c.height)],svg:[Math.round(sb.left-c.left),Math.round(sb.top-c.top),Math.round(sb.width),Math.round(sb.height)],vis,inSvg,paths}}""")
            print(step,info)
            await pg.screenshot(path='v11_'+step+'.png')
        print('errs',errs); await ctx.close(); await b.close()
asyncio.run(main())
