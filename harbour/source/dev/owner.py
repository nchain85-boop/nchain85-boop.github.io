"""The owner's side of each boat: order something, turn round, press every button, come back. owner.py W H lang tag [boat ...] ; pictures go to /tmp/o{tag}_{boat}_{n}.jpg"""
import asyncio,sys
from playwright.async_api import async_playwright as P
W,H,L,T=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4]; ORD=['freshcoat','cover','halfwall','thecore','keycraft','nightshift','wideshade']; ONLY=sys.argv[5:] or ORD
A=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']; TOUCH=W<700 or H<500
async def m():
  async with P() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=A); c=await b.new_context(viewport={'width':W,'height':H},has_touch=TOUCH,is_mobile=TOUCH); pg=await c.new_page(); bad=[]
    pg.on('pageerror',lambda e:bad.append(str(e)[:300])); pg.on('console',lambda m:m.type in('error','warning') and 'GL Driver' not in m.text and bad.append(m.text[:600]))
    await pg.goto(f'http://localhost:8123/?lang={L}')
    async def until(js):
      for _ in range(300):
        if await pg.evaluate(js): return
        await asyncio.sleep(.2)
      raise Exception('never '+js+str(bad))
    await until('document.body.classList.contains("on")||document.body.classList.contains("flat")'); await pg.evaluate('document.documentElement.style.scrollBehavior="auto";window.D=harbour.draw.bind(harbour);window.S=harbour.step.bind(harbour);harbour.draw=()=>{};harbour.step=()=>{};0')
    async def run(s): await pg.evaluate('(n)=>{for(let i=0;i<n;i++)S(1/30)}',int(s*30))
    async def click(q): await pg.locator(q).click(); await asyncio.sleep(.05)
    for f in ONLY:
      n=[0]; i=ORD.index(f)
      async def shot(): await pg.evaluate('new Promise(q=>requestAnimationFrame(()=>{D();q()}))'); await pg.screenshot(path=f'/tmp/o{T}_{f}_{n[0]}.jpg',type='jpeg',quality=88); n[0]+=1
      await pg.evaluate(f'document.getElementById("{f}").scrollIntoView()'); await until(f'!!harbour.boats[{i}]'+('&&!!harbour.boats[5].room' if i==5 else '')); await run(3); await click(f'#{f} .plain'); await until('document.documentElement.classList.contains("aboard")'); await run(4); pre='rm'
      if f=='freshcoat':
        for k in ('t1','add','add','add','odaisy','add','add','ocandle','add'): await click(f'#room [data-at="{k}"]')
      if f=='cover': await click('#room [data-at="oD"]'); await click('#rm-act'); await click('#rm-act')
      if f=='thecore': await click('#room [data-at="ofront"]')
      if f=='nightshift':
        pre='ab'
        for g in (0,4,9,14): await pg.evaluate(f'document.querySelectorAll("#ab-goods button")[{min(g,8)}]?.click()'); await run(2)
      await click(f'#{pre}-{"pay" if pre=="ab" else "act"}'); await asyncio.sleep(1); await shot(); await click(f'#{pre}-own'); await until('document.documentElement.classList.contains("owning")')
      await run(1.3); await shot(); await run(4); await shot(); print(f,await pg.evaluate('[document.getElementById("ow-who").textContent,document.getElementById("ow-say").textContent,harbour.stand.k,document.getElementById("ow-read").textContent]'))
      for _ in range(5):
        if await pg.evaluate('document.getElementById("ow-act").textContent===document.querySelector("#ow-back span").textContent'): break
        await click('#ow-act'); await asyncio.sleep(1.6); await run(.2); await shot(); print('  ',await pg.inner_text('#ow-say'))
      if W<700: await pg.go_back()
      else: await pg.keyboard.press('Escape')
      await asyncio.sleep(.3); await run(4); await shot(); print('  back',await pg.evaluate('[document.documentElement.className,harbour.stand.k,document.activeElement.id,history.state]')); await click(f'#{pre}-back'); await asyncio.sleep(.3); await run(3); print('  off',await pg.evaluate('[document.documentElement.className,harbour.visit.k,history.state]'))
    print(T,'BAD',bad); await b.close()
asyncio.run(m())
