"""The whole visit, by hand: a phone and a computer. The enquiry is caught before it leaves; nothing is really sent."""
import sys,asyncio,json
from playwright.async_api import async_playwright as P
A=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']; bad=[]
def ok(n,v): print('ok  ' if v else 'FAIL',n); v or bad.append(n)
async def until(pg,js,s=40):
    for _ in range(int(s/.25)):
        if await pg.evaluate(js): return True
        await asyncio.sleep(.25)
    return False
async def visit(b,W,H,zh):
    c=await b.new_context(viewport={'width':W,'height':H},has_touch=W<600,is_mobile=W<600); pg=await c.new_page(); err=[]; sent=[]; T=f'{W}{"zh" if zh else "en"}'
    pg.on('console',lambda m:m.type in('error','warning') and 'GL Driver' not in m.text and err.append(m.text[:200])); pg.on('pageerror',lambda e:err.append(str(e)[:200])); pg.on('response',lambda r:r.status>=400 and 'web3forms' not in r.url and err.append(f'{r.status} {r.url}'))
    fail=[True]
    async def catch(r):
        sent.append(json.loads(r.request.post_data or '{}'));
        if fail[0]: fail[0]=False; await r.fulfill(status=500,body='{}',headers={'access-control-allow-origin':'*'})
        else: await r.fulfill(status=200,json={'success':True},headers={'access-control-allow-origin':'*'})
    await c.route('**/api.web3forms.com/**',catch)
    await pg.goto('http://localhost:8124/harbour/index.html',timeout=60000); ok(T+' opens',await until(pg,'document.body.classList.contains("on")')); await pg.evaluate('window.D=harbour.draw.bind(harbour);harbour.draw=()=>{}') # no graphics card here, so only the frames we look at are drawn
    if zh: await pg.click('#lang'); ok(T+' Chinese title',await pg.evaluate('document.documentElement.lang')=='zh-Hans')
    ok(T+' no sideways scroll',await pg.evaluate('document.documentElement.scrollWidth<=innerWidth'))
    small=await pg.evaluate('''[...document.querySelectorAll("a,button,input:not(.pot),select,textarea")].filter(e=>e.offsetParent&&!e.matches(".skip")).map(e=>[e.textContent.slice(0,20)||e.id||e.value,e.getBoundingClientRect()]).filter(([,r])=>r.width&&(r.height<44||r.width<44)).map(([t,r])=>t+" "+Math.round(r.width)+"x"+Math.round(r.height))'''); ok(T+f' tap sizes {small}',not small)
    ok(T+' tide out',await pg.evaluate('harbour.want<0'))
    await until(pg,'harbour.all===true',60); await pg.evaluate('document.documentElement.style.scrollBehavior="auto";document.querySelector("#cover").scrollIntoView()'); await asyncio.sleep(.5)
    ok(T+' tide in at Cover',await pg.evaluate('harbour.want>1.8&&Math.round(harbour.at.from+harbour.at.k)===3')); await pg.click('#cover button'); ok(T+' gap filled',await pg.evaluate('harbour.boats[1].on===1'))
    await pg.evaluate('document.querySelector("#keycraft").scrollIntoView()'); await asyncio.sleep(3)
    pt=await pg.evaluate('''(()=>{const w=harbour;for(let y=70;y<innerHeight*.7;y+=8)for(let x=20;x<innerWidth-20;x+=10){const h=w.pick(x,y);if(h&&h.who===4&&w.keyAt(w.boats[4],h.p)!=null&&document.elementFromPoint(x,y)?.id==="c")return[x,y]}return null})()'''); ok(T+f' a key under the finger {pt}',bool(pt))
    if pt:
        n=await pg.evaluate('harbour.boats[4].n'); await (pg.touchscreen.tap(*pt) if W<600 else pg.mouse.click(*pt)); await asyncio.sleep(.2); ok(T+' key pressed',await pg.evaluate('harbour.boats[4].n')>n)
    # the enquiry
    await pg.evaluate('document.querySelector("#yours").scrollIntoView()'); await asyncio.sleep(.3); await pg.click('#next'); ok(T+' asks for a need',await pg.is_visible('#e-needs'))
    await pg.check('[value=shop]'); await pg.check('[value=app]'); ok(T+' error clears',not await pg.is_visible('#e-needs')); await pg.click('#next'); await pg.fill('#f-name','Test Bakes 测试'); await pg.check('[name=paint][value="2"]'); await pg.click('#next'); await pg.click('#next')
    ok(T+' shows three errors',await pg.evaluate('document.querySelectorAll(".err:not([hidden])").length')==3); await pg.fill('#f-about','Please ignore, a test of the form.'); await pg.fill('#f-person','Tester'); await pg.fill('#f-email','tester@example.com')
    ok(T+' name on the boat',await pg.evaluate('harbour.mine.want.name==="Test Bakes 测试"&&harbour.mine.want.paint===2&&harbour.mine.want.gear.join()==="shop,app"'))
    await pg.evaluate('D()'); await pg.screenshot(path=f'/tmp/f_{T}_form.png'); await pg.click('#next'); ok(T+' failure is shown, words kept',await until(pg,'!document.querySelector("#e-send").hidden',6) and await pg.input_value('#f-person')=='Tester' and not await pg.evaluate('!!harbour.gone'))
    await pg.click('#next'); ok(T+' sent',await until(pg,'!document.querySelector("#sent").hidden',6)); ok(T+' launching',await pg.evaluate('harbour.gone===true')); await until(pg,'harbour.mine.slide===1',45); await asyncio.sleep(1.2); await pg.evaluate('D()'); await pg.screenshot(path=f'/tmp/f_{T}_sent.png'); 
    if len(sent)>1: print('   message:',repr(sent[1]['message'])[:260])
    ok(T+' two tries, both caught',len(sent)==2)
    # leaving and coming back
    await pg.evaluate('document.querySelector("#projects").scrollIntoView()'); await asyncio.sleep(1.5); await pg.screenshot(path=f'/tmp/f_{T}_list.png'); rows=await pg.evaluate('document.querySelectorAll("#list li").length'); held=await pg.evaluate('/ravenous|hamlet|ward field|shampooches|dcs/i.test(document.querySelector("#list").textContent)'); ok(T+f' list has {rows}, real shops left out',rows>20 and not held)
    await pg.goto('about:blank'); await pg.go_back(); ok(T+' back again',await until(pg,'document.body.classList.contains("on")&&harbour.ready')); 
    ok(T+f' no errors {err[:4]}',not [e for e in err if '500' not in e]); await c.close()
async def rest(b):
    c=await b.new_context(viewport={'width':390,'height':844},reduced_motion='reduce'); pg=await c.new_page(); await pg.goto('http://localhost:8124/harbour/index.html?flat'); await asyncio.sleep(1); ok('no-3D version has pictures',await pg.evaluate('document.body.classList.contains("flat")&&[...document.querySelectorAll(".shot")].every(i=>i.src)&&document.documentElement.scrollWidth<=innerWidth')); await pg.screenshot(path='/tmp/f_flat.png'); await pg.evaluate('document.querySelector("#cover").scrollIntoView()'); await asyncio.sleep(.6); await pg.screenshot(path='/tmp/f_flat2.png'); await c.close()
async def m():
  async with P() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=A); await asyncio.gather(visit(b,390,844,True),visit(b,1280,800,False),rest(b)) if len(sys.argv)<2 else await visit(b,*json.loads(sys.argv[1])); await b.close()
  print('BAD' if bad else 'ALL GOOD',bad)
asyncio.run(m())
