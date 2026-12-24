"""Phone screens as they really appear: opening, stops, each form step, list, about. phone.py W H lang tag"""
import asyncio,sys
from playwright.async_api import async_playwright as P
W,H,L,T=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4]
A=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']
async def m():
  async with P() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=A); c=await b.new_context(viewport={'width':W,'height':H},has_touch=True,is_mobile=True,device_scale_factor=1); pg=await c.new_page(); bad=[]
    pg.on('pageerror',lambda e:bad.append(str(e)[:200])); await pg.route('**/api.web3forms.com/**',lambda r:r.fulfill(status=200,json={'success':True}))
    await pg.goto(f'http://localhost:8123/?lang={L}'); 
    for _ in range(200):
      if await pg.evaluate('document.body.classList.contains("on")'): break
      await asyncio.sleep(.25)
    await pg.evaluate('document.documentElement.style.scrollBehavior="auto";window.D=harbour.draw.bind(harbour);harbour.draw=()=>{};0')
    for _ in range(200):
      if await pg.evaluate('harbour.all===true'): break
      await asyncio.sleep(.25)
    k=[0]
    async def shot(n):
      await pg.evaluate('new Promise(q=>requestAnimationFrame(()=>{D();q()}))'); await pg.screenshot(path=f'/tmp/p{T}_{k[0]}.png'); k[0]+=1
      r=await pg.evaluate('''()=>{const o=[],q=[...document.querySelectorAll("a,button,input,select,textarea,label")].filter(e=>e.checkVisibility({visibilityProperty:true})&&!e.closest(".pot,.skip")&&!e.matches(".pot,.skip"));for(const e of q){const b=(e.closest(".picks label,.pots label")||e).getBoundingClientRect();if(b.width&&b.bottom>0&&b.top<innerHeight&&e.tagName!="LABEL"&&(b.height<44||b.width<44))o.push([e.id||e.textContent.slice(0,12),Math.round(b.width),Math.round(b.height)])}const f=document.querySelector("#form");return {small:o,over:document.documentElement.scrollWidth-innerWidth,form:[f.scrollHeight,f.clientHeight],h:Math.round(document.documentElement.scrollHeight/innerHeight)}}''')
      print(T,n,r)
    async def go(i,f=0):
      await pg.evaluate('([i,f])=>{const r=document.querySelectorAll(".sec")[i].getBoundingClientRect();scrollTo(0,scrollY+r.top+r.height*f)}',[i,f]); await asyncio.sleep(.5); await pg.evaluate('()=>{for(let i=0;i<240;i++)harbour.step(1/60)}')
    await shot('open')
    for i in (1,3,6,7): await go(i); await shot(f'stop{i}')
    await go(9,0); await shot('form0')
    await pg.evaluate('document.querySelector("#needs input").click();document.querySelector("#next").click()'); await asyncio.sleep(.3); await shot('form1')
    await pg.evaluate('document.querySelector("#next").click()'); await asyncio.sleep(.3); await shot('form2')
    await pg.evaluate('document.querySelector("#next").click()'); await asyncio.sleep(.3); await shot('errors')
    await pg.evaluate('document.querySelector("#projects").scrollIntoView()'); await asyncio.sleep(1); await shot('list')
    await pg.evaluate('document.querySelector("#about").scrollIntoView()'); await asyncio.sleep(.3); await shot('about'); print('BAD',bad); await b.close()
asyncio.run(m())
