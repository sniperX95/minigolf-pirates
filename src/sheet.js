// Planches A3 paysage : cadre et grille ISO 5457, cartouche ISO 7200, projection européenne
// (premier dièdre, ISO 5456-2), échelles normalisées ISO 5455 (1:25 usuelle en décor).
// Deux planches par pièce : 1/2 élévation de peinture, 2/2 plan d'intention pour la fabrication.
const { Ctx } = require('./ctx');
const G = require('./geo');
const { scaleFigures } = require('./people');

const DENS = [1, 2, 5, 10, 20, 25, 50, 100];
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const tr = (o, lang) => (o == null ? '' : typeof o === 'string' || typeof o === 'number' ? String(o) : o[lang] || o.fr);
const mm = (v) => `${G.R(v)}mm`;

// Zones de la feuille, en mm papier depuis le coin haut gauche.
const Z = {
  tb: { x: 230, y: 251, w: 180, h: 36 },
  rev: { x: 230, y: 240.5, w: 180, h: 10.5 },
  main: { x: 24, y: 14, w: 270, h: 225, hLeft: 263, wLeft: 202 },
  col: { x: 300, y: 13, w: 107, h: 224 },
  strip: { x: 24, y: 241, w: 202, h: 36 },
  bar: { x: 24, y: 279, w: 202, h: 6 },
};

const T = {
  project: { fr: 'Décors pirates · minigolf lumière noire', en: 'Pirate decor · blacklight mini golf' },
  subtitle: { fr: 'Pièce de décor grandeur réelle', en: 'Full-size decor piece' },
  owner: { fr: 'Belgique', en: 'Belgium' },
  createdBy: { fr: 'Établi par', en: 'Created by' },
  approvedBy: { fr: 'Approuvé par', en: 'Approved by' },
  docType: { fr: 'Type de document', en: 'Document type' },
  status: { fr: 'Statut', en: 'Status' },
  statusV: { fr: 'Pour consultation', en: 'For quotation' },
  scale: { fr: 'Échelle', en: 'Scale' },
  proj: { fr: 'Projection', en: 'Projection' },
  title: { fr: 'Titre', en: 'Title' },
  owner2: { fr: 'Propriétaire', en: 'Owner' },
  idNo: { fr: "N° d'identification", en: 'Identification number' },
  rev: { fr: 'Ind.', en: 'Rev.' },
  date: { fr: 'Date', en: 'Date' },
  langL: { fr: 'Langue', en: 'Lang.' },
  sheet: { fr: 'Feuille', en: 'Sheet' },
  typePaint: { fr: 'Élévation de peinture', en: 'Paint elevation' },
  typeRef: { fr: 'Références et intention', en: 'References and intent' },
  take: { fr: 'Ce qu\'on reprend des références', en: 'What we take from the references' },
  better: { fr: 'Ce qu\'on fait mieux', en: 'What we do better' },
  envelope: { fr: 'Encombrement', en: 'Overall size' },
  refNote: { fr: 'Photos et modèles : références de niveau et d\'esprit, pas de cotes. La forme et les cotes sont celles du plan, feuille 2.', en: 'Photos and models set the quality and the spirit, not the dimensions. Shape and dimensions are those of the drawing, sheet 2.' },
  typeFab: { fr: "Plan d'intention", en: 'Design-intent drawing' },
  revObj: { fr: 'Première émission, pour consultation (prix et délais)', en: 'First issue, for quotation (price and lead time)' },
  revDesc: { fr: 'Objet de la modification', en: 'Description of change' },
  revBy: { fr: 'Établi', en: 'By' },
  revChk: { fr: 'Vérifié', en: 'Checked' },
  refs: { fr: 'Repères', en: 'Item list' },
  data: { fr: 'Données de fabrication', en: 'Fabrication data' },
  notes: { fr: 'Notes', en: 'Notes' },
  genNotes: { fr: 'Notes générales, conventions et abréviations : FG-PIR-00, feuille 2.', en: 'General notes, conventions and abbreviations: FG-PIR-00, sheet 2.' },
  intent: { fr: 'Intention', en: 'Design intent' },
  schedule: { fr: 'Nuancier et mise en peinture', en: 'Paint schedule' },
  zone: { fr: 'Zone', en: 'Zone' },
  day: { fr: 'Jour', en: 'Day' },
  uv: { fr: 'UV', en: 'UV' },
  desc: { fr: 'Surface · teinte · sous UV · technique · finition', en: 'Surface · colour · under UV · technique · finish' },
  uvPrev: { fr: 'Sous lumière noire UV-A 365 nm (simulation)', en: 'Under UV-A 365 nm blacklight (simulation)' },
  human: { fr: 'Échelle humaine', en: 'Human scale' },
  adult: { fr: 'Adulte', en: 'Adult' },
  child: { fr: 'Enfant', en: 'Child' },
  dontScale: { fr: 'Ne pas mesurer sur le plan. Cotes en mm.', en: 'Do not scale the drawing. Dimensions in mm.' },
  detail: { fr: 'Détail', en: 'Detail' },
  paintNote: { fr: "Teintes indicatives : chaque zone est validée sur un échantillon peint, regardé à la lumière du jour et sous la lampe UV du parcours, avant la mise en peinture.", en: 'Colours are indicative: each zone is approved on a painted sample, viewed in daylight and under the course UV lamp, before painting starts.' },
  onA3: { fr: 'en A3', en: 'on A3' },
};

const DATE = '2026-10-26';

// ---------- Appareil de la feuille ----------

function frameSVG(lang) {
  const L = (x1, y1, x2, y2, w) => `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#111" stroke-width="${w}"/>`;
  const txt = (x, y, s, size = 2.6) => `<text x="${x}" y="${y}" font-size="${size}" text-anchor="middle" font-family="Bahnschrift, Arial" fill="#111">${s}</text>`;
  let s = '';
  s += `<rect x="15" y="5" width="400" height="287" fill="none" stroke="#111" stroke-width="0.25"/>`;
  s += `<rect x="20" y="10" width="390" height="277" fill="none" stroke="#111" stroke-width="0.7"/>`;
  // Grille de repérage : champs de 50 mm comptés depuis les repères de centrage.
  const cols = [20, 60, 110, 160, 210, 260, 310, 360, 410];
  const rows = [10, 48.5, 98.5, 148.5, 198.5, 248.5, 287];
  cols.slice(1, -1).forEach((x) => { s += L(x, 5, x, 10, 0.35); if (x < 160 || x > 260) s += L(x, 287, x, 292, 0.35); });
  rows.slice(1, -1).forEach((y) => { s += L(15, y, 20, y, 0.35) + L(410, y, 415, y, 0.35); });
  for (let i = 0; i < 8; i++) {
    const cx = (cols[i] + cols[i + 1]) / 2;
    s += txt(cx, 8.5, i + 1);
    if (i !== 3 && i !== 4) s += txt(cx, 290.5, i + 1);
  }
  for (let j = 0; j < 6; j++) {
    const cy = (rows[j] + rows[j + 1]) / 2 + 0.9;
    s += txt(17.5, cy, 'ABCDEF'[j]) + txt(412.5, cy, 'ABCDEF'[j]);
  }
  // Repères de centrage.
  s += L(210, 2, 210, 15, 0.7) + L(210, 282, 210, 295, 0.7) + L(6, 148.5, 25, 148.5, 0.7) + L(405, 148.5, 418, 148.5, 0.7);
  // Graduation métrique de référence, 100 mm en divisions de 10 mm.
  s += L(160, 289.5, 260, 289.5, 0.25);
  for (let x = 160; x <= 260; x += 10) {
    const big = (x - 160) % 50 === 0;
    s += L(x, big ? 287.6 : 288.4, x, big ? 291.4 : 290.6, big ? 0.35 : 0.25);
  }
  s += `<text x="262.5" y="290.4" font-size="1.9" font-family="Bahnschrift, Arial" fill="#111">100 mm</text>`;
  return `<svg class="frame" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 297" width="420mm" height="297mm">${s}</svg>`;
}

// Symbole du premier dièdre : tronc de cône de face, puis vu du petit bout, placé à sa droite.
function projSymbol() {
  const ax = `stroke="#111" stroke-width="0.18" stroke-dasharray="1.6 0.5 0.2 0.5"`;
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 9" width="16mm" height="7.2mm">`
    + `<path d="M1.6 3.1 L7.4 1.1 L7.4 7.9 L1.6 5.9 Z" fill="none" stroke="#111" stroke-width="0.35"/>`
    + `<circle cx="14.6" cy="4.5" r="3.4" fill="none" stroke="#111" stroke-width="0.35"/><circle cx="14.6" cy="4.5" r="1.4" fill="none" stroke="#111" stroke-width="0.35"/>`
    + `<line x1="0.6" y1="4.5" x2="19.2" y2="4.5" ${ax}/><line x1="14.6" y1="0.4" x2="14.6" y2="8.6" ${ax}/></svg>`;
}

function titleBlock(s, lang, info) {
  const cell = (cls, label, value) => `<div class="${cls}"><span>${esc(tr(label, lang))}</span>${value}</div>`;
  const alt = lang === 'fr' ? 'en' : 'fr';
  return `<div class="tb" style="left:${mm(Z.tb.x)};top:${mm(Z.tb.y)}">
    <div class="r1">
      ${cell('c', T.createdBy, '<b>FGF</b>')}
      ${cell('c', T.approvedBy, '<b>&nbsp;</b>')}
      ${cell('c', T.docType, `<b>${esc(tr(info.type, lang))}</b>`)}
      ${cell('c st', T.status, `<b>${esc(tr(T.statusV, lang))}</b>`)}
      ${cell('c', T.scale, `<b>${esc(info.scale)}</b>`)}
      ${cell('c pj', T.proj, projSymbol())}
    </div>
    <div class="r2">
      ${cell('own', T.owner2, `<b>FUN GALAXY<br>FACTORY</b><em>${esc(tr(T.owner, lang))}</em>`)}
      ${cell('ttl', T.title, `<b>${esc(tr(s.name, lang))}</b><i>${esc(tr(s.name, alt))}</i><em>${esc(tr(T.project, lang))} · ${esc(tr(T.subtitle, lang))}</em>`)}
      <div class="idb">
        ${cell('idn', T.idNo, `<b>FG-PIR-${esc(s.id)}</b>`)}
        <div class="idr">
          ${cell('c', T.rev, '<b>A</b>')}
          ${cell('c dt', T.date, `<b>${DATE}</b>`)}
          ${cell('c', T.langL, `<b>${lang.toUpperCase()}</b>`)}
          ${cell('c', T.sheet, `<b>${info.sheet}/${info.of}</b>`)}
        </div>
      </div>
    </div>
  </div>`;
}

function revTable(lang) {
  return `<table class="rev" style="left:${mm(Z.rev.x)};top:${mm(Z.rev.y)}"><tr><th>${esc(tr(T.rev, lang))}</th><th>${esc(tr(T.date, lang))}</th><th>${esc(tr(T.revDesc, lang))}</th><th>${esc(tr(T.revBy, lang))}</th><th>${esc(tr(T.revChk, lang))}</th></tr>`
    + `<tr><td>A</td><td>${DATE}</td><td>${esc(tr(T.revObj, lang))}</td><td>FGF</td><td></td></tr></table>`;
}

// Échelle graphique : reste juste quand le PDF est imprimé en A4 ou regardé à l'écran.
function scaleBar(den, lang, x, y) {
  const steps = den <= 5 ? [0, 100, 200, 300, 400, 500] : den <= 10 ? [0, 200, 400, 600, 800, 1000] : den <= 25 ? [0, 500, 1000, 1500, 2000] : [0, 1000, 2000, 3000, 4000, 5000];
  const unit = steps[1] / den;
  let s = '';
  steps.slice(0, -1).forEach((v, i) => { s += `<rect x="${i * unit}" y="1.6" width="${unit}" height="1.4" fill="${i % 2 ? '#fff' : '#111'}" stroke="#111" stroke-width="0.18"/>`; });
  steps.forEach((v, i) => { s += `<text x="${i * unit}" y="5.6" font-size="2" text-anchor="middle" font-family="Bahnschrift, Arial" fill="#111">${v}</text>`; });
  const w = unit * (steps.length - 1);
  s += `<text x="${w + 3}" y="3.2" font-size="2.2" font-family="Bahnschrift, Arial" fill="#111">mm · 1:${den} ${esc(tr(T.onA3, lang))}</text>`;
  return `<svg class="abs" style="left:${mm(x)};top:${mm(y)}" xmlns="http://www.w3.org/2000/svg" viewBox="-2 0 ${w + 50} 6.4" width="${mm(w + 52)}" height="6.4mm">${s}</svg>`;
}

// ---------- Composition des vues ----------

const pads = (v, extra = {}) => ({ l: 12, r: 12, t: 12, b: 14, ...(v.pad || {}), ...extra });

function viewSVG(v, c, box, wMM, hMM) {
  return c.toSVG({ x0: box[0], y0: box[1], x1: box[2], y1: box[3] }, wMM, hMM);
}

function markDetails(c, s, key) {
  const k = c.k;
  Object.entries(s.detailViews || {}).forEach(([, d], i) => {
    if (!d.on || d.on[0] !== key) return;
    const [, x, y, r] = d.on;
    const L = String.fromCharCode(65 + i);
    c.push(`<circle cx="${G.fx(x)}" cy="${G.fy(y)}" r="${G.R(r)}" fill="none" stroke="#111" stroke-width="${G.R(0.25 * k)}"/>`);
    const a = G.deg(40);
    c.text(x + Math.cos(a) * (r + 2.6 * k), y + Math.sin(a) * (r + 2.6 * k) - 1.2 * k, L, { size: 3.6, weight: 600 });
  });
}

// Projection européenne : vue de gauche à DROITE de la face, vue de dessus SOUS la face, alignées.
function fabLayout(s, lang, A) {
  const F = s.views[s.fab.front];
  const Lv = s.fab.left ? s.views[s.fab.left] : null;
  const P = s.fab.top ? s.views[s.fab.top] : null;
  const gap = 7;
  let L = null;
  for (const den of (s.fab.scale ? [s.fab.scale] : DENS)) {
    const k = den;
    const pF = pads(F), pL = Lv && pads(Lv), pP = P && pads(P);
    const cx0 = Math.min(F.bbox[0] - pF.l * k, P ? P.bbox[0] - pP.l * k : Infinity);
    const cx1 = Math.max(F.bbox[2] + pF.r * k, P ? P.bbox[2] + pP.r * k : -Infinity);
    const ry0 = Math.min(F.bbox[1] - pF.b * k, Lv ? Lv.bbox[1] - pL.b * k : Infinity);
    const ry1 = Math.max(F.bbox[3] + pF.t * k, Lv ? Lv.bbox[3] + pL.t * k : -Infinity);
    const colW = (cx1 - cx0) / k, rowH = (ry1 - ry0) / k;
    const lW = Lv ? (Lv.bbox[2] - Lv.bbox[0]) / k + pL.l + pL.r : 0;
    const pH = P ? (P.bbox[3] - P.bbox[1]) / k + pP.t + pP.b : 0;
    const W = colW + (Lv ? gap + lW : 0), H = rowH + (P ? gap + pH : 0);
    const fits = W <= A.w && rowH <= A.h && (H <= A.h || (H <= A.hLeft && colW <= A.wLeft));
    if (fits) { L = { den, k, cx0, cx1, ry0, ry1, colW, rowH, lW, pH, W, H, pF, pL, pP }; break; }
  }
  if (!L) throw new Error(`${s.id} : les vues de fabrication ne tiennent pas`);
  const { k } = L;
  const x0 = A.x + (L.H > A.h ? 0 : Math.max(0, (A.w - L.W) * (s.fab.alignX != null ? s.fab.alignX : 0.5)));
  const y0 = A.y + Math.max(0, ((L.H > A.h ? A.hLeft : A.h) - L.H) * (s.fab.alignY != null ? s.fab.alignY : 0.35));
  const out = [];
  const draw = (key, v, box, px, py, wMM, hMM, pp) => {
    const c = new Ctx({ mode: 'tech', k, lang });
    v.draw(c);
    const off = c.placeTags(v.bbox, { top: v.bbox[3] + (pp.t - 5.5) * k, bottom: v.bbox[1] - (pp.b - 8.5) * k, lo: box[0] + 3 * k, hi: box[2] - 3 * k });
    if (off.length) console.warn(`!! ${s.id} ${key} : repères ${off.join(', ')} hors de la vue, à répartir sur une autre vue`);
    markDetails(c, s, key);
    out.push(`<div class="view" style="left:${mm(px)};top:${mm(py)};width:${mm(wMM)};height:${mm(hMM)}">${viewSVG(v, c, box, wMM, hMM)}</div>`);
    // titre sous la vue, aligné sur son bord gauche
    const tx = px + (v.bbox[0] - box[0]) / k, ty = py + (box[3] - v.bbox[1]) / k + (v.titleDy != null ? v.titleDy : pp.b - 4);
    out.push(`<div class="vtitle" style="left:${mm(tx)};top:${mm(ty)}">${esc(tr(v.title, lang))}</div>`);
  };
  draw(s.fab.front, F, [L.cx0, L.ry0, L.cx1, L.ry1], x0, y0, L.colW, L.rowH, L.pF);
  if (Lv) draw(s.fab.left, Lv, [Lv.bbox[0] - L.pL.l * k, L.ry0, Lv.bbox[2] + L.pL.r * k, L.ry1], x0 + L.colW + gap, y0, L.lW, L.rowH, L.pL);
  if (P) draw(s.fab.top, P, [L.cx0, P.bbox[1] - L.pP.b * k, L.cx1, P.bbox[3] + L.pP.t * k], x0, y0 + L.rowH + gap, L.colW, L.pH, L.pP);
  // espaces libres pour les détails, du plus naturel au plus lointain
  const free = [];
  if (Lv && P) free.push({ x: x0 + L.colW + gap, y: y0 + L.rowH + gap, w: A.x + A.w - (x0 + L.colW + gap), h: A.y + A.h - (y0 + L.rowH + gap) });
  const tall = L.H > A.h;
  free.push({ x: x0 + L.W + gap, y: A.y, w: A.x + A.w - (x0 + L.W + gap), h: A.h });
  if (!tall) free.push({ x: A.x, y: y0 + L.H + gap, w: A.w, h: A.y + A.h - (y0 + L.H + gap) });
  free.push(tall ? { x: x0 + L.colW + gap, y: Z.strip.y, w: Z.strip.x + Z.strip.w - (x0 + L.colW + gap), h: Z.strip.h } : { ...Z.strip });
  // bas de la colonne de droite, réservé par la pièce quand ses textes laissent la place
  if (s.fab.colFree) free.splice(1, 0, { x: Z.col.x + 3.2, y: Z.col.y + Z.col.h - s.fab.colFree, w: Z.col.w - 3.2, h: s.fab.colFree });
  return { html: out.join(''), den: L.den, free };
}

// Range les détails dans les espaces libres, chacun à la plus grande échelle qui tient.
function placeDetails(s, lang, free, mainDen) {
  const out = [];
  const shelves = free.filter((r) => r.w > 20 && r.h > 20).map((r) => ({ ...r, cx: r.x }));
  Object.entries(s.detailViews || {}).forEach(([key, d], i) => {
    const L = String.fromCharCode(65 + i);
    const dp = { l: 6, r: 6, t: 8, b: 6, ...(d.pad || {}) };
    const dens = d.scale === 'main' ? [mainDen] : d.scale ? [d.scale] : DENS.filter((n) => n <= mainDen);
    let placed = false;
    for (const den of dens) {
      const w = (d.bbox[2] - d.bbox[0]) / den + dp.l + dp.r, h = (d.bbox[3] - d.bbox[1]) / den + dp.t + dp.b;
      const sh = shelves.find((r) => r.x + r.w - r.cx >= w && r.h >= h);
      if (!sh) continue;
      const c = new Ctx({ mode: 'tech', k: den, lang });
      d.draw(c);
      const box = [d.bbox[0] - dp.l * den, d.bbox[1] - dp.b * den, d.bbox[2] + dp.r * den, d.bbox[3] + dp.t * den];
      const off = c.placeTags(d.bbox, { top: d.bbox[3] + (dp.t - 5.5) * den, bottom: d.bbox[1] - (dp.b - 5.5) * den, lo: box[0] + 3 * den, hi: box[2] - 3 * den });
      if (off.length) console.warn(`!! ${s.id} détail ${key} : repères ${off.join(', ')} hors du cadre`);
      out.push(`<div class="view" style="left:${mm(sh.cx)};top:${mm(sh.y)};width:${mm(w)};height:${mm(h)}">${viewSVG(d, c, box, w, h)}</div>`);
      out.push(`<div class="dtitle" style="left:${mm(sh.cx)};top:${mm(sh.y)}"><b>${esc(tr(T.detail, lang))} ${L}</b> · ${esc(tr(d.title, lang))} · 1:${den}</div>`);
      sh.cx += w + 4;
      placed = true;
      break;
    }
    if (!placed) throw new Error(`${s.id} : le détail ${key} ne trouve pas de place`);
  });
  return out.join('');
}

// Planche de peinture : vues en couleur alignées sur le même sol, et la même vue sous UV
// à la même échelle (dessous, à droite, ou dans la colonne si la place manque).
const pBox = (v) => v.paintBox || v.bbox;
const pPad = (v) => ({ l: 6, r: 6, t: 15, b: 13, ...(v.paintPad || {}) });
const UVP = { l: 5, r: 5, t: 8, b: 4 };

function paintLayout(s, lang, A, maps) {
  const vs = s.paint.views.map((key) => s.views[key]);
  const uvV = s.views[s.paint.uvView || s.paint.views[0]];
  const gap = 8, vgap = 6;
  const options = [];
  for (const mode of s.paint.uvMode ? [s.paint.uvMode] : ['below', 'right', 'column']) {
    for (const den of (s.paint.scale ? [s.paint.scale] : DENS)) {
      const k = den;
      const ws = vs.map((v) => (pBox(v)[2] - pBox(v)[0]) / k + pPad(v).l + pPad(v).r);
      const above = Math.max(...vs.map((v) => pBox(v)[3] / k + pPad(v).t));
      const below = Math.max(...vs.map((v) => -Math.min(0, pBox(v)[1]) / k + pPad(v).b));
      const rowW = ws.reduce((a, b) => a + b, 0) + gap * (vs.length - 1), rowH = above + below;
      const ub = pBox(uvV);
      const uw = (ub[2] - ub[0]) / k + UVP.l + UVP.r;
      const uh = mode === 'below' ? Math.max(...vs.map((v) => pBox(v)[3] / k)) + Math.max(...vs.map((v) => -Math.min(0, pBox(v)[1]) / k)) + UVP.t + UVP.b : (ub[3] - Math.min(0, ub[1])) / k + UVP.t + UVP.b;
      const W = mode === 'right' ? rowW + gap + uw : rowW;
      let H = mode === 'below' ? rowH + vgap + uh : mode === 'right' ? Math.max(rowH, uh) : rowH;
      let uk = k;
      if (mode === 'below' && H > A.h) {
        // la simulation UV peut descendre d'un cran d'échelle
        const nk = DENS[DENS.indexOf(den) + 1];
        if (nk) { uk = nk; H = rowH + vgap + (uh - UVP.t - UVP.b) * (k / nk) + UVP.t + UVP.b; }
      }
      if (W <= A.w && H <= A.h) { options.push({ mode, den, k, uk, ws, above, below, rowW, rowH, uw, uh: mode === 'below' ? H - rowH - vgap : uh, W, H }); break; }
    }
  }
  if (!options.length) throw new Error(`${s.id} : les vues de peinture ne tiennent pas`);
  options.sort((a, b) => a.den - b.den);
  const L = options[0];
  const { k } = L;
  const x0 = A.x + (A.w - L.W) / 2;
  const y0 = A.y + (A.h - L.H) * 0.42;
  const out = [];
  let x = x0;
  const floorY = y0 + L.above;
  vs.forEach((v, i) => {
    const p = pPad(v);
    const b = pBox(v);
    const c = new Ctx({ mode: 'paint', k, lang, ...maps, zones: s.paint.zones, profile: 'illus' });
    v.draw(c);
    c.placeZones(b, { top: b[3] + (p.t - 5.5) * k, bottom: Math.min(0, b[1]) - (p.b - 7.6) * k });
    const box = [b[0] - p.l * k, -L.below * k, b[2] + p.r * k, L.above * k];
    const w = L.ws[i];
    out.push(`<div class="view" style="left:${mm(x)};top:${mm(y0)};width:${mm(w)};height:${mm(L.rowH)}">${viewSVG(v, c, box, w, L.rowH)}</div>`);
    out.push(`<div class="vtitle" style="left:${mm(x + p.l)};top:${mm(y0 + L.rowH - 4.2)}">${esc(tr(v.title, lang))}</div>`);
    x += w + gap;
  });
  let uv = '';
  if (L.mode === 'below') {
    const py = y0 + L.rowH + vgap;
    const uk = L.uk;
    const uAbove = Math.max(...vs.map((v) => pBox(v)[3] / uk)) + UVP.t, uBelow = L.uh - uAbove;
    let ux = 0;
    const kids = vs.map((v, i) => {
      const p = pPad(v), b = pBox(v), w = (b[2] - b[0]) / uk + p.l + p.r;
      const c = new Ctx({ mode: 'uvf', k: uk, lang, ...maps });
      v.draw(c);
      const svg = `<div class="view" style="left:${mm(ux)};top:0;width:${mm(w)};height:${mm(L.uh)}">${c.toSVG({ x0: b[0] - p.l * uk, x1: b[2] + p.r * uk, y0: -uBelow * uk, y1: uAbove * uk }, w, L.uh)}</div>`;
      ux += w + gap;
      return svg;
    }).join('');
    uv = `<div class="uvbox" style="left:${mm(x0)};top:${mm(py)};width:${mm(ux - gap)};height:${mm(L.uh)}">${kids}<span>${esc(tr(T.uvPrev, lang))} · 1:${uk}</span></div>`;
  } else if (L.mode === 'right') {
    const ub = pBox(uvV);
    const px = x0 + L.rowW + gap;
    const py = floorY + (-Math.min(0, ub[1]) / k + UVP.b) - L.uh;
    uv = uvPanel(s, lang, uvV, { x: px, y: py, w: L.uw, h: L.uh }, k, maps);
  }
  return { html: out.join('') + uv, den: L.den, uvInColumn: L.mode === 'column' };
}

function uvPanel(s, lang, v, box, k, maps) {
  const c = new Ctx({ mode: 'uvf', k, lang, ...maps });
  v.draw(c);
  const b = pBox(v);
  const vb = { x0: b[0] - UVP.l * k, x1: b[0] - UVP.l * k + box.w * k, y0: Math.min(0, b[1]) - UVP.b * k, y1: Math.min(0, b[1]) - UVP.b * k + box.h * k };
  return `<div class="uvbox" style="left:${mm(box.x)};top:${mm(box.y)};width:${mm(box.w)};height:${mm(box.h)}">${c.toSVG(vb, box.w, box.h)}<span>${esc(tr(T.uvPrev, lang))} · 1:${k}</span></div>`;
}

function zoneMaps(zones, uvLines) {
  const paintMap = {}, uvMap = {}, uvEdgeMap = {};
  zones.forEach((z) => (z.mats || []).forEach((m) => {
    const o = (z.colors && z.colors[m]) || {};
    paintMap[m] = o.day || z.day; uvMap[m] = o.uv || z.uv;
    if (o.uvEdge || z.uvEdge) uvEdgeMap[m] = o.uvEdge || z.uvEdge;
  }));
  return { paintMap, uvMap, uvEdgeMap, uvLineMap: uvLines || null };
}

// Silhouettes d'échelle à côté de la pièce, dans la bande basse. Renvoie aussi la largeur prise.
function humanInset(s, lang, box, maps, mode = 'paint') {
  const v = s.views[s.paint.views[0]];
  const b = pBox(v);
  const pieceW = b[2] - b[0], pieceH = s.overall.H;
  const gapW = 350;
  const figW = 0.27 * 1830 + 0.08 * 1830 + 0.26 * 1100;
  const worldW = figW + gapW + pieceW, worldH = Math.max(1830, pieceH);
  const head = 4;
  let den = null;
  for (const n of [10, 20, 25, 50, 100]) if (worldW / n <= box.w - 60 && worldH / n + 3.2 <= box.h - head) { den = n; break; }
  const k = den;
  const c = mode === 'line' ? new Ctx({ mode: 'line', k, lang, profile: 'illus' }) : new Ctx({ mode: 'paint', k, lang, ...maps, zones: s.paint.zones });
  scaleFigures(c, 0);
  c.g({ transform: `translate(${G.R(figW + gapW - b[0])} 0)` }, () => v.draw(c));
  c.autoZones = [];
  c.floor(-120, worldW + 120);
  const lab = (x, y, t) => c.push(`<text x="${G.fx(x)}" y="${G.fy(y)}" font-size="${G.R(2.1 * k)}" text-anchor="middle" font-family="Bahnschrift, Arial" fill="#333">${esc(t)}</text>`);
  lab(0.27 * 1830 / 2, 1830 + 0.9 * k, '1830');
  lab(0.27 * 1830 + 0.08 * 1830 + 0.26 * 1100 / 2, 1100 + 0.9 * k, '1100');
  lab(figW + gapW + pieceW / 2, pieceH + 0.9 * k, String(pieceH));
  const w = worldW / k + 6, h = box.h - head;
  const vb = { x0: -3 * k, x1: worldW + 3 * k, y0: -1 * k, y1: h * k - 1 * k };
  const html = `<div class="inset" style="left:${mm(box.x)};top:${mm(box.y)}"><div class="ih">${esc(tr(T.human, lang))} · 1:${den}</div><div style="width:${mm(w)};height:${mm(h)}">${c.toSVG(vb, w, h)}</div></div>`;
  return { html, w };
}

// ---------- Planches ----------

function paintSheet(s, lang, page) {
  const maps = zoneMaps(s.paint.zones, s.paint.uvLines);
  const { html, den, uvInColumn } = paintLayout(s, lang, Z.main, maps);
  const zoneRows = s.paint.zones.map((z) => `<tr><td class="zc">${esc(z.id)}</td><td class="sw"><i style="background:${z.day}"></i></td><td class="sw"><i class="u" style="background:${z.uv}"></i></td>`
    + `<td><b>${esc(tr(z.name, lang))}</b> · ${esc(tr(z.ref, lang))}<br><span class="uvn">UV : ${esc(tr(z.uvNote, lang))}</span><br>${esc(tr(z.tech, lang))}<span class="fin"> · ${esc(tr(z.finish, lang))}</span></td></tr>`).join('');
  const col = `<div class="col" style="left:${mm(Z.col.x)};top:${mm(Z.col.y)};width:${mm(Z.col.w)};height:${mm(Z.col.h)}">
    <h3>${esc(tr(T.intent, lang))}</h3><p class="lead">${esc(tr(s.intro, lang))}</p>
    <h3>${esc(tr(T.schedule, lang))}</h3>
    <table class="ps"><tr><th>${esc(tr(T.zone, lang))}</th><th>${esc(tr(T.day, lang))}</th><th>${esc(tr(T.uv, lang))}</th><th>${esc(tr(T.desc, lang))}</th></tr>${zoneRows}</table>
    <p class="small">${esc(tr(T.paintNote, lang))}</p>
  </div>`;
  let uv = '';
  if (uvInColumn) {
    const uvV = s.views[s.paint.uvView || s.paint.views[0]];
    const b = pBox(uvV);
    const h = s.paint.uvH || 62;
    let k = DENS.find((n) => (b[2] - b[0]) / n + UVP.l + UVP.r <= Z.col.w - 3 && (b[3] - Math.min(0, b[1])) / n + UVP.t + UVP.b <= h);
    const w = (b[2] - b[0]) / k + UVP.l + UVP.r, hh = (b[3] - Math.min(0, b[1])) / k + UVP.t + UVP.b;
    uv = uvPanel(s, lang, uvV, { x: Z.col.x + 3.2, y: Z.col.y + Z.col.h - hh, w, h: hh }, k, maps);
  }
  const strip = { x: Z.strip.x, y: Z.strip.y, w: Z.strip.w, h: 44 };
  const inset = humanInset(s, lang, strip, maps);
  return page({ s, lang, type: T.typePaint, sheet: 1, den, body: html + col + uv + inset.html + scaleBar(den, lang, Z.strip.x + inset.w + 10, Z.bar.y) });
}

// Une image de référence contenue dans sa boîte ; les pastilles numérotées sont posées par le script de la page.
function refFig(r, box, lang) {
  const marks = (r.marks || []).map((m) => `<b class="mk" data-x="${m.x}" data-y="${m.y}">${m.n}</b>`).join('');
  const credit = [r.credit, r.lic].filter(Boolean).map((x) => esc(tr(x, lang))).join(' · ');
  const cover = r.fit === 'cover';
  const [fx, fy] = r.focus || [0.5, 0.5];
  const st = cover ? ` style="object-fit:cover;object-position:${fx * 100}% ${fy * 100}%"` : '';
  // colonne étroite : légende et crédit sur deux lignes, sinon le crédit (CC BY : obligatoire) disparaît
  const two = box.w < 100;
  const cap = `<b>${esc(r.tag)}</b> ${esc(tr(r.cap, lang))}`;
  return `<figure class="rf${two ? ' two' : ''}" style="left:${mm(box.x)};top:${mm(box.y)};width:${mm(box.w)};height:${mm(box.h)}">
    <div class="ri" data-fit="${cover ? 'cover' : 'contain'}" data-fx="${fx}" data-fy="${fy}"><img src="${esc(r.src)}" referrerpolicy="no-referrer" alt=""${st}>${marks}</div>
    <figcaption>${two ? `<i>${cap}</i>` : cap}<span>${credit}</span></figcaption></figure>`;
}

// Planche 1 : les pièces réelles qui servent de modèle, ce qu'on en garde, ce qu'on fait mieux, la mise en peinture.
function refSheet(s, lang, page) {
  const R0 = s.refs;
  const imgs = [R0.hero, ...(R0.more || [])].map((r, i) => ({ ...r, tag: r.tag || `R${i + 1}` }));
  // la cible (rendu 3D, 4:3) en grand ; les références réelles en colonne, recadrées
  let html = refFig(imgs[0], { x: 24, y: 14, w: 204, h: 153 }, lang);
  const more = imgs.slice(1, 4).map((r) => (r.fit ? r : { ...r, fit: 'cover' }));
  const gap = 4, mh = more.length ? (153 - gap * (more.length - 1)) / more.length : 0;
  more.forEach((r, i) => { html += refFig(r, { x: 232, y: 14 + i * (mh + gap), w: 62, h: mh }, lang); });
  const li = (arr, numbered) => `<${numbered ? 'ol' : 'ul'}>${(arr || []).map((t) => `<li>${esc(tr(t, lang))}</li>`).join('')}</${numbered ? 'ol' : 'ul'}>`;
  html += `<div class="rl" style="left:${mm(24)};top:${mm(174)};width:${mm(270)};height:${mm(64)}">
    <div><h3>${esc(tr(T.take, lang))}</h3>${li(R0.take, true)}</div>
    <div><h3>${esc(tr(T.better, lang))}</h3>${li(R0.better, false)}</div></div>`;
  const maps = zoneMaps(s.paint.zones, s.paint.uvLines);
  const zoneRows = s.paint.zones.map((z) => `<tr><td class="zc">${esc(z.id)}</td><td class="sw"><i style="background:${z.day}"></i></td><td class="sw"><i class="u" style="background:${z.uv}"></i></td>`
    + `<td><b>${esc(tr(z.name, lang))}</b> · ${esc(tr(z.ref, lang))}<br><span class="uvn">UV : ${esc(tr(z.uvNote, lang))}</span><br>${esc(tr(z.tech, lang))}<span class="fin"> · ${esc(tr(z.finish, lang))}</span></td></tr>`).join('');
  const o = s.overall;
  const col = `<div class="col" style="left:${mm(Z.col.x)};top:${mm(Z.col.y)};width:${mm(Z.col.w)};height:${mm(Z.col.h)}">
    <h3>${esc(tr(T.intent, lang))}</h3><p class="lead">${esc(tr(s.intro, lang))}</p>
    <p class="env"><b>${esc(tr(T.envelope, lang))}</b> ${o.L} × ${o.W} × ${o.H} mm</p>
    <h3>${esc(tr(T.schedule, lang))}</h3>
    <table class="ps"><tr><th>${esc(tr(T.zone, lang))}</th><th>${esc(tr(T.day, lang))}</th><th>${esc(tr(T.uv, lang))}</th><th>${esc(tr(T.desc, lang))}</th></tr>${zoneRows}</table>
    <p class="small">${esc(tr(T.paintNote, lang))}</p><p class="small">${esc(tr(T.refNote, lang))}</p>
  </div>`;
  const inset = humanInset(s, lang, { x: Z.strip.x, y: Z.strip.y, w: Z.strip.w, h: 44 }, maps, 'line');
  return page({ s, lang, type: T.typeRef, sheet: 1, scale: lang === 'fr' ? 'sans' : 'NTS', body: html + col + inset.html });
}

function fabSheet(s, lang, page) {
  const { html, den, free } = fabLayout(s, lang, Z.main);
  const dets = placeDetails(s, lang, free, den);
  const refs = `<table class="refs">${s.details.map((d) => `<tr><td class="n">${d.n}</td><td>${esc(tr(d, lang))}</td></tr>`).join('')}</table>`;
  const data = `<table class="data">${(s.data || []).map((d) => `<tr><th>${esc(tr(d.k, lang))}</th><td>${esc(tr(d.v, lang))}</td></tr>`).join('')}</table>`;
  const notes = `<ol class="notes">${(s.notes || []).map((n) => `<li>${esc(tr(n, lang))}</li>`).join('')}<li>${esc(tr(T.genNotes, lang))}</li></ol>`;
  const col = `<div class="col" style="left:${mm(Z.col.x)};top:${mm(Z.col.y)};width:${mm(Z.col.w)};height:${mm(Z.col.h)}">
    <h3>${esc(tr(T.refs, lang))}</h3>${refs}<h3>${esc(tr(T.data, lang))}</h3>${data}<h3>${esc(tr(T.notes, lang))}</h3>${notes}</div>`;
  const dontScale = `<div class="dont" style="left:${mm(Z.bar.x + 142)};top:${mm(Z.bar.y + 0.6)}">${esc(tr(T.dontScale, lang))}</div>`;
  return page({ s, lang, type: T.typeFab, sheet: 2, den, body: html + dets + col + scaleBar(den, lang, Z.bar.x, Z.bar.y) + dontScale });
}

function pieceSheet({ s, lang, type, sheet, den, scale, body }) {
  return `<section class="page">${frameSVG(lang)}${body}${revTable(lang)}${titleBlock(s, lang, { type, scale: scale || `1:${den}`, sheet, of: 2 })}</section>`;
}

function pieceSheets(s, lang) {
  return [s.refs ? refSheet(s, lang, pieceSheet) : paintSheet(s, lang, pieceSheet), fabSheet(s, lang, pieceSheet)];
}

const CSS = `
@page { size: 420mm 297mm; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { background: #fff; }
body { font-family: Bahnschrift, 'DIN Alternate', 'Segoe UI', Arial, sans-serif; color: #141414; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.page { width: 420mm; height: 297mm; position: relative; overflow: hidden; page-break-after: always; background: #fff; }
.page > * { position: absolute; }
.frame { left: 0; top: 0; }
.abs { position: absolute; }
.view svg, .inset svg, .uvbox svg { display: block; }
.vtitle { font-size: 3mm; font-weight: 600; text-transform: uppercase; letter-spacing: 0.35mm; white-space: nowrap; }
.dtitle { font-size: 2.5mm; white-space: nowrap; text-transform: uppercase; letter-spacing: 0.2mm; }
.dtitle b { font-weight: 600; }
.col { border-left: 0.25mm solid #111; padding-left: 3.2mm; font-size: 2.55mm; line-height: 1.34; }
.col h3 { font-size: 2.6mm; text-transform: uppercase; letter-spacing: 0.35mm; font-weight: 600; border-bottom: 0.25mm solid #111; padding-bottom: 0.6mm; margin: 2.6mm 0 1.3mm; }
.col h3:first-child { margin-top: 0.4mm; }
.col .lead { font-size: 2.75mm; line-height: 1.4; }
.col .small { font-size: 2.2mm; color: #333; margin-top: 1.4mm; line-height: 1.3; }
.refs, .data, .ps { border-collapse: collapse; width: 100%; }
.refs td { border-bottom: 0.13mm solid #999; padding: 0.55mm 0.8mm; vertical-align: top; }
.refs td.n { width: 6mm; text-align: center; font-weight: 600; }
.refs td.n::before { content: ''; }
.data th { text-align: left; font-weight: 400; color: #444; width: 33mm; padding: 0.55mm 1mm 0.55mm 0; border-bottom: 0.13mm solid #999; vertical-align: top; }
.data td { padding: 0.55mm 0; border-bottom: 0.13mm solid #999; vertical-align: top; }
.notes { padding-left: 4mm; }
.notes li { margin-bottom: 0.7mm; }
.ps th { font-size: 2mm; font-weight: 600; text-transform: uppercase; letter-spacing: 0.2mm; text-align: left; border-bottom: 0.25mm solid #111; padding: 0 0.6mm 0.6mm; }
.ps td { border-bottom: 0.13mm solid #999; padding: 0.9mm 0.6mm; vertical-align: top; font-size: 2.3mm; line-height: 1.3; }
.ps td.zc { font-weight: 600; font-size: 2.7mm; width: 7mm; }
.ps td.sw { width: 7.4mm; padding-left: 0; padding-right: 0; }
.ps td.sw i { display: block; width: 6.4mm; height: 6.4mm; border: 0.18mm solid #111; border-radius: 0.6mm; }
.ps td.sw i.u { box-shadow: inset 0 0 0 0.9mm #07070b; }
.ps .uvn { color: #3c3c46; }
.ps .fin { color: #3c3c46; }
.uvbox { background: #07070b; border-radius: 1.2mm; overflow: hidden; }
.uvbox .view { position: absolute; }
.uvbox span { position: absolute; left: 2.4mm; top: 1.6mm; font-size: 2.1mm; color: #c9c9d6; letter-spacing: 0.2mm; text-transform: uppercase; }
.inset .ih { font-size: 2.4mm; font-weight: 600; text-transform: uppercase; letter-spacing: 0.3mm; margin-bottom: 0.4mm; }
.inset .il { font-size: 2mm; color: #444; }
.rf { margin: 0; }
.rf .ri { position: absolute; left: 0; top: 0; right: 0; bottom: 5.4mm; background: #f3f1ec; border: 0.25mm solid #111; overflow: hidden; }
.rf .ri img { position: absolute; left: 0; top: 0; width: 100%; height: 100%; object-fit: contain; }
.rf .mk { position: absolute; width: 5.6mm; height: 5.6mm; margin: -2.8mm 0 0 -2.8mm; border-radius: 50%; background: #fff; border: 0.35mm solid #111; font-size: 3mm; line-height: 4.9mm; text-align: center; font-weight: 600; box-shadow: 0 0 0 0.5mm rgba(255,255,255,.75); }
.rf figcaption { position: absolute; left: 0; right: 0; bottom: 0; height: 5mm; font-size: 2.25mm; line-height: 1.2; overflow: hidden; display: flex; gap: 1.2mm; align-items: baseline; padding-top: 0.8mm; white-space: nowrap; }
.rf figcaption b { font-weight: 600; }
.rf figcaption span { color: #555; font-size: 1.95mm; margin-left: auto; overflow: hidden; text-overflow: ellipsis; }
.rf.two .ri { bottom: 8mm; }
.rf.two figcaption { display: block; height: 7.6mm; }
.rf.two figcaption i, .rf.two figcaption span { display: block; font-style: normal; overflow: hidden; text-overflow: ellipsis; margin: 0 0 0.3mm; }
.rl { display: grid; grid-template-columns: 1fr 1fr; gap: 7mm; font-size: 2.85mm; line-height: 1.36; }
.rl h3 { font-size: 2.6mm; text-transform: uppercase; letter-spacing: 0.35mm; font-weight: 600; border-bottom: 0.25mm solid #111; padding-bottom: 0.6mm; margin: 0 0 1.4mm; }
.rl ol, .rl ul { padding-left: 4.6mm; }
.rl li { margin-bottom: 0.9mm; }
.rl ol li::marker { font-weight: 600; }
.col .env { font-size: 2.55mm; margin-top: 1.2mm; }
.col .env b { font-weight: 600; text-transform: uppercase; letter-spacing: 0.25mm; font-size: 2.3mm; margin-right: 1mm; }
.dont { font-size: 2.3mm; font-weight: 600; text-transform: uppercase; letter-spacing: 0.25mm; white-space: nowrap; }
.rev { border-collapse: collapse; width: 180mm; table-layout: fixed; font-size: 2.2mm; background: #fff; }
.rev th, .rev td { border: 0.25mm solid #111; padding: 0.3mm 1mm; text-align: left; height: 3.6mm; white-space: nowrap; overflow: hidden; }
.rev th { font-weight: 400; color: #333; font-size: 1.9mm; height: 3.4mm; }
.rev th:nth-child(1) { width: 10mm; } .rev th:nth-child(2) { width: 21mm; } .rev th:nth-child(4), .rev th:nth-child(5) { width: 17mm; }
.rev td { height: 6.6mm; }
.tb { width: 180mm; height: 36mm; border: 0.7mm solid #111; background: #fff; display: grid; grid-template-rows: 10mm 1fr; }
.tb span { display: block; font-size: 1.75mm; color: #333; letter-spacing: 0.1mm; text-transform: uppercase; line-height: 1.1; }
.tb b { font-weight: 600; }
.tb .r1 { display: grid; grid-template-columns: 20mm 22mm 54mm 40mm 20mm 1fr; border-bottom: 0.35mm solid #111; }
.tb .r1 .c { border-right: 0.25mm solid #111; padding: 0.8mm 1.2mm; font-size: 2.6mm; overflow: hidden; }
.tb .r1 .c:last-child { border-right: none; }
.tb .r1 .st b { color: #9b2316; text-transform: uppercase; letter-spacing: 0.2mm; }
.tb .r1 .pj { padding: 0.5mm 1mm 0; }
.tb .r1 .pj svg { display: block; margin: -0.2mm auto 0; }
.tb .r2 { display: grid; grid-template-columns: 42mm 1fr 52mm; }
.tb .own { border-right: 0.35mm solid #111; padding: 1mm 1.4mm; }
.tb .own b { display: block; font-size: 4.3mm; line-height: 1.02; letter-spacing: 0.15mm; margin-top: 1.4mm; }
.tb .own em { display: block; font-style: normal; font-size: 2.3mm; margin-top: 1mm; }
.tb .ttl { border-right: 0.35mm solid #111; padding: 1mm 1.6mm; overflow: hidden; }
.tb .ttl b { display: block; font-size: 5.2mm; line-height: 1.05; margin-top: 0.8mm; letter-spacing: -0.05mm; }
.tb .ttl i { display: block; font-style: normal; font-size: 3mm; color: #333; margin-top: 0.3mm; }
.tb .ttl em { display: block; font-style: normal; font-size: 2.05mm; color: #333; margin-top: 1.2mm; }
.tb .idb { display: grid; grid-template-rows: 1fr 9.6mm; }
.tb .idn { padding: 1mm 1.4mm; border-bottom: 0.25mm solid #111; }
.tb .idn b { display: block; font-size: 5.6mm; letter-spacing: 0.2mm; margin-top: 1mm; }
.tb .idr { display: grid; grid-template-columns: 9mm 19mm 11mm 1fr; }
.tb .idr .c { border-right: 0.25mm solid #111; padding: 0.7mm 1mm; font-size: 2.6mm; }
.tb .idr .c:last-child { border-right: none; }
`;

const MARKS_JS = `function placeMarks(){document.querySelectorAll('.rf .ri').forEach(function(b){var im=b.querySelector('img');if(!im||!im.naturalWidth)return;var W=b.clientWidth,H=b.clientHeight,cv=b.dataset.fit==='cover',r=(cv?Math.max:Math.min)(W/im.naturalWidth,H/im.naturalHeight),w=im.naturalWidth*r,h=im.naturalHeight*r,x0=(W-w)*(cv?parseFloat(b.dataset.fx):0.5),y0=(H-h)*(cv?parseFloat(b.dataset.fy):0.5);b.querySelectorAll('.mk').forEach(function(m){var mx=x0+w*parseFloat(m.dataset.x),my=y0+h*parseFloat(m.dataset.y);m.style.left=mx+'px';m.style.top=my+'px';if(mx<0||my<0||mx>W||my>H)m.style.display='none';});});}window.addEventListener('load',placeMarks);`;

function doc(pages, extraCSS = '') {
  return `<!doctype html><html><head><meta charset="utf-8"><title>Décors pirates</title><style>${CSS}${extraCSS}</style><script>${MARKS_JS}</script></head><body>${pages.join('')}</body></html>`;
}

module.exports = { pieceSheets, doc, frameSVG, titleBlock, revTable, scaleBar, zoneMaps, T, tr, esc, mm, Z, DENS, DATE, CSS, projSymbol };
