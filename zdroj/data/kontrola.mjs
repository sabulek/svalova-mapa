import {CVIKY} from './cviky.mjs';import {R1} from './rodiny1.mjs';import {R2} from './rodiny2.mjs';import {SVALY} from './svaly.mjs';import {ANIMS} from '../src/anims.js';
const R={...R1,...R2},ids=new Set(CVIKY.map(c=>c[0])),sv=new Set(SVALY.map(s=>s[0]));let e=0;const E=(...a)=>{e++;console.log('CHYBA',...a)};
if(ids.size!==CVIKY.length)E('duplicita',CVIKY.map(c=>c[0]).filter((x,i,a)=>a.indexOf(x)!==i));
const use={},br={},vb={};for(const c of CVIKY){const r=R[c[2]];if(!r){E('rodina',c[0],c[2]);continue}
 const s={...r.s,...c[6]};for(const [k,v] of Object.entries(s)){if(!sv.has(k))E('sval',c[0],k);else if(v>=15)(use[k]||=[]).push(c[0])}
 if(Math.max(...Object.values(s))!==100)E('max',c[0],Math.max(...Object.values(s)));
 if(!ANIMS[c[5][0]])E('anim',c[0]);else ANIMS[c[5][0]](...c[5].slice(1));if(!c[7]||c[7].length<20)E('pozn',c[0]);if(!c[4])E('vaha',c[0]);
 vb[c[3]]=(vb[c[3]]||0)+1;if(c[8])br[c[8][0]]=(br[c[8][0]]||0)+1}
for(const [k,r] of Object.entries(R)){if(!CVIKY.some(c=>c[2]===k))E('nepouzita',k);if(!ids.has(r.z.l[0]))E('snazsi',k,r.z.l[0]);for(const x of Object.keys(r.s))if(!sv.has(x))E('sval r',k,x)}
for(const s of sv)if(!use[s])E('sval bez cviku',s);
console.log(CVIKY.length,'cviků',Object.keys(R).length,'rodin',br,vb,'chyb',e);console.log(Object.entries(use).filter(([k,v])=>v.length<4).map(([k,v])=>k+':'+v));
