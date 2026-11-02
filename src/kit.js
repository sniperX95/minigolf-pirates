// Composants détaillés pour les pièces vues de près, à l'échelle réelle : planches, ferrures,
// pièces de monnaie, gemmes, perles, coupe, lingots. Coordonnées monde en mm, Y vers le haut.
const G = require('./geo');
const X = require('./parts');

const rectD = (x, y, w, h) => G.polyD([{ x, y }, { x: x + w, y }, { x: x + w, y: y + h }, { x, y: y + h }]);

// Planches : n lames dans un rectangle, joints, fil du bois légèrement ondulé, nœuds.
function planks(c, x, y, w, h, n, o = {}) {
  const mat = o.mat || 'wood';
  const vertical = o.dir === 'v';
  const d = rectD(x, y, w, h);
  c.path(d, mat, o.extra);
  const r = G.rng(o.seed || 3);
  c.clip(d, () => {
    for (let i = 1; i < n; i++) {
      if (vertical) c.line(x + (w * i) / n, y, x + (w * i) / n, y + h, 'detail');
      else c.line(x, y + (h * i) / n, x + w, y + (h * i) / n, 'detail');
    }
    if (o.grain === false) return;
    const per = o.grainN || 3;
    for (let i = 0; i < n; i++) for (let j = 0; j < per; j++) {
      const pts = [];
      if (vertical) {
        const x0 = x + (w * (i + (j + 0.5) / per)) / n + (r() - 0.5) * (w / n) * 0.2;
        const ya = y + r() * h * 0.3, yb = ya + h * (0.4 + r() * 0.5);
        for (let t = 0; t <= 6; t++) pts.push({ x: x0 + Math.sin(t * 1.1 + r() * 2) * (w / n) * 0.04, y: G.lerp(ya, yb, t / 6) });
      } else {
        const y0 = y + (h * (i + (j + 0.5) / per)) / n + (r() - 0.5) * (h / n) * 0.2;
        const xa = x + r() * w * 0.3, xb = xa + w * (0.4 + r() * 0.5);
        for (let t = 0; t <= 6; t++) pts.push({ x: G.lerp(xa, xb, t / 6), y: y0 + Math.sin(t * 1.1 + r() * 2) * (h / n) * 0.04 });
      }
      c.curve(pts, 'grain');
    }
    for (let i = 0; i < (o.knots || 0); i++) {
      const kx = x + (0.1 + r() * 0.8) * w, ky = y + (0.1 + r() * 0.8) * h;
      c.ellipse(kx, ky, 16 + r() * 10, 6 + r() * 3, 'grain', { fill: 'none' }, vertical ? 90 : 0);
      c.ellipse(kx, ky, 7, 3, 'grain', { fill: 'none' }, vertical ? 90 : 0);
    }
  });
  return d;
}

// Bande de fer avec rivets répartis.
function strap(c, x, y, w, h, o = {}) {
  c.rect(x, y, w, h, o.mat || 'iron', {}, o.rx || 0);
  const n = o.rivets || 0;
  const vertical = h >= w;
  const rr = o.rr || Math.min(w, h) * 0.15;
  for (let i = 0; i < n; i++) {
    const t = (i + 0.5) / n;
    c.circle(vertical ? x + w / 2 : x + w * t, vertical ? y + h * t : y + h / 2, rr, o.mat || 'iron');
  }
}

// Équerre de coin en fer : deux branches de largeur b, longueur a, bouts arrondis, 3 rivets.
// (x, y) = coin ; sx, sy = sens des branches (+1 / -1).
function cornerPlate(c, x, y, a, b, sx, sy, mat = 'iron') {
  const P = (u, v) => ({ x: x + sx * u, y: y + sy * v });
  const pts = [P(0, 0), P(a, 0), P(a + b * 0.25, b * 0.5), P(a, b), P(b, b), P(b, a), P(b * 0.5, a + b * 0.25), P(0, a)];
  c.path(G.crD(pts, true, 0.25), mat);
  for (const [u, v] of [[b * 0.5, b * 0.5], [a - b * 0.35, b * 0.5], [b * 0.5, a - b * 0.35]]) c.circle(x + sx * u, y + sy * v, b * 0.14, mat);
}

// Pièce de monnaie vue en biais : tranche, face, grènetis. tilt = 1 de face, 0 de chant.
function coin(c, cx, cy, r, tilt, rot = 0, mat = 'gold') {
  const th = Math.max(2, r * 0.11);
  c.ellipse(cx, cy - th, r, r * tilt, mat, {}, rot);
  c.ellipse(cx, cy, r, r * tilt, mat, {}, rot);
  if (r * tilt > 6) c.ellipse(cx, cy, r * 0.72, r * tilt * 0.72, 'fine', { fill: 'none' }, rot);
}

// Tas de pièces : contour du dessus (points de gauche à droite), fermé jusqu'à yBase.
// Les pièces sont semées surtout près de la surface ; celles du fond d'abord.
function coinMound(c, profile, yBase, o = {}) {
  const top = G.sampleCR(profile, 80);
  const d = G.polyD([{ x: top[0].x, y: yBase }, ...top, { x: top[top.length - 1].x, y: yBase }]);
  c.path(d, o.mat || 'gold');
  const yAt = (x) => {
    for (let i = 1; i < top.length; i++) if (top[i].x >= x) { const a = top[i - 1], b = top[i]; return G.lerp(a.y, b.y, (x - a.x) / ((b.x - a.x) || 1)); }
    return top[top.length - 1].y;
  };
  const r = G.rng(o.seed || 9);
  const R = o.r || 19;
  const items = [];
  for (let i = 0; i < (o.n || 120); i++) {
    const x = G.lerp(top[0].x + R, top[top.length - 1].x - R, r());
    const yt = yAt(x);
    const depth = Math.pow(r(), 2.2);
    items.push({ x, y: yt - R * 0.35 - depth * (yt - yBase) * 0.85, rr: R * (0.85 + r() * 0.3), tilt: 0.22 + r() * 0.55, rot: (r() - 0.5) * 60 });
  }
  items.sort((a, b) => b.y - a.y);
  c.clip(d, () => items.forEach((it) => coin(c, it.x, it.y, it.rr, it.tilt, it.rot, o.mat || 'gold')));
  // quelques pièces posées sur la crête, qui dépassent du contour
  const crest = [];
  for (let i = 0; i < (o.crest || 14); i++) {
    const x = G.lerp(top[0].x + R * 2, top[top.length - 1].x - R * 2, r());
    crest.push({ x, y: yAt(x) - R * 0.1, rr: R * (0.85 + r() * 0.3), tilt: 0.3 + r() * 0.4, rot: (r() - 0.5) * 50 });
  }
  crest.sort((a, b) => b.y - a.y).forEach((it) => coin(c, it.x, it.y, it.rr, it.tilt, it.rot, o.mat || 'gold'));
  return { d, yAt };
}

// Gemme taillée en émeraude (octogone allongé) vue de face, avec ses facettes.
function gem(c, cx, cy, w, h, mat, rot = 0) {
  const cw = w * 0.22, ch = h * 0.24;
  const oct = (s) => [[-w / 2 + cw, -h / 2], [w / 2 - cw, -h / 2], [w / 2, -h / 2 + ch], [w / 2, h / 2 - ch], [w / 2 - cw, h / 2], [-w / 2 + cw, h / 2], [-w / 2, h / 2 - ch], [-w / 2, -h / 2 + ch]].map(([u, v]) => ({ x: cx + u * s, y: cy + v * s }));
  c.rotate(rot, cx, cy, () => {
    const o = oct(1), t = oct(0.55);
    c.poly(o, mat);
    c.poly(t, 'fine', {}, true);
    for (let i = 0; i < 8; i++) c.line(o[i].x, o[i].y, t[i].x, t[i].y, 'fine');
    c.onlyColor(() => c.poly([t[6], t[7], t[0], { x: G.lerp(t[0].x, t[1].x, 0.5), y: t[0].y }], 'none', { fill: '#ffffff', 'fill-opacity': 0.35, stroke: 'none' }));
  });
}

// Rang de perles le long d'une courbe ; un fermoir doré au bout.
function pearls(c, pts, r, o = {}) {
  const s = G.sampleCR(pts, 200);
  const fr = G.frames(s);
  const step = r * 2.05;
  for (let d = r; d < fr.total - r; d += step) {
    const f = G.at(fr, d / fr.total);
    c.circle(f.p.x, f.p.y, r, o.mat || 'pearl');
    c.onlyColor(() => c.circle(f.p.x - r * 0.3, f.p.y + r * 0.3, r * 0.3, 'none', { fill: '#ffffff', 'fill-opacity': 0.7, stroke: 'none' }));
  }
}

// Coupe d'orfèvre (calice) : pied, nœud, tige, coupe. (cx, y0) = dessous du pied, h = hauteur.
function chalice(c, cx, y0, h, rot = 0, mat = 'gold') {
  const S = (u, v) => ({ x: u * h, y: v * h });
  const half = [S(0.24, 0), S(0.25, 0.03), S(0.16, 0.07), S(0.06, 0.12), S(0.045, 0.3), S(0.09, 0.34), S(0.045, 0.38), S(0.05, 0.47), S(0.2, 0.55), S(0.27, 0.72), S(0.29, 0.9), S(0.31, 1)];
  const outline = [...half, ...half.slice().reverse().map((p) => ({ x: -p.x, y: p.y }))].map((p) => ({ x: cx + p.x, y: y0 + p.y }));
  c.rotate(rot, cx, y0, () => {
    c.path(G.crD(outline, true, 0.4), mat);
    c.ellipse(cx, y0 + h, 0.31 * h, 0.05 * h, mat);
    c.ellipse(cx, y0 + h, 0.26 * h, 0.035 * h, 'black');
    c.line(cx - 0.27 * h, y0 + 0.72 * h, cx + 0.27 * h, y0 + 0.72 * h, 'fine');
    c.ellipse(cx, y0 + 0.34 * h, 0.09 * h, 0.03 * h, 'fine', { fill: 'none' });
  });
}

// Lingot (tronc de pyramide) vu de face, légèrement de biais.
function ingot(c, x, y, w, h, rot = 0, mat = 'gold') {
  const pts = [{ x, y }, { x: x + w, y }, { x: x + w * 0.88, y: y + h }, { x: x + w * 0.12, y: y + h }];
  c.rotate(rot, x + w / 2, y, () => {
    c.poly(pts, mat);
    c.poly([{ x: x + w * 0.18, y: y + h * 0.78 }, { x: x + w * 0.82, y: y + h * 0.78 }], 'fine', {}, false);
  });
}

const circleD = (cx, cy, r) => G.crD(G.blob(cx, cy, r, r, 40, 0, 1), true);

// Sphère (boulet) : ombre propre en bas à droite, reflet en haut à gauche.
// Au plan : trois arcs en croissant. En peinture : dégradé radial. Sous UV : reflet de couleur.
function sphere(c, cx, cy, r, mat = 'iron') {
  c.circle(cx, cy, r, mat);
  const d = circleD(cx, cy, r * 0.999);
  if (c.tech) c.clip(d, () => { for (const t of [0.14, 0.24, 0.32]) c.circle(cx - r * t, cy + r * t, r, 'hatch'); });
  if (c.paint) c.circle(cx, cy, r, 'none', { fill: c.rgrad(cx, cy, r, [[0, '#ffffff', 0.22], [0.5, '#000000', 0], [1, '#000000', 0.45]]), stroke: 'none' });
  const arc = [];
  for (let a = 112; a <= 158; a += 6) arc.push({ x: cx + Math.cos(G.deg(a)) * r * 0.7, y: cy + Math.sin(G.deg(a)) * r * 0.7 });
  c.poly(arc, 'glint', {}, false);
}

// Fût de canon d'après les proportions d'Armstrong (milieu XVIIIe, rapport 06 § 2) :
// 1er renfort jusqu'à 2/7 L, 2e renfort sur 1/7 L + 1 calibre, volée ensuite ; tourillons à 3/7 L
// de la culasse, Ø 1 calibre, axe un demi-calibre sous l'âme ; bourrelet évasé à la bouche.
// Renvoie les stations (x depuis la plate-bande de culasse, r) pour dessiner et coter.
function cannonStations(L, cal) {
  const b = L / 32, rr = 0.75 * b;
  const x1 = (2 / 7) * L, x2 = x1 + L / 7 + cal, xm = L - 3 * cal;
  return [
    [0, 1.8], [b, 1.8], [b, 1.72], [x1 - rr, 1.62], [x1 - rr, 1.68], [x1, 1.68], [x1, 1.52],
    [x2 - rr, 1.45], [x2 - rr, 1.5], [x2, 1.5], [x2, 1.32], [xm, 1.14], [xm, 1.22], [xm + 0.3 * cal, 1.22],
    [xm + 0.3 * cal, 1.06], [xm + 1.3 * cal, 1.08], [L - 0.7 * cal, 1.34], [L - 0.25 * cal, 1.36], [L - 0.25 * cal, 1.3], [L, 1.3],
  ].map(([x, r]) => ({ x, r: r * cal }));
}

// Fût de profil (view 'side') ou vu de dessus ('top', tourillons de chaque côté), bouche à droite.
// (x0, y0) = centre de la plate-bande de culasse. Renvoie les repères utiles.
function cannonBarrel(c, x0, y0, L, cal, o = {}) {
  const view = o.view || 'side';
  const mat = o.mat || 'bronze';
  const st = cannonStations(L, cal);
  const up = st.map((p) => ({ x: x0 + p.x, y: y0 + p.r })), dn = st.map((p) => ({ x: x0 + p.x, y: y0 - p.r }));
  // culasse arrondie et bouton de culasse
  const cas = [];
  for (let a = 90; a <= 270; a += 10) cas.push({ x: x0 + Math.cos(G.deg(a)) * cal * 0.9, y: y0 + Math.sin(G.deg(a)) * cal * 1.6 });
  const body = [...cas.slice(0, 10).reverse().map((p) => ({ x: p.x, y: p.y })), ...up, ...dn.slice().reverse(), ...cas.slice(9).reverse()];
  const neck = x0 - cal * 1.25;
  if (!o.noCascabel) {
    c.rect(neck - cal * 0.1, y0 - cal * 0.32, cal * 0.5, cal * 0.64, mat);
    c.circle(neck - cal * 0.45, y0, cal * 0.5, mat);
  }
  const d = G.polyD([...up, ...dn.slice().reverse(), { x: x0 - cal * 0.9, y: y0 - cal * 0.6 }, { x: x0 - cal * 0.9, y: y0 + cal * 0.6 }]);
  c.path(G.crD([{ x: x0 + 1, y: y0 + 1.8 * cal }, { x: x0 - cal * 0.6, y: y0 + 1.3 * cal }, { x: x0 - cal * 0.92, y: y0 }, { x: x0 - cal * 0.6, y: y0 - 1.3 * cal }, { x: x0 + 1, y: y0 - 1.8 * cal }], true, 0.5), mat);
  c.path(d, mat);
  // arêtes des moulures
  const lm = o.lineMat || 'detail';
  st.forEach((p, i) => { if (i > 0 && i < st.length - 1 && Math.abs(p.x - st[i - 1].x) < 0.01) c.line(x0 + p.x, y0 - Math.max(p.r, st[i - 1].r), x0 + p.x, y0 + Math.max(p.r, st[i - 1].r), lm); });
  X.shade(c, d, [x0, y0 - 1.8 * cal, x0 + L, y0 + 1.8 * cal], { side: 'bottom', frac: 0.48, dark: 0.36, hi: 0.22 });
  const xt = x0 + (3 / 7) * L;
  if (view === 'side') {
    c.circle(xt, y0 - 0.5 * cal, cal / 2, mat);
    c.circle(xt, y0 - 0.5 * cal, cal * 0.3, 'detail');
    c.rect(x0 + 0.8 * cal, y0 + 1.72 * cal - 1, cal * 0.25, 6, 'black');             // lumière de mise à feu
  } else {
    const rt = st.find((p) => p.x >= (3 / 7) * L).r;
    for (const sg of [-1, 1]) c.rect(xt - cal / 2, sg > 0 ? y0 + rt - 4 : y0 - rt - cal + 4, cal, cal, mat);
  }
  return { st, xt, yt: y0 - 0.5 * cal, muzzle: x0 + L, rMuzzle: 1.36 * cal, rBreech: 1.8 * cal, neck, button: neck - cal * 0.45 };
}

module.exports = { rectD, circleD, planks, strap, cornerPlate, coin, coinMound, gem, pearls, chalice, ingot, sphere, cannonStations, cannonBarrel };
