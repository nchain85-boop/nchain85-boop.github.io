"""The new parts with a keyboard only and with reduced motion: focus, Esc, Back, languages, tapping the stand's screen, and a season change."""
import asyncio,sys
from playwright.async_api import async_playwright as P
U=sys.argv[1] if len(sys.argv)>1 else 'http://localhost:8123/'; ok=[]; no=[]
def t(n,v,x=''): (ok if v else no).append(n); print('ok ' if v else 'NO ',n,x)
async def m():
  async with P() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); c=await b.new_context(viewport={'width':1100,'height':700},reduced_motion='reduce'); pg=await c.new_page(); bad=[]
    pg.on('pageerror',lambda e:bad.append(str(e)[:300])); pg.on('console',lambda m:m.type=='error' and '404' not in m.text and bad.append(m.text[:400]))
    J=pg.evaluate; K=pg.keyboard.press; await pg.goto(U)
    async def until(js):
      for _ in range(250):
        if await J(js): return
        await asyncio.sleep(.2)
      raise Exception('never '+js+str(bad))
    await until('document.body.classList.contains("on")'); await J('window.D=harbour.draw.bind(harbour);window.S=harbour.step.bind(harbour);harbour.draw=()=>{};harbour.step=()=>{};0')
    async def run(n=3): await J('(n)=>{for(let i=0;i<n;i++)S(0)}',n); await asyncio.sleep(.15)
    F=lambda: J('document.activeElement.id'); H=lambda: J('document.documentElement.className')
    await J('document.querySelector(".fleet").scrollIntoView()'); await asyncio.sleep(.3); await pg.focus('[data-season=summer]'); await K('Enter'); await run(); t('a season changes from the keyboard, at once in reduced motion',await J('harbour.season==="summer"&&harbour.sw.summer===1&&harbour.sw.winter===0'))
    await pg.focus('#made'); await K('Enter'); await asyncio.sleep(.4); t('peel opens and takes the focus',await F()=='pl-back' and 'peel' in await H()); await K('Tab'); t('the next stop is the line',await F()=='pl-bar'); await K('End'); await asyncio.sleep(.2); a=await J('harbour.peeled'); await K('Home'); await asyncio.sleep(.2); z=await J('harbour.peeled'); t('End and Home move it all the way',a==1 and z==0,(a,z))
    await pg.click('#lang'); t('it speaks the other language',await J('/线/.test(document.getElementById("pl-say").textContent)')); await pg.click('#lang')
    await pg.focus('#pl-bar'); await K('Escape'); await asyncio.sleep(.4); t('Esc puts it back and returns the focus',await F()=='made' and await H()=='' and await J('harbour.peeled')==1,(await F(),await H()))
    await J('document.getElementById("freshcoat").scrollIntoView()'); await asyncio.sleep(.3); await run(); await pg.focus('#freshcoat .plain'); await K('Enter'); await until('document.documentElement.classList.contains("desk")'); await run(); await pg.focus('#rm-act'); await K('Enter'); await asyncio.sleep(1.1)
    await pg.focus('#rm-own'); await K('Enter'); await until('document.documentElement.classList.contains("owning")'); await run(); t('the owner’s side opens and takes the focus',await F()=='ow-back'); t('the view is there at once in reduced motion',await J('harbour.stand.k')==1)
    await K('Tab'); t('the next stop is the one thing to do',await F()=='ow-act'); await K('Enter'); await asyncio.sleep(.2); t('it moves on',await J('document.getElementById("ow-act").textContent')=='Start baking'); t('a reader hears the screen',await J('/Two tiers/.test(document.getElementById("ow-read").textContent)'))
    await pg.click('#lang'); await asyncio.sleep(.1); t('the screen changes language',await J('/奶油/.test(document.getElementById("ow-read").textContent)')); await pg.click('#lang')
    q=await J('(()=>{const c=harbour.stand.s.getWorldPosition(harbour.cam.position.clone()).project(harbour.cam);return [(c.x+1)/2*innerWidth,(1-c.y)/2*innerHeight]})()'); await pg.mouse.click(*q); await asyncio.sleep(.2); t('a tap on the screen itself does it too',await J('document.getElementById("ow-act").textContent')=='It’s ready',q)
    await pg.focus('#ow-act'); await K('ArrowLeft'); t('arrows look round',await J('harbour.stand.wyaw')<0); await K('Escape'); await asyncio.sleep(.3); await run(); t('Esc goes back to your side, still aboard',await F()=='rm-own' and await H()=='aboard desk',(await F(),await H()))
    await pg.focus('#rm-own'); await K('Enter'); await asyncio.sleep(.3); await pg.go_back(); await asyncio.sleep(.3); t('Back does the same',await H()=='aboard desk'); await pg.focus('#rm-own'); await K('Enter'); await asyncio.sleep(.3); await pg.click('#ow-back'); await asyncio.sleep(.3); await pg.go_back(); await asyncio.sleep(.3); t('Back again leaves the boat',await H()=='',await H())
    small=await J('[...document.querySelectorAll("button,a")].filter(e=>e.offsetParent&&e.offsetHeight<44&&!e.closest(".skip")&&!e.classList.contains("skip")).map(e=>e.id||e.textContent)'); t('nothing to tap is under 44px',not small,small)
    print(len(ok),'ok',no,'BAD',bad); await b.close()
asyncio.run(m())
