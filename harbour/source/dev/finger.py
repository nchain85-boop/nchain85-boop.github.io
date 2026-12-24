"""The live page on a pretend Android phone, scrolled with a real touch gesture, drawing loop left running as a visitor has it."""
import asyncio,sys
from playwright.async_api import async_playwright as P
U=sys.argv[1] if len(sys.argv)>1 else 'https://nchain85-boop.github.io/harbour/'
async def m():
  async with P() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    c=await b.new_context(**{**p.devices['Pixel 7'],'device_scale_factor':1}); pg=await c.new_page(); pg.on('console',lambda m:'GL Driver' in m.text or print('LOG',m.text[:300])); pg.on('pageerror',lambda e:print('ERR',e)); pg.on('requestfailed',lambda r:print('MISS',r.url,r.failure))
    await pg.goto(U,timeout=60000); S='({y:scrollY,on:document.body.className,h:document.documentElement.scrollHeight,at:window.harbour&&[harbour.at.from,+harbour.at.k.toFixed(2)],boats:window.harbour&&harbour.boats.filter(Boolean).length,vis:window.harbour&&harbour.boats.filter(b=>b&&b.g.visible).map(b=>b.f.id),all:window.harbour&&harbour.all,scale:window.harbour&&harbour.scale})'
    for i in range(4): await asyncio.sleep(3); print(await pg.evaluate(S))
    d=await c.new_cdp_session(pg)
    for i in range(4):
      await d.send('Input.synthesizeScrollGesture',{'x':200,'y':450,'yDistance':-1100,'speed':1600,'gestureSourceType':'touch'}); await asyncio.sleep(2.5); print(await pg.evaluate(S)); await pg.screenshot(path=f'/tmp/fg{i}.png',timeout=60000)
    await b.close()
asyncio.run(m())
