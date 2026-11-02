// Géométrie 2D en millimètres, axe Y vers le haut (hauteur réelle).
// Les chemins SVG sont émis avec Y retourné : toutes les fonctions de ce
// fichier prennent des coordonnées "monde" et rendent un attribut d prêt à l'emploi.

const R = (v) => Math.round(v * 10) / 10;
const fx = (x) => R(x);
const fy = (y) => R(-y);

class PathB {
  constructor() { this.s = []; }
  M(x, y) { this.s.push(`M${fx(x)} ${fy(y)}`); return this; }
  L(x, y) { this.s.push(`L${fx(x)} ${fy(y)}`); return this; }
  C(x1, y1, x2, y2, x, y) { this.s.push(`C${fx(x1)} ${fy(y1)} ${fx(x2)} ${fy(y2)} ${fx(x)} ${fy(y)}`); return this; }
  Q(x1, y1, x, y) { this.s.push(`Q${fx(x1)} ${fy(y1)} ${fx(x)} ${fy(y)}`); return this; }
  // Le retournement de Y inverse le sens de balayage et la rotation.
  A(rx, ry, rot, large, sweep, x, y) { this.s.push(`A${R(rx)} ${R(ry)} ${R(-rot)} ${large ? 1 : 0} ${sweep ? 0 : 1} ${fx(x)} ${fy(y)}`); return this; }
  Z() { this.s.push('Z'); return this; }
  d() { return this.s.join(''); }
}
const P = () => new PathB();

const pt = (x, y) => ({ x, y });
const add = (a, b) => ({ x: a.x + b.x, y: a.y + b.y });
const sub = (a, b) => ({ x: a.x - b.x, y: a.y - b.y });
const mul = (a, k) => ({ x: a.x * k, y: a.y * k });
const len = (a) => Math.hypot(a.x, a.y);
const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const norm = (a) => { const l = len(a) || 1; return { x: a.x / l, y: a.y / l }; };
const perp = (a) => ({ x: -a.y, y: a.x });
const lerp = (a, b, t) => a + (b - a) * t;
const lerpP = (a, b, t) => ({ x: lerp(a.x, b.x, t), y: lerp(a.y, b.y, t) });
const rotP = (p, ang, c = { x: 0, y: 0 }) => {
  const s = Math.sin(ang), co = Math.cos(ang);
  const dx = p.x - c.x, dy = p.y - c.y;
  return { x: c.x + dx * co - dy * s, y: c.y + dx * s + dy * co };
};
const deg = (d) => (d * Math.PI) / 180;
const toPts = (arr) => arr.map((a) => (Array.isArray(a) ? { x: a[0], y: a[1] } : a));

// Générateur pseudo-aléatoire déterministe : un dessin se régénère à l'identique.
function rng(seed = 1) {
  let s = seed >>> 0;
  return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
}

function polyD(points, closed = true) {
  const p = toPts(points);
  if (!p.length) return '';
  const b = P().M(p[0].x, p[0].y);
  for (let i = 1; i < p.length; i++) b.L(p[i].x, p[i].y);
  if (closed) b.Z();
  return b.d();
}

// Catmull-Rom vers Bézier : une courbe lisse qui passe par chaque point.
function crD(points, closed = false, tension = 1) {
  const p = toPts(points);
  const n = p.length;
  if (n < 2) return '';
  const b = P().M(p[0].x, p[0].y);
  const get = (i) => {
    if (closed) return p[(i + n) % n];
    return p[Math.max(0, Math.min(n - 1, i))];
  };
  const segs = closed ? n : n - 1;
  for (let i = 0; i < segs; i++) {
    const p0 = get(i - 1), p1 = get(i), p2 = get(i + 1), p3 = get(i + 2);
    const c1 = { x: p1.x + ((p2.x - p0.x) / 6) * tension, y: p1.y + ((p2.y - p0.y) / 6) * tension };
    const c2 = { x: p2.x - ((p3.x - p1.x) / 6) * tension, y: p2.y - ((p3.y - p1.y) / 6) * tension };
    b.C(c1.x, c1.y, c2.x, c2.y, p2.x, p2.y);
  }
  if (closed) b.Z();
  return b.d();
}

// Échantillonne une Catmull-Rom en n points (pour les rubans, motifs le long d'un chemin).
function sampleCR(points, n = 60, closed = false) {
  const p = toPts(points);
  const m = p.length;
  const get = (i) => (closed ? p[(i + m) % m] : p[Math.max(0, Math.min(m - 1, i))]);
  const segs = closed ? m : m - 1;
  const out = [];
  for (let k = 0; k <= n; k++) {
    const u = (k / n) * segs;
    let i = Math.min(Math.floor(u), segs - 1);
    const t = u - i;
    const p0 = get(i - 1), p1 = get(i), p2 = get(i + 1), p3 = get(i + 2);
    const t2 = t * t, t3 = t2 * t;
    const f = (a, b2, c, d) => 0.5 * (2 * b2 + (-a + c) * t + (2 * a - 5 * b2 + 4 * c - d) * t2 + (-a + 3 * b2 - 3 * c + d) * t3);
    out.push({ x: f(p0.x, p1.x, p2.x, p3.x), y: f(p0.y, p1.y, p2.y, p3.y) });
  }
  return out;
}

// Repère le long d'une polyligne : positions, tangentes, normales, abscisse curviligne.
function frames(pts) {
  const out = [];
  let s = 0;
  for (let i = 0; i < pts.length; i++) {
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)];
    const t = norm(sub(b, a));
    if (i > 0) s += dist(pts[i], pts[i - 1]);
    out.push({ p: pts[i], t, n: perp(t), s });
  }
  const L = s || 1;
  out.forEach((f) => (f.u = f.s / L));
  out.total = L;
  return out;
}

// Point à l'abscisse u (0..1) d'une liste de repères.
function at(fr, u) {
  const target = u * fr.total;
  for (let i = 1; i < fr.length; i++) {
    if (fr[i].s >= target) {
      const a = fr[i - 1], b = fr[i];
      const t = (target - a.s) / ((b.s - a.s) || 1);
      return { p: lerpP(a.p, b.p, t), t: norm(lerpP(a.t, b.t, t)), n: norm(lerpP(a.n, b.n, t)), u };
    }
  }
  const l = fr[fr.length - 1];
  return { p: l.p, t: l.t, n: l.n, u };
}

// Ruban à largeur variable autour d'une ligne médiane (tentacules, cordages, corps).
function ribbon(center, widthAt, n = 80, opts = {}) {
  const c = sampleCR(center, n, false);
  const fr = frames(c);
  const left = [], right = [];
  fr.forEach((f) => {
    const w = widthAt(f.u) / 2;
    left.push(add(f.p, mul(f.n, w)));
    right.push(add(f.p, mul(f.n, -w)));
  });
  const capEnd = opts.roundEnd !== false;
  let d = polyD(left, false);
  const lastL = left[left.length - 1], lastR = right[right.length - 1];
  if (capEnd) {
    const f = fr[fr.length - 1];
    const w = widthAt(1) / 2;
    const tip = add(f.p, mul(f.t, w));
    d += P().Q(tip.x + f.n.x * w, tip.y + f.n.y * w, tip.x, tip.y).d().replace(/^/, '');
    d += P().Q(tip.x - f.n.x * w, tip.y - f.n.y * w, lastR.x, lastR.y).d();
  } else {
    d += P().L(lastR.x, lastR.y).d();
  }
  for (let i = right.length - 2; i >= 0; i--) d += P().L(right[i].x, right[i].y).d();
  d += 'Z';
  return { d, frames: fr, left, right };
}

function bbox(pts) {
  const p = toPts(pts);
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  p.forEach((q) => { x0 = Math.min(x0, q.x); y0 = Math.min(y0, q.y); x1 = Math.max(x1, q.x); y1 = Math.max(y1, q.y); });
  return { x0, y0, x1, y1, w: x1 - x0, h: y1 - y0 };
}

// Polygone régulier "bruité" (rochers, éclats, bords déchirés).
function blob(cx, cy, rx, ry, n, jitter, seed, rot = 0) {
  const r = rng(seed);
  const pts = [];
  for (let i = 0; i < n; i++) {
    const a = rot + (i / n) * Math.PI * 2;
    const k = 1 - jitter / 2 + r() * jitter;
    pts.push({ x: cx + Math.cos(a) * rx * k, y: cy + Math.sin(a) * ry * k });
  }
  return pts;
}

// Bord déchiré entre deux points (voiles, planches cassées).
function tornEdge(a, b, n, amp, seed) {
  const r = rng(seed);
  const out = [a];
  const dir = sub(b, a), nn = norm(perp(dir));
  for (let i = 1; i < n; i++) {
    const t = i / n;
    const base = lerpP(a, b, t);
    const k = (r() - 0.5) * 2 * amp * (i % 2 ? 1 : 0.45);
    out.push(add(base, mul(nn, k)));
  }
  out.push(b);
  return out;
}

module.exports = {
  R, P, pt, add, sub, mul, len, dist, norm, perp, lerp, lerpP, rotP, deg, toPts, rng,
  polyD, crD, sampleCR, frames, at, ribbon, bbox, blob, tornEdge, fx, fy,
};
