"""Step aboard each of the six boats you work on, use it, order, and leave. rooms.py W H lang tag [boat ...] ; pictures go to /tmp/r{tag}_{boat}_{n}.png"""
import asyncio,sys
from playwright.async_api import async_playwright as P
W,H,L,T=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4]; ONLY=sys.argv[5:] or ['freshcoat','cover','halfwall','thecore','keycraft','wideshade']; ORD=['freshcoat','cover','halfwall','thecore','keycraft','nightshift','wideshade']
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
    async def hit(x,y): await (pg.touchscreen.tap(x,y) if TOUCH else pg.mouse.click(x,y)); await asyncio.sleep(.1)
    async def at(js): # a point in the boat's own space, as a place on the screen
      return await pg.evaluate(f'(()=>{{const r=harbour.visit,c=harbour.cam.position.clone();c.set({js});c.applyMatrix4(r.b.g.matrixWorld).project(harbour.cam);return [(c.x+1)/2*innerWidth,(1-c.y)/2*innerHeight]}})()')
    async def tap(js): q=await at(js); print('  tap',[round(v) for v in q], await pg.evaluate('(q)=>document.elementFromPoint(q[0],q[1])?.tagName',q)); await hit(*q)
    async def chip(k): await pg.locator(f'#room [data-at="{k}"]').click(); await asyncio.sleep(.05)
    for f in ONLY:
      n=[0]
      async def shot(): await pg.evaluate('new Promise(q=>requestAnimationFrame(()=>{D();q()}))'); await pg.screenshot(path=f'/tmp/r{T}_{f}_{n[0]}.png'); n[0]+=1
      say=lambda: pg.evaluate('[document.getElementById("rm-say").textContent,document.getElementById("rm-price").textContent,document.getElementById("rm-sub").textContent].join(" / ")')
      i=ORD.index(f); await pg.evaluate(f'document.getElementById("{f}").scrollIntoView()'); await asyncio.sleep(.5); await until(f'!!harbour.boats[{i}]'); await run(3); await shot(); await pg.click(f'#{f} .plain'); await until('document.documentElement.classList.contains("desk")'); await run(5); await shot()
      if f=='freshcoat':
        await chip('t1'); await asyncio.sleep(.1); await run(1)
        for q in ('-.30,r.tiers[0][2],.74','.05,r.tiers[0][2],.82','.42,r.tiers[0][2],.70','.12,r.tiers[1][2],.2'): await tap(q)
        await chip('odaisy')
        for q in ('-.45,r.base+.45,.91','.02,r.base+.40,1.018','-.18,r.base+1.25,.63'): await tap(q)
        await chip('ocandle'); await tap('.02,r.base+.6,1.018'); print('  ',await say())
        for _ in range(4): await chip('add')
        await chip('ocherry'); await chip('add'); await chip('t0'); await chip('ocornflower'); await run(3)
      if f=='cover':
        await chip('oY'); print('  ',await say(), await pg.is_disabled('#rm-act')); await chip('oD'); print('  ',await say()); await pg.click('#rm-act'); await run(3); await shot(); print('  ',await say()); await tap('1.72,r.Y+.82,.3'); await run(4); print('  ',await say())
      if f=='halfwall':
        await tap('-1.05,r.Y+.66,-.5'); await run(2.5); print('  ',await say()); await shot(); await chip('t1'); await chip('o0'); await chip('t2'); await chip('o0'); await chip('t3'); await chip('o1'); await chip('t4'); await chip('o3'); await run(4)
      if f=='thecore':
        await tap('1.2*Math.sin(.6),r.h+.4,.95*Math.cos(.6)'); await run(5); print('  ',await say()); await shot(); await chip('rise'); await run(4); await chip('ohigh'); await run(5)
      if f=='keycraft':
        await pg.evaluate('window.K=[];const o=harbour.onkey;harbour.onkey=(c)=>{K.push(c);o(c)};0'); await tap('(r.b.keys[52][0]+r.b.keys[52][1])/2,r.b.keys[52][4],(r.b.keys[52][2]+r.b.keys[52][3])/2'); await run(.1); await pg.keyboard.press('h'); await pg.keyboard.press('j'); await run(.08); await shot(); print('   keys',await pg.evaluate('K')); await chip('omidnight'); await chip('t1'); await chip('ored'); await chip('t2'); await run(3)
      if f=='wideshade':
        await chip('obell'); await chip('t1'); await chip('obrass'); await run(3); await shot(); await tap('0,r.Y+2.1,.8'); await run(2); await shot(); await chip('t2'); await chip('o4000'); await chip('t0'); await chip('odisc'); await chip('t3'); await chip('o1000'); await run(3)
      print('  ',await say()); await shot(); await pg.click('#rm-act'); await asyncio.sleep(1.1); await shot(); print(f,(await pg.inner_text('#rm-slip')).replace('\n',' | ')); await pg.evaluate('harbour.visit.turn(.4,.1)')
      if W<700: await pg.go_back()
      else: await pg.keyboard.press('Escape')
      await asyncio.sleep(.3); await run(3); await shot(); print('  ',await pg.evaluate('[document.documentElement.className,harbour.visit.k,document.activeElement.textContent,history.state]'))
    print(T,'BAD',bad); await b.close()
asyncio.run(m())
