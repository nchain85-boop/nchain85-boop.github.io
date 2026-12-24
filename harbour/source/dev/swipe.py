"""Does a finger swipe move the page? Drawing is stubbed so slow software rendering can't hide the answer."""
import asyncio,sys
from playwright.async_api import async_playwright as P
U=sys.argv[1] if len(sys.argv)>1 else 'https://nchain85-boop.github.io/harbour/'
async def one(b,p,u,stub):
    c=await b.new_context(**{**p.devices['Pixel 7'],'device_scale_factor':1}); pg=await c.new_page()
    pg.on('console',lambda m:'GL Driver' in m.text or print('LOG',m.text[:400])); pg.on('pageerror',lambda e:print('ERR',e))
    await pg.goto(u,timeout=60000)
    for _ in range(60):
      if await pg.evaluate('document.body.classList.contains("on")||document.body.classList.contains("flat")'): break
      await asyncio.sleep(.5)
    if stub: await pg.evaluate('window.harbour&&(harbour.draw=()=>{},harbour.step=()=>{})')
    await asyncio.sleep(1); d=await c.new_cdp_session(pg); out=[await pg.evaluate('[document.body.className,getComputedStyle(document.getElementById("c")).touchAction,document.elementFromPoint(200,450)?.id]')]
    for i in range(3):
      for t,y in [('touchStart',700)]+[('touchMove',700-40*k) for k in range(1,14)]+[('touchEnd',None)]:
        await d.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if y is None else [{'x':200,'y':y}]}); await asyncio.sleep(.02)
      await asyncio.sleep(1); out.append(await pg.evaluate('scrollY'))
    print(u[-12:],stub,out); await c.close()
async def m():
  async with P() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    await one(b,p,U,True); await one(b,p,U+'?flat',False); await b.close()
asyncio.run(m())
