"""Cat tap, reduced motion, no WebGL, leave and return, phone cat spots."""
import asyncio
from playwright.async_api import async_playwright as P
A=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']; URL='http://localhost:8124/harbour/'
async def until(pg,js):
  for _ in range(240):
    if await pg.evaluate(js): return
    await asyncio.sleep(.25)
  raise Exception('never: '+js)
async def ready(pg):
  await until(pg,'document.body.classList.contains("on")')
  await pg.evaluate('document.documentElement.style.scrollBehavior="auto";window.D=harbour.draw.bind(harbour);harbour.draw=()=>{}')
  await until(pg,'harbour.all===true')
def watch(pg,bad):
  pg.on('pageerror',lambda e:bad.append(str(e)[:200])); pg.on('console',lambda m:m.type=='error' and bad.append(m.text[:200]))
async def go(pg,i):
  await pg.evaluate('(i)=>{const r=document.querySelectorAll(".sec")[i].getBoundingClientRect();scrollTo(0,scrollY+r.top+r.height*.1)}',i); await asyncio.sleep(2)
  await pg.evaluate('()=>{for(let i=0;i<360;i++)harbour.step(1/60);D()}')
async def phone(b):
  bad=[];pg=await b.new_page(viewport={'width':390,'height':844},has_touch=True); watch(pg,bad); await pg.goto(URL); await ready(pg)
  for i in (2,5):
    await go(pg,i); await pg.evaluate('new Promise(q=>requestAnimationFrame(()=>{D();q()}))'); await pg.screenshot(path=f'/tmp/x{i}.png')
  await pg.goto('about:blank'); await pg.go_back(); await until(pg,'document.body.classList.contains("on")'); print('phone: returned ok, bad',bad)
async def tap(b):
  bad=[];pg=await b.new_page(viewport={'width':1280,'height':720}); watch(pg,bad); await pg.goto(URL); await ready(pg); await go(pg,2)
  q=await pg.evaluate('()=>{const c=harbour.cam,v=harbour.cat.g.position.clone();v.y+=.35;v.project(c);return [(v.x+1)/2*innerWidth,(1-v.y)/2*innerHeight]}')
  await pg.evaluate('window.N=0;const o=harbour.life.pet.bind(harbour.life);harbour.life.pet=(...a)=>{N++;return o(...a)};0'); await pg.mouse.click(*q); await asyncio.sleep(.5); print('cat tap at',q,'petted',await pg.evaluate('N'),'bad',bad)
async def still(b):
  bad=[];c=await b.new_context(viewport={'width':1280,'height':720},reduced_motion='reduce');pg=await c.new_page(); watch(pg,bad); await pg.goto(URL); await ready(pg); await go(pg,7)
  print('reduced: hour',await pg.evaluate('harbour.hour'),'bad',bad)
async def flat(p):
  b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--disable-gpu','--disable-3d-apis']);bad=[];pg=await b.new_page(viewport={'width':390,'height':844}); watch(pg,bad); await pg.goto(URL); await asyncio.sleep(5)
  print('flat:',await pg.evaluate('[document.body.className,hear.offsetHeight,getComputedStyle(hear).visibility,document.documentElement.scrollWidth,[...document.images].filter(i=>i.complete&&!i.naturalWidth).length]'),bad); await pg.screenshot(path='/tmp/x9.png'); await b.close()
async def m():
  async with P() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=A)
    for r in await asyncio.gather(phone(b),tap(b),still(b),flat(p),return_exceptions=True):
      if r: print('FAILED',repr(r)[:500])
    await b.close()
asyncio.run(m())
