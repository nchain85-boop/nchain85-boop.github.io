"""A thumb on a phone: does one swipe move one stop, do the menu buttons land, does the form clear the keyboard? Sends nothing."""
import asyncio
from playwright.async_api import async_playwright as P
async def m():
  async with P() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); c=await b.new_context(**{**p.devices['Pixel 7'],'device_scale_factor':1}); pg=await c.new_page(); bad=[]
    pg.on('pageerror',lambda e:bad.append(str(e)[:200])); await pg.route('**/api.web3forms.com/**',lambda r:r.fulfill(status=200,json={'success':True}))
    await pg.goto('http://localhost:8123/')
    for _ in range(200):
      if await pg.evaluate('document.body.classList.contains("on")'): break
      await asyncio.sleep(.25)
    await pg.evaluate('harbour.draw=()=>{};harbour.step=()=>{};0'); d=await c.new_cdp_session(pg); H=await pg.evaluate('document.querySelector(".sec").offsetHeight'); at=[]
    async def swipe(dist):
      y0=700 if dist>0 else 300
      for t,y in [('touchStart',y0)]+[('touchMove',y0-dist*k/6) for k in range(1,7)]+[('touchEnd',None)]:
        await d.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if y is None else [{'x':200,'y':y}]}); await asyncio.sleep(.012)
      await asyncio.sleep(1.2); return round(await pg.evaluate('scrollY')/H,2)
    for y in (240,180,420,-240): at.append(await swipe(y))
    print('stops after each swipe (last one back):',at)
    for h in ('#projects','#about','#yours'):
      await pg.locator(f'nav a[href="{h}"]').tap(); await asyncio.sleep(2); print(h,await pg.evaluate('(h)=>[Math.round(document.querySelector(h).getBoundingClientRect().top),document.body.className]',h))
      if h=='#projects': print('  free scroll in the list:',[await swipe(300) for _ in range(2)])
    await pg.locator('#needs label').first.tap(); await pg.locator('#next').tap(); print('step 2, box focused:',await pg.evaluate('document.activeElement.tagName')); await pg.locator('#next').tap()
    await pg.evaluate('()=>{Object.defineProperty(visualViewport,"height",{get:()=>innerHeight-330});0}')
    for i in ('f-about','f-email'):
      await pg.locator('#'+i).focus(); await pg.evaluate('visualViewport.dispatchEvent(new Event("resize"));0'); await asyncio.sleep(.3)
      print(i,await pg.evaluate('(i)=>{const r=document.getElementById(i).getBoundingClientRect();return {top:Math.round(r.top),bottom:Math.round(r.bottom),keyboardTop:innerHeight-330,cls:document.body.className}}',i)); await pg.screenshot(path=f'/tmp/k_{i}.png')
    print('BAD',bad); await b.close()
asyncio.run(m())
