"""python dev/page.py W H lang 'section[:frac]' ... : stills of the real page, stepped by hand."""
import sys,asyncio
from playwright.async_api import async_playwright as P
W,H,L=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
async def m():
  async with P() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=await b.new_page(viewport={'width':W,'height':H},has_touch=W<600); pg.on('console',lambda m:'GL Driver' in m.text or print('LOG',m.text[:600])); pg.on('pageerror',lambda e:print('ERR',e)); pg.on('response',lambda r:r.status>=400 and print(r.status,r.url))
    await pg.goto(f'http://localhost:8123/index.html?hold&lang={L}',timeout=60000); 
    for _ in range(300):
      if await pg.evaluate('!!(window.harbour&&harbour.set===1)'): break
      await asyncio.sleep(.3)
    print('overflow',await pg.evaluate('document.documentElement.scrollWidth-innerWidth'))
    for a in sys.argv[4:]:
      s,_,f=a.partition(':'); await pg.evaluate('''async([s,f])=>{document.documentElement.style.scrollBehavior="auto";const e=isNaN(s)?document.querySelector(s):document.querySelectorAll(".sec")[+s];const r=e.getBoundingClientRect();scrollTo(0,scrollY+r.top+f*r.height);await new Promise(q=>setTimeout(q,120));const w=harbour;w.jump=true;w.tide=w.want;w.step(.8);w.jump=true;w.step(.8);w.draw()}''',[s,float(f or 0)])
      await pg.screenshot(path=f'/tmp/p{W}{L}{s.strip("#")}.png')
    await b.close()
asyncio.run(m())
