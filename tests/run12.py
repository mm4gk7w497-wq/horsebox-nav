import os; APP=os.environ.get('APP_DIR',os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
import asyncio,json,copy
exec(open('run.py').read().split('async def main')[0])
crit=copy.deepcopy(route); crit['routes'][0]['sections'][0]['notices']=[{"title":"Violated vehicle restriction.","code":"violatedVehicleRestriction","severity":"critical"}]
state={'mode':'ok','delay':0}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx=await b.new_context(service_workers='block',viewport={'width':390,'height':844},geolocation={'latitude':50.6195,'longitude':-3.4137},permissions=['geolocation'],accept_downloads=True)
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        dialogs={'accept':True}
        pg.on('dialog',lambda d:asyncio.ensure_future(d.accept() if dialogs['accept'] else d.dismiss()))
        async def h(r):
            u=r.request.url
            if u.startswith('https://app.test/'): return await r.fulfill(path=APP+'/'+(u.split('/')[-1] or 'index.html'))
            if 'leaflet-rotate' in u: return await r.fulfill(path='node_modules/leaflet-rotate/dist/leaflet-rotate.js')
            if 'unpkg.com/leaflet' in u: return await r.fulfill(path='node_modules/leaflet/dist/'+u.split('/')[-1])
            if 'autosuggest' in u: return await r.fulfill(json=sug)
            if 'router.hereapi.com' in u:
                if 'transportMode=car' in u: return await r.fulfill(json=car)
                if state['delay']: await asyncio.sleep(state['delay'])
                return await r.fulfill(json=crit if state['mode']=='crit' else route)
            return await r.fulfill(status=204,body='')
        await pg.route('**/*',h)
        await pg.add_init_script("if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('hbnav.v1',JSON.stringify({apiKey:'SECRETKEY',mapStyle:'osm',truck:{h:3.2,w:2.5,l:8.2,axles:2,gross:12000,empty:9000,horseKg:550,horses:0,extras:300}}))}")
        await pg.goto('https://app.test/index.html')
        await pg.fill('#toIn','Bicton'); await pg.wait_for_selector('#toSug button'); await pg.click('#toSug button')
        # 1) overload: 5 horses + 500 kg
        await pg.click('#routeBtn'); await pg.wait_for_selector('#lsOk',state='visible')
        for _ in range(5): await pg.click('#hPlus')
        await pg.fill('#lsExtra','500'); await pg.dispatch_event('#lsExtra','input')
        print('1 OVERLOAD weight:',await pg.input_value('#lsWeight'),'| ok disabled:',await pg.evaluate("$('lsOk').disabled"),'|',(await pg.inner_text('#lsWeightHint'))[:120])
        await pg.evaluate("$('lsOk').disabled=false"); await pg.click('#lsOk',force=True); await pg.wait_for_timeout(200)
        print('  sheet still open after forced OK:',await pg.is_visible('#loadSheet'))
        # exact limit manual
        await pg.fill('#lsWeight','12000'); await pg.dispatch_event('#lsWeight','input')
        print('  exact 12000 allowed:',not await pg.evaluate("$('lsOk').disabled"))
        await pg.fill('#lsWeight','8000'); await pg.dispatch_event('#lsWeight','input')
        print('  below empty blocked:',await pg.evaluate("$('lsOk').disabled"),(await pg.inner_text('#lsWeightHint'))[-70:])
        await pg.fill('#lsWeight','11500'); await pg.dispatch_event('#lsWeight','input'); await pg.click('#lsOk'); await pg.wait_for_selector('.rt')
        print('  sent weight:',await pg.evaluate("routes[0].profile.cur"))
        # 2) truck changed after planning -> blocked
        await pg.click('#truckLine'); await pg.fill('#lsWeight','11000'); await pg.dispatch_event('#lsWeight','input'); await pg.click('#lsOk'); await pg.wait_for_timeout(200)
        print('2 STALE start button:',await pg.inner_text('#startBtn'),'|',await pg.inner_text('#planErr'))
        await pg.click('#startBtn'); await pg.wait_for_timeout(200); print('  drive started?',await pg.evaluate("!!N"))
        # 3) critical route: label + blocked; sim allowed
        state['mode']='crit'
        await pg.click('#routeBtn'); await pg.click('#lsOk'); await pg.wait_for_selector('.rt'); await pg.wait_for_timeout(200)
        print('3 CRIT card:',(await pg.inner_text('.rt'))[:60].replace('\n',' | '),'| start:',await pg.inner_text('#startBtn'),'| err:',(await pg.inner_text('#planErr'))[:70])
        await pg.click('#startBtn'); print('  real drive started?',await pg.evaluate("!!N"))
        await pg.click('#simBtn'); await pg.wait_for_timeout(300); print('  test drive allowed:',await pg.evaluate("!!N&&N.sim")); await pg.click('#endBtn')
        # 4) reroute: all critical -> keep route, degraded
        state['mode']='ok'
        await pg.fill('#toIn','Bicton'); await pg.wait_for_selector('#toSug button'); await pg.click('#toSug button')
        await pg.click('#routeBtn'); await pg.click('#lsOk'); await pg.wait_for_selector('.rt')
        await pg.click('#startBtn'); await pg.wait_for_timeout(500)
        state['mode']='crit'
        before=await pg.evaluate("N.r===routes[selIdx]")
        await pg.evaluate("reroute(N.last||[50.62,-3.41])"); await pg.wait_for_timeout(600)
        print('4 REROUTE crit: route kept',await pg.evaluate("N.r===routes[selIdx]"),'| degraded:',await pg.evaluate("N.degraded"),'| html:',await pg.evaluate("$('dChips').innerHTML"))
        # 5) late answer after drive ended
        state['mode']='ok'; state['delay']=1.5
        await pg.evaluate("N.rerouting=false;reroute(N.last||[50.62,-3.41])"); await pg.wait_for_timeout(200)
        await pg.click('#endBtn'); await pg.wait_for_timeout(2000); state['delay']=0
        print('5 LATE answer after end: N is',await pg.evaluate("N"),'| drive screen on:',await pg.evaluate("$('drive').classList.contains('on')"))
        # 6) weak + lost GPS
        await pg.fill('#toIn','Bicton'); await pg.wait_for_selector('#toSug button'); await pg.click('#toSug button')
        await pg.click('#routeBtn'); await pg.click('#lsOk'); await pg.wait_for_selector('.rt'); await pg.click('#startBtn'); await pg.wait_for_timeout(500)
        a0=await pg.evaluate("N.along")
        await pg.evaluate("onPos({coords:{latitude:N.r.coords[20][0],longitude:N.r.coords[20][1],accuracy:120,speed:10,heading:0},timestamp:Date.now()+5000})")
        print('6 WEAK: along unchanged',await pg.evaluate("N.along")==a0,'| gps:',await pg.evaluate("N.gps"),await pg.evaluate("$('dChips').innerHTML"))
        await pg.evaluate("N.lastFixAt=Date.now()-20000;gpsState()")
        print('  LOST state:',await pg.evaluate("N.gps"),await pg.evaluate("$('dChips').innerHTML"),'| banner dim:',await pg.evaluate("$('ban').style.opacity"))
        await pg.screenshot(path='gps_lost.png'); await pg.click('#endBtn')
        # 7) truck save rejects bad values
        await pg.click('.tabs button[data-v=truck]'); await pg.fill('#tH','7'); await pg.click('#saveTruck'); await pg.wait_for_timeout(200)
        print('7 BAD HEIGHT:',await pg.inner_text('#toast'),'| stored h:',await pg.evaluate("S.truck.h"))
        await pg.fill('#tH','3.2'); await pg.fill('#tE','13000'); await pg.click('#saveTruck'); await pg.wait_for_timeout(200)
        print('  EMPTY>GROSS:',await pg.inner_text('#toast'))
        await pg.fill('#tE','9000')
        # 8) backup without key
        dialogs['accept']=False
        async with pg.expect_download() as dl: await pg.click('#backupBtn')
        bk=json.load(open(await (await dl.value).path()))
        print('8 BACKUP key included:',bk['state']['apiKey']!='','| hasKey flag:',bk['hasKey'])
        print('ERRORS:',errs); await b.close()
asyncio.run(main())
