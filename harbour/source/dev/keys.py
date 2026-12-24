"""Aboard with reduced motion and only a keyboard; Back button; every tap target; aboard by tapping the boat; second visit restocked."""
import asyncio
from playwright.async_api import async_playwright as P
A=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']
async def m():
  async with P() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=A); c=await b.new_context(viewport={'width':1000,'height':600},reduced_motion='reduce'); pg=await c.new_page(); bad=[]
    pg.on('pageerror',lambda e:bad.append(str(e)[:300]))
    await pg.goto('http://localhost:8124/harbour/?lang=en')
    async def until(js):
      for _ in range(240):
        if await pg.evaluate(js): return
        await asyncio.sleep(.2)
      raise Exception('never '+js)
    await until('document.body.classList.contains("on")'); await pg.evaluate('window.D=harbour.draw.bind(harbour);harbour.draw=()=>{};0'); await until('harbour.all===true')
    await pg.evaluate('document.querySelector("#nightshift").scrollIntoView()'); await asyncio.sleep(1); await pg.focus('#nightshift .plain'); await pg.keyboard.press('Enter'); await asyncio.sleep(.5)
    A_='document.activeElement.textContent.trim().slice(0,40)+"|"+document.activeElement.id'; print('in:',await pg.evaluate(A_))
    seq=[]
    for _ in range(16): await pg.keyboard.press('Tab'); seq.append(await pg.evaluate(A_))
    print(seq); print(await pg.evaluate('JSON.stringify({c:harbour.cam.position,b:harbour.boats[5].g.position,v:harbour.boats[5].g.visible,k:harbour.visit.k,m:harbour.boats[5].g.matrixWorld.elements.slice(12),f:harbour.boats[5].un.uFade.value,at:harbour.at,a:harbour.boats[5].g.children.length})')); await pg.focus('#ab-goods button'); 
    await pg.evaluate('new Promise(q=>requestAnimationFrame(()=>{D();q()}))'); await pg.screenshot(path='/tmp/keys.png')
    for _ in range(9): await pg.keyboard.press('Enter'); await asyncio.sleep(.15)
    print('after 9:',await pg.evaluate('[document.querySelectorAll("#ab-slots .has").length,document.getElementById("ab-say").textContent,document.getElementById("ab-pay").textContent]'),await pg.evaluate(A_), 'slip',await pg.is_visible('#ab-slip'))
    print('box small:',await pg.evaluate('[...document.querySelectorAll("#aboard button,#aboard a")].filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.width<44||r.height<44)}).map(e=>e.id)'))
    await pg.keyboard.press('Escape'); await asyncio.sleep(.5); print('out:',await pg.evaluate(A_),await pg.evaluate('document.documentElement.className'))
    await pg.evaluate('harbour.boats[5].g.updateMatrixWorld(true)')
    q=await pg.evaluate('(()=>{const v=harbour.boats[5].g.position.clone();v.y+=2.4;v.z+=1;v.project(harbour.cam);return [(v.x+1)/2*innerWidth,(1-v.y)/2*innerHeight]})()'); await pg.mouse.click(*q); await asyncio.sleep(.5)
    print('tap boat:',await pg.evaluate('[document.documentElement.className,harbour.visit.items.filter(i=>i.gone).length,document.querySelectorAll("#ab-slots .has").length]')); await pg.go_back(); await asyncio.sleep(.4); 
    await pg.evaluate('document.querySelector("#yours").scrollIntoView()'); await asyncio.sleep(.6); await pg.check('[value=shop]'); await pg.click('#next'); await pg.fill('#f-name','Test Bakes'); await pg.check('[name=paint][value="2"]'); await asyncio.sleep(.6); await pg.evaluate('new Promise(q=>requestAnimationFrame(()=>{D();q()}))'); await pg.screenshot(path='/tmp/keys2.png'); print('built',await pg.evaluate('[harbour.mine.planks,harbour.mine.paint]')); print('back:',await pg.evaluate('[document.documentElement.className,location.href,scrollY>100]'),'BAD',bad); await b.close()
asyncio.run(m())
