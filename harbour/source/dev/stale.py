"""What a phone sees when its browser mixes files kept from the first-boat page with the new ones."""
import asyncio,os
from playwright.async_api import async_playwright as P
O='/tmp/oldh/harbour/'
def case(name,old,gone=()): return (name,old,gone)
C=[case('all new',[]),case('old sand.json + new sand.bin',['data/sand.json']),case('old sand both',['data/sand.json','data/sand.bin.gz']),case('old sand.bin only',['data/sand.bin.gz']),case('old page+script, new data',['index.html','dist/proof.js'])]
async def one(b,p,n,old,_):
    c=await b.new_context(**{**p.devices['Pixel 7'],'device_scale_factor':1}); pg=await c.new_page(); log=[]
    pg.on('console',lambda m:'GL Driver' in m.text or log.append(m.text[:160])); pg.on('pageerror',lambda e:log.append('ERR '+str(e)[:160]))
    async def h(r):
        q=r.request.url.split('/harbour/')[-1] or 'index.html'
        if q in old and os.path.exists(O+q): return await r.fulfill(path=O+q)
        await r.continue_()
    await pg.route('**/harbour/**',h); await pg.goto('http://localhost:8124/harbour/',timeout=60000); cls=''
    for _ in range(40):
        cls=await pg.evaluate('document.body.className'); 
        if cls: break
        await asyncio.sleep(.5)
    print(f'{n}: body="{cls}"',log[:4]); await c.close()
async def m():
  async with P() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    for x in C: await one(b,p,*x)
    await b.close()
asyncio.run(m())
