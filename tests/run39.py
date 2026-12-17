import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
# ChatGPT review of PR #26 (2024141): links that aren't a place, search failures and stale results,
# voice availability, and the difficultTurns 400 path while planning.
exec(open('run38.py').read().split("\nasync def main")[0])
async def sheet(pg): return await pg.evaluate("getComputedStyle($('loadSheet')).display")!='none'
def voices_js(spec):
    return """(()=>{let V=%s.map(([n,l,loc],i)=>({name:n,lang:l,voiceURI:'v.'+n,localService:loc!==false,default:false}));window._setV=a=>{V=a.map(([n,l,loc])=>({name:n,lang:l,voiceURI:'v.'+n,localService:loc!==false}));if(speechSynthesis.onvoiceschanged)speechSynthesis.onvoiceschanged();};
  window._spoke=[];window.SpeechSynthesisUtterance=function(t){this.text=t;this.voice=null;this.rate=1;};
  Object.defineProperty(window,'speechSynthesis',{configurable:true,value:{getVoices:()=>V,speak:u=>window._spoke.push({t:u.text,v:u.voice&&u.voice.name}),cancel(){},onvoiceschanged:null}});})();"""%json.dumps(spec)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        M.update(via='ok',urls=[],n400=False,dimp=0,drt=0,imp400=False,fuelfail=False)
        ctx,pg,errs=await mk(b)
        # ---------- links and numbers
        cases={'typed':"50.8806, -2.8946",'place':"https://www.google.com/maps/place/Chard+Equestrian/@50.8700,-2.9100,15z/data=!3m1!4b1!4m6!3m5!1s0x1:0x2!8m2!3d50.8806!4d-2.8946",
          'view':"https://www.google.com/maps/@50.8806,-2.8946,15z",'q':"https://www.google.com/maps?q=50.8806,-2.8946",'short':"https://maps.app.goo.gl/AbCdEf123",
          'dir':"https://www.google.com/maps/dir/50.76,-3.39/50.88,-2.89",'range':"95.1, 10.2",'text':"Call 01460 220209 at 50.1",'other':"https://example.com/maps/@50.8,-2.9"}
        r=await pg.evaluate("(c)=>Object.fromEntries(Object.entries(c).map(([k,v])=>[k,parseCoords(v)]))",cases)
        chk('1 typed coordinates accepted',r['typed']=={'lat':50.8806,'lng':-2.8946,'kind':'typed'},r['typed'])
        chk('1 place link: the place point, not the view centre',r['place']['lat']==50.8806 and r['place']['kind']=='place',r['place'])
        chk('1 explicit q= coordinate accepted',r['q'] and r['q'].get('kind')=='link')
        chk('1 view-only link refused with a reason',r['view'] and 'only shows where the map was looking' in r['view'].get('bad',''),r['view'])
        chk('1 short link refused with what to do',r['short'] and 'Short links' in r['short'].get('bad',''))
        chk('1 directions link refused',r['dir'] and 'directions link' in r['dir'].get('bad',''))
        chk('1 out-of-range numbers refused',r['range'] and 'not a valid' in r['range'].get('bad',''))
        chk('1 arbitrary text / other sites ignored',r['text'] is None and r['other'] is None,(r['text'],r['other']))
        M['urls']=[]; await pg.fill('#toIn',cases['view']); await pg.wait_for_timeout(700); t=await pg.inner_text('#toSug')
        chk('2 view-only link in the box: message and tips, no pin, no search','only shows where the map was looking' in t and 'drop a pin' in t and not await pg.locator('#toSug button[data-i]').count() and not [u for u in M['urls'] if 'search.hereapi' in u],t[:90])
        await pg.fill('#toIn',cases['place']); await pg.wait_for_selector('#toSug button[data-i]'); await pg.click('#toSug button[data-i]'); await pg.wait_for_timeout(300)
        chk('2 picked pin is shown on the planning map to check the entrance',await pg.evaluate("!!pinMk&&Math.abs(pinMk.getLatLng().lat-50.8806)<1e-6"))
        # ---------- search: failure, stale, selection, nearby entrances
        state={'fail':False,'delay':0,'two':False}
        async def srch(r):
            u=r.request.url
            if 'autosuggest' in u and state['fail']: return await r.fulfill(status=500,body='x')
            if 'discover' in u:
                q=urllib.parse.parse_qs(urllib.parse.urlparse(u).query)['q'][0]
                if state['delay'] and 'Alpha' in q: await asyncio.sleep(state['delay'])
                items=[{"title":q+" yard","address":{"label":"Somewhere"},"position":{"lat":50.88,"lng":-2.89}}]
                if state['two']: items=[{"title":"Chard Equestrian","address":{"label":"Main gate"},"position":{"lat":50.8806,"lng":-2.8946}},{"title":"Chard Equestrian","address":{"label":"Lorry park"},"position":{"lat":50.8813,"lng":-2.8946}}]
                return await r.fulfill(json={"items":items})
            return await r.fallback()
        await pg.route('**/*search.hereapi.com/**',srch)
        await pg.evaluate("()=>{sugCache={};}"); state['fail']=True
        await pg.fill('#toIn','Nowhere Farm'); await pg.wait_for_timeout(700); t=await pg.inner_text('#toSug')
        chk('3 failed first search: error shown, Search more still offered',('500' in t or 'error' in t.lower()) and await pg.locator('#toSug button[data-more]').count()==1,t[:80])
        state['fail']=False; state['delay']=1.2
        await pg.fill('#toIn','Alpha place'); await pg.wait_for_selector('#toSug button[data-more]'); await pg.click('#toSug button[data-more]'); await pg.wait_for_timeout(100)
        await pg.fill('#toIn','Bravo place'); await pg.wait_for_selector('#toSug button[data-more]'); await pg.wait_for_timeout(1500); t=await pg.inner_text('#toSug')
        chk('4 late answer for an earlier query never shown',"Alpha place yard" not in t,t[:80])
        await pg.fill('#toIn','Alpha place'); await pg.wait_for_selector('#toSug button[data-more]'); await pg.wait_for_timeout(1500); t=await pg.inner_text('#toSug')
        chk('4 A -> B -> A: nothing stale reappears',"Alpha place yard" not in t and 'Searching' not in t,t[:80])
        await pg.click('#toSug button[data-more]'); await pg.wait_for_timeout(100); await pg.click('#toSug button[data-i]'); await pg.wait_for_timeout(1500)
        chk('5 picking a result while searching more: the list stays closed',await pg.inner_text('#toSug')=='')
        state['delay']=0; state['two']=True
        await pg.fill('#toIn','Chard Equestrian'); await pg.wait_for_selector('#toSug button[data-more]'); await pg.click('#toSug button[data-more]'); await pg.wait_for_timeout(500)
        n=await pg.evaluate("[...document.querySelectorAll('#toSug button[data-i]')].filter(x=>x.firstChild.textContent==='Chard Equestrian').length")
        chk('6 two entrances 80 m apart both shown',n==2,n)
        chk('1-6 errors',not errs,errs); await ctx.close()
        # ---------- voices
        ctx,pg,errs=await mk(b)
        await pg.add_init_script(voices_js([['Daniel','en-GB'],['Serena','en-GB',False]])); await pg.evaluate("()=>{S.prefs.voiceURI='v.Gone';save()}"); await pg.reload(); await pg.wait_for_timeout(600)
        await pg.click('.tabs button[data-v=truck]'); await pg.wait_for_timeout(300)
        note=await pg.inner_text('#voiceNote'); opts=await pg.evaluate("[...$('voiceSel').options].map(o=>o.textContent)")
        chk('7 saved voice missing: said so, a phone voice used',"isn't available" in note and 'Daniel' in note,note)
        chk('7 online voice labelled',any('Serena' in o and 'needs internet' in o for o in opts),opts)
        await ctx.close(); ctx,pg,errs=await mk(b)
        await pg.add_init_script(voices_js([])); await pg.reload(); await pg.wait_for_timeout(600)
        await pg.click('.tabs button[data-v=truck]'); await pg.wait_for_timeout(200)
        e0=await pg.evaluate("$('voiceSel').options[0].textContent")
        await pg.evaluate("_setV([['Serena','en-GB',false],['Kate','en-GB']])"); await pg.wait_for_timeout(200)
        e1=await pg.evaluate("[...$('voiceSel').options].map(o=>o.textContent)"); dv=await pg.evaluate("voice&&voice.name")
        chk('8 no voices yet: clear placeholder; late list fills the picker',"no English voices listed yet" in e0 and len(e1)==2,(e0,e1))
        chk('8 default prefers a voice on the phone (not online)',dv=='Kate',dv)
        chk('7-8 errors',not errs,errs); await ctx.close()
        # ---------- difficultTurns 400 while planning
        ctx,pg,errs=await mk(b)
        dt={'mode':'dt'}
        async def h400(r):
            u=urllib.parse.unquote(r.request.url)
            if 'transportMode=truck' not in u: return await r.fallback()
            if dt['mode']=='all': return await r.fulfill(status=400,json={"title":"Malformed request","cause":"bad"})
            if 'difficultTurns' in u: return await r.fulfill(status=400,json={"title":"Invalid value for avoid[features]"})
            if 'routingMode=short' in u: await asyncio.sleep(0.8)
            return await r.fallback()
        await pg.route('**/v8/routes**',h400)
        await pg.evaluate("()=>{S.prefs.turns=true;S.prefs.rmode='smooth';save()}"); M['urls']=[]
        await pg.fill('#toIn','Bicton'); await pg.wait_for_selector('#toSug button[data-i]'); await pg.click('#toSug button[data-i]')
        await pg.click('#routeBtn'); await pg.click('#lsOk'); await pg.wait_for_selector('.rt',timeout=10000); await pg.wait_for_timeout(1200)
        tu=[urllib.parse.unquote(u) for u in M['urls'] if 'transportMode=truck' in u and 'router.hereapi' in u]
        st=await pg.evaluate("({ref:dtRefused,n:routes.length,feed:S.feed.filter(f=>f.t==='Difficult turns not available').length})")
        chk('9 fast and short both retried without it, out of order: plan made, said once',st['ref'] and st['n']>=1 and st['feed']==1 and not errs,(st,errs))
        chk('9 only difficultTurns removed (uTurns, vehicle kept)',any('difficultTurns' not in u and 'avoid[features]=uTurns' in u and 'vehicle[height]=320' in u and 'vehicle[grossWeight]=12000' in u for u in tu))
        M['urls']=[]; await pg.click('#routeBtn'); await pg.wait_for_timeout(300)
        if await sheet(pg): await pg.click('#lsOk')
        await pg.wait_for_selector('.rt',timeout=10000); await pg.wait_for_timeout(1200)
        tu=[urllib.parse.unquote(u) for u in M['urls'] if 'transportMode=truck' in u and 'router.hereapi' in u]
        chk('10 next plan: difficultTurns not sent again this session',tu and not any('difficultTurns' in u for u in tu),len(tu))
        dt['mode']='all'; await pg.evaluate("clearPlan()"); await pg.fill('#toIn','Bicton'); await pg.wait_for_selector('#toSug button[data-i]'); await pg.click('#toSug button[data-i]')
        await pg.click('#routeBtn'); await pg.wait_for_timeout(300)
        if await sheet(pg): await pg.click('#lsOk')
        await pg.wait_for_timeout(2500); er=await pg.inner_text('#planErr')
        chk('11 permanent 400: HERE\'s own error shown, no crash','Malformed request' in er and not any('TypeError' in e for e in errs),(er,errs))
        chk('9-11 errors',not errs,errs); await ctx.close(); await b.close()
asyncio.run(main())
