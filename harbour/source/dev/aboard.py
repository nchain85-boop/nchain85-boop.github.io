"""Step aboard, look round, shop, pay, leave. aboard.py W H lang tag"""
import asyncio,sys
from playwright.async_api import async_playwright as P
W,H,L,T=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4]
A=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']
async def m():
  async with P() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=A); c=await b.new_context(viewport={'width':W,'height':H},has_touch=W<700,is_mobile=W<700); pg=await c.new_page(); bad=[]
    pg.on('pageerror',lambda e:bad.append(str(e)[:300])); pg.on('console',lambda m:m.type in('error','warning') and 'GL Driver' not in m.text and bad.append(m.text[:600]))
    await pg.goto(f'http://localhost:8123/?lang={L}')
    async def until(js):
      for _ in range(240):
        if await pg.evaluate(js): return
        await asyncio.sleep(.2)
      raise Exception('never '+js)
    await until('document.body.classList.contains("on")||document.body.classList.contains("flat")'); await pg.evaluate('document.documentElement.style.scrollBehavior="auto";window.D=harbour.draw.bind(harbour);window.S=harbour.step.bind(harbour);harbour.draw=()=>{};harbour.step=()=>{};0'); await until('harbour.all===true')
    async def run(s): await pg.evaluate('(n)=>{for(let i=0;i<n;i++)S(1/30)}',int(s*30))
    k=[0]
    async def shot(n): await pg.evaluate('new Promise(q=>requestAnimationFrame(()=>{D();q()}))'); await pg.screenshot(path=f'/tmp/v{T}_{k[0]}.png'); k[0]+=1
    await pg.evaluate('document.querySelector("#nightshift").scrollIntoView()'); await asyncio.sleep(.6); await run(8); await shot('quay')
    await pg.click('#nightshift .plain'); await run(1.2); await shot('door'); await run(1.6); await shot('in')
    async def tapk(kind):
      q=await pg.evaluate('(k)=>{const v=harbour.visit,q=v.items.filter(i=>i.kind===k&&!i.gone).map(i=>{const c=i.c.clone().applyMatrix4(v.b.g.matrixWorld).project(harbour.cam);return [(c.x+1)/2*innerWidth,(1-c.y)/2*innerHeight]}).filter(p=>p[0]>20&&p[0]<innerWidth-20&&p[1]>70&&p[1]<innerHeight-190);return q[0]}',kind); 
      if not q: print(T,kind,'not in view'); return
      await (pg.touchscreen.tap(*q) if W<700 else pg.mouse.click(*q))
    await tapk('noodles'); await run(.6); await shot('hold'); await run(1); await tapk('rice'); await run(1.4); await tapk('catfood'); await run(8); await shot('cat')
    print(T,await pg.evaluate('[document.getElementById("ab-pay").textContent,document.getElementById("ab-slots").querySelectorAll(".has").length,document.getElementById("found").textContent]'))
    await pg.evaluate('harbour.visit.turn(2.9,0)'); await run(1.5); await shot('out'); await pg.evaluate('harbour.visit.turn(-2.9,0)'); await run(1.2)
    await pg.click('#ab-pay'); await asyncio.sleep(1.1); await shot('receipt'); print(T,(await pg.inner_text('#ab-slip')).replace('\n',' | '))
    if W<700: await pg.go_back()
    else: await pg.keyboard.press('Escape')
    await asyncio.sleep(.3); await run(3); await shot('back'); print(T,await pg.evaluate('[document.documentElement.className,location.href,harbour.visit.k,harbour.visit.items.some(i=>i.gone),document.activeElement.textContent,history.state]'),'BAD',bad); await b.close()
asyncio.run(m())
