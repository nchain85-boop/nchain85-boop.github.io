"""The whole site round the harbour: old links, project pages, admin, the picture version, broken files. site.py [url]; sends nothing."""
import asyncio,sys
from playwright.async_api import async_playwright as P
U=(sys.argv[1:] or ['http://localhost:8124/'])[0]
A=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']
async def m():
  async with P() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=A)
    async def go(name,path,js,size=(390,844),wait=6,shot=None):
      pg=await b.new_page(viewport={'width':size[0],'height':size[1]}); bad=[]
      await pg.route('**/api.web3forms.com/**',lambda r:r.abort())
      pg.on('pageerror',lambda e:bad.append(str(e)[:200])); pg.on('response',lambda r:r.status>=400 and bad.append(f'{r.status} {r.url[-70:]}'))
      await pg.goto(U+path); v=None
      for _ in range(wait*4):
        await asyncio.sleep(.25)
        try: v=await pg.evaluate(js)
        except Exception as e: v=str(e)[:80]; continue
        if v: break
      if shot: await pg.screenshot(path=shot,type='jpeg',quality=85)
      print('ok  ' if v and not bad else 'FAIL',name,v,bad); await pg.close()
    imgs='''(()=>{const l=[...document.querySelectorAll('#list img')];l.forEach(i=>i.loading='eager');const d=l.filter(i=>i.complete);return l.length>15&&d.length===l.length&&l.every(i=>i.naturalWidth)?l.length+' pictures':0})()'''
    await asyncio.gather(
      go('pictures version','?flat','''(()=>{const s=[...document.querySelectorAll('.shot')];return s.length===8&&s.every(i=>{i.loading='eager';return i.naturalWidth})&&'eight pictures'})()'''),
      go('project list pictures','?flat',imgs,(1280,800),10),
      go('old #work link','?flat#work','location.hash==="#projects"'),
      go('old #contact link','?flat#contact','location.hash==="#yours"'),
      go('test address moves','harbour/','!location.pathname.endsWith("/harbour/")&&document.querySelector("#boats section")&&location.pathname',(390,844),10),
      go('project page','project.html?p=keycraft','!document.querySelector("article.p").hidden&&document.querySelector(".p-title").textContent',(390,844),15),
      go('project page links','project.html?p=keycraft','[...document.querySelectorAll("a[href*=\'#\']")].map(a=>a.getAttribute("href")).join(" ")'),
      go('admin sign in','admin.html','document.querySelector("input[type=password],input[type=email]")&&document.title',(1280,800),8,'/tmp/admin.jpg'))
    await go('3D opens','','document.body.classList.contains("on")&&!document.body.classList.contains("flat")&&document.title',(390,844),50,'/tmp/live390.jpg')
    await b.close()
asyncio.run(m())
