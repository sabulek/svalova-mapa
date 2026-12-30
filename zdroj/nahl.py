import sys,json,io,base64,os
from playwright.sync_api import sync_playwright
from PIL import Image
sx,i,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); a=json.load(open('nahl.json'))[i::n]; o=f'site/img/cvik/{sx}'; os.makedirs(o,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=b.new_page(viewport={'width':300,'height':340}); pg.goto('http://localhost:8123/test_sheet%s.html'%('_z' if sx=='z' else '')); pg.wait_for_function('window.ready',timeout=60000)
    pg.evaluate("()=>{const c=document.getElementById('c');c.style.width='360px';c.style.height='360px'}")
    for nm,k,pr,se in a:
        pg.evaluate("([k,p,q])=>{S.play(false);S.show(k,p,q);S.now(.5)}",[k,pr,se]); d=pg.evaluate("()=>{S.now(.5);return document.getElementById('c').toDataURL('image/png')}")
        q=Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGBA'); im=Image.new('RGB',q.size,(24,28,35)); im.paste(q,(0,0),q); im.resize((360,360),Image.LANCZOS).save(f'{o}/{nm}.webp',quality=80,method=5)
    b.close()
print(sx,i,len(a))
