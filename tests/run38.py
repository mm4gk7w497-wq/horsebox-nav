import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
# Owner feedback 17 Dec 2026 (evening): choose a clearer voice; search couldn't find "Chard Equestrian";
# "difficult turns" made HERE avoid an ordinary junction near home.
exec(open('run35.py').read().split("\nasync def main")[0])
FAKE_VOICES="""
(()=>{const V=[['Samantha','en-US'],['Daniel','en-GB'],['Kate (Enhanced)','en-GB'],['Moira','en-IE'],['Thomas','fr-FR'],['Karen','en-AU']]
  .map(([n,l],i)=>({name:n,lang:l,voiceURI:'com.apple.voice.'+i+'.'+n,localService:true,default:i===0}));
  window._spoke=[];window.SpeechSynthesisUtterance=function(t){this.text=t;this.lang='';this.voice=null;this.rate=1;};
  Object.defineProperty(window,'speechSynthesis',{configurable:true,value:{getVoices:()=>V,speak:u=>window._spoke.push({t:u.text,v:u.voice&&u.voice.name,r:u.rate,l:u.lang}),cancel(){},onvoiceschanged:null}});})();
"""
DISC={"items":[{"title":"Chard Equestrian","address":{"label":"Whitehouse Farm, Cricket St Thomas, Chard TA20 4PB"},"position":{"lat":50.8806,"lng":-2.8946}},{"title":"Chard Equestrian","address":{"label":"Whitehouse Farm, Cricket St Thomas, Chard TA20 4PB"},"position":{"lat":50.88061,"lng":-2.89461}}]}
OSM=[{"name":"Chard Equestrian Centre","display_name":"Chard Equestrian Centre, Cricket St Thomas, Somerset, England","lat":"50.8809","lon":"-2.8950"},
     {"name":"Chard Equestrian","display_name":"Chard Equestrian, Cricket St Thomas, Somerset, England","lat":"50.8806","lon":"-2.8946"}]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        M.update(via='ok',urls=[],n400=False,dimp=0,drt=0,imp400=False,fuelfail=False)
        ctx,pg,errs=await mk(b)
        # extra fake services for this test
        async def extra(r):
            u=r.request.url; M['urls'].append(u)
            if 'discover.search.hereapi.com' in u: return await r.fulfill(json=DISC)
            if 'nominatim.openstreetmap.org' in u: return await r.fulfill(json=OSM)
            return await r.fallback()
        await pg.route('**/discover**',extra); await pg.route('**nominatim**',extra)
        await pg.add_init_script(FAKE_VOICES); await pg.reload(); await pg.wait_for_timeout(600)
        # voices
        await pg.click('.tabs button[data-v=truck]'); await pg.wait_for_timeout(300)
        opts=await pg.evaluate("[...$('voiceSel').options].map(o=>o.textContent)")
        chk('1 English voices listed, British first, French left out',opts and opts[0].startswith('Kate') and opts[1].startswith('Daniel') and not any('Thomas' in o for o in opts),opts)
        await pg.select_option('#voiceSel',label=[o for o in opts if o.startswith('Moira')][0]); await pg.wait_for_timeout(200)
        sp=await pg.evaluate("window._spoke.slice(-1)[0]")
        chk('2 picking a voice saves it and plays a sample in it',sp and sp['v']=='Moira' and sp['l']=='en-IE' and 'turn left' in sp['t'] and 'Moira' in (await pg.evaluate("S.prefs.voiceURI") or ''),sp)
        await pg.select_option('#voiceRate','0.85'); await pg.wait_for_timeout(100); await pg.click('#voiceTest')
        sp=await pg.evaluate("window._spoke.slice(-1)[0]")
        chk('3 speed and Test voice',sp['r']==0.85 and sp['v']=='Moira',sp)
        await pg.reload(); await pg.wait_for_timeout(600)
        await pg.evaluate("()=>{muted=false;S.prefs.voice=true;speak('Rerouting.')}")
        sp=await pg.evaluate("window._spoke.slice(-1)[0]")
        chk('4 directions use the chosen voice and speed after a reload',sp['v']=='Moira' and sp['r']==0.85 and sp['t']=='Rerouting.',sp)
        await pg.click('.tabs button[data-v=plan]'); await pg.wait_for_timeout(200)
        # search: coordinates and Google Maps links
        M['urls']=[]; await pg.fill('#toIn','50.8806, -2.8946'); await pg.wait_for_selector('#toSug button'); t=await pg.inner_text('#toSug')
        chk('5 typed coordinates become a pin, no search request','Pin 50.88060, -2.89460' in t and not [u for u in M['urls'] if 'search.hereapi' in u],t[:60])
        await pg.fill('#toIn','https://www.google.com/maps/place/Chard+Equestrian/@50.8801,-2.8960,17z/data=!3m1!4b1!4m6!3m5!1s0x0:0x0!8m2!3d50.8806!4d-2.8946'); await pg.wait_for_timeout(600)
        t=await pg.inner_text('#toSug'); chk('6 Google Maps link: the place point (!3d!4d) is used','Pin 50.88060, -2.89460' in t,t[:60])
        await pg.click('#toSug button[data-i="0"]'); chk('6 pin becomes the destination',await pg.evaluate("toSel&&Math.abs(toSel.lat-50.8806)<1e-6"))
        # Search more places
        M['urls']=[]; await pg.fill('#toIn','Chard Equestrian'); await pg.wait_for_selector('#toSug button[data-more]')
        await pg.click('#toSug button[data-more]'); await pg.wait_for_timeout(700); t=await pg.inner_text('#toSug')
        chk('7 Search more places finds it in HERE places (no OpenStreetMap request)','HERE places' in t and 'Chard Equestrian' in t and not [u for u in M['urls'] if 'nominatim' in u],t[:200])
        n=await pg.evaluate("[...document.querySelectorAll('#toSug button[data-i]')].filter(x=>x.firstChild.textContent==='Chard Equestrian').length")
        chk('7 place shown once',n==1,n)
        chk('7 HERE place search counted in the usage meter',await pg.evaluate("usageNow().c.search")>=1)
        chk('7 tips shown after searching more','postcode' in t and 'long-press our map' in t)
        # drop a pin when there is no destination
        await pg.fill('#toIn',''); await pg.evaluate("()=>{toSel=null;clearPlan()}")
        await pg.evaluate("()=>pmap.fire('contextmenu',{latlng:L.latLng(50.8806,-2.8946)})"); await pg.wait_for_timeout(300)
        chk('8 long-press with no destination drops a pin there',await pg.evaluate("toSel&&toSel.name==='Dropped pin'&&$('toIn').value.startsWith('Dropped pin')"))
        # difficult turns
        chk('9 new install: difficult turns off',await pg.evaluate("S.prefs.turns===false"))
        M['urls']=[]; await pg.click('#routeBtn'); await pg.click('#lsOk'); await pg.wait_for_selector('.rt'); await pg.wait_for_timeout(300)
        tu=[urllib.parse.unquote(u) for u in M['urls'] if 'transportMode=truck' in u and 'router.hereapi' in u]
        chk('9 not sent to HERE when off',tu and not any('difficultTurns' in u for u in tu))
        chk('errors',not errs,errs); await ctx.close()
        # 10: turned on, and HERE refuses it: route still found without it
        ctx,pg,errs=await mk(b)
        async def dt400(r):
            u=urllib.parse.unquote(r.request.url)
            if 'difficultTurns' in u: M['urls'].append(r.request.url); return await r.fulfill(status=400,json={"title":"Invalid value for avoid[features]"})
            return await r.fallback()
        await pg.route('**/v8/routes**',dt400)
        await pg.evaluate("()=>{S.prefs.turns=true;save()}"); M['urls']=[]
        await pg.fill('#toIn','Bicton'); await pg.wait_for_selector('#toSug button[data-i]'); await pg.click('#toSug button[data-i]')
        await pg.click('#routeBtn'); await pg.click('#lsOk'); await pg.wait_for_selector('.rt',timeout=8000); await pg.wait_for_timeout(300)
        tu=[urllib.parse.unquote(u) for u in M['urls'] if 'transportMode=truck' in u and 'router.hereapi' in u]
        chk('10 HERE refuses difficultTurns: planned without it, truck details kept',any('difficultTurns' in u for u in tu) and any('difficultTurns' not in u and 'vehicle[height]=320' in u and 'avoid[features]=uTurns' in u for u in tu),len(tu))
        chk('10 errors',not errs,errs); await ctx.close(); await b.close()
asyncio.run(main())
