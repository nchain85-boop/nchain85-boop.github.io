"""Changing the season on the page, then a walk past some boats in it. seasons.py W H lang tag season stop,stop ; pictures go to /tmp/q{tag}_{n}.jpg"""
import asyncio,sys
from playwright.async_api import async_playwright as P
W,H,L,T,S,ST=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4],sys.argv[5],sys.argv[6].split(','); TOUCH=W<700 or H<500; ORD=['freshcoat','cover','halfwall','thecore','keycraft','nightshift','wideshade']
async def m():
  async with P() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); c=await b.new_context(viewport={'width':W,'height':H},has_touch=TOUCH,is_mobile=TOUCH); pg=await c.new_page(); bad=[]; n=0
    pg.on('pageerror',lambda e:bad.append(str(e)[:300])); pg.on('console',lambda m:m.type in('error','warning') and 'GL Driver' not in m.text and bad.append(m.text[:600]))
    await pg.goto(f'http://localhost:8123/?lang={L}')
    async def until(js):
      for _ in range(250):
        if await pg.evaluate(js): return
        await asyncio.sleep(.2)
      raise Exception('never '+js+str(bad))
    await until('document.body.classList.contains("on")'); await pg.evaluate('document.documentElement.style.scrollBehavior="auto";window.D=harbour.draw.bind(harbour);window.S=harbour.step.bind(harbour);harbour.draw=()=>{};harbour.step=()=>{};0')
    print('starts in',await pg.evaluate('harbour.season')); await pg.evaluate('document.querySelector(".fleet").scrollIntoView()'); await asyncio.sleep(.3); await pg.click(f'[data-season={S}]')
    for s in ST:
      await pg.evaluate('(q)=>document.querySelector(q).scrollIntoView()',s if s[0] in '.#' else '#'+s); await asyncio.sleep(.3)
      if s in ORD: await until(f'!!harbour.boats[{ORD.index(s)}]&&harbour.done.has("g{ORD.index(s)}")')
      if s=='#yours': await until('!!harbour.mine')
      await pg.evaluate('(n)=>{for(let i=0;i<n;i++)S(1/30)}',120); await pg.evaluate('new Promise(q=>requestAnimationFrame(()=>{D();q()}))'); await pg.screenshot(path=f'/tmp/q{T}_{n}.jpg',type='jpeg',quality=88); n+=1
    print(T,await pg.evaluate('[...document.querySelectorAll("[data-season]")].map(e=>e.textContent+e.ariaPressed+" "+e.offsetWidth+"x"+e.offsetHeight).join()'),await pg.evaluate('document.documentElement.scrollWidth-innerWidth'),'BAD',bad); await b.close()
asyncio.run(m())
