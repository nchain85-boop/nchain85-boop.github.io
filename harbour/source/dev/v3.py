"""Opening, ripples, fish, kitten, send-off. v3.py part W H tag"""
import asyncio,sys
from playwright.async_api import async_playwright as P
Pt,W,H,T=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
A=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']
async def m():
  async with P() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=A); c=await b.new_context(viewport={'width':W,'height':H},has_touch=W<700,is_mobile=W<700); pg=await c.new_page(); bad=[]
    pg.on('pageerror',lambda e:bad.append(str(e)[:300])); pg.on('console',lambda m:m.type=='error' and '404' not in m.text and bad.append(m.text[:600]))
    await pg.route('**/api.web3forms.com/**',lambda r:r.fulfill(status=200,content_type='application/json',body='{"success":true}'))
    await pg.goto('http://localhost:8123/?lang=en')
    async def until(js):
      for _ in range(240):
        if await pg.evaluate(js): return
        await asyncio.sleep(.2)
      raise Exception('never '+js)
    await until('document.body.classList.contains("on")||document.body.classList.contains("flat")'); await pg.evaluate('document.documentElement.style.scrollBehavior="auto";window.D=harbour.draw.bind(harbour);window.S=harbour.step.bind(harbour);harbour.draw=()=>{};harbour.step=()=>{};0'); await until('harbour.all===true')
    async def run(s): await pg.evaluate('(n)=>{for(let i=0;i<n;i++)S(1/30)}',int(s*30))
    k=[0]
    async def shot():
      await pg.evaluate('new Promise(q=>requestAnimationFrame(()=>{D();q()}))'); await pg.screenshot(path=f'/tmp/w{T}{Pt}_{k[0]}.png'); k[0]+=1
    if Pt=='open':
      await pg.evaluate('harbour.intro=0;0')
      for s in (.1,1.2,1.2,1.2,2): await run(s); await shot()
    if Pt=='sail':
      await pg.evaluate('document.querySelector("#start,form").scrollIntoView()'); await asyncio.sleep(.5); await pg.check('[value=shop]'); await pg.check('[value=app]'); await pg.click('#next'); await pg.fill('#f-name','Test Bakes'); await pg.check('[name=paint][value="2"]'); await pg.click('#next'); await pg.fill('#f-about','Please ignore, a test.'); await pg.fill('#f-person','Tester'); await pg.fill('#f-email','tester@example.com'); await run(6); await pg.click('#next'); await until('!document.querySelector("#sent").hidden')
      for s in (6,3.5,3,4,5,5,4,4,5): await run(s); await shot(); print(T,await pg.evaluate('[harbour.sailT,harbour.sailK,harbour.lost]'))
    if Pt=='cat':
      await pg.evaluate('document.querySelector("#nightshift").scrollIntoView()'); await asyncio.sleep(.5); await run(8)
      for i in range(3): await pg.evaluate('harbour.life.pet();0'); await run(1.5)
      for s in (12,6,2,2): await run(s); await shot(); print(await pg.evaluate('[JSON.stringify([harbour.life.p,harbour.life.on,harbour.life.hop&&harbour.life.hop.k,harbour.life.v,harbour.life.h,harbour.life.cat.sit]),harbour.life.lead,harbour.life.p.x-harbour.boats[5].x,harbour.life.kit.g.visible,harbour.life.kit.g.position.x-harbour.boats[5].x]'))
    if Pt=='water':
      await pg.evaluate('document.querySelector("#halfwall").scrollIntoView()'); await asyncio.sleep(.5); await run(6)
      for i in range(6):
        if W<700: await pg.touchscreen.tap(W*.45,H*.55)
        else: await pg.mouse.click(W*.62,H*.86)
        await run(.45)
        if i in(1,4,5): await shot()
      await run(.4); await shot(); print(await pg.evaluate('document.getElementById("found").textContent'))
    print(T,Pt,'BAD',bad); await b.close()
asyncio.run(m())
