"""The six work boats with reduced motion and only a keyboard: getting in, choosing, ordering, language, Esc; target sizes; and getting aboard by tapping the boat itself. deskkeys.py [base] [W H]"""
import asyncio,sys
from playwright.async_api import async_playwright as P
U=sys.argv[1] if len(sys.argv)>1 else 'http://localhost:8123/'; W,H=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (1000,640)
A=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']; ORD=['freshcoat','cover','halfwall','thecore','keycraft','nightshift','wideshade']
async def m():
  async with P() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=A); c=await b.new_context(viewport={'width':W,'height':H},reduced_motion='reduce'); pg=await c.new_page(); bad=[]
    pg.on('pageerror',lambda e:bad.append(str(e)[:300]))
    await pg.goto(U+'?lang=en')
    async def until(js):
      for _ in range(300):
        if await pg.evaluate(js): return
        await asyncio.sleep(.2)
      raise Exception('never '+js)
    await until('document.body.classList.contains("on")'); await pg.evaluate('window.D=harbour.draw.bind(harbour);harbour.draw=()=>{};0'); await until('harbour.all===true'); A_='(document.activeElement.textContent.trim().slice(0,24)+"|"+(document.activeElement.dataset.at||document.activeElement.id))'
    for f in ORD:
      if f=='nightshift': continue
      await pg.evaluate(f'document.getElementById("{f}").scrollIntoView()'); await asyncio.sleep(.5); await pg.focus(f'#{f} .plain'); await pg.keyboard.press('Enter'); await until('document.documentElement.classList.contains("desk")'); await asyncio.sleep(.4); inn=await pg.evaluate(A_)
      seq=[]
      for _ in range(40):
        await pg.keyboard.press('Tab'); a=await pg.evaluate(A_); seq.append(a)
        if a.endswith('|rm-open'): break
      small=await pg.evaluate('[...document.querySelectorAll("#room button,#room a")].filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.width<44||r.height<44)}).map(e=>e.textContent)'); over=await pg.evaluate('document.documentElement.scrollWidth>innerWidth')
      last=[a.split('|')[1] for a in seq if a.split('|')[1].startswith('o')][1]; await pg.focus(f'#room [data-at="{last}"]'); await pg.keyboard.press('Enter'); await asyncio.sleep(.2); kept=await pg.evaluate(A_)
      if f=='cover': await pg.focus('#rm-act'); await pg.keyboard.press('Enter'); await asyncio.sleep(.1); await pg.keyboard.press('Enter'); await asyncio.sleep(.1)
      if f=='freshcoat':
        await pg.focus('[data-at="add"]')
        for _ in range(26): await pg.keyboard.press('Enter'); await asyncio.sleep(.03)
        print('  26 adds:',await pg.evaluate('[harbour.visit.placed.length,document.getElementById("rm-say").textContent,document.getElementById("rm-price").textContent]'),await pg.evaluate(A_))
      if W>760: await pg.evaluate('document.getElementById("lang").click()'); zh=await pg.evaluate('[document.documentElement.lang,document.getElementById("rm-say").textContent,document.getElementById("rm-act").textContent]'); await pg.evaluate('document.getElementById("lang").click()')
      else: zh=''
      await pg.evaluate('new Promise(q=>requestAnimationFrame(()=>{D();q()}))'); await pg.screenshot(path=f'/tmp/dk_{f}.png')
      await pg.focus('#rm-act'); await pg.keyboard.press('Enter'); await asyncio.sleep(.2); slip=await pg.evaluate(A_); await pg.keyboard.press('Escape'); await asyncio.sleep(.5)
      print(f,'IN',inn,'| tabs',len(seq),seq[-1],'| small',small,'| wide',over,'| kept',last,kept,'|',zh,'| slip',slip,'| out',await pg.evaluate(A_),await pg.evaluate('document.documentElement.className'))
      i=ORD.index(f); q=await pg.evaluate(f'(()=>{{const v=harbour.boats[{i}].g.position.clone();v.y+={2.9 if f=='wideshade' else 1.9};v.z+=.6;v.project(harbour.cam);return [(v.x+1)/2*innerWidth,(1-v.y)/2*innerHeight]}})()'); await pg.mouse.click(*q); await asyncio.sleep(.6); print('  tap boat:',await pg.evaluate('[document.documentElement.className,document.getElementById("room").dataset.kind]')); await pg.go_back(); await asyncio.sleep(.4)
    print('BAD',bad,await pg.evaluate('[document.documentElement.className,document.getElementById("room").hidden]')); await b.close()
asyncio.run(m())
