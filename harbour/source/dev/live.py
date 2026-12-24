"""Opens the published page as a visitor would, and checks the project list really came from the admin page. Sends nothing."""
import asyncio
from playwright.async_api import async_playwright as P
async def m():
  async with P() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    for q in ('?flat','?hold'):
      pg=await b.new_page(viewport={'width':390,'height':844}); tot=[0,0]; pg.on('console',lambda m:'GL Driver' in m.text or print(q,'LOG',m.text[:300])); pg.on('pageerror',lambda e:print('ERR',e)); pg.on('response',lambda r:(r.status>=400 and print(r.status,r.url), 'supabase' in r.url and print(r.status,r.url[:70]), tot.__setitem__(0,tot[0]+int(r.headers.get('content-length') or 0))))
      await pg.goto('https://nchain85-boop.github.io/harbour/'+q,timeout=60000)
      if q=='?hold':
        await asyncio.sleep(3)
        for _ in range(200):
          if await pg.evaluate('!!(window.harbour&&harbour.set===1)'): break
          await asyncio.sleep(.3)
        await pg.screenshot(path='/tmp/live.png'); print('all loaded',await pg.evaluate('harbour.all'),'MB',round(tot[0]/1e6,2))
      else: await asyncio.sleep(5); print('rows',await pg.evaluate('document.querySelectorAll("#list li").length'), 'broken pictures', await pg.evaluate('document.querySelectorAll("#list i").length'))
    r=await pg.goto('https://nchain85-boop.github.io/'); print('old site',r.status, await pg.title()); await b.close()
asyncio.run(m())
