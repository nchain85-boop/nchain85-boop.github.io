import sys,asyncio,io
from PIL import Image
from playwright.async_api import async_playwright as P
S={'fresh-coat':'freshcoat','halfwall':'halfwall','the-core':'thecore','night-shift':'nightshift','one-window':'onewindow','catwalk':'catwalk','one-street':'onestreet','ten-square-metres':'10sqm','hushwood':'hushwood','cover':'cover','keycraft':'keycraft','wideshade':'lampworks'}
async def one(b,k,v):
    pg=await b.new_page(viewport={'width':1280,'height':800})
    try:
        r=await pg.goto(f'https://nchain85-boop.github.io/{v}/',timeout=40000,wait_until='domcontentloaded'); await asyncio.sleep(22); im=Image.open(io.BytesIO(await pg.screenshot(timeout=60000))).convert('RGB').resize((444,278)); im.save(f'stills/site-{k}.jpg',quality=80); print(k,r.status)
    except Exception as e: print(k,'FAIL',str(e)[:100])
    await pg.close()
async def m():
  async with P() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    L=[(k,v) for k,v in S.items() if len(sys.argv)<2 or k in sys.argv[1:]]
    for i in range(0,len(L),3): await asyncio.gather(*(one(b,k,v) for k,v in L[i:i+3]))
    await b.close()
asyncio.run(m())
