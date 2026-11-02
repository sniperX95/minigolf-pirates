// Contexte de dessin : une seule géométrie, trois rendus.
//  - 'tech'  : plan au trait sur fond blanc (ISO 128), cotes en mm. Profil 'fab' (fabrication) ou 'illus'.
//  - 'paint' : élévation de mise en peinture, aplats par zone de peinture, ombre posée au feutre.
//  - 'uvf'   : simulation sous lumière noire, chaque zone dans sa teinte UV, sur fond noir. Aucun halo.
//  - 'line'  : le trait du plan, sans cotes, repères ni axes (encart d'échelle humaine).
// Coordonnées en mm réels, Y vers le haut. k = mm monde par mm papier.

const G = require('./geo');

// Teintes de secours quand une matière n'appartient à aucune zone de peinture.
const DEFAULT_PAINT = {
  wood: '#6b4a2f', woodDark: '#4a3221', woodLight: '#8a6440', trim: '#b88a2e', metal: '#4d535c', iron: '#2f3338', brass: '#c39a3a',
  sail: '#e8e0cc', sailShade: '#cfc5ad', rope: '#b89a66', bone: '#e9e2cf', rock: '#6d6a66', rockDark: '#4f4c49', moss: '#5f7a3a',
  tentacle: '#6c3d7a', belly: '#c98aa8', sucker: '#e6c3cf', gold: '#d9b23a', gemPink: '#c4497e', gemCyan: '#3fa3b5', gemGreen: '#3f9a5a',
  gemRed: '#b03a3a', black: '#1d1d22', glass: '#9fc6cf', flag: '#1d1d22', dark: '#3a3a42', mech: '#8a96a8', skin: '#6c3d7a',
  feather: '#c8322b', featherB: '#2f5fae', featherG: '#3f8a4a', featherY: '#e3b52c', beak: '#e8dcc4', cloth: '#7a2e2a', leather: '#5a3a24',
};
const LINE_MATS = ['detail', 'fine', 'grain', 'hatch', 'hidden', 'axis', 'lane', 'ballPath', 'floor', 'rig', 'mechLine'];
const isLine = (m) => LINE_MATS.includes(m) || /^detail|^glow/.test(m);

function matStyle(mat, ctx) {
  const k = ctx.k;
  const W = (mm) => mm * k;
  let mode = ctx.mode;
  if (mat === 'none') return { fill: 'none', stroke: 'none' };
  if (mode === 'line') {
    if (['hidden', 'axis', 'lane', 'ballPath', 'mechLine'].includes(mat)) return null;
    mode = 'tech';
  }
  // Reflet : invisible au plan, trait clair en peinture, couleur UV choisie par la pièce sous lumière noire.
  if (mat === 'glint') {
    if (mode === 'paint') return { fill: 'none', stroke: '#ffffff', 'stroke-width': W(0.45), 'stroke-opacity': 0.55, 'stroke-linecap': 'round' };
    if (mode === 'uvf' && ctx.uvLineMap && ctx.uvLineMap.glint) return { fill: 'none', stroke: ctx.uvLineMap.glint, 'stroke-width': W(0.5), 'stroke-opacity': 0.9, 'stroke-linecap': 'round' };
    return null;
  }
  // Brai des coutures : trait noir franc dans tous les rendus.
  if (mat === 'pitch') return { fill: 'none', stroke: mode === 'uvf' ? '#000000' : '#111111', 'stroke-width': W(mode === 'tech' ? 0.25 : 0.3), 'stroke-linecap': 'round' };
  // Silhouettes humaines d'échelle : gris clair, jamais dans la sous-couche ni sous UV.
  if (mat === 'figure') return mode === 'uvf' ? null : { fill: mode === 'tech' ? '#f3f3f5' : '#d9dadf', stroke: '#85868f', 'stroke-width': W(0.18), 'stroke-linejoin': 'round' };
  if (mode === 'tech') {
    // Fabrication (ISO 128, groupe 0,35) : contour 0,35 · détail et cotes 0,18 · fin et hachure 0,13.
    // Illustration : contours d'éléments 0,25 ; la silhouette d'ensemble passe à 0,7 par sous-couche.
    const WT = ctx.profile === 'illus'
      ? { out: 0.25, det: 0.18, fine: 0.13, hatch: 0.1, floor: 1.0, hid: 0.18 }
      : { out: 0.35, det: 0.18, fine: 0.13, hatch: 0.13, floor: 0.7, hid: 0.18 };
    const lines = {
      detail: ['#111111', WT.det], fine: ['#111111', WT.fine], grain: ['#3a3a3a', WT.hatch], hatch: ['#111111', WT.hatch],
      hidden: ['#111111', WT.hid, [2.2, 0.55]], axis: ['#111111', WT.fine, [4.3, 0.55, 0.15, 0.55]],
      lane: ['#111111', 0.25, [5, 1.6]], ballPath: ['#111111', 0.25, [1.6, 1.2]],
      floor: ['#111111', WT.floor], rig: ['#111111', WT.fine], mechLine: ['#111111', 0.25, [2, 1]],
    };
    const lm = lines[mat] || (isLine(mat) ? lines.detail : null);
    if (lm) {
      const [stroke, w, dash] = lm;
      const st = { fill: 'none', stroke, 'stroke-width': W(w), 'stroke-linecap': 'round', 'stroke-linejoin': 'round' };
      if (dash) st['stroke-dasharray'] = dash.map((v) => G.R(W(v))).join(' ');
      return st;
    }
    if (mat === 'shadow') return { fill: '#d9d9de', stroke: 'none' };
    if (mat === 'ballFill') return { fill: '#ffffff', stroke: '#111111', 'stroke-width': W(0.25) };
    // Plein : blanc, la forme se lit par le trait. Le noir reste noir (orbites, bouche du canon).
    const small = ['rope', 'sucker', 'coin', 'gold', 'gemPink', 'gemCyan', 'gemGreen', 'gemRed', 'glass', 'belly'];
    const fill = mat === 'black' || mat === 'flag' ? '#262626' : mat === 'dark' ? '#bdbdbd' : '#ffffff';
    return { fill, stroke: '#111111', 'stroke-width': W(small.includes(mat) ? WT.det : WT.out), 'stroke-linejoin': 'round', 'stroke-linecap': 'round' };
  }
  if (mode === 'paint') {
    if (['hidden', 'axis', 'lane', 'ballPath', 'mechLine'].includes(mat)) return null;
    if (mat === 'floor') return { fill: 'none', stroke: '#1d1d24', 'stroke-width': W(0.5) };
    if (isLine(mat)) return { fill: 'none', stroke: '#1d1d24', 'stroke-width': W(0.13), 'stroke-opacity': 0.55, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' };
    if (mat === 'shadow') return { fill: '#000000', stroke: 'none', 'fill-opacity': 0.18 };
    const hex = (ctx.paintMap && ctx.paintMap[mat]) || DEFAULT_PAINT[mat] || '#9a9aa6';
    return { fill: hex, stroke: '#1d1d24', 'stroke-width': W(0.22), 'stroke-linejoin': 'round', 'stroke-linecap': 'round' };
  }
  // 'uvf' : ce qui ne fluoresce pas tombe dans le noir, ce qui fluoresce garde sa teinte UV.
  if (['hidden', 'axis', 'lane', 'ballPath', 'mechLine', 'floor'].includes(mat)) return null;
  if (isLine(mat)) {
    const lc = ctx.uvLineMap && ctx.uvLineMap[mat];
    return lc ? { fill: 'none', stroke: lc, 'stroke-width': W(0.32), 'stroke-opacity': 0.9, 'stroke-linecap': 'round' } : { fill: 'none', stroke: '#000000', 'stroke-width': W(0.13), 'stroke-opacity': 0.45, 'stroke-linecap': 'round' };
  }
  if (mat === 'shadow') return null;
  const fill = (ctx.uvMap && ctx.uvMap[mat]) || '#121217';
  const edge = ctx.uvEdgeMap && ctx.uvEdgeMap[mat];
  return { fill, stroke: edge || '#050507', 'stroke-width': W(edge ? 0.45 : 0.15), 'stroke-linejoin': 'round', 'stroke-linecap': 'round' };
}

function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }

class Ctx {
  constructor({ mode = 'tech', k = 20, lang = 'fr', paintMap = null, uvMap = null, uvEdgeMap = null, uvLineMap = null, profile = 'fab', zones = null } = {}) {
    Object.assign(this, { mode, k, lang, paintMap, uvMap, uvEdgeMap, uvLineMap, profile, zones });
    this.stack = [[]];
    this.defs = [];
    this.uid = 0;
    Ctx.count = (Ctx.count || 0) + 1;
    this.px = 'u' + Ctx.count + '_';
  }
  get uv() { return false; } // ancien rendu néon, abandonné
  get tech() { return this.mode === 'tech' || this.mode === 'line'; }
  get ann() { return this.mode === 'tech'; } // cotes, repères, notes
  get paint() { return this.mode === 'paint'; }
  get uvf() { return this.mode === 'uvf'; }
  get color() { return this.mode === 'paint' || this.mode === 'uvf'; }
  t(o) { return o == null ? '' : typeof o === 'string' ? o : (o[this.lang] || o.fr || o.en); }
  push(s) { this.stack[this.stack.length - 1].push(s); }
  id(p = 'i') { this.uid += 1; return `${this.px}${p}${this.uid}`; }

  attrs(mat, extra = {}) {
    const st = matStyle(mat, this);
    if (!st) return null;
    let ex = extra;
    // Sous-couche de silhouette : on marque les pleins pour les redessiner en épais dessous.
    if (this.profile === 'illus' && !this.uvf && st.fill && st.fill !== 'none' && mat !== 'none' && mat !== 'shadow' && mat !== 'figure') ex = { ...ex, class: 's' };
    const a = { ...st, ...ex };
    return Object.entries(a).filter(([, v]) => v !== undefined && v !== null).map(([k2, v]) => `${k2}="${typeof v === 'number' ? G.R(v) : v}"`).join(' ').replace(new RegExp(`url\\(#(?!${this.px})`, 'g'), `url(#${this.px}`);
  }
  el(tag, geom, mat, extra = {}) {
    const a = this.attrs(mat, extra);
    if (a === null) return;
    this.push(`<${tag} ${geom} ${a}/>`);
  }
  path(d, mat, extra) { if (d) this.el('path', `d="${d}"`, mat, extra); }
  poly(pts, mat, extra, closed = true) { this.path(G.polyD(pts, closed), mat, extra); }
  curve(pts, mat, extra, closed = false) { this.path(G.crD(pts, closed), mat, extra); }
  circle(cx, cy, r, mat, extra) { this.el('circle', `cx="${G.fx(cx)}" cy="${G.fy(cy)}" r="${G.R(r)}"`, mat, extra); }
  ellipse(cx, cy, rx, ry, mat, extra, rotDeg = 0) {
    const tr = rotDeg ? ` transform="rotate(${G.R(-rotDeg)} ${G.fx(cx)} ${G.fy(cy)})"` : '';
    this.el('ellipse', `cx="${G.fx(cx)}" cy="${G.fy(cy)}" rx="${G.R(rx)}" ry="${G.R(ry)}"${tr}`, mat, extra);
  }
  // Image posée à l'échelle dans la boîte monde [x0, y0, x1, y1] : vue au trait rendue depuis une 3D de bibliothèque.
  // o.blend 'multiply' : une image posée sur une vue au trait (blanche, opaque) en garde les traits par-dessus
  image(href, x0, y0, x1, y1, o = {}) {
    this.push(`<image href="${esc(href)}" x="${G.fx(x0)}" y="${G.fy(y1)}" width="${G.R(x1 - x0)}" height="${G.R(y1 - y0)}" preserveAspectRatio="none"${o.opacity ? ` opacity="${o.opacity}"` : ''}${o.blend ? ` style="mix-blend-mode:${o.blend}"` : ''}/>`);
  }
  // Rectangle donné par son coin bas-gauche (monde).
  rect(x, y, w, h, mat, extra, rx = 0) {
    this.el('rect', `x="${G.fx(x)}" y="${G.fy(y + h)}" width="${G.R(w)}" height="${G.R(h)}"${rx ? ` rx="${G.R(rx)}"` : ''}`, mat, extra);
  }
  line(x1, y1, x2, y2, mat, extra) { this.el('line', `x1="${G.fx(x1)}" y1="${G.fy(y1)}" x2="${G.fx(x2)}" y2="${G.fy(y2)}"`, mat, extra); }

  // Groupe : opts.clip (d monde), opts.transform (chaîne SVG en repère retourné), opts.opacity
  g(opts, fn) {
    this.stack.push([]);
    fn();
    const body = this.stack.pop().join('');
    let attrs = '';
    if (opts.clip) {
      const cid = this.id('c');
      this.defs.push(`<clipPath id="${cid}"><path d="${opts.clip}"/></clipPath>`);
      attrs += ` clip-path="url(#${cid})"`;
    }
    if (opts.transform) attrs += ` transform="${opts.transform}"`;
    if (opts.opacity != null) attrs += ` opacity="${opts.opacity}"`;
    this.push(`<g${attrs}>${body}</g>`);
  }
  clip(d, fn) { this.g({ clip: d }, fn); }
  mirrorX(cx, fn) { this.g({ transform: `translate(${G.R(2 * cx)} 0) scale(-1 1)` }, fn); }
  rotate(angDeg, cx, cy, fn) { this.g({ transform: `rotate(${G.R(-angDeg)} ${G.fx(cx)} ${G.fy(cy)})` }, fn); }
  glow(level, fn) { fn(); }
  onlyTech(fn) { if (this.tech) fn(); }
  onlyColor(fn) { if (this.color) fn(); }

  // Dégradé linéaire en coordonnées monde (pour l'ombre posée en peinture).
  grad(p0, p1, stops) {
    const id = this.id('g');
    this.defs.push(`<linearGradient id="${id}" gradientUnits="userSpaceOnUse" x1="${G.fx(p0.x)}" y1="${G.fy(p0.y)}" x2="${G.fx(p1.x)}" y2="${G.fy(p1.y)}">${stops.map(([o, col, op]) => `<stop offset="${o}" stop-color="${col}" stop-opacity="${op}"/>`).join('')}</linearGradient>`);
    return `url(#${id})`;
  }

  // Dégradé radial (sphères) : centre lumineux décalé vers la lumière, en haut à gauche.
  rgrad(cx, cy, r, stops, fdx = -0.35, fdy = 0.35) {
    const id = this.id('r');
    this.defs.push(`<radialGradient id="${id}" gradientUnits="userSpaceOnUse" cx="${G.fx(cx)}" cy="${G.fy(cy)}" r="${G.R(r)}" fx="${G.fx(cx + fdx * r)}" fy="${G.fy(cy + fdy * r)}">${stops.map(([o, col, op]) => `<stop offset="${o}" stop-color="${col}" stop-opacity="${op}"/>`).join('')}</radialGradient>`);
    return `url(#${id})`;
  }

  // Texte peint sur l'objet (pochoir, marque au fer) : dessiné dans tous les rendus.
  paintText(x, y, s, o = {}) {
    const size = o.size || 100;
    let fill = '#1b1b1b';
    if (this.paint) fill = (o.mat && this.paintMap && this.paintMap[o.mat]) || o.color || '#e8e0c8';
    if (this.uvf) fill = (o.mat && this.uvMap && this.uvMap[o.mat]) || '#16161c';
    const rot = o.rot ? ` transform="rotate(${-o.rot} ${G.fx(x)} ${G.fy(y)})"` : '';
    const ls = o.spacing ? ` letter-spacing="${G.R(o.spacing)}"` : '';
    const op = this.paint && o.opacity ? ` fill-opacity="${o.opacity}"` : '';
    // En plan, le lettrage peint est dessiné au trait : on lit sa place et sa taille, pas une tache noire.
    const paintAttr = this.tech ? `fill="none" stroke="#1b1b1b" stroke-width="${G.R(0.16 * this.k)}"` : `fill="${fill}"${op}`;
    this.push(`<text x="${G.fx(x)}" y="${G.fy(y)}" font-family="${o.font || "Georgia, 'Times New Roman', serif"}" font-size="${G.R(size)}" font-weight="${o.weight || 700}" text-anchor="${o.anchor || 'middle'}" ${paintAttr}${ls}${rot}>${esc(s)}</text>`);
  }

  // ---------- Cotation (plan seulement) ----------
  text(x, y, s, o = {}) {
    if (!this.ann && !o.always) return;
    this.push(this.textSVG(x, y, s, o));
  }
  textSVG(x, y, s, o = {}) {
    const size = (o.size || 2.5) * this.k;
    const anchor = o.anchor || 'middle';
    const rot = o.rot ? ` transform="rotate(${-o.rot} ${G.fx(x)} ${G.fy(y)})"` : '';
    const col = o.color || '#1b1b1b';
    const w = o.weight || 400;
    const bg = o.halo !== false ? ` paint-order="stroke" stroke="#ffffff" stroke-width="${G.R(0.9 * this.k)}" stroke-linejoin="round"` : '';
    return `<text x="${G.fx(x)}" y="${G.fy(y)}" font-family="Bahnschrift, 'Segoe UI', Arial, sans-serif" font-size="${G.R(size)}" font-weight="${w}" text-anchor="${anchor}" fill="${col}"${bg}${rot}>${esc(s)}</text>`;
  }
  arrow(tip, dir, color = '#1b1b1b') {
    const L = 2.2 * this.k, w = 0.75 * this.k;
    const d = G.norm(dir), n = G.perp(d);
    const b = G.sub(tip, G.mul(d, L));
    const p1 = G.add(b, G.mul(n, w)), p2 = G.add(b, G.mul(n, -w));
    this.push(`<path d="${G.polyD([tip, p1, p2])}" fill="${color}" stroke="none"/>`);
  }
  dimLine(a, b, label, o = {}) {
    // a, b : extrémités de la ligne de cote (déjà décalée)
    const col = o.color || '#1b1b1b';
    const sw = G.R(0.18 * this.k);
    const d = G.sub(b, a); const L = G.len(d);
    const u = G.norm(d);
    const small = L / this.k < 9;
    if (small) {
      const ext = 6 * this.k;
      const a2 = G.sub(a, G.mul(u, ext)), b2 = G.add(b, G.mul(u, ext));
      this.push(`<path d="${G.polyD([a2, b2], false)}" fill="none" stroke="${col}" stroke-width="${sw}"/>`);
      this.arrow(a, u, col); this.arrow(b, G.mul(u, -1), col);
    } else {
      this.push(`<path d="${G.polyD([a, b], false)}" fill="none" stroke="${col}" stroke-width="${sw}"/>`);
      this.arrow(a, G.mul(u, -1), col); this.arrow(b, u, col);
    }
    const mid = G.lerpP(a, b, 0.5);
    let ang = (Math.atan2(u.y, u.x) * 180) / Math.PI;
    if (ang > 90.1) ang -= 180; if (ang < -89.9) ang += 180;
    const off = G.mul(G.perp(G.norm({ x: Math.cos((ang * Math.PI) / 180), y: Math.sin((ang * Math.PI) / 180) })), 1.1 * this.k);
    let pos = G.add(mid, off);
    if (o.textAt) pos = G.add(G.lerpP(a, b, o.textAt), off);
    if (small && o.smallSide !== 'mid') pos = G.add(G.add(b, G.mul(u, 6 * this.k + 4 * this.k)), { x: 0, y: -0.9 * this.k });
    const opts = { rot: ang, size: o.size || 2.5, color: col, anchor: small && o.smallSide !== 'mid' ? 'start' : 'middle' };
    if (small || o.textAt) { this.text(pos.x, pos.y, label, opts); return; }
    // texte centré : il glissera le long de sa ligne si une attache de repère le traverse (placeTags)
    const labels = (this.dimLabels = this.dimLabels || []);
    labels.push({ a, b, off, label, opts, t: 0.5 });
    this.push(`\u0001${labels.length - 1}\u0001`);
  }
  extLine(from, to) {
    const sw = G.R(0.13 * this.k);
    const d = G.norm(G.sub(to, from));
    const a = G.add(from, G.mul(d, 1.0 * this.k));
    const b = G.add(to, G.mul(d, 1.4 * this.k));
    this.push(`<path d="${G.polyD([a, b], false)}" fill="none" stroke="#1b1b1b" stroke-width="${sw}"/>`);
  }
  // Cote horizontale entre deux points, ligne de cote à la hauteur y.
  dimH(x1, y1, x2, y2, y, o = {}) {
    if (!this.ann) return;
    this.extLine({ x: x1, y: y1 }, { x: x1, y });
    this.extLine({ x: x2, y: y2 }, { x: x2, y });
    const v = Math.abs(x2 - x1);
    this.dimLine({ x: Math.min(x1, x2), y }, { x: Math.max(x1, x2), y }, o.label || fmt(v), o);
  }
  dimV(x1, y1, x2, y2, x, o = {}) {
    if (!this.ann) return;
    this.extLine({ x: x1, y: y1 }, { x, y: y1 });
    this.extLine({ x: x2, y: y2 }, { x, y: y2 });
    const v = Math.abs(y2 - y1);
    this.dimLine({ x, y: Math.min(y1, y2) }, { x, y: Math.max(y1, y2) }, o.label || fmt(v), o);
  }
  // Cote alignée, décalée de off (monde) du côté gauche du vecteur p1->p2.
  dimA(p1, p2, off, o = {}) {
    if (!this.ann) return;
    const n = G.perp(G.norm(G.sub(p2, p1)));
    const a = G.add(p1, G.mul(n, off)), b = G.add(p2, G.mul(n, off));
    this.extLine(p1, a); this.extLine(p2, b);
    this.dimLine(a, b, o.label || fmt(G.dist(p1, p2)), o);
  }
  // Cote angulaire : arc de rayon r centré en c, de a0 à a1 (degrés).
  dimAng(cx, cy, r, a0, a1, label, o = {}) {
    if (!this.ann) return;
    const pts = [];
    for (let i = 0; i <= 24; i++) { const a = G.deg(G.lerp(a0, a1, i / 24)); pts.push({ x: cx + Math.cos(a) * r, y: cy + Math.sin(a) * r }); }
    this.push(`<path d="${G.polyD(pts, false)}" fill="none" stroke="#1b1b1b" stroke-width="${G.R(0.18 * this.k)}"/>`);
    const t0 = G.deg(a0), t1 = G.deg(a1);
    this.arrow(pts[0], { x: Math.sin(t0), y: -Math.cos(t0) });
    this.arrow(pts[24], { x: -Math.sin(t1), y: Math.cos(t1) });
    const am = G.deg(o.at != null ? o.at : (a0 + a1) / 2);
    this.text(cx + Math.cos(am) * (r + 3.2 * this.k), cy + Math.sin(am) * (r + 3.2 * this.k) - 1 * this.k, label);
  }
  // Cotation en coordonnées (ISO 129-1) : origine marquée d'un petit cercle, valeurs au bout des attaches.
  ordH(x0, xs, y0, yText, o = {}) {
    if (!this.ann) return;
    const k = this.k;
    const sw = G.R(0.13 * k);
    const all = [x0, ...xs];
    all.forEach((x, i) => {
      const yb = Array.isArray(y0) ? y0[i] : y0;
      const sg = Math.sign(yText - yb) || 1;
      this.push(`<path d="${G.polyD([{ x, y: yb + sg * 1 * k }, { x, y: yText }], false)}" fill="none" stroke="#1b1b1b" stroke-width="${sw}"/>`);
      this.text(x + 0.9 * k, yText + sg * (i === 0 ? 2 : 0.8) * k, i === 0 ? '0' : fmt(Math.abs(x - x0)), { rot: 90, anchor: sg > 0 ? 'start' : 'end', size: o.size || 2.3 });
    });
    this.push(`<circle cx="${G.fx(x0)}" cy="${G.fy(yText)}" r="${G.R(0.9 * k)}" fill="#ffffff" stroke="#1b1b1b" stroke-width="${G.R(0.18 * k)}"/>`);
  }
  // Trait de rupture (zigzag) entre deux points.
  breakLine(a, b) {
    if (!this.ann) return;
    const d = G.sub(b, a), L = G.len(d), u = G.norm(d), n = G.perp(u);
    const m = G.lerpP(a, b, 0.5), h = 1.6 * this.k, w = 1.1 * this.k;
    const pts = [G.add(a, G.mul(u, -1.5 * this.k)), G.add(m, G.mul(u, -w)), G.add(G.add(m, G.mul(u, -w * 0.3)), G.mul(n, h)), G.add(G.add(m, G.mul(u, w * 0.3)), G.mul(n, -h)), G.add(m, G.mul(u, w)), G.add(b, G.mul(u, 1.5 * this.k))];
    if (L > 0) this.push(`<path d="${G.polyD(pts, false)}" fill="none" stroke="#1b1b1b" stroke-width="${G.R(0.18 * this.k)}"/>`);
  }
  // Diamètre ou rayon par renvoi : flèche sur le bord, texte au bout.
  dimDia(cx, cy, r, angDeg, label, o = {}) {
    if (!this.ann) return;
    const a = G.deg(angDeg);
    const u = { x: Math.cos(a), y: Math.sin(a) };
    const tip = { x: cx + u.x * r, y: cy + u.y * r };
    const far = G.add(tip, G.mul(u, (o.len || 9) * this.k));
    const sh = { x: far.x + (u.x >= 0 ? 1 : -1) * 3 * this.k, y: far.y };
    this.push(`<path d="${G.polyD([tip, far, sh], false)}" fill="none" stroke="#1b1b1b" stroke-width="${G.R(0.18 * this.k)}"/>`);
    this.arrow(tip, G.mul(u, -1));
    this.text(sh.x + (u.x >= 0 ? 0.8 : -0.8) * this.k, sh.y - 0.9 * this.k, label, { anchor: u.x >= 0 ? 'start' : 'end' });
  }
  // Renvoi de note : point sur l'objet, trait, texte.
  note(x, y, tx, ty, label, o = {}) {
    if (!this.ann) return;
    const sw = G.R(0.16 * this.k);
    const right = tx >= x;
    const sh = { x: tx + (right ? 4 : -4) * this.k, y: ty };
    this.push(`<path d="${G.polyD([{ x, y }, { x: tx, y: ty }, sh], false)}" fill="none" stroke="#1b1b1b" stroke-width="${sw}"/>`);
    this.push(`<circle cx="${G.fx(x)}" cy="${G.fy(y)}" r="${G.R(0.5 * this.k)}" fill="#1b1b1b"/>`);
    this.text(sh.x + (right ? 0.8 : -0.8) * this.k, sh.y - 0.8 * this.k, label, { anchor: right ? 'start' : 'end', size: o.size || 2.3, color: o.color });
  }
  // Repère de nomenclature : bulle numérotée au trait (ISO 6433), attache terminée par un point.
  tag(n, x, y, tx, ty) {
    if (!this.ann) return;
    const r = 2.4 * this.k;
    const sw = G.R(0.18 * this.k);
    const d = G.norm(G.sub({ x, y }, { x: tx, y: ty }));
    const edge = G.add({ x: tx, y: ty }, G.mul(d, r));
    (this.leaders = this.leaders || []).push({ x1: x, y1: y, x2: edge.x, y2: edge.y, cx: tx, cy: ty, r });
    this.push(`<path d="${G.polyD([{ x, y }, edge], false)}" fill="none" stroke="#111111" stroke-width="${sw}"/>`);
    this.push(`<circle cx="${G.fx(x)}" cy="${G.fy(y)}" r="${G.R(0.5 * this.k)}" fill="#111111" stroke="#ffffff" stroke-width="${G.R(0.25 * this.k)}" paint-order="stroke"/>`);
    this.push(`<circle cx="${G.fx(tx)}" cy="${G.fy(ty)}" r="${G.R(r)}" fill="#ffffff" stroke="#111111" stroke-width="${G.R(0.35 * this.k)}"/>`);
    this.push(`<text x="${G.fx(tx)}" y="${G.fy(ty - 0.95 * this.k)}" font-family="Bahnschrift, Arial" font-size="${G.R(2.8 * this.k)}" font-weight="600" text-anchor="middle" fill="#111111">${n}</text>`);
  }
  // Repère à placement automatique : la bulle est rangée en rangée hors de la vue.
  tagAuto(n, x, y, row) { if (this.ann) (this.autoTags = this.autoTags || []).push({ n, x, y, row }); }
  // Pastille de zone de peinture (code + teinte), placée comme les repères.
  zoneTag(id, x, y, row) { if (this.paint) (this.autoZones = this.autoZones || []).push({ n: id, x, y, row }); }

  // Range des étiquettes : rangée haute pour les points du haut, basse pour ceux du bas,
  // triées par x pour que les attaches ne se croisent pas.
  // lo : bord gauche du cadre de la vue ; sans lui, la rangée peut sortir à gauche (ancien comportement).
  static spread(list, b, gap, lo) {
    list.sort((a, c2) => a.x - c2.x);
    const xs = list.map((t) => t.x);
    for (let i = 1; i < xs.length; i++) xs[i] = Math.max(xs[i], xs[i - 1] + gap);
    const over = xs[xs.length - 1] - Math.max(list[list.length - 1].x, b[2]);
    if (over > 0) for (let i = 0; i < xs.length; i++) xs[i] -= over;
    for (let i = xs.length - 2; i >= 0; i--) xs[i] = Math.min(xs[i], xs[i + 1] - gap);
    if (lo != null && xs[0] < lo) { const d = lo - xs[0]; for (let i = 0; i < xs.length; i++) xs[i] += d; }
    return xs;
  }
  groups(items, b) {
    const midY = (b[1] + b[3]) / 2;
    const g = { top: [], bottom: [] };
    items.forEach((t) => g[t.row || (t.y >= midY ? 'top' : 'bottom')].push(t));
    return g;
  }
  // Rend les repères dont la bulle sort du cadre [rows.lo, rows.hi] : la rangée est trop longue pour la vue.
  placeTags(b, rows) {
    if (!this.autoTags || !this.autoTags.length) return [];
    const off = [];
    for (const [side, list] of Object.entries(this.groups(this.autoTags, b))) {
      if (!list.length) continue;
      const xs = Ctx.spread(list, b, 7.4 * this.k, rows.lo);
      list.forEach((t, i) => {
        this.tag(t.n, t.x, t.y, xs[i], side === 'top' ? rows.top : rows.bottom);
        if ((rows.lo != null && xs[i] < rows.lo) || (rows.hi != null && xs[i] > rows.hi)) off.push(t.n);
      });
    }
    this.dodgeLabels();
    return off;
  }
  // Chaque texte de cote touché par une attache ou une bulle prend la première place libre le long de sa ligne.
  dodgeLabels() {
    const labels = this.dimLabels || [], T = this.leaders || [];
    if (!labels.length || !T.length) return;
    const box = (p, lb) => {
      const size = lb.opts.size * this.k, w = String(lb.label).length * 0.56 * size + 0.8 * this.k;
      return Math.abs(lb.opts.rot) > 45 ? [p.x - 0.9 * size, p.y - w / 2, p.x + 0.9 * size, p.y + w / 2] : [p.x - w / 2, p.y - 0.2 * size, p.x + w / 2, p.y + 0.9 * size];
    };
    const hit = (bx) => T.some((q) => segRect(q.x1, q.y1, q.x2, q.y2, bx) || circRect(q.cx, q.cy, q.r, bx));
    for (const lb of labels) {
      const t = [0.5, 0.36, 0.64, 0.24, 0.76, 0.14, 0.86].find((u) => !hit(box(G.add(G.lerpP(lb.a, lb.b, u), lb.off), lb)));
      if (t != null) lb.t = t;
    }
  }
  placeZones(b, rows) {
    if (!this.autoZones || !this.autoZones.length) return;
    const k = this.k;
    const bw = 11.5 * k, bh = 4.6 * k;
    for (const [side, list] of Object.entries(this.groups(this.autoZones, b))) {
      if (!list.length) continue;
      const xs = Ctx.spread(list, b, bw + 1.6 * k);
      const y = side === 'top' ? rows.top : rows.bottom;
      list.forEach((t, i) => {
        const bx = xs[i], by = y;
        const ey = side === 'top' ? by - bh / 2 : by + bh / 2;
        this.push(`<path d="${G.polyD([{ x: t.x, y: t.y }, { x: bx, y: ey }], false)}" fill="none" stroke="#1d1d24" stroke-width="${G.R(0.2 * k)}"/>`);
        this.push(`<circle cx="${G.fx(t.x)}" cy="${G.fy(t.y)}" r="${G.R(0.65 * k)}" fill="#1d1d24" stroke="#ffffff" stroke-width="${G.R(0.3 * k)}" paint-order="stroke"/>`);
        const z = (this.zones || []).find((q) => q.id === t.n) || {};
        this.push(`<rect x="${G.fx(bx - bw / 2)}" y="${G.fy(by + bh / 2)}" width="${G.R(bw)}" height="${G.R(bh)}" rx="${G.R(0.8 * k)}" fill="#ffffff" stroke="#1d1d24" stroke-width="${G.R(0.22 * k)}"/>`);
        this.push(`<rect x="${G.fx(bx - bw / 2 + 0.7 * k)}" y="${G.fy(by + bh / 2 - 0.7 * k)}" width="${G.R(bh - 1.4 * k)}" height="${G.R(bh - 1.4 * k)}" rx="${G.R(0.4 * k)}" fill="${z.day || '#999'}" stroke="#1d1d24" stroke-width="${G.R(0.15 * k)}"/>`);
        this.push(`<text x="${G.fx(bx + bh / 2 - 0.1 * k)}" y="${G.fy(by - 1.05 * k)}" font-family="Bahnschrift, Arial" font-size="${G.R(3 * k)}" font-weight="600" text-anchor="middle" fill="#1d1d24">${esc(t.n)}</text>`);
      });
    }
  }
  // Repère de niveau : +1600 au-dessus du sol fini.
  level(x, y, label, o = {}) {
    if (!this.ann && !o.always) return;
    const s = 1.6 * this.k;
    const sw = G.R(0.16 * this.k);
    const L = (o.len || 14) * this.k;
    const dir = o.left ? -1 : 1;
    this.push(`<path d="${G.polyD([{ x, y }, { x: x + dir * L, y }], false)}" fill="none" stroke="#1b1b1b" stroke-width="${sw}"/>`);
    const tx = x + dir * L * 0.55;
    this.push(`<path d="${G.polyD([{ x: tx, y }, { x: tx - s * 0.7, y: y + s }, { x: tx + s * 0.7, y: y + s }])}" fill="#1b1b1b"/>`);
    this.text(tx + dir * s * 1.2, y + s * 0.15, label, { anchor: dir > 0 ? 'start' : 'end', size: 2.3, always: o.always });
  }
  // Sol fini.
  floor(x0, x1, y = 0) {
    if (this.tech) {
      this.line(x0, y, x1, y, 'floor');
      const step = 2.2 * this.k, h = 1.6 * this.k;
      let s = '';
      for (let x = x0; x < x1; x += step) s += G.polyD([{ x, y }, { x: x - h, y: y - h }], false);
      this.push(`<path d="${s}" fill="none" stroke="#1b1b1b" stroke-width="${G.R(0.12 * this.k)}"/>`);
    } else if (this.paint) {
      this.push(`<path d="${G.polyD([{ x: x0, y }, { x: x1, y }], false)}" fill="none" stroke="#1d1d24" stroke-width="${G.R(0.5 * this.k)}"/>`);
    }
  }

  toSVG(vb, widthMM, heightMM, opts = {}) {
    // vb : boîte monde {x0, y0, x1, y1}
    const body = this.stack[0].join('').replace(/\u0001(\d+)\u0001/g, (m, i) => {
      const lb = this.dimLabels[+i], p = G.add(G.lerpP(lb.a, lb.b, lb.t), lb.off);
      return this.textSVG(p.x, p.y, lb.label, lb.opts);
    });
    const vx = G.R(vb.x0), vy = G.R(-vb.y1), vw = G.R(vb.x1 - vb.x0), vh = G.R(vb.y1 - vb.y0);
    let defs = this.defs.join('');
    let content = body;
    let bg = '';
    const px = this.px;
    if (this.tech) {
      const s = G.R(2.2 * this.k);
      defs += `<pattern id="${px}hatch" patternUnits="userSpaceOnUse" width="${s}" height="${s}" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="${s}" stroke="#1b1b1b" stroke-width="${G.R(0.14 * this.k)}"/></pattern>`;
    }
    if (this.uvf && opts.background !== false) bg = `<rect x="${vx}" y="${vy}" width="${vw}" height="${vh}" fill="#07070b"/>`;
    if (this.profile === 'illus' && !this.uvf) {
      const w = G.R((this.tech ? 1.25 : 1.1) * this.k);
      defs += `<style>.${px}ul *:not(g):not(.s){visibility:hidden}.${px}ul .s{fill:#111!important;stroke:#111!important;stroke-width:${w}px!important;stroke-opacity:1!important;fill-opacity:1!important}</style>`;
      content = `<g class="${px}ul">${body}</g>${body}`;
    }
    const w = widthMM ? ` width="${G.R(widthMM)}mm" height="${G.R(heightMM)}mm"` : '';
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${vx} ${vy} ${vw} ${vh}"${w} preserveAspectRatio="xMidYMid meet"><defs>${defs}</defs>${bg}${content}</svg>`;
  }
}

function fmt(v) { return String(Math.round(v)); }

// Le segment (x1, y1)-(x2, y2) coupe-t-il la boîte [x0, y0, x1, y1] ? (Liang-Barsky)
function segRect(ax, ay, bx, by, [x0, y0, x1, y1]) {
  let t0 = 0, t1 = 1;
  const dx = bx - ax, dy = by - ay;
  for (const [p, q] of [[-dx, ax - x0], [dx, x1 - ax], [-dy, ay - y0], [dy, y1 - ay]]) {
    if (p === 0) { if (q < 0) return false; continue; }
    const r = q / p;
    if (p < 0) { if (r > t1) return false; if (r > t0) t0 = r; } else { if (r < t0) return false; if (r < t1) t1 = r; }
  }
  return true;
}
function circRect(cx, cy, r, [x0, y0, x1, y1]) {
  const nx = Math.max(x0, Math.min(cx, x1)), ny = Math.max(y0, Math.min(cy, y1));
  return (cx - nx) ** 2 + (cy - ny) ** 2 <= r * r;
}

module.exports = { Ctx, fmt, DEFAULT_PAINT, matStyle };
