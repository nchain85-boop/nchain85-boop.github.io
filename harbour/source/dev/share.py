"""Pictures for link previews, 1200 by 630 with no buttons. share.py season stop,stop ; go to /tmp/share_{season}_{n}.jpg"""
import asyncio,sys
from playwright.async_api import async_playwright as P
S,ST=sys.argv[1],sys.argv[2].split(',')
async def m():
  async with P() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=await b.new_page(viewport={'width':1200,'height':630})
    await pg.goto(f'http://localhost:8123/?season={S}'); n=0
    while not await pg.evaluate('document.body.classList.contains("on")') and n<150: await asyncio.sleep(.3); n+=1
    await pg.evaluate('document.documentElement.style.scrollBehavior="auto";window.D=harbour.draw.bind(harbour);window.S=harbour.step.bind(harbour);harbour.draw=()=>{};harbour.step=()=>{};0')
    for n,s in enumerate(ST):
      await pg.evaluate('(q)=>document.querySelector(q).scrollIntoView()',s); await asyncio.sleep(2.5)
      await pg.evaluate('for(let i=0;i<200;i++)S(1/30)'); await asyncio.sleep(2); await pg.evaluate('for(let i=0;i<60;i++)S(1/30)'); await pg.evaluate('for(const e of document.querySelectorAll("header,main,#hear,#found,.skip"))e.style.opacity=0')
      await pg.evaluate('new Promise(q=>requestAnimationFrame(()=>{D();q()}))'); await pg.screenshot(path=f'/tmp/share_{S}_{n}.jpg',type='jpeg',quality=86)
    await b.close()
asyncio.run(m())
