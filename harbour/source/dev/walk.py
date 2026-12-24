"""The running page, walked through by scrolling: does the clock move, does the cat arrive, does anything complain?"""
import asyncio,sys
from playwright.async_api import async_playwright as P
W,H=int(sys.argv[1]),int(sys.argv[2])
async def m():
  async with P() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=await b.new_page(viewport={'width':W,'height':H}); bad=[]
    pg.on('console',lambda m:'GL Driver' in m.text or bad.append(m.text[:300])); pg.on('pageerror',lambda e:bad.append('ERR '+str(e)[:300])); pg.on('response',lambda r:r.status>=400 and bad.append(f'{r.status} {r.url}'))
    await pg.goto('http://localhost:8124/harbour/',timeout=60000)
    for _ in range(120):
      if await pg.evaluate('document.body.classList.contains("on")'): break
      await asyncio.sleep(.25)
    await pg.evaluate('document.documentElement.style.scrollBehavior="auto";window.D=harbour.draw.bind(harbour);harbour.draw=()=>{}')
    for _ in range(120):
      if await pg.evaluate('harbour.all===true'): break
      await asyncio.sleep(.25)
    await pg.click('#sound'); print('sound', await pg.evaluate('[sound.getAttribute("aria-pressed"),sound.textContent,sound.offsetHeight]'))
    for i in range(10):
      await pg.evaluate('(i)=>{const s=document.querySelectorAll(".sec")[i],r=s.getBoundingClientRect();scrollTo(0,scrollY+r.top+r.height*.1)}',i); await asyncio.sleep(2.2)
      r=await pg.evaluate('()=>{for(let i=0;i<360;i++)harbour.step(1/60);D();return [clock.textContent,harbour.hour.toFixed(2),harbour.cat.sit.toFixed(2),harbour.life.on,harbour.cat.g.position.toArray().map(v=>+v.toFixed(2)),harbour.cat.g.visible,harbour.rain.visible&&harbour.U.uRain.value.toFixed(2)]}'); print(i,r)
      if i in (2,4,5,8,9): await pg.evaluate('new Promise(q=>requestAnimationFrame(()=>{D();q()}))'); await pg.screenshot(path=f'/tmp/w{W}_{i}.png')
    await pg.evaluate('document.querySelector("#projects").scrollIntoView()'); await asyncio.sleep(.4); print('ashore', await pg.evaluate('[document.body.className,getComputedStyle(hear).visibility]'),'BAD',bad); await b.close()
asyncio.run(m())
