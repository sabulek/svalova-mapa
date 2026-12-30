import subprocess,time,re,json
from playwright.sync_api import sync_playwright
D='/tmp/w3/svalova-mapa/'; U='http://localhost:8130/svalova-mapa/'
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']); c=b.new_context(viewport={'width':390,'height':780}); g=c.new_page()
    g.goto(U+'#/vice'); g.wait_for_function("document.querySelector('.off')?.textContent.startsWith('Vše')",timeout=60000); print('v1',g.inner_text('.off')[:30])
    c.set_offline(True); g.reload(); g.goto(U+'#/cvik/hs-bench'); g.wait_for_function("document.querySelector('.stage .nahr')?.hidden",timeout=20000); print('offline cvik OK', g.evaluate("[...document.images].filter(i=>i.complete&&!i.naturalWidth).length"),'rozbitých'); 
    q=c.new_page(); q.goto(U+'cvik/hs-bench'); print('offline přímá cesta', q.title()); q.close(); c.set_offline(False)
    # nová verze: změněný text a soubor
    a=open(D+'app.js').read().replace('mapa</h1>','mapa 2</h1>'); open(D+'app.js','w').write(a); import hashlib; h=hashlib.sha256(a.encode()).hexdigest()[:10]
    i=open(D+'index.html').read(); i=re.sub(r'app\.js\?h=\w+','app.js?h='+h,i); open(D+'index.html','w').write(i); hi=hashlib.sha256(i.encode()).hexdigest()[:10]
    s=open(D+'sw.js').read(); s=re.sub(r'"app\.js":"\w+"',f'"app.js":"{h}"',s); s=re.sub(r'"index\.html":"\w+"',f'"index.html":"{hi}"',s); s=re.sub(r"VERZE = '\w+'","VERZE = 'nova'",s); open(D+'sw.js','w').write(s)
    g.goto('about:blank'); g.goto(U+'#/'); g.wait_for_function("document.querySelector('h1')?.textContent==='Svalová mapa 2'",timeout=20000); print('nová verze naskočila sama')
    print('klíčů app.js v cache', g.evaluate("caches.open('svalova-mapa').then(c=>c.keys()).then(k=>k.filter(r=>/app\\.js/.test(r.url)).length)")); b.close()
