// Cahier des décors pour Seb (Fun Galaxy) : les pièces à la suite, une par page. Pour chacune, son nom, son
// encombrement, le rendu, le dessin coté et ses couleurs. Rien d'autre : la version « fiche de design » (couverture,
// grille, nuancier, notes) a été refusée le 2026-10-27, « moins de texte, moins de structure, un truc simple normal ».
// Usage : node src/cahier.js [fr|en] [--pdf] [--png] [--dsf=2] [01,02,...]
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const { chromium } = require('playwright-core');
const { Ctx } = require('./ctx');
const G = require('./geo');
const C = require('./colors');
const { loadAll } = require('./fiches');
const { figure } = require('./people');

const ROOT = path.join(__dirname, '..');
const OUT = path.join(ROOT, 'out');
const CACHE = path.join(OUT, 'cahier');
const args = process.argv.slice(2);
const lang = args.find((a) => a === 'fr' || a === 'en') || 'fr';
const only = (args.find((a) => /^\d\d(,\d\d)*$/.test(a)) || '').split(',').filter(Boolean);
const want = (f) => args.includes(f);
const dsf = Number((args.find((a) => a.startsWith('--dsf=')) || '--dsf=1').slice(6));

const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const tr = (o) => (o == null ? '' : typeof o === 'string' || typeof o === 'number' ? String(o) : o[lang] || o.fr);
const t = (fr, en) => ({ fr, en });

const L = {
  title: t('Décors pirates', 'Pirate decor'),
  lwh: t('L × l × H', 'L × W × H'),
  colours: t('Couleurs', 'Colours'),
  edges: t('sur les arêtes', 'on the edges'),
  mm: t('Cotes en mm', 'Dimensions in mm'),
  adult: t('1,83 m', '1.83 m'),
  credits: t('Crédits des modèles 3D', '3D model credits'),
  // Conditions communes aux 15 pièces : l'usine déclare ses matériaux (elle ne les reçoit pas imposés), la classe de feu
  // appartient à l'assemblage et la zone de secours la fixe, un vernis anti-UV éteindrait la peinture fluorescente.
  spec: [
    [t('Matière', 'Material'), t('stratifié verre-polyester (FRP) sur cadre acier, épaisseurs déclarées au devis', 'glass-fibre polyester laminate (FRP) on a steel frame, thicknesses stated in the quote')],
    [t('Feu', 'Fire'), t('résine ignifugée, rapport EN 13501-1 sur l\'assemblage, classe fixée par la zone de secours', 'flame-retardant resin, EN 13501-1 report on the assembly, class set by the local fire service')],
    [t('Usage', 'Use'), t('intérieur, lumière noire : vernis sans filtre anti-UV', 'indoors, blacklight: clear coat with no UV filter')],
  ],
};

// ---------- Images allégées pour le PDF (les rendus et les vues au trait de Blender pèsent 1 à 2 Mo chacun) ----------

function fresh(dst, src) { return fs.existsSync(dst) && fs.statSync(dst).mtimeMs >= fs.statSync(src).mtimeMs; }
function heroJPG(s) {
  const src = path.join(OUT, s.refs.hero.src);
  const name = `${s.id}-${path.basename(path.dirname(src))}-rendu.jpg`;
  const dst = path.join(CACHE, name);
  if (!fresh(dst, src)) execFileSync('magick', [src, '-resize', '1800x1350', '-quality', '86', '-sampling-factor', '4:2:0', '-strip', '-interlace', 'JPEG', dst]);
  return `cahier/${name}`;
}
// Une vue au trait est rendue à 1 px pour 1 mm de pièce : on la réduit pour garder environ 300 points par pouce à l'échelle du plan.
function lineImages(svg, den) {
  return svg.replace(/href="blender\/([^/"]+)\/(front|left|top)\.png"/g, (m, dir, key) => {
    const src = path.join(OUT, 'blender', dir, `${key}.png`);
    const f = Math.min(1, 11.8 / den);
    const name = `${dir}-${key}-${den}.png`;
    const dst = path.join(CACHE, name);
    if (!fresh(dst, src)) execFileSync('magick', [src, '-resize', `${(f * 100).toFixed(1)}%`, '-colorspace', 'Gray', '-colors', '32', '-strip', '-define', 'png:compression-level=9', `PNG8:${dst}`]);
    return `href="cahier/${name}"`;
  });
}

// ---------- Le dessin coté : les vues à la plus grande échelle qui tient, sans repères ----------

const VDENS = [5, 10, 20, 25, 50];
const TITLE = 5; // mm sous chaque rangée de vues, pour leur nom
const pads = (v) => ({ l: 12, r: 12, t: 12, b: 14, ...(v.pad || {}) });
function viewsBlock(s, W, H) {
  const F = s.views[s.fab.front], Lv = s.fab.left ? s.views[s.fab.left] : null, P = s.fab.top ? s.views[s.fab.top] : null;
  const gap = 6;
  let Q = null;
  // à échelle égale, trois vues valent mieux que deux ; une échelle plus grande vaut mieux qu'une vue de plus
  for (const den of VDENS) {
    for (const top of P ? [true, false] : [false]) {
      const k = den, pF = pads(F), pL = Lv && pads(Lv), pP = top && pads(P);
      const cx0 = Math.min(F.bbox[0] - pF.l * k, top ? P.bbox[0] - pP.l * k : Infinity);
      const cx1 = Math.max(F.bbox[2] + pF.r * k, top ? P.bbox[2] + pP.r * k : -Infinity);
      const ry0 = Math.min(F.bbox[1] - pF.b * k, Lv ? Lv.bbox[1] - pL.b * k : Infinity);
      const ry1 = Math.max(F.bbox[3] + pF.t * k, Lv ? Lv.bbox[3] + pL.t * k : -Infinity);
      const colW = (cx1 - cx0) / k, rowH = (ry1 - ry0) / k;
      const lW = Lv ? (Lv.bbox[2] - Lv.bbox[0]) / k + pL.l + pL.r : 0;
      const pH = top ? (P.bbox[3] - P.bbox[1]) / k + pP.t + pP.b : 0;
      const w = colW + (Lv ? gap + lW : 0), h = rowH + TITLE + (top ? gap + pH + TITLE : 0);
      if (w <= W && h <= H) { Q = { den, k, top, cx0, cx1, ry0, ry1, colW, rowH, lW, pH, w, h, pF, pL, pP }; break; }
    }
    if (Q) break;
  }
  if (!Q) throw new Error(`${s.id} : les vues ne tiennent pas dans ${W} × ${H} mm`);
  const { k } = Q;
  // un adulte de 1,83 m à gauche de la face, s'il tient sans réduire l'échelle
  const FW = 0.27 * 1830, figW = (FW + 160) / k + 4, fh = 1830 + 40;
  const dy0 = Math.max(0, (fh - Q.ry1) / k);
  const fig = Q.w + figW <= W && Q.h + dy0 <= H;
  const dy = fig ? dy0 : 0;
  const x0 = fig ? figW : 0, out = [];
  if (fig) {
    const c = new Ctx({ mode: 'line', k, lang });
    figure(c, 0, 1830, 'adult');
    const fwb = FW + 160;
    out.push(`<div class="vw" style="left:${G.R(x0 - figW)}mm;top:${G.R(dy + (Q.ry1 - fh) / k)}mm;width:${G.R(fwb / k)}mm;height:${G.R((fh + 20) / k)}mm">${c.toSVG({ x0: -fwb / 2, y0: -20, x1: fwb / 2, y1: fh }, fwb / k, (fh + 20) / k)}</div>`);
    out.push(`<div class="fg" style="left:${G.R(x0 - figW)}mm;width:${G.R(fwb / k)}mm;top:${G.R(dy + Q.ry1 / k + 1)}mm">${esc(tr(L.adult))}</div>`);
  }
  const draw = (v, box, px, py, wMM, hMM) => {
    const c = new Ctx({ mode: 'tech', k, lang });
    v.draw(c);
    const svg = lineImages(c.toSVG({ x0: box[0], y0: box[1], x1: box[2], y1: box[3] }, wMM, hMM), Q.den);
    out.push(`<div class="vw" style="left:${G.R(px)}mm;top:${G.R(py)}mm;width:${G.R(wMM)}mm;height:${G.R(hMM)}mm">${svg}</div>`);
    out.push(`<div class="vt" style="left:${G.R(px + (v.bbox[0] - box[0]) / k)}mm;top:${G.R(py + hMM + 0.6)}mm">${esc(tr(v.title))}</div>`);
  };
  draw(F, [Q.cx0, Q.ry0, Q.cx1, Q.ry1], x0, dy, Q.colW, Q.rowH);
  if (Lv) draw(Lv, [Lv.bbox[0] - Q.pL.l * k, Q.ry0, Lv.bbox[2] + Q.pL.r * k, Q.ry1], x0 + Q.colW + gap, dy, Q.lW, Q.rowH);
  if (Q.top) draw(P, [Q.cx0, P.bbox[1] - Q.pP.b * k, Q.cx1, P.bbox[3] + Q.pP.t * k], x0, dy + Q.rowH + TITLE + gap, Q.colW, Q.pH);
  return { html: out.join(''), h: Q.h + dy, w: Q.w + (fig ? figW : 0) };
}

// ---------- Une page par pièce ----------

const chip = (p) => `<i class="chip" style="background:${p.hexes ? `linear-gradient(90deg, ${p.hexes.map((h, i) => `${h} ${(i * 100) / p.hexes.length}% ${((i + 1) * 100) / p.hexes.length}%`).join(', ')})` : p.hex}"></i>`;
const paintName = (p) => (p.code ? `RAL ${p.code}` : tr(p.label));

function colours(s) {
  return s.paint.zones.map((z) => {
    const r = C.spec(z);
    const uv = r.uv ? `<span class="uv">${chip(r.uv)}${esc(paintName(r.uv))}${r.uv.accent ? ` ${esc(tr(L.edges))}` : ''}</span>` : '';
    return `<li>${chip(r.base)}<b>${esc(tr(z.name))}</b> ${esc(paintName(r.base))}, ${esc(tr(z.finish))}${uv}</li>`;
  }).join('');
}

function credit(s) {
  const n = (s.notes || []).map(tr).find((x) => /^(Modèles? 3D de départ|Starting 3D models?)/.test(x));
  return n ? n.replace(/^(Modèles? 3D de départ|Starting 3D models?)\s*:\s*/, '') : `${tr(s.refs.hero.credit)}${s.refs.hero.lic ? `, ${tr(s.refs.hero.lic)}` : ''}`;
}

// Fixation et charge : ce qui empêche la pièce de bouger quand les enfants s'appuient dessus (Movsar, 2026-10-27)
function solid(s) {
  const rows = ['Fixation', 'Charge'].map((k) => (s.data || []).find((d) => d.k.fr === k)).filter(Boolean)
    .map((d) => `<b>${esc(tr(d.k))}</b> ${esc(tr(d.v))}`);
  return [...rows, L.spec.map(([k, v]) => `<b>${esc(tr(k))}</b> ${esc(tr(v))}`).join(' · ')].join('<br>');
}

function piecePage(s) {
  const v = viewsBlock(s, 196, 230);
  return `<section class="page">
  <h1>${esc(s.id)}. ${esc(tr(s.name))}</h1>
  <p class="sz">${s.overall.L} × ${s.overall.W} × ${s.overall.H} mm <span>(${esc(tr(L.lwh))})</span></p>
  <p class="fx">${solid(s)}</p>
  <img class="hero" src="${heroJPG(s)}" alt="">
  <div class="co${s.paint.zones.length > 9 ? ' dense' : ''}${s.paint.zones.length > 10 ? ' dense2' : ''}${s.paint.zones.length > 12 ? ' dense3' : ''}"><h2>${esc(tr(L.colours))}</h2><ul>${colours(s)}</ul></div>
  <div class="dw" style="height:${G.R(v.h)}mm">${v.html}</div>
  <p class="mm" style="top:${G.R(52 + v.h + 3)}mm">${esc(tr(L.mm))}</p>
</section>`;
}

// Aucun crédit dans le PDF (Movsar, 2026-10-27 : « retire partout »). Les licences CC BY exigent de citer les auteurs
// quand les rendus circulent : la liste part à côté, en texte, pour le mail qui accompagne le PDF.
function creditsText(pieces) {
  const sep = lang === 'fr' ? ' : ' : ': ';
  return [tr(L.credits), '', ...pieces.map((s) => `${s.id}. ${tr(s.name)}${sep}${credit(s).replace(/\.\s*$/, '')}`)].join('\n') + '\n';
}

const CSS = `
@page { size: 420mm 297mm; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { background: #fff; }
body { font-family: Arial, Helvetica, sans-serif; color: #111; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
section.page { width: 420mm; height: 297mm; position: relative; overflow: hidden; break-after: page; background: #fff; }
h1 { position: absolute; left: 18mm; top: 16mm; font-size: 8mm; font-weight: 700; }
.sz { position: absolute; left: 18mm; top: 27mm; font-size: 4.6mm; }
.sz span { color: #666; font-size: 3.6mm; }
.fx { position: absolute; left: 18mm; top: 33.5mm; width: 384mm; font-size: 3.1mm; line-height: 1.4; color: #333; }
.fx b { font-weight: 700; color: #111; }
.hero { position: absolute; left: 18mm; top: 52mm; width: 186mm; height: 139.5mm; object-fit: cover; display: block; }
.co { position: absolute; left: 18mm; top: 196mm; width: 186mm; }
.co h2 { font-size: 4.6mm; font-weight: 700; margin-bottom: 2.4mm; }
.co ul { list-style: none; }
.co li { display: flex; align-items: center; flex-wrap: wrap; column-gap: 1.6mm; row-gap: 1mm; font-size: 3.5mm; line-height: 1.3; padding: 1.3mm 0; }
.co.dense li { padding: 0.6mm 0; }
/* au-delà de 10 zones (l'entrée), puces et marges plus serrées : la liste finit avant le bas de la page */
.co.dense2 li { padding: 0.3mm 0; }
.co.dense2 .chip { width: 5.4mm; height: 5.4mm; }
/* au-delà de 12 (l'entrée et ses coffres), un cran de plus : à 6 mm la rangée, 15 zones descendaient sous la page */
.co.dense3 li { padding: 0.2mm 0; font-size: 3.3mm; }
.co.dense3 .chip { width: 4.4mm; height: 4.4mm; }
.co li b { font-weight: 700; }
.co .uv { display: inline-flex; align-items: center; column-gap: 1.6mm; margin-left: 4mm; }
.chip { display: inline-block; flex: none; width: 6mm; height: 6mm; box-shadow: inset 0 0 0 0.2mm rgba(0,0,0,.3); }
.dw { position: absolute; left: 206mm; top: 52mm; width: 196mm; }
.vw { position: absolute; }
.vw svg { display: block; width: 100%; height: 100%; }
.vt, .fg { position: absolute; font-size: 2.8mm; color: #555; white-space: nowrap; }
.fg { text-align: center; }
.mm { position: absolute; left: 206mm; font-size: 2.8mm; color: #555; }
`;

async function main() {
  fs.mkdirSync(CACHE, { recursive: true });
  const all = loadAll().filter((s) => s.refs && s.refs.hero && s.paint);
  const pieces = all.filter((s) => !only.length || only.includes(s.id));
  const pages = pieces.map(piecePage);
  const tag = only.length ? `-${only.join('_')}` : '';
  fs.writeFileSync(path.join(OUT, `Credits-modeles-3D-${lang.toUpperCase()}${tag}.txt`), creditsText(pieces));
  const htmlPath = path.join(OUT, `cahier-${lang}${tag}.html`);
  fs.writeFileSync(htmlPath, `<!doctype html><html lang="${lang}"><head><meta charset="utf-8"><title>${esc(tr(L.title))}</title><style>${CSS}</style></head><body>${pages.join('\n')}</body></html>`);
  console.log('html', htmlPath, pages.length, 'pages');
  if (!want('--png') && !want('--pdf')) return;
  const browser = await chromium.launch({ channel: process.env.PW_CHANNEL || 'chrome' });
  const page = await (await browser.newContext({ viewport: { width: 1588, height: 1123 }, deviceScaleFactor: dsf })).newPage();
  await page.goto('file:///' + htmlPath.replace(/\\/g, '/'), { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  // une image manquante ne doit pas partir en silence chez le client
  const broken = await page.evaluate(() => [...document.images].filter((i) => !i.complete || !i.naturalWidth).map((i) => i.getAttribute('src')));
  if (broken.length) throw new Error(`images introuvables : ${broken.join(', ')}`);
  if (want('--png')) {
    const pd = path.join(CACHE, 'png');
    fs.mkdirSync(pd, { recursive: true });
    const secs = await page.$$('section.page');
    for (let i = 0; i < secs.length; i++) {
      const f = path.join(pd, `${lang}${tag}-p${String(i + 1).padStart(2, '0')}.png`);
      await secs[i].screenshot({ path: f });
      console.log('png', f);
    }
  }
  if (want('--pdf')) {
    const f = path.join(OUT, `Decors-pirates-Fun-Galaxy-${lang.toUpperCase()}${tag}.pdf`);
    await page.pdf({ path: f, width: '420mm', height: '297mm', printBackground: true, preferCSSPageSize: true });
    console.log('pdf', f, (fs.statSync(f).size / 1024 / 1024).toFixed(1), 'Mo');
  }
  await browser.close();
}

main().catch((e) => { console.error(e); process.exit(1); });
