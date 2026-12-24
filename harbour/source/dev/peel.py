"""How it was made: open it, drag, use the keys, scroll on, put it back. peel.py W H lang tag ; pictures go to /tmp/p{tag}_{n}.jpg"""
import asyncio,sys
from playwright.async_api import async_playwright as P
W,H,L,T=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4]; TOUCH=W<700 or H<500
async def m():
  async with P() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); c=await b.new_context(viewport={'width':W,'height':H},has_touch=TOUCH,is_mobile=TOUCH); pg=await c.new_page(); bad=[]; n=[0]
    pg.on('pageerror',lambda e:bad.append(str(e)[:300])); pg.on('console',lambda m:m.type in('error','warning') and 'GL Driver' not in m.text and bad.append(m.text[:600]))
    await pg.goto(f'http://localhost:8123/?lang={L}')
    async def until(js):
      for _ in range(200):
        if await pg.evaluate(js): return
        await asyncio.sleep(.2)
      raise Exception('never '+js+str(bad))
    await until('document.body.classList.contains("on")'); await pg.evaluate('document.documentElement.style.scrollBehavior="auto";window.D=harbour.draw.bind(harbour);window.S=harbour.step.bind(harbour);harbour.draw=()=>{};harbour.step=()=>{};harbour.budget=1e5;0'); await until('!!harbour.boats[2]')
    async def shot(run=3): await pg.evaluate('(n)=>{for(let i=0;i<n;i++)S(1/30)}',int(run*30)); await asyncio.sleep(1.6); await pg.evaluate('new Promise(q=>requestAnimationFrame(()=>{D();q()}))'); await asyncio.sleep(.9); await pg.screenshot(path=f'/tmp/p{T}_{n[0]}.jpg',type='jpeg',quality=88); n[0]+=1
    at=lambda: pg.evaluate('[harbour.peeled,document.getElementById("pl-bar").getAttribute("aria-valuetext"),document.activeElement.id,document.getElementById("pl-n").textContent]')
    await pg.evaluate('document.querySelector(".fleet").scrollIntoView()'); await asyncio.sleep(.4); await shot(); await pg.click('#made'); await shot(); print(await at())
    await pg.evaluate('document.getElementById("freshcoat").scrollIntoView()'); await asyncio.sleep(.4); await shot(4)
    if not TOUCH: await pg.mouse.move(W*.2,H*.3); await pg.mouse.down(); await pg.mouse.move(W*.45,H*.3,steps=5); await pg.mouse.up()
    await pg.focus('#pl-bar'); await pg.keyboard.press('ArrowRight'); await pg.evaluate('document.getElementById("halfwall").scrollIntoView()'); await asyncio.sleep(.4); await shot(4); print(await at())
    await pg.focus('#pl-bar'); await pg.keyboard.press('Home'); await pg.evaluate('document.getElementById("thecore").scrollIntoView()'); await until('!!harbour.boats[3]'); await shot(4); print(await at())
    if TOUCH: await pg.go_back()
    else: await pg.keyboard.press('Escape')
    await asyncio.sleep(2.5); print('back',await pg.evaluate('[harbour.peeled,document.documentElement.className,document.getElementById("peel").hidden,history.state]')); print(T,'BAD',bad); await b.close()
asyncio.run(m())
