import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
import json, asyncio, math
from playwright.async_api import async_playwright
FP='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'
def uenc(v):
    s=''
    while v>0x1F:
        s+=FP[(v&0x1F)|0x20]; v>>=5
    return s+FP[v]
def senc(v):
    v=v<<1
    if v<0: v=~v
    return uenc(v)
def enc(pts):
    s=uenc(1)+uenc(5); la=lo=0
    for a,b in pts:
        A=round(a*1e5);B=round(b*1e5); s+=senc(A-la)+senc(B-lo); la,lo=A,B
    return s
pts=[(50.6195+i*0.0005,-3.4137) for i in range(20)]+[(50.6195+19*0.0005,-3.4137+i*0.0007) for i in range(1,20)]
poly=enc(pts)
route={"routes":[{"sections":[{"polyline":poly,"summary":{"duration":300,"length":2000},
 "actions":[{"action":"depart","instruction":"Head north on Exeter Road.","offset":0},
  {"action":"turn","direction":"right","severity":"heavy","instruction":"Turn right onto Bicton Lane. Go for 0.6 mi.","offset":19},
  {"action":"arrive","instruction":"Arrive at Bicton Arena.","offset":38}],
 "spans":[{"offset":0,"speedLimit":13.4,"names":[{"value":"Exeter Road"}]},{"offset":19,"speedLimit":8.9,"names":[{"value":"Bicton Lane"}]}],
 "notices":[]}]}]}
car={"routes":[{"sections":[{"summary":{"duration":200,"length":1800}}]}]}
sug={"items":[{"title":"Bicton Arena","address":{"label":"East Budleigh, EX9"},"position":{"lat":50.629,"lng":-3.40}}]}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx=await b.new_context(service_workers='block',viewport={'width':390,'height':844},geolocation={'latitude':50.6195,'longitude':-3.4137},permissions=['geolocation'])
        pg=await ctx.new_page(); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.on('console',lambda m:m.type=='error' and errs.append(m.text))
        async def h(route_):
            u=route_.request.url
            if u.startswith('https://app.test/'):
                return await route_.fulfill(path=APP+'/'+(u.split('/')[-1] or 'index.html'))
            if 'leaflet-rotate' in u:
                return await route_.fulfill(path='node_modules/leaflet-rotate/dist/leaflet-rotate.js')
            if 'unpkg.com/leaflet' in u:
                return await route_.fulfill(path='node_modules/leaflet/dist/'+u.split('/')[-1])
            if 'autosuggest' in u: return await route_.fulfill(json=sug)
            if 'router.hereapi.com' in u:
                return await route_.fulfill(json=car if 'transportMode=car' in u else route)
            return await route_.fulfill(status=204,body='')
        await pg.route('**/*',h)
        await pg.add_init_script("localStorage.setItem('hbnav.v1',JSON.stringify({apiKey:'k',mapStyle:'osm',truck:{h:3.75,w:2.5,l:8.2,axles:2,gross:12000,cur:11500,horses:0,empty:7600,horseKg:550,extras:300}}))")
        await pg.goto('https://app.test/index.html')
        await pg.fill('#toIn','Bicton'); await pg.wait_for_selector('#toSug button'); await pg.click('#toSug button')
        await pg.click('#routeBtn'); await pg.wait_for_selector('#lsOk',state='visible'); await pg.click('#hPlus'); await pg.click('#hPlus'); await pg.screenshot(path='sheet.png'); print('SHEET:',(await pg.inner_text('#loadSheet')).replace('\n',' | ')); await pg.click('#lsOk'); await pg.wait_for_selector('.rt'); print('CUR:',await pg.evaluate('S.truck.cur'),await pg.evaluate('S.truck.horses'))
        print('ROUTE CARD:',(await pg.inner_text('#routes'))[:300].replace('\n',' | '))
        await pg.screenshot(path='plan.png')
        await pg.click('#simBtn'); await pg.wait_for_timeout(4000)
        print('BANNER:',await pg.inner_text('#ban'),'|',await pg.inner_text('.sheet'),'| spd',await pg.inner_text('#spd'))
        await pg.screenshot(path='drive.png')
        await pg.evaluate("N.along=N.r.cum[17]; update()")
        await pg.wait_for_timeout(300)
        print('NEAR TURN:',await pg.inner_text('#ban'),'| alert:',await pg.inner_text('#alertbox'))
        await pg.screenshot(path='drive2.png')
        await pg.evaluate("N.sim=false;clearInterval(simT);[1,2,3].forEach(i=>onPos({coords:{latitude:50.70,longitude:-3.5,accuracy:5,speed:10},timestamp:Date.now()+i*1000}))")
        await pg.wait_for_timeout(1000)
        print('REROUTES:',await pg.evaluate("N.reroutes"))
        await pg.evaluate("N.along=N.r.total-10;update()")
        await pg.wait_for_timeout(6500)
        print('FEED:',(await pg.inner_text('#v-alerts'))[:400].replace('\n',' | '))
        await pg.screenshot(path='alerts.png')
        await pg.click('.tabs button[data-v=truck]'); await pg.wait_for_timeout(300); await pg.screenshot(path='truck.png',full_page=True)
        print('ERRORS:',errs)
        await b.close()
asyncio.run(main())
