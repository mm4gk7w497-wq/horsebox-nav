import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
import asyncio
exec(open('run26.py').read().split('\nasync def main')[0])
now_iso=lambda h=0: __import__('datetime').datetime.utcfromtimestamp(__import__('time').time()-h*3600).strftime('%Y-%m-%dT%H:%M:%SZ')
def st(i,la,lo,p): return {'id':i,'lat':la,'lng':lo,'name':'S'+i,'brand':'B'+i,'pc':'EX','mway':False,'super':False,'hgv':False,'diesel':{'B7_STANDARD':[p,now_iso(1)]}}
c=pts
fuel={'updated':now_iso(1),'stations':[st('on1',c[50][0],c[50][1],189.9),st('on2',c[300][0],c[300][1],185.9),st('off1',c[100][0]+0.008,c[100][1],179.9),st('off2',c[20][0]+0.004,c[20][1],182.9)]}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        for land in (False,True):
            ctx,pg,errs=await mk(b,land=land,theme='day',style='here')
            async def h(r):
                if 'transportMode=truck' in r.request.url: return await r.fulfill(json=longr)
                await r.fallback()
            await pg.route('**/router.hereapi.com/**',h)
            await pg.route('**/raw.githubusercontent.com/**',lambda r:r.fulfill(json=fuel,headers={'Access-Control-Allow-Origin':'*'}))
            await pg.fill('#toIn','Bicton'); await pg.wait_for_selector('#toSug button'); await pg.click('#toSug button'); await pg.click('#routeBtn')
            if not land: await pg.click('#lsOk')
            await pg.wait_for_timeout(1200)
            # route fully visible, not under cards
            vis=await pg.evaluate("""()=>{const r=routes[0],m=$('pmap').getBoundingClientRect();const cov=[ 'truckCard','sumBar'].map(id=>{const e=$(id);return e&&e.offsetParent?e.getBoundingClientRect():null}).filter(Boolean);
              let hidden=0,out=0;r.coords.forEach(ll=>{const p=pmap.latLngToContainerPoint(ll),X=p.x+m.left,Y=p.y+m.top;if(p.x<0||p.y<0||p.x>m.width||p.y>m.height)out++;else if(cov.some(b=>X>=b.left&&X<=b.right&&Y>=b.top&&Y<=b.bottom))hidden++;});return[out,hidden,r.coords.length]}""")
            chk(('land' if land else 'port')+' whole route visible, none under cards',vis[0]==0 and vis[1]==0,vis)
            if not land:
                t=await pg.inner_text('#fuelBox'); print('  ',t.replace('\n',' | ')[:400])
                o=[await pg.evaluate("[...document.querySelectorAll('#fuelBox [data-fs]')].length")]
                chk('on-route first, cheapest',t.index('185.9')<t.index('189.9')<t.index('179.9'))
                await pg.click('[data-fsort=soon]'); await pg.wait_for_timeout(200); t=await pg.inner_text('#fuelBox')
                chk('first on the way',t.index('189.9')<t.index('185.9') and t.index('185.9')<t.index('182.9'))
                await pg.click('[data-fsort=near]'); await pg.wait_for_timeout(200); t=await pg.inner_text('#fuelBox')
                chk('nearest: on-route group first then nearer detour',t.index('182.9')<t.index('179.9'))
                await pg.locator('#fuelBox').screenshot(path='v12_fuel.png')
            else: await pg.screenshot(path='v12_land.png')
            chk('errors',not errs,errs); await ctx.close()
        await b.close()
asyncio.run(main())
