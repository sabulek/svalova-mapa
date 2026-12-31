// Jedno pravidlo pro celou aplikaci: hlavní sval je ten, na který cvik opravdu míří.
// 95 % a víc vždy, 85 až 94 % jen když sval patří do partie, pro kterou se cvik dělá.
import { SVALY } from './svaly.mjs';
const PARTIE = new Map(SVALY.map(s => [s[0], s[1]]));
export const zaber = (r, d) => {
  const s = Object.entries({ ...r.s, ...d }).filter(x => x[1] >= 15).sort((a, b) => b[1] - a[1]);
  const hlavni = ([m, p]) => p >= 95 || (p >= 85 && PARTIE.get(m) === r.c);
  return { s, hl: s.filter(hlavni).map(x => x[0]), ve: s.filter(x => !hlavni(x)).map(x => x[0]) };
};
// skupiny cviků s pohybem hlavně v jednom kloubu
export const IZOLOVANE = new Set(['rozpaz', 'pecdeck', 'upaz', 'upazstroj', 'predpaz', 'zadnidelt', 'zadnistroj', 'rotator', 'shrug', 'pullover', 'curl', 'curlopora', 'hammer', 'pushdown', 'ohext', 'skull', 'kickback', 'tristroj', 'wrist', 'legext', 'legcurl', 'nordic', 'kickglute', 'abdukce', 'addukce', 'vypony', 'vyponysed', 'tibialis', 'backext', 'crunch', 'uklon', 'rotace']);
