# Svalová mapa

Česká mobilní aplikace (PWA) do posilovny: které svaly procvičí který cvik.

- `docs/` je hotová aplikace, kterou publikuje GitHub Pages.
- `zdroj/` je zdrojový kód: `web/` rozhraní, `data/` cviky a svaly, `src/` 3D animace, `blender/` kresby postavy.
- Sestavení: ve `zdroj/` spustit `npm install` a `node build.mjs` (potřebuje složku `site/`, což je kopie `docs/`).

## Zdroje a licence

- Kresby mužské postavy a detaily svalů (`docs/img/telo/m-*`, `docs/img/sval/`, `docs/ikona/`): odvozeno z modelu [ecorche](https://github.com/Charleeh/ecorche) (Charleeh), vycházejícího z projektů Z-Anatomy a BodyParts3D, © The Database Center for Life Science. Licence [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Upraveno: nové vykreslení, zvětšení svalových bříšek, kresba vláken a obrysů. Tyto obrázky se šíří pod stejnou licencí.
- Kresby ženské postavy, 3D modely a náhledy cviků (`docs/img/telo/z-*`, `docs/model/`, `docs/img/cvik/`): odvozeno z [human-muscle-rig](https://github.com/robin38n/human-muscle-rig) (robin38n), licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Upraveno: zmenšení, barvy, vlastní pohyby.
- three.js (MIT), písma Barlow a Barlow Condensed (SIL OFL 1.1).

Názvy strojů patří jejich výrobcům, aplikace s nimi není spojená.
