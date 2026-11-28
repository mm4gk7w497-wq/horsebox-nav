import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
import asyncio,copy
exec(open('run17.py').read().split('\nasync def main')[0])
def mkroute(pts,dur,acts,spans):
    return {"sections":[{"polyline":enc(pts),"summary":{"duration":dur,"length":4000},"actions":acts,"spans":spans,"notices":[]}]}
st=[(50.6195+i*0.0004,-3.4137) for i in range(60)]
zig=[];la,lo=50.6195,-3.4137
for i in range(60):
    la+=0.0004; lo+= (0.0004 if (i//3)%2 else -0.0004); zig.append((la,lo))
dep={"action":"depart","instruction":"Head north.","offset":0}; arr={"action":"arrive","instruction":"Arrive.","offset":59}
twisty=mkroute(zig,600,[dep]+[{"action":"turn","direction":"left","instruction":"Turn left.","offset":k} for k in (10,20,30,40)]+[{"action":"roundaboutExit","instruction":"At the roundabout take the 2nd exit.","offset":50},arr],
  [{"offset":0,"speedLimit":26.8},{"offset":15,"speedLimit":13.4},{"offset":25,"speedLimit":26.8},{"offset":35,"speedLimit":13.4}])
smooth=mkroute(st,660,[dep,{"action":"turn","direction":"right","instruction":"Turn right.","offset":30},arr],[{"offset":0,"speedLimit":26.8}])
slow=mkroute(st,800,[dep,arr],[{"offset":0,"speedLimit":26.8}])
multi={"routes":[twisty,smooth,slow]}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx,pg,errs=await mk(b)
        global route
        import builtins
        async def h(r):
            u=r.request.url; MODE['urls'].append(u)
            if 'router.hereapi.com' in u and 'transportMode=truck' in u: return await r.fulfill(json=multi)
            return await r.fallback()
        await pg.route('**/router.hereapi.com/**',h)
        chk('default smooth',await pg.evaluate("S.prefs.rmode")=='smooth')
        await plan(pg)
        rq=[u for u in MODE['urls'] if 'transportMode=truck' in u]
        chk('asks 3 alternatives','alternatives=3' in rq[-1] and 'routingMode=fast' in rq[-1])
        info=await pg.evaluate("routes.map(r=>({d:r.dur,c:r.comfort,s:!!r.smooth,x:r.extraMin}))")
        for i in info: print('  ',i)
        chk('picks smoother within 15%',info[0]['d']==660 and info[0]['s'] and info[0]['x']==1)
        chk('twisty scored worse',info[1]['c']['score']>info[0]['c']['score'])
        print('  card:',(await pg.inner_text('.rt.sel')).replace('\n',' | '))
        await pg.screenshot(path='v4_smooth.png')
        await pg.click('#rmFast'); await plan(pg)
        chk('fastest mode keeps fastest first',await pg.evaluate("routes[0].dur")==600 and 'alternatives=2' in [u for u in MODE['urls'] if 'transportMode=truck' in u][-1])
        chk('errors',not errs,errs); await ctx.close()
        ctx,pg,errs=await mk(b,land=True); await pg.screenshot(path='v4_land.png'); chk('land errors',not errs,errs); await ctx.close()
        await b.close()
asyncio.run(main())
