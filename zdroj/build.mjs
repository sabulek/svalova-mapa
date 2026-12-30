import fs from 'fs'; import path from 'path'; import crypto from 'crypto'; import { execSync } from 'child_process';
const S = 'site', h = b => crypto.createHash('sha256').update(b).digest('hex').slice(0, 10), rd = p => fs.readFileSync(p);
execSync('npx esbuild src/viewer.js --bundle --format=esm --minify --outfile=site/js/viewer.js --log-level=warning', { stdio: 'inherit' });
execSync('npx esbuild web/app.js --bundle --format=esm --minify --target=safari15.4 --external:./js/viewer.js --outfile=site/app.js --log-level=warning', { stdio: 'inherit' });
execSync('npx esbuild web/styl.css --minify --outfile=site/styl.css --log-level=warning', { stdio: 'inherit' });
fs.copyFileSync('web/manifest.webmanifest', S + '/manifest.webmanifest'); fs.writeFileSync(S + '/.nojekyll', '');
const ver = new Date().toISOString().slice(0, 16).replace('T', ' ') + ' UTC'; // jen popisek
let js = rd(S + '/app.js', 'utf8').toString().replace('__NAHL__', h(rd(S + '/data/nahledy.json'))).replace('__VERZE__', ver).replaceAll('./js/viewer.js', './js/viewer.js?h=' + h(rd(S + '/js/viewer.js'))); fs.writeFileSync(S + '/app.js', js);
let html = rd('web/index.html').toString().replace('__STYL__', h(rd(S + '/styl.css'))).replace('__APP__', h(js)); fs.writeFileSync(S + '/index.html', html);
fs.writeFileSync(S + '/404.html', `<!doctype html><html lang="cs"><meta charset="utf-8"><title>Svalová mapa</title><script>location.replace('/'+location.pathname.split('/')[1]+'/#'+(location.pathname.split('/').slice(2).join('/')?'/'+location.pathname.split('/').slice(2).join('/'):'/'))</script><a href="./">Otevřít Svalovou mapu</a></html>`);
const files = []; (function w(d) { for (const f of fs.readdirSync(d)) { const p = path.join(d, f); fs.statSync(p).isDirectory() ? w(p) : files.push(path.relative(S, p)); } })(S);
const SOUB = {}; for (const f of files.sort()) if (!/^(sw\.js|404\.html|\.nojekyll|README|LICENSE|LICENCE)/.test(f)) SOUB[f] = h(rd(S + '/' + f));
const JADRO = Object.keys(SOUB).filter(f => /^(index\.html|app\.js|styl\.css|manifest|font\/|ikona\/|data\/|js\/|img\/telo\/)/.test(f));
fs.writeFileSync(S + '/sw.js', rd('web/sw.js').toString().replace('__VERZE__', h(JSON.stringify(SOUB))).replace('__SOUBORY__', JSON.stringify(SOUB)).replace('__JADRO__', JSON.stringify(JADRO)));
const mb = l => (l.reduce((a, f) => a + fs.statSync(S + '/' + f).size, 0) / 1e6).toFixed(1); console.log(Object.keys(SOUB).length, 'souborů', mb(Object.keys(SOUB)), 'MB, jádro', JADRO.length, mb(JADRO), 'MB');
