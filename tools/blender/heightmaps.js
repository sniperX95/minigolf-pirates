// Cartes de hauteur des reliefs sculptés (blanc = haut), pour le Displace de Blender.
// node tools/blender/heightmaps.js  -> tools/blender/maps/*.png
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright-core');
const { Ctx } = require('../../src/ctx');
const chest = require('../../src/structures-2d/02-coffre');

const OUT = path.join(__dirname, 'maps');
fs.mkdirSync(OUT, { recursive: true });
const PX = 4;                      // pixels par mm
// blanc = relief haut ; gris = relief bas ; noir = creux (orbites, nez, entrée de clé)
const WHITE = new Proxy({}, { get: (o, k) => (k === 'black' ? '#000000' : k === 'reliefLow' ? '#7a7a7a' : '#ffffff') });

// Un motif dessiné en aplats blancs sur fond noir, dans une boîte w × h mm centrée sur l'origine.
function motifSVG(draw, w, h) {
  const c = new Ctx({ mode: 'paint', k: 1, paintMap: WHITE });
  draw(c, 0, 0, w, h);
  const vb = { x0: -w / 2, y0: -h / 2, x1: w / 2, y1: h / 2 };
  const svg = c.toSVG(vb, w, h).replace(/<svg /, '<svg style="background:#000" ');
  return svg;
}

const { RAIL, PANELS } = chest;
const pw = PANELS[0][1] - PANELS[0][0] - 28, ph = RAIL.t - RAIL.b - 28;
const jobs = Object.entries(chest.motifs).map(([k, fn]) => ({ name: `panel-${k}`, w: pw, h: ph, svg: motifSVG(fn, pw, ph), blur: 7 }));
jobs.push({ name: 'panel-compass-end', w: 400 - 28, h: 300 - 85 - 28, svg: motifSVG(chest.motifs.compass, 372, 187), blur: 7 });
// la tête de mort de la serrure : platine 110 × 144, crâne de 62
jobs.push({ name: 'lock-skull', w: 110, h: 144, svg: motifSVG((c) => require('../../src/parts').skull(c, 0, 26, 62, { mat: 'relief' }), 110, 144), blur: 3 });

(async () => {
  const b = await chromium.launch({ channel: 'chrome' });
  const p = await b.newPage();
  for (const j of jobs) {
    const W = Math.round(j.w * PX), H = Math.round(j.h * PX);
    await p.setViewportSize({ width: W, height: H });
    await p.setContent(`<html><body style="margin:0;background:#000"><div style="width:${W}px;height:${H}px;filter:blur(${j.blur}px)">${j.svg.replace(/width="[^"]*mm" height="[^"]*mm"/, `width="${W}" height="${H}"`)}</div></body></html>`);
    const f = path.join(OUT, `${j.name}.png`);
    await p.screenshot({ path: f });
    console.log(f, W, H);
  }
  await b.close();
})();
