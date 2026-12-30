# ostatní stránky, klepnutí, zoom, oblíbené, vlastní fotka
import json,time,sys
from wk import drv,B
from PIL import Image
d=drv(9650); R=[]
def ok(n,c): R.append((n,bool(c)))
W=lambda s,t=8:next((1 for _ in range(int(t*10)) if d.execute_script('return '+s) or time.sleep(.1)),0)
S=d.execute_script
try:
    d.get(B); ok('kresba',W("document.querySelector('.fig canvas')?.width===960 && !document.querySelector('.nac')"))
    tap="""const p=document.querySelector('.plocha'),r=document.querySelector('.fig').getBoundingClientRect(),x=r.left+r.width*arguments[0],y=r.top+r.height*arguments[1];for(const t of['pointerdown','pointerup'])p.dispatchEvent(new PointerEvent(t,{pointerId:1,clientX:x,clientY:y,bubbles:true}))"""
    S(tap,.42,.21); ok('klepnutí na prsa',W("location.hash.startsWith('#/sval/pec')")); print(S('return location.hash'))
    S("document.querySelector('[data-zpet]').click()"); ok('zpět v aplikaci',W("document.querySelector('.plocha')")); W("document.querySelector('.fig canvas')?.width===960 && !document.querySelector('.nac')")
    S("""const p=document.querySelector('.plocha'),e=(t,i,x,y)=>p.dispatchEvent(new PointerEvent(t,{pointerId:i,clientX:x,clientY:y,bubbles:true}));e('pointerdown',1,150,300);e('pointerdown',2,250,300);for(let i=0;i<10;i++){e('pointermove',1,150-i*8,300);e('pointermove',2,250+i*8,300)}e('pointerup',1,0,0);e('pointerup',2,0,0)"""); t=S("return document.querySelector('.fig').style.transform"); print(t); ok('zoom','scale(1)' not in t and 'scale' in t)
    S("document.querySelector('[data-sex=z]').click()"); W("document.querySelector('.fig canvas')?.width===960 && !document.querySelector('.nac')"); ok('žena uložená',S("return localStorage['sm:sex']")=='"z"')
    S("document.querySelector('[data-otoc]').click();document.querySelector('[data-l=deep]').click()"); time.sleep(1.5); d.save_screenshot('/tmp/w0.png')
    ids=S("return fetch('data/nahledy.json').then?1:0"); sv=json.loads(json.dumps(open('../work/ids.txt').read().split('\n')))
    bad=[]
    for s in sv:
        S(f"location.hash='#/sval/{s}'"); 
        if not W(f"document.querySelector('.kresba img')?.src.includes('/{s}.webp')&&document.querySelector('.kresba img').naturalWidth&&document.querySelectorAll('.rad').length>0",5): bad.append(s)
    ok('59 svalů '+str(bad),not bad and len(sv)==59)
    S("location.hash='#/cviky'"); W("document.querySelectorAll('.rad').length>300"); S("const i=document.querySelector('input');i.value='hýždě hammer';i.dispatchEvent(new Event('input'))"); print(S("return document.querySelector('.pocet').innerText")); ok('hledání',S("return document.querySelectorAll('.rad').length")>0)
    S("document.querySelector('.rad [data-fav]').click();location.hash='#/oblibene'"); ok('oblíbené',W("document.querySelectorAll('.rad').length===1")); d.get('about:blank'); d.get(B+'#/oblibene'); ok('oblíbené po restartu',W("document.querySelectorAll('.rad').length===1"))
    d.get(B+'#/cvik/hs-bench'); W("document.querySelector('.fo input')")
    d.execute_async_script("""const D=arguments[0];const c=document.createElement('canvas');c.width=2000;c.height=1500;const x=c.getContext('2d');x.fillStyle='teal';x.fillRect(0,0,2000,1500);c.toBlob(b=>{const i=document.querySelector('.fo input');const t=new DataTransfer();t.items.add(new File([b],'a.jpg',{type:'image/jpeg'}));i.files=t.files;i.dispatchEvent(new Event('change'));setTimeout(D,1500)},'image/jpeg')""")
    ok('vlastní fotka',W("document.querySelector('.foto img')?.naturalWidth===1600")); S("document.querySelector('.foto').click()"); ok('celá obrazovka',W("document.querySelector('.full img')?.naturalWidth")); S("document.querySelector('.full button').click()")
    d.get('about:blank'); d.get(B+'#/cvik/hs-bench'); ok('fotka po restartu',W("document.querySelector('.foto img')?.naturalWidth===1600"))
    for h in ('#/vice','#/svaly','#/neexistuje','#/cvik/nic'): S(f"location.hash='{h}'"); time.sleep(.3); ok(h,S("return !!document.querySelector('h1,h2') && document.documentElement.scrollWidth<=innerWidth"))
    d.get(B+'#/cvik/legpress-45'); time.sleep(3); d.save_screenshot('/tmp/w1.png'); S("document.querySelector('.dve').scrollIntoView()"); time.sleep(2); d.save_screenshot('/tmp/w2.png')
finally: d.quit()
print([x for x in R if not x[1]] or 'VŠE OK',len(R))
