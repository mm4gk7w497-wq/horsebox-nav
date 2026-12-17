import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
# Via points ("go my way") and restriction markers on the planning map (owner feedback 17 Dec 2026:
# none of the routes was the one he knows; HERE reported a 3.0 m height limit on the car route).
import asyncio,copy,json,urllib.parse
exec(open('run.py').read().split('\nasync def main')[0])
def chk(name,ok,extra=''): print(('PASS ' if ok else 'FAIL ')+name,extra)
pts_via=[(50.6195,-3.4137),(50.6250,-3.4100),(50.6290,-3.4000)]
mine=copy.deepcopy(route); mine['routes'][0]['sections'][0]['polyline']=enc(pts_via)
mine['routes'][0]['sections'][0]['actions']=[{"action":"depart","instruction":"Head north.","offset":0},{"action":"arrive","instruction":"Arrive at Bicton Arena.","offset":2}]
mine['routes'][0]['sections'][0]['spans']=[{"offset":0,"speedLimit":13.4,"names":[{"value":"Station Road"}]}]
mine['routes'][0]['sections'][0]['summary']={"duration":280,"length":1900}
mine_near=copy.deepcopy(mine); mine_near['routes'][0]['sections'][0]['polyline']=enc([(50.6195,-3.4137),(50.6240,-3.4050),(50.6290,-3.4000)])
blocked=copy.deepcopy(mine); sec=blocked['routes'][0]['sections'][0]
sec['notices']=[{"title":"Violated vehicle restriction","code":"violatedVehicleRestriction","severity":"critical","details":[{"type":"restriction","maxHeight":300}]}]
sec['spans']=[{"offset":0,"speedLimit":13.4,"names":[{"value":"Station Road"}]},{"offset":1,"speedLimit":13.4,"notices":[0]}]
carp=[(50.6195,-3.4137),(50.6240,-3.4050),(50.6290,-3.4000)]
car2={"routes":[{"sections":[{"polyline":enc(carp),"summary":{"duration":120,"length":1500}}]}]}
imp={"routes":[{"sections":[{"polyline":enc(carp),"summary":{"duration":120,"length":1500},"notices":[{"code":"violatedVehicleRestriction","title":"Violated","details":[{"maxHeight":300}]}],"spans":[{"offset":0},{"offset":1,"notices":[0]}]}]}]}
M={'via':'ok','urls':[],'n400':False}
async def mk(b):
    ctx=await b.new_context(service_workers='block',viewport={'width':390,'height':844},geolocation={'latitude':50.6195,'longitude':-3.4137},permissions=['geolocation'])
    pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
    async def h(r):
        u=r.request.url; M['urls'].append(u)
        if u.startswith('https://app.test/'): return await r.fulfill(path=APP+'/'+(u.split('/')[-1] or 'index.html'))
        if 'leaflet-rotate' in u: return await r.fulfill(path='node_modules/leaflet-rotate/dist/leaflet-rotate.js')
        if 'unpkg.com/leaflet' in u: return await r.fulfill(path='node_modules/leaflet/dist/'+u.split('/')[-1])
        if 'autosuggest' in u: return await r.fulfill(json=sug)
        if '/v8/import' in u:
            M.setdefault('imports',0); M['imports']+=1
            if M.get('dimp'): await asyncio.sleep(M['dimp'])
            if M.get('imp400') and 'spans=notices' in u: return await r.fulfill(status=400,json={})
            return await r.fulfill(json=imp if 'spans=notices' in u else {"routes":[{"sections":[{"summary":{},"notices":imp['routes'][0]['sections'][0]['notices']}]}]})
        if 'router.hereapi.com' in u:
            if M.get('drt') and 'transportMode=truck' in u: await asyncio.sleep(M['drt'])
            if M.get('fuelfail') and 'stopDuration' in u: await asyncio.sleep(1.5); return await r.fulfill(status=500,body='x')
            if 'transportMode=car' in u: return await r.fulfill(json=car2)
            if M['n400'] and 'notices' in urllib.parse.unquote(u).split('spans=')[-1].split('&')[0]: return await r.fulfill(status=400,json={})
            if '&via=' in u: return await r.fulfill(json=blocked if M['via']=='blocked' else mine_near if M['via']=='near' else mine)
            return await r.fulfill(json=route)
        if 'maps.hereapi.com' in u: return await r.fulfill(path=APP+'/icon-180.png')
        return await r.fulfill(status=204,body='')
    await pg.route('**/*',h)
    await pg.add_init_script("if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('hbnav.v1',JSON.stringify({apiKey:'k',mapStyle:'osm',prefs:{},truck:{h:3.2,w:2.5,l:9,axles:2,gross:12000,empty:7600,horseKg:550}}))}")
    await pg.goto('https://app.test/index.html'); await pg.wait_for_timeout(500)
    return ctx,pg,errs
async def plan(pg):
    await pg.fill('#toIn','Bicton'); await pg.wait_for_selector('#toSug button'); await pg.click('#toSug button')
    await pg.click('#routeBtn'); await pg.click('#lsOk'); await pg.wait_for_selector('.rt'); await pg.wait_for_timeout(500)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx,pg,errs=await mk(b); await plan(pg)
        chk('1 hint under the map','Long-press the map' in await pg.inner_text('#viaBar'))
        chk('2 car-route restriction shown on the map',await pg.locator('.rl.onCar').count()>=1 and '3.0 m' in await pg.locator('.rl.onCar').first.inner_text())
        M['urls']=[]
        # long-press = Leaflet contextmenu on the planning map
        await pg.evaluate("()=>pmap.fire('contextmenu',{latlng:L.latLng(50.6250,-3.4100)})"); await pg.wait_for_timeout(1800)
        vu=[urllib.parse.unquote(u) for u in M['urls'] if 'router.hereapi.com' in u and '&via=' in u]
        chk('3 long-press plans through the point',vu and 'via=50.62500,-3.41000!passThrough=true' in vu[0],vu[:1])
        chk('3 load not asked again',await pg.evaluate("getComputedStyle($('loadSheet')).display")=='none')
        lbl=await pg.inner_text('.rt>>nth=0'); chk('4 your way listed first',lbl.startswith('YOUR WAY · VIA 1 POINT'),lbl[:60])
        chk('4 recommended still offered',await pg.evaluate("routes.length>=2&&!routes[1].mine"))
        chk('4 your way is drivable',await pg.evaluate("canDrive(routes[selIdx])===null&&routes[selIdx].mine===true"))
        chk('5 via marker and bar','Going your way: via 1 point' in await pg.inner_text('#viaBar') and await pg.locator('.pinV').count()==1)
        await pg.screenshot(path='v35_via.png')
        # your way breaks a restriction: shown where, test drive only
        M['via']='blocked'; await pg.evaluate("()=>pmap.fire('contextmenu',{latlng:L.latLng(50.6270,-3.4050)})"); await pg.wait_for_timeout(1800)
        lbl=await pg.inner_text('.rt>>nth=0'); msg=await pg.inner_text('#routes')
        chk('6 restricted way labelled test drive only','YOUR WAY · RESTRICTION · TEST DRIVE ONLY' in lbl and '3.0 m height limit' in msg,lbl[:70])
        chk('6 restriction marked on the map',await pg.locator('.rl:not(.onCar)').count()>=1)
        chk('6 cannot start a real drive',await pg.evaluate("canDrive(routes[selIdx])!==null"))
        await pg.screenshot(path='v35_blocked.png')
        # tap a via marker to remove it; clear removes all
        await pg.click('#viaBar .viaRm[data-i="1"]'); await pg.wait_for_timeout(1800)
        chk('7 the ✕ button removes that via point',await pg.evaluate("planVia.length")==1 and await pg.locator('.pinV').count()==1)
        await pg.click('#viaClear'); await pg.wait_for_timeout(1800)
        chk('7 clear goes back to the normal routes',await pg.evaluate("planVia.length")==0 and not (await pg.inner_text('.rt>>nth=0')).startswith('YOUR WAY'))
        # max 3
        M['via']='ok'
        for q in [(50.621,-3.412),(50.623,-3.411),(50.625,-3.410),(50.627,-3.409)]:
            await pg.evaluate("([a,b])=>pmap.fire('contextmenu',{latlng:L.latLng(a,b)})",list(q)); await pg.wait_for_timeout(1700)
        chk('8 at most 3 via points',await pg.evaluate("planVia.length")==3)
        # a new destination drops the via points
        await pg.evaluate("()=>{toSel=Object.assign({},toSel,{name:'Elsewhere'})}"); await pg.click('#routeBtn'); await pg.click('#lsOk'); await pg.wait_for_timeout(800)
        chk('9 new destination clears via points',await pg.evaluate("planVia.length")==0)
        # HERE refuses spans=notices: planning still works
        M['n400']=True; M['urls']=[]; await pg.evaluate("clearPlan()"); await plan(pg)
        chk('10 spans=notices refused: falls back and still plans',await pg.locator('.rt').count()>=1 and any('streetAttributes&' in urllib.parse.unquote(u) for u in M['urls']))
        chk('errors',not errs,errs); await ctx.close(); await b.close()
if __name__=='__main__': asyncio.run(main())
