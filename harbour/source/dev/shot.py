"""python dev/shot.py 'g1,b2' name:W:H:json ...  loads the listed pieces, then takes the stills."""
import os,sys,asyncio,json,base64
from playwright.async_api import async_playwright as P
async def m():
  async with P() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=await b.new_page(viewport={'width':1280,'height':800}); pg.on('console',lambda m:print('LOG',m.text[:1200])); pg.on('pageerror',lambda e:print('ERR',e)); pg.on('requestfailed',lambda r:print('MISS',r.url)); pg.on('response',lambda r:r.status>=400 and print(r.status,r.url))
    await pg.goto('http://localhost:8123/dev/dev.html'+os.environ.get('Q',''),timeout=60000); await pg.wait_for_function('window.w&&w.set===1',timeout=60000)
    if sys.argv[1]: await pg.evaluate('(a)=>w.sel(a)',sys.argv[1].split(','))
    for a in sys.argv[2:]:
      n,w,h,o=a.split(':',3); await pg.set_viewport_size({'width':int(w),'height':int(h)})
      d=await pg.evaluate('(o)=>{const t=performance.now();const k=w.shot(o);return [w.r.domElement.toDataURL("image/jpeg",.92),k,performance.now()-t]}',json.loads(o)); open(f'/tmp/{n}.jpg','wb').write(base64.b64decode(d[0].split(',')[1])); print(n,round(d[2]),'ms',d[1],'tris')
    await b.close()
asyncio.run(m())
