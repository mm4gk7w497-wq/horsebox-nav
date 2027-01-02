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
async def mk(b):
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
    return pg,errs,ctx

def chk(n,ok,extra=''): print(('PASS ' if ok else 'FAIL ')+n,'' if ok else extra)
async def plan(pg):
    await pg.fill('#toIn','Bicton'); await pg.wait_for_selector('#toSug button'); await pg.click('#toSug button')
    await pg.click('#routeBtn'); await pg.wait_for_selector('#lsOk',state='visible'); await pg.click('#lsOk'); await pg.wait_for_selector('#routes .rt'); await pg.wait_for_timeout(500)
PINK="document.querySelectorAll('#pmap path.noLetter').length"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        sec=route['routes'][0]['sections'][0]
        # 1 one B road stretch, one lane without a number
        sec['spans']=[{"offset":0,"names":[{"value":"London Road"}],"routeNumbers":[{"value":"B3174"}]},{"offset":19,"names":[{"value":"Gribble Lane"}]}]
        pg,errs,ctx=await mk(b); await plan(pg)
        t=await pg.inner_text('#routes'); line=await pg.inner_text('#routes .rt .rdl')
        chk('1 card shows B road and no-letter miles','B road' in line and 'No letter' in line and 'A road' not in line and 'none' not in line,line)
        chk('1 key says letter is not width','not how wide' in t and 'safe' not in line.lower(),t[-300:])
        chk('1 only the unnumbered stretch is pink',await pg.evaluate(PINK)==1 and await pg.evaluate("routes[0].letters.filter(x=>!x.k).length")==1)
        await pg.screenshot(path='roads.png'); await pg.set_viewport_size({'width':1024,'height':768}); await pg.wait_for_timeout(600); await pg.screenshot(path='roads_ipad.png')
        u=await pg.evaluate("['#pmap','#pmap .leaflet-control-attribution','#dmap'].map(q=>getComputedStyle(document.querySelector(q)).userSelect)")
        chk('1 map text cannot be selected by a long press',u==['none','none','none'],u)
        # 2 classification
        r=await pg.evaluate("[['M5'],['A38(M)'],['A30'],['E05','A30'],['B3180'],['E05'],['C123'],[]].map(a=>roadLetter({routeNumbers:a.map(v=>({value:v}))}))")
        chk('2 M, A(M), A, B and none',r==['M','M','A','A','B','','',''],r)
        s=await pg.evaluate("[[5,'none'],[0,'x']].map(([d])=>letterTxt({letters:[{from:0,to:1,k:''}],cum:[0,d],scale:1}))")
        chk('2 a very short unlettered bit is not called none',s==['No letter 10 yd','No letter: none'],s)
        # 3 saved route keeps the summary after a reload
        await pg.evaluate("()=>{const p=JSON.parse(JSON.stringify(S.plan));clearPlan();S.plan=p;restorePlan()}"); await pg.click('#useSaved'); await pg.wait_for_timeout(700)
        chk('3 saved route still shows it','B road' in await pg.inner_text('#routes'))
        chk('errors',not errs,errs); await ctx.close()
        # 4 HERE answered without road data: say nothing rather than "no letter"
        sec.pop('spans')
        pg,errs,ctx=await mk(b); await plan(pg); t=await pg.inner_text('#routes')
        chk('4 no road data: no summary, no key, no pink','No letter' not in t and 'Pink' not in t and await pg.evaluate(PINK)==0,t[:200])
        chk('errors',not errs,errs); await ctx.close(); await b.close()
asyncio.run(main())
