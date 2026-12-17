import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
# ChatGPT re-review of PR #26 (b58fc4c): destination pin lifecycle, stale search controls, link hardening.
exec(open('run39.py').read().split("\nasync def main")[0])
async def pins(pg): return await pg.evaluate("document.querySelectorAll('#pmap .pin').length")
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        M.update(via='ok',urls=[],n400=False,dimp=0,drt=0,imp400=False,fuelfail=False)
        ctx,pg,errs=await mk(b)
        await pg.evaluate("()=>{S.home={lat:50.62,lng:-3.41};renderFavs()}")
        # ---------- links
        L={'lookalike':"https://www.google.com.example.com/maps/place/X/data=!3d50.88!4d-2.89",'malformed':"https://www.google.com/maps/place/X%ZZ/data=!3d50.88!4d-2.89",
           'fragment':"https://www.google.com/maps#!3d50.88!4d-2.89",'ll':"https://www.google.com/maps?ll=50.88,-2.89&z=15",'api':"https://www.google.com/maps/search/?api=1&query=50.8806,-2.8946",
           'mapsdomain':"https://maps.google.co.uk/?q=50.8806,-2.8946",'notplace':"https://www.google.com/maps/search/stuff/data=!3d50.88!4d-2.89"}
        r=await pg.evaluate("(c)=>Object.fromEntries(Object.entries(c).map(([k,v])=>[k,parseCoords(v)]))",L)
        chk('1 lookalike host ignored',r['lookalike'] is None,r['lookalike'])
        chk('1 damaged link refused, no crash',r['malformed'] and 'damaged' in r['malformed'].get('bad',''),r['malformed'])
        chk('1 place token in the fragment not accepted',r['fragment'] and 'bad' in r['fragment'],r['fragment'])
        chk('1 ll= view link refused',r['ll'] and 'only shows where the map was looking' in r['ll'].get('bad',''))
        chk('1 api=1 query and maps.google.co.uk q= accepted',r['api'].get('kind')=='link' and r['mapsdomain'].get('kind')=='link',(r['api'],r['mapsdomain']))
        chk('1 place token outside a /maps/place/ link not accepted',r['notplace'] and 'bad' in r['notplace'],r['notplace'])
        await pg.fill('#toIn',L['malformed']); await pg.wait_for_timeout(700)
        chk('2 damaged link in the box: message, no error',"damaged" in await pg.inner_text('#toSug') and not errs,errs)
        # ---------- pin lifecycle
        await pg.fill('#toIn','50.8806, -2.8946'); await pg.wait_for_selector('#toSug button[data-i]'); await pg.click('#toSug button[data-i]'); await pg.wait_for_timeout(200)
        chk('3 coordinate destination: one pin on the map',await pins(pg)==1)
        await pg.click('#favChips button[data-i]'); await pg.wait_for_timeout(200)   # Home favourite
        chk('3 a different destination (favourite) removes the pin',await pins(pg)==0 and await pg.evaluate("toSel&&toSel.name==='Home'"))
        await pg.fill('#toIn','50.8806, -2.8946'); await pg.wait_for_selector('#toSug button[data-i]'); await pg.click('#toSug button[data-i]'); await pg.wait_for_timeout(200)
        await pg.evaluate("clearPlan()"); await pg.wait_for_timeout(100)
        chk('3 Clear removes the pin',await pins(pg)==0)
        await pg.fill('#fromIn','50.7000, -3.4000'); await pg.wait_for_selector('#fromSug button[data-i]'); await pg.click('#fromSug button[data-i]'); await pg.wait_for_timeout(200)
        chk('4 a coordinate START never makes a destination pin',await pins(pg)==0)
        await pg.evaluate("()=>{fromSel=null;$('fromIn').value=''}")
        await pg.fill('#toIn','Bicton'); await pg.wait_for_selector('#toSug button[data-i]'); await pg.click('#toSug button[data-i]')
        await pg.click('#routeBtn'); await pg.click('#lsOk'); await pg.wait_for_selector('.rt'); await pg.wait_for_timeout(300)
        await pg.evaluate("clearPlan()"); await pg.fill('#toIn','50.6290, -3.4000'); await pg.wait_for_selector('#toSug button[data-i]'); await pg.click('#toSug button[data-i]'); await pg.wait_for_timeout(200)
        await pg.click('#routeBtn'); await pg.click('#lsOk'); await pg.wait_for_selector('.rt'); await pg.wait_for_timeout(300)
        chk('5 planned route: only the route\'s own markers (no extra pin)',await pg.evaluate("!pinMk"))
        await pg.evaluate("clearPlan()")
        # ---------- stale search controls
        state={'delay':0,'n':0,'adelay':0}
        async def srch(r):
            u=r.request.url
            if 'autosuggest' in u and state['adelay']: await asyncio.sleep(state['adelay'])
            if 'discover' in u:
                q=urllib.parse.parse_qs(urllib.parse.urlparse(u).query)['q'][0]; state['n']+=1; n=state['n']
                if state['delay'] and 'Alpha' in q: await asyncio.sleep(state['delay'] if n==1 else 0.2)
                return await r.fulfill(json={"items":[{"title":q+" yard #"+str(n),"address":{"label":"x"},"position":{"lat":50.88,"lng":-2.89}}]})
            return await r.fallback()
        await pg.route('**/*search.hereapi.com/**',srch)
        await pg.fill('#toIn','Bicton'); await pg.wait_for_selector('#toSug button[data-i]')
        h=await pg.query_selector('#toSug button[data-i]')
        await pg.fill('#toIn','Bicton Bravo'); n_old=await pg.locator('#toSug button').count()
        await h.evaluate("b=>b.click()"); await pg.wait_for_timeout(100)
        chk('6 typing again clears old buttons at once; an old button does nothing',n_old==0 and await pg.evaluate("toSel===null"),n_old)
        state['adelay']=1.0; await pg.fill('#toIn','Somewhere slow'); await pg.wait_for_timeout(400)
        await pg.click('#favChips button[data-i]'); await pg.wait_for_timeout(1300)
        chk('7 favourite picked while a search is in flight: list stays closed, favourite kept',await pg.inner_text('#toSug')=='' and await pg.evaluate("toSel&&toSel.name==='Home'"))
        state['adelay']=0; state['delay']=1.0
        await pg.fill('#toIn','Alpha one'); await pg.wait_for_selector('#toSug button[data-more]'); await pg.click('#toSug button[data-more]'); await pg.wait_for_timeout(100)
        await pg.evaluate("clearPlan()"); await pg.wait_for_timeout(1300)
        chk('7 Clear while Search more is in flight: nothing comes back',await pg.inner_text('#toSug')=='')
        state['n']=0; state['delay']=2.0
        await pg.fill('#toIn','Alpha place'); await pg.wait_for_selector('#toSug button[data-more]'); await pg.click('#toSug button[data-more]'); await pg.wait_for_timeout(100)
        await pg.fill('#toIn','Bravo place'); await pg.wait_for_timeout(50)
        await pg.fill('#toIn','Alpha place'); await pg.wait_for_selector('#toSug button[data-more]'); await pg.click('#toSug button[data-more]')
        await pg.wait_for_timeout(2600); t=await pg.inner_text('#toSug')
        chk('8 overlapping A -> B -> A: only the latest A answer shown','yard #2' in t and 'yard #1' not in t,t[:120])
        chk('errors',not errs,errs); await ctx.close(); await b.close()
asyncio.run(main())
