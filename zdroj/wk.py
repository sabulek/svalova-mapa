# test v jádru WebKit (stejné jádro jako Safari): python wk.py režim [i n]
import sys,time,json,os,subprocess
from selenium import webdriver
from selenium.webdriver.webkitgtk.service import Service
from selenium.webdriver.webkitgtk.options import Options
B=os.environ.get('BASE','http://localhost:8123/site/')
def drv(port):
    o=Options(); o.binary_location=subprocess.getoutput("find / -name MiniBrowser -path '*webkit*' 2>/dev/null | head -1"); o.add_argument('--automation'); d=webdriver.WebKitGTK(options=o,service=Service('/usr/bin/WebKitWebDriver',port=port)); d.set_window_size(430,900); d.set_script_timeout(40); return d
CHK="""const done=arguments[arguments.length-1];(async()=>{const t0=Date.now(),q=s=>[...document.querySelectorAll(s)];const E=[];
while(Date.now()-t0<25000){const n=document.querySelector('.stage .nahr');if(n&&n.hidden)break;if(document.querySelector('.stage .rada')?.textContent.startsWith('Animace'))break;await new Promise(r=>setTimeout(r,60))}
if(!document.querySelector('h1'))E.push('bez nadpisu');if(!document.querySelector('.stage .nahr')?.hidden)E.push('animace');
document.querySelector('.dve')?.scrollIntoView();while(Date.now()-t0<30000){if(q('.dve canvas').every(c=>c.width===480))break;await new Promise(r=>setTimeout(r,60))}
if(!q('.dve canvas').every(c=>c.width===480))E.push('postava');q('img').forEach(i=>i.loading='eager');await new Promise(r=>setTimeout(r,80));await Promise.all(q('img').filter(i=>i.isConnected&&!i.complete).map(i=>new Promise(r=>{i.onload=i.onerror=r;setTimeout(r,5000)})));
q('img').forEach(i=>{if(i.isConnected&&!(i.complete&&i.naturalWidth))E.push('obrázek '+i.src)});if(q('section').length<8)E.push('málo sekcí '+q('section').length);if(/undefined|NaN|\\[object/.test(document.body.innerText))E.push('text');if(document.documentElement.scrollWidth>innerWidth+1)E.push('přetéká '+document.documentElement.scrollWidth);
done({h:document.querySelector('h1')?.textContent,E})})()"""
if __name__=='__main__':
    m,i,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); ids=json.load(open('ids.json')); ids=ids[i::n]; lim=time.time()+float(os.environ.get('LIM',100)); d=drv(9600+i); print(d.execute_script('return navigator.userAgent')) if i==0 else 0; bad=[];k=0
    done=set(json.load(open(f'wk_ok_{m}.{i}.json'))) if os.path.exists(f'wk_ok_{m}.{i}.json') else set()
    try:
        for x in ids:
            if x in done: continue
            if time.time()>lim: break
            d.get('about:blank'); d.get(B+'#/cvik/'+x); r=d.execute_async_script(CHK); k+=1
            if r['E']: bad.append((x,r)); 
            else: done.add(x)
    finally: json.dump(sorted(done),open(f'wk_ok_{m}.{i}.json','w')); d.quit()
    print(i,'prošlo',len(done),'z',len(ids),'CHYBY',bad)
