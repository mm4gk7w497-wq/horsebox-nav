import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
# ChatGPT re-review of PR #26 (ba4274b): the remaining programmatic trip changes (My location, pick start on map,
# Swap, Shows -> Drive there / Drive home) cancel searches in flight and remove an old destination pin.
exec(open('run39.py').read().split("\nasync def main")[0])
async def pins(pg): return await pg.evaluate("document.querySelectorAll('#pmap .pin').length")
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        M.update(via='ok',urls=[],n400=False,dimp=0,drt=0,imp400=False,fuelfail=False)
        ctx,pg,errs=await mk(b)
        await pg.evaluate("()=>{S.home={lat:50.62,lng:-3.41,name:'Home'};S.venues.push({id:'v1',name:'Bicton Arena',lat:50.64,lng:-3.30});S.comps.push({id:'c1',venueId:'v1',time:'10:00',leaveAt:new Date(Date.now()+864e5).toISOString()});renderFavs()}")
        state={'slow':''}
        async def srch(r):
            u=r.request.url; q=urllib.parse.parse_qs(urllib.parse.urlparse(u).query).get('q',[''])[0]
            if state['slow'] and state['slow'] in q: await asyncio.sleep(1.2)
            if 'autosuggest' in u or 'discover' in u:
                return await r.fulfill(json={"items":[{"title":q+" result","resultType":"place","address":{"label":q+" result"},"position":{"lat":50.7,"lng":-3.2}}]})
            return await r.fallback()
        await pg.route('**/*search.hereapi.com/**',srch)
        async def dest(t='Exmouth'):
            await pg.fill('#toIn',t); await pg.wait_for_selector('#toSug button[data-i]'); await pg.click('#toSug button[data-i]'); await pg.wait_for_timeout(150)
        async def slow_from(word):
            state['slow']=word; await pg.fill('#fromIn',word+' start'); await pg.wait_for_timeout(450)   # past the debounce, reply pending
        async def after(): await pg.wait_for_timeout(1400); state['slow']=''; return await pg.inner_text('#fromSug')
        # 1 My location while a start search is pending
        await dest(); await slow_from('Slowa')
        await pg.evaluate("$('fromPin').click()"); await pg.click('#fromMe')
        chk('1 My location: pending start search never shows',await after()=='' and await pg.evaluate("fromSel===null&&$('fromIn').value===''"))
        # 2 pick start on map while a start search is pending
        await slow_from('Slowb'); await pg.evaluate("$('fromPin').click()"); await pg.click('#fromMap')
        t=await after(); await pg.evaluate("pmap.fire('click',{latlng:L.latLng(50.70,-3.40)})")
        chk('2 Pick on map: pending start search never shows, pinned start kept',t=='' and await pg.inner_text('#fromSug')=='' and await pg.evaluate("fromSel&&fromSel.name==='Pinned point'"))
        # 3 Swap while a start search is pending
        await slow_from('Slowc'); await pg.click('#swapBtn')
        chk('3 Swap (typing cleared the start, so it is My location): pending search never shows; swapped trip kept',await after()=='' and await pg.evaluate("toSel.name==='My location'&&fromSel&&fromSel.name==='Exmouth result'"),await pg.evaluate("[toSel&&toSel.name,fromSel&&fromSel.name]"))
        # 4 Drive there while a destination search is pending
        await pg.evaluate("clearPlan()"); state['slow']='Slowd'; await pg.fill('#toIn','Slowd place'); await pg.wait_for_timeout(450)
        await pg.evaluate("goDrive(S.comps[0],false)"); await pg.wait_for_timeout(1400); state['slow']=''
        chk('4 Drive there: pending destination search never shows, venue kept',await pg.inner_text('#toSug')=='' and await pg.evaluate("toSel.venueId==='v1'"))
        await pg.evaluate("()=>{const c=$('lsCancel')||[...document.querySelectorAll('#loadSheet button')].find(b=>/cancel/i.test(b.textContent));if(c)c.click()}")
        # 5 Drive home while a destination search is pending
        await pg.evaluate("clearPlan()"); state['slow']='Slowe'; await pg.fill('#toIn','Slowe place'); await pg.wait_for_timeout(450)
        await pg.evaluate("goDrive(S.comps[0],true)"); await pg.wait_for_timeout(1400); state['slow']=''
        chk('5 Drive home: pending destination search never shows, Home kept',await pg.inner_text('#toSug')=='' and await pg.evaluate("toSel.name==='Home'"))
        await pg.evaluate("()=>{const c=$('lsCancel')||[...document.querySelectorAll('#loadSheet button')].find(b=>/cancel/i.test(b.textContent));if(c)c.click()}")
        # 6 old coordinate pin -> Drive there with planning cancelled / failed
        await pg.evaluate("clearPlan()"); await pg.evaluate("show('plan')")
        await pg.fill('#toIn','50.8806, -2.8946'); await pg.wait_for_selector('#toSug button[data-i]'); await pg.click('#toSug button[data-i]'); await pg.wait_for_timeout(150)
        p0=await pins(pg)
        await pg.evaluate("goDrive(S.comps[0],false)"); await pg.wait_for_timeout(100)
        chk('6 Drive there removes the old coordinate pin at once',p0==1 and await pins(pg)==0,(p0,await pins(pg)))
        await pg.evaluate("()=>{const c=$('lsCancel')||[...document.querySelectorAll('#loadSheet button')].find(b=>/cancel/i.test(b.textContent));if(c)c.click()}"); await pg.wait_for_timeout(200)
        chk('6 still no pin after planning is cancelled',await pins(pg)==0 and await pg.evaluate("!pinMk"))
        await pg.evaluate("clearPlan()"); await pg.fill('#toIn','50.8806, -2.8946'); await pg.wait_for_selector('#toSug button[data-i]'); await pg.click('#toSug button[data-i]'); await pg.wait_for_timeout(150)
        await pg.route('**/router.hereapi.com/**',lambda r:r.fulfill(status=500,json={"title":"fail"}))
        await pg.evaluate("goDrive(S.comps[0],false)"); await pg.wait_for_timeout(100)
        if await pg.locator('#lsOk').is_visible(): await pg.click('#lsOk')
        await pg.wait_for_timeout(800)
        chk('6 still no pin when planning fails',await pins(pg)==0 and await pg.evaluate("!pinMk"))
        chk('errors',not errs,errs); await ctx.close(); await b.close()
asyncio.run(main())
