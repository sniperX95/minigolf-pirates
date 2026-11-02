// 07 · Ancre et câble (pièce moyenne, grandeur réelle).
// Ancre de type amirauté vers 1700-1750, debout, le diamant planté dans un rocher bas.
// Proportions (Falconer 1780) : bras à 60° de la verge, pointes relevées de 30° sur l'horizontale,
// pattes en triangle isocèle posées sur la face haute des bras, base au milieu du bras ;
// jas de chêne en deux pièces boulonnées et cerclées ; organeau garni de cordage.
// La patte est une plaque perpendiculaire au plan des bras : vue de face, on la voit par la tranche.
// Câble de chanvre à 3 torons : pas de chaîne, anachronique avant 1808.
// Repère : x dans le plan des bras, y vers le haut, z vers l'avant (le jas est le long de z).
const G = require('../geo');
const X = require('../parts');

const YC = 160;                                  // pointe du diamant, enfouie dans le rocher
const SH = 1500;                                 // verge, du diamant à la tête
const YT = YC + SH;                              // tête de verge
const ZA = -200;                                 // plan des bras
const SPAN = 960;                                // envergure, bec à bec
const WS = [104, 80];                            // verge : section carrée, au diamant et en tête
const WA = [104, 52], TA = [96, 50];             // bras : largeur dans le plan des bras, épaisseur suivant z
const PAL = { w: 240, t0: 30, t1: 12, r: 15 };   // patte : largeur de base, épaisseurs, rayon du bec
const EYE = { d: 124, l: 96, hole: 55 };         // œil de tête, axe suivant x
EYE.y = YT - 50;
const RING = { D: 320, d: 45, p: 12 };           // organeau : Ø, rond, emboudinure
const RC = (RING.D - RING.d) / 2;                // rayon moyen de l'organeau
const RY = EYE.y + RC;                           // centre de l'organeau
const RO = RING.D / 2 + RING.p, RI = RING.D / 2 - RING.d - RING.p; // contour garni
const STK = { L: 1320, c: 160, e: 110, y: 1460, bands: [120, 500], bw: 60, bt: 8 };
const CAB = 90;                                  // câble
const COIL = { x: 430, z: 110, r0: 165, turns: 1.5 };

const T = (c, fr, en) => c.t({ fr, en });
const wsy = (y) => WS[0] + (WS[1] - WS[0]) * Math.min(1, Math.max(0, (y - YC) / SH));
const stkH = (dz) => G.lerp(STK.c, STK.e, Math.min(1, Math.abs(dz) / (STK.L / 2)));

// ---------- bras : axe légèrement cintré, 30° à la naissance, 34° au bec ----------
const YA = YC + WA[0] / 2 / Math.cos(G.deg(30));   // naissance de l'axe des bras sur la verge
const ARM = (() => {
  const n = 240, ds = 3;
  const pts = [{ s: 0, x: 0, y: 0, a: G.deg(30) }];
  for (let i = 1; i <= n; i++) {
    const s = i * ds;
    const a = G.deg(30 + 4 * (s / (n * ds)) ** 2);
    const q = pts[i - 1];
    pts.push({ s, x: q.x + Math.cos(a) * ds, y: q.y + Math.sin(a) * ds, a });
  }
  return pts;
})();
const LA = (() => { const i = ARM.findIndex((p) => p.x >= SPAN / 2 - 4); return ARM[i].s; })();
const wa = (s) => G.lerp(WA[0], WA[1], Math.min(1, s / LA));
const ta = (s) => G.lerp(TA[0], TA[1], Math.min(1, s / LA));
const tp = (s) => G.lerp(PAL.t0, PAL.t1, Math.min(1, Math.max(0, (s - LA / 2) / (LA / 2))));
function armAt(s, sg) {
  const i = Math.max(0, Math.min(ARM.length - 1, Math.round(s / 3)));
  const q = ARM[i];
  return { p: { x: sg * q.x, y: YA + q.y }, t: { x: sg * Math.cos(q.a), y: Math.sin(q.a) }, n: { x: sg * Math.sin(q.a), y: -Math.cos(q.a) } };
}
const axis = (s, sg) => armAt(s, sg).p;
const nd = (s, sg) => armAt(s, sg).n;                         // normale vers le bas et l'extérieur
const lowP = (s, sg) => G.add(axis(s, sg), G.mul(nd(s, sg), wa(s) / 2));
const upP = (s, sg) => G.add(axis(s, sg), G.mul(nd(s, sg), -wa(s) / 2));
const palP = (s, sg) => G.add(axis(s, sg), G.mul(nd(s, sg), -(wa(s) / 2 + tp(s))));
const S_THROAT = (() => { let s = 0; while (upP(s, 1).x < wsy(upP(s, 1).y) / 2) s += 1; return s; })();
const BILL = axis(LA, 1);

// ---------- rocher : polyèdre convexe dessiné à la main, arêtes adoucies ----------
// y = a·x + b·z + c ; les 8 premiers plans sont les faces lisibles, les suivants les flancs raides.
const PL = (() => {
  const P = [
    { a: -0.03, b: -0.09, c: 240 },            // dessus, qui descend vers l'avant
    { a: -0.02, b: -0.55, c: 270 },            // pan avant, où se love le câble
    { a: 0.25, b: -0.6, c: 322 },              // pan avant gauche
    { a: 0.35, b: 0, c: 335 },                 // pan gauche
    { a: -0.4, b: 0, c: 367 },                 // pan droit
    { a: 0, b: 0.5, c: 385 },                  // pan arrière
    { a: -0.3, b: 0.45, c: 427 },              // arrière droit
    { a: 0.3, b: 0.45, c: 446 },               // arrière gauche
    { a: -0.12, b: -0.35, c: 165 + 0.12 * 430 + 0.35 * 110 }, // palier de droite, sous la glène
  ];
  const r = G.rng(71);
  for (let i = 0; i < 9; i++) {
    const t = G.deg(i * 40 + 12 + (r() - 0.5) * 14);
    const R = Math.hypot(630 * Math.cos(t), 420 * Math.sin(t)) * (0.97 + r() * 0.05);
    const s = 2.4 + r() * 0.6;
    P.push({ a: -s * Math.cos(t), b: -s * Math.sin(t), c: s * (R + 60 * Math.cos(t)) });
  }
  return P;
})();
const NMAJ = 9, RK = 15;
function rh(x, z) {
  let s = 0;
  for (const p of PL) s += Math.exp(-(p.a * x + p.b * z + p.c) / RK);
  return -RK * Math.log(s);
}
function silhouette(view, filter = () => true) {
  const pts = [];
  for (let u = -720; u <= 780; u += 8) {
    let m = 0;
    for (let v = -720; v <= 780; v += 8) {
      if (!filter(v)) continue;
      m = Math.max(m, view === 'front' ? rh(u, v) : rh(v, u));
    }
    pts.push({ x: u, y: m });
  }
  const s = pts.filter((p) => p.y > 0.5);
  return [{ x: s[0].x, y: 0 }, ...s, { x: s[s.length - 1].x, y: 0 }];
}
const SIL = {
  front: silhouette('front'), frontNear: silhouette('front', (z) => z >= ZA + 45),
  left: silhouette('left'), leftNear: silhouette('left', (x) => x <= -45),
};
const FOOT = (() => {
  const pts = [];
  for (let a = 0; a < 360; a += 4) {
    const t = G.deg(a);
    let lo = 0, hi = 900;
    for (let i = 0; i < 30; i++) { const m = (lo + hi) / 2; if (rh(Math.cos(t) * m, -10 + Math.sin(t) * m) > 0) lo = m; else hi = m; }
    pts.push({ x: Math.cos(t) * lo, z: -10 + Math.sin(t) * lo });
  }
  return pts;
})();
const RX = [Math.min(...FOOT.map((p) => p.x)), Math.max(...FOOT.map((p) => p.x))];
const RZ = [Math.min(...FOOT.map((p) => p.z)), Math.max(...FOOT.map((p) => p.z))];
const RHMAX = Math.max(...SIL.front.map((p) => p.y));
const EDGES = (() => {
  const out = [];
  const lin = (pl, p0, d) => ({ A: pl.a * p0.x + pl.b * p0.z + pl.c, B: pl.a * d.x + pl.b * d.z });
  for (let i = 0; i < NMAJ; i++) for (let j = i + 1; j < NMAJ; j++) {
    const P = PL[i], Q = PL[j];
    const da = P.a - Q.a, db = P.b - Q.b, dc = Q.c - P.c;
    const L2 = da * da + db * db;
    if (L2 < 1e-10) continue;
    const p0 = { x: (da * dc) / L2, z: (db * dc) / L2 };
    const d = { x: -db / Math.sqrt(L2), z: da / Math.sqrt(L2) };
    let t0 = -1e5, t1 = 1e5, ok = true;
    const Pi = lin(P, p0, d);
    const cons = (A, B) => { if (Math.abs(B) < 1e-12) { if (A < -1e-6) ok = false; return; } const t = -A / B; if (B > 0) t0 = Math.max(t0, t); else t1 = Math.min(t1, t); };
    PL.forEach((pk, k) => { if (k !== i && k !== j) { const Pk = lin(pk, p0, d); cons(Pk.A - Pi.A, Pk.B - Pi.B); } });
    cons(Pi.A - 30, Pi.B);
    if (!ok || t1 - t0 < 30) continue;
    const e = [t0 + 12, t1 - 12].map((t) => { const x = p0.x + d.x * t, z = p0.z + d.z * t; return { x, z, y: rh(x, z) }; });
    out.push({ i, j, e });
  }
  return out;
})();
function rockView(c, view, near) {
  const sil = SIL[view + (near ? 'Near' : '')];
  const d = G.crD(sil, true, 0.4);
  c.path(d, 'rock');
  const facing = (pl) => (view === 'front' ? pl.b < -0.01 : pl.a > 0.01);
  const span = view === 'front' ? RX : RZ;
  c.clip(d, () => {
    for (const ed of EDGES) {
      if (!facing(PL[ed.i]) && !facing(PL[ed.j])) continue;
      if (near && view === 'front' && Math.min(ed.e[0].z, ed.e[1].z) < ZA + 45) continue;
      if (near && view === 'left' && Math.max(ed.e[0].x, ed.e[1].x) > -45) continue;
      const P = ed.e.map((q) => (view === 'front' ? { x: q.x, y: q.y } : { x: q.z, y: q.y }));
      c.line(P[0].x, P[0].y, P[1].x, P[1].y, 'detail');
    }
    // strates sur les flancs raides, fissures
    const r = G.rng(view === 'front' ? 5 : 9);
    for (const [y, k] of [[48, 1], [92, 0.8], [138, 0.6]]) {
      const pts = [];
      for (let x = span[0] + 40; x <= span[1] - 40; x += 45) pts.push({ x, y: y + Math.sin(x / 70 + y) * 5 + (r() - 0.5) * 4 });
      c.curve(pts, 'grain', { 'stroke-opacity': k });
    }
    for (let i = 0; i < 7; i++) {
      const x0 = G.lerp(span[0] + 80, span[1] - 80, r());
      const pts = [{ x: x0, y: 6 + r() * 30 }];
      for (let q = 0; q < 3; q++) { const l = pts[pts.length - 1]; pts.push({ x: l.x + (r() - 0.5) * 50, y: l.y + 22 + r() * 30 }); }
      c.poly(pts, 'fine', {}, false);
    }
  });
  if (!near) X.shade(c, d, [span[0], 0, span[1], RHMAX], { side: 'right', frac: 0.3, dark: 0.22, hi: 0.08 });
  return d;
}
function rockTop(c) {
  const d = G.crD(FOOT.map((p) => ({ x: p.x, y: -p.z })), true, 0.5);
  c.path(d, 'rock');
  c.clip(d, () => {
    for (const ed of EDGES) c.line(ed.e[0].x, -ed.e[0].z, ed.e[1].x, -ed.e[1].z, 'detail');
    const r = G.rng(13);
    for (let i = 0; i < 6; i++) {
      const t = r() * Math.PI * 2, R0 = 330 + r() * 120;
      const pts = [{ x: Math.cos(t) * R0, y: -(-10 + Math.sin(t) * R0 * 0.7) }];
      for (let q = 0; q < 3; q++) { const l = pts[pts.length - 1]; pts.push({ x: l.x - Math.cos(t) * 40 + (r() - 0.5) * 40, y: l.y + Math.sin(t) * 28 + (r() - 0.5) * 40 }); }
      c.poly(pts, 'fine', {}, false);
    }
  });
  return d;
}

// ---------- cordage commis à droite ----------
function plen(p) { let L = 0; for (let i = 1; i < p.length; i++) L += G.dist(p[i], p[i - 1]); return L; }
function cord(c, pts, d, o = {}) {
  if (pts.length < 2 || plen(pts) < 1) return null;
  const n = Math.max(8, Math.round(plen(pts) / (d * 0.35)));
  const rb = G.ribbon(pts, () => d, n, { roundEnd: o.end === true });
  c.path(rb.d, o.mat || 'rope');
  const fr = rb.frames, tot = fr.total, p = 1.1 * d;
  for (let s = 0.5 * p; s < tot - p * 0.3; s += p) {
    const f = G.at(fr, s / tot);
    const A = G.add(G.add(f.p, G.mul(f.n, 0.47 * d)), G.mul(f.t, -0.4 * d));
    const B = G.add(G.add(f.p, G.mul(f.n, -0.47 * d)), G.mul(f.t, 0.4 * d));
    c.curve([A, G.add(f.p, G.mul(f.t, 0.07 * d)), B], 'detail');
  }
  return rb;
}
function proj(p, view) { return view === 'front' ? { x: p.x, y: p.y } : view === 'left' ? { x: p.z, y: p.y } : { x: p.x, y: -p.z }; }
function depth(p, view) { return view === 'front' ? p.z : view === 'left' ? -p.x : p.y; }
function sample3(pts, n) {
  const xs = G.sampleCR(pts.map((p) => ({ x: p.x, y: p.y })), n);
  const zs = G.sampleCR(pts.map((p) => ({ x: p.z, y: 0 })), n);
  return xs.map((p, i) => ({ x: p.x, y: p.y, z: zs[i].x }));
}
// Partie dormante : tour sur le rond de l'organeau (en bas à droite), descente en courbe,
// appui sur le bec droit, arrivée sur le palier du rocher, glène serrée de 1,5 tour.
const ringPt = (deg, r) => ({ x: Math.cos(G.deg(deg)) * r, y: RY + Math.sin(G.deg(deg)) * r });
const CAB3 = (() => {
  const a = ringPt(-28, 70), b = ringPt(-42, 150), cc = ringPt(-50, 215);
  const P = [
    [a.x, a.y, ZA - 45], [b.x, b.y, ZA + 20], [cc.x, cc.y, ZA + 48], [205, 1515, ZA + 50], [262, 1430, ZA + 52],
    [325, 1290, ZA + 54], [380, 1100, ZA + 56], [420, 880, ZA + 56], [452, 690, ZA + 54], [482, 585, ZA + 48],
    [512, 520, ZA + 44], [546, 430, -110], [560, 300, -30], [556, 210, 20],
  ].map(([x, y, z]) => ({ x, y, z }));
  const head = sample3(P, 150);
  const a0 = Math.atan2(20 - COIL.z, 556 - COIL.x), n = 80;
  const sp = [];
  for (let i = 1; i <= n; i++) {
    const t = i / n;
    const a = a0 + t * COIL.turns * 2 * Math.PI;
    const r = COIL.r0 - t * COIL.turns * CAB;
    const x = COIL.x + Math.cos(a) * r, z = COIL.z + Math.sin(a) * r;
    sp.push({ x, z, y: Math.max(CAB / 2, rh(x, z) + CAB / 2 - 3) });
  }
  return [...head, ...sp];
})();
// Bout de l'étalingure, couché le long de la partie dormante, côté extérieur.
const END3 = (() => {
  const a = ringPt(-18, 80), b = ringPt(-26, 160), cc = ringPt(-34, 235);
  return sample3([[a.x, a.y, ZA - 40], [b.x, b.y, ZA + 10], [cc.x, cc.y, ZA + 40], [272, 1545, ZA + 44], [312, 1480, ZA + 46], [328, 1450, ZA + 48]].map(([x, y, z]) => ({ x, y, z })), 50);
})();
const HT = Math.round(Math.max(RY + RO, ...CAB3.map((p) => p.y + CAB / 2), ...END3.map((p) => p.y + CAB / 2)));
// Tronçons du plus loin au plus près.
function cord3(c, pts3, view, d, o = {}) {
  const chunk = o.chunk || 8;
  const parts = [];
  for (let i = 0; i < pts3.length - 1; i += chunk) {
    const seg = pts3.slice(i, Math.min(pts3.length, i + chunk + 1));
    if (seg.length < 2) continue;
    parts.push({ seg, dm: seg.reduce((s, p) => s + depth(p, view), 0) / seg.length, ym: seg.reduce((s, p) => s + p.y, 0) / seg.length, last: i + chunk >= pts3.length - 1 });
  }
  parts.filter((p) => !o.filter || o.filter(p)).sort((a, b) => a.dm - b.dm).forEach((p) => cord(c, p.seg.map((s) => proj(s, view)), d, { end: p.last && o.end }));
}
// Trois amarrages qui serrent la partie dormante et le bout.
const SEIZE = [0.56, 0.74, 0.92].map((f) => {
  const b = END3[Math.round(f * (END3.length - 1))];
  let best = CAB3[0], bd = 1e9;
  CAB3.slice(0, 150).forEach((p) => { const dd = Math.hypot(p.x - b.x, p.y - b.y); if (dd < bd) { bd = dd; best = p; } });
  return [best, b];
});
function seizings(c, view) {
  for (const [a3, b3] of SEIZE) {
    const A = proj(a3, view), B = proj(b3, view);
    let u = G.sub(B, A);
    if (G.len(u) < 30) u = { x: 0, y: 1 };
    u = G.norm(u);
    const n = G.perp(u), w = 40, e = CAB / 2 + 5;
    const a = G.add(A, G.mul(u, -e)), b = G.add(B, G.mul(u, e));
    c.poly([G.add(a, G.mul(n, w / 2)), G.add(b, G.mul(n, w / 2)), G.add(b, G.mul(n, -w / 2)), G.add(a, G.mul(n, -w / 2))], 'seize');
    for (let t = -w / 2 + 10; t < w / 2 - 4; t += 10) { const p = G.add(a, G.mul(n, t)), q = G.add(b, G.mul(n, t)); c.line(p.x, p.y, q.x, q.y, 'fine'); }
  }
}

// ---------- ancre ----------
function armOutline(sg) {
  const pts = [];
  for (let s = 0; s <= LA - 14; s += 15) pts.push(lowP(s, sg));
  const { p, t, n } = armAt(LA, sg);
  const w1 = wa(LA) / 2, t1 = tp(LA);
  pts.push(G.add(G.add(p, G.mul(t, 2)), G.mul(n, w1 * 0.85)));
  pts.push(G.add(G.add(p, G.mul(t, PAL.r + 6)), G.mul(n, w1 * 0.1)));
  pts.push(G.add(G.add(p, G.mul(t, PAL.r + 10)), G.mul(n, -w1 * 0.55)));
  pts.push(G.add(G.add(p, G.mul(t, PAL.r - 2)), G.mul(n, -(w1 + t1 * 0.9))));
  for (let s = LA - 16; s > LA / 2 + 14; s -= 18) pts.push(palP(s, sg));
  const b = armAt(LA / 2, sg);
  pts.push(G.add(b.p, G.mul(b.n, -(wa(LA / 2) / 2 + PAL.t0 * 0.92))));
  pts.push(G.add(G.add(b.p, G.mul(b.t, -8)), G.mul(b.n, -(wa(LA / 2) / 2 + PAL.t0 * 0.35))));
  for (let s = LA / 2 - 14; s >= S_THROAT + 70; s -= 18) pts.push(upP(s, sg));
  return pts;
}
function anchorOutline() {
  const R = armOutline(1), L = armOutline(-1).reverse();
  const yTh = upP(S_THROAT, 1).y + 60;
  const right = [{ x: 0, y: YC }, ...R, { x: wsy(yTh) / 2 + 9, y: yTh - 26 }, { x: wsy(yTh + 50) / 2 + 1, y: yTh + 50 }];
  const shR = [];
  for (let y = yTh + 160; y <= YT - 110; y += 160) shR.push({ x: wsy(y) / 2, y });
  const top = [{ x: WS[1] / 2, y: YT - 110 }, { x: EYE.l / 2, y: YT - 92 }, { x: EYE.l / 2, y: YT - 18 }, { x: EYE.l / 2 - 16, y: YT }, { x: -EYE.l / 2 + 16, y: YT }, { x: -EYE.l / 2, y: YT - 18 }, { x: -EYE.l / 2, y: YT - 92 }, { x: -WS[1] / 2, y: YT - 110 }];
  const shL = shR.slice().reverse().map((p) => ({ x: -p.x, y: p.y }));
  const left = [{ x: -wsy(yTh + 50) / 2 - 1, y: yTh + 50 }, { x: -wsy(yTh) / 2 - 9, y: yTh - 26 }, ...L];
  return [...right, ...shR, ...top, ...shL, ...left];
}
function eyeLines(c, dy = 0) {
  c.line(-EYE.l / 2, EYE.y + EYE.hole / 2 + dy, EYE.l / 2, EYE.y + EYE.hole / 2 + dy, 'hidden');
  c.line(-EYE.l / 2, EYE.y - EYE.hole / 2 + dy, EYE.l / 2, EYE.y - EYE.hole / 2 + dy, 'hidden');
}
function eyeHead(c, dy = 0) {
  const pts = [{ x: -WS[1] / 2, y: YT - 130 }, { x: -WS[1] / 2, y: YT - 110 }, { x: -EYE.l / 2, y: YT - 92 }, { x: -EYE.l / 2, y: YT - 18 }, { x: -EYE.l / 2 + 16, y: YT }, { x: EYE.l / 2 - 16, y: YT }, { x: EYE.l / 2, y: YT - 18 }, { x: EYE.l / 2, y: YT - 92 }, { x: WS[1] / 2, y: YT - 110 }, { x: WS[1] / 2, y: YT - 130 }];
  c.path(G.polyD(pts.map((p) => ({ x: p.x, y: p.y + dy }))), 'iron');
  eyeLines(c, dy);
}
function anchorFront(c) {
  const d = G.crD(anchorOutline(), true, 0.22);
  c.path(d, 'iron');
  c.clip(d, () => {
    const yTh = upP(S_THROAT, 1).y + 90;
    for (const sg of [-1, 1]) {
      // pans abattus de la verge (section octogonale) et des bras
      c.line(sg * (wsy(yTh) / 2 - 16), yTh, sg * (wsy(YT - 140) / 2 - 12), YT - 140, 'fine');
      const lo = [], up = [];
      for (let s = 70; s <= LA - 30; s += 30) lo.push(G.add(lowP(s, sg), G.mul(nd(s, sg), -wa(s) * 0.16)));
      for (let s = S_THROAT + 90; s <= LA / 2 - 20; s += 30) up.push(G.add(upP(s, sg), G.mul(nd(s, sg), wa(s) * 0.16)));
      c.curve(lo, 'fine'); c.curve(up, 'fine');
      // jonction patte / bras
      const pj = []; for (let s = LA / 2; s <= LA - 10; s += 18) pj.push(upP(s, sg));
      c.curve(pj, 'detail');
    }
  });
  X.shade(c, d, [-SPAN / 2 - 30, YC, SPAN / 2 + 30, YT], { side: 'right', frac: 0.35, dark: 0.25, hi: 0.12 });
  eyeLines(c);
  // âme acier cachée
  c.onlyTech(() => {
    for (const sg of [-1, 1]) c.line(sg * 30, 15, sg * 30, STK.y + 40, 'hidden');
    c.line(-30, STK.y + 40, 30, STK.y + 40, 'hidden');
    c.poly([{ x: -200, y: 0 }, { x: -200, y: 15 }, { x: 200, y: 15 }, { x: 200, y: 0 }], 'hidden', {}, false);
    for (const sg of [-1, 1]) for (const off of [-25, 25]) {
      const a = G.add(axis(45, sg), G.mul(nd(45, sg), off)), b = G.add(axis(LA - 120, sg), G.mul(nd(LA - 120, sg), off));
      c.line(a.x, a.y, b.x, b.y, 'hidden');
    }
  });
  return d;
}
// Jas vu en bout : sections emboîtées, de la plus lointaine à la plus proche.
function stockEnd(c, cx, cy) {
  const sq = (s, mat, rx = 6) => c.rect(cx - s / 2, cy - s / 2, s, s, mat, {}, rx);
  const [b1, b2] = STK.bands;
  sq(stkH(b1) + 2 * STK.bt, 'band', 4);
  sq(stkH(b1 + STK.bw / 2 + 2), 'woodDark', 8);
  sq(stkH(b2) + 2 * STK.bt, 'band', 4);
  sq(stkH(b2 + STK.bw / 2 + 2), 'woodDark', 8);
  const e = STK.e;
  c.rect(cx - e / 2, cy - e / 2, e, e, 'woodEnd', {}, 10);
  c.line(cx, cy - e / 2, cx, cy + e / 2, 'detail');
  for (const sg of [-1, 1]) for (const rr of [18, 34]) {
    const pts = []; for (let a = -70; a <= 70; a += 14) pts.push({ x: cx + sg * (8 + rr * Math.cos(G.deg(a)) * 0.6), y: cy + rr * Math.sin(G.deg(a)) });
    c.curve(pts, 'grain');
  }
  c.poly([{ x: cx + 18, y: cy + e / 2 - 4 }, { x: cx + 25, y: cy + 16 }, { x: cx + 21, y: cy - 4 }], 'fine', {}, false);
  for (const [dx, dy] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
    const s1 = stkH(b2 + STK.bw / 2 + 2) / 2, s0 = e / 2;
    c.line(cx + dx * s1, cy + dy * s1, cx + dx * s0, cy + dy * s0, 'fine');
  }
}
// Organeau garni : anneau de cordage, tours d'emboudinure en biais.
function ringFront(c, cx, cy) {
  const d = `${G.crD(G.blob(cx, cy, RO, RO, 64, 0, 1), true)}${G.crD(G.blob(cx, cy, RI, RI, 48, 0, 1).reverse(), true)}`;
  c.path(d, 'rope', { 'fill-rule': 'evenodd' });
  c.clip(d, () => {
    for (let a = 0; a < 360; a += 8) {
      const t = G.deg(a), t2 = G.deg(a + 5);
      c.line(cx + Math.cos(t) * (RI - 2), cy + Math.sin(t) * (RI - 2), cx + Math.cos(t2) * (RO + 2), cy + Math.sin(t2) * (RO + 2), 'fine');
    }
  });
}
// Bernacle : petit cône à opercule, orienté suivant la normale de la surface.
function barnacle(c, p, n, s) {
  if (G.len(n) < 0.35) { c.circle(p.x, p.y, s * 0.5, 'barn'); c.circle(p.x, p.y, s * 0.16, 'fine'); return; }
  const u = G.norm(n), v = G.perp(u);
  const P = (a, b) => G.add(G.add(p, G.mul(v, a * s)), G.mul(u, b * s));
  c.path(G.crD([P(-0.55, -0.05), P(-0.38, 0.38), P(-0.15, 0.52), P(0.15, 0.52), P(0.38, 0.38), P(0.55, -0.05)], true, 0.6), 'barn');
  c.line(P(-0.12, 0.5).x, P(-0.12, 0.5).y, P(0.12, 0.5).x, P(0.12, 0.5).y, 'fine');
}
const BARN = (() => {
  const r = G.rng(17), out = [];
  for (const sg of [-1, 1]) for (let i = 0; i < 7; i++) {
    const s = 60 + r() * 150, a = axis(s, sg), n = nd(s, sg), sz = 18 + r() * 12;
    const face = i % 3;
    if (face === 0) { const q = G.add(a, G.mul(n, wa(s) / 2)); out.push({ p: { x: q.x, y: q.y, z: ZA + (r() - 0.5) * ta(s) * 0.6 }, n: { x: n.x, y: n.y, z: 0 }, s: sz }); }
    else { const zz = face === 1 ? 1 : -1; const q = G.add(a, G.mul(n, (r() - 0.3) * wa(s) * 0.6)); out.push({ p: { x: q.x, y: q.y, z: ZA + zz * ta(s) / 2 }, n: { x: 0, y: 0, z: zz }, s: sz }); }
  }
  for (let i = 0; i < 5; i++) {
    const y = RHMAX + 10 + r() * 110, sgx = i % 2 ? -1 : 1, sz = 18 + r() * 10;
    if (i < 3) out.push({ p: { x: sgx * wsy(y) / 2, y, z: ZA + (r() - 0.5) * 60 }, n: { x: sgx, y: 0, z: 0 }, s: sz });
    else out.push({ p: { x: (r() - 0.5) * 60, y, z: ZA + sgx * wsy(y) / 2 }, n: { x: 0, y: 0, z: sgx }, s: sz });
  }
  return out;
})();
function barnacles(c, view, pick) {
  BARN.filter(pick).forEach((b) => {
    const n = view === 'front' ? { x: b.n.x, y: b.n.y } : view === 'left' ? { x: b.n.z, y: b.n.y } : { x: b.n.x, y: -b.n.z };
    barnacle(c, proj(b.p, view), n, b.s);
  });
}
// Touffes d'algues posées sur le rocher autour du diamant.
const TUFT = [[-140, ZA + 70, 1.0, 3], [95, ZA + 85, 0.9, 7], [-70, ZA - 95, 0.8, 11], [175, ZA - 55, 0.85, 15], [-265, ZA + 25, 0.7, 19], [330, ZA + 40, 0.6, 23]]
  .map(([x, z, k, seed]) => ({ x, z, y: rh(x, z) - 4, k, seed }));
function tuft(c, base, k, seed, view) {
  const r = G.rng(seed);
  for (let i = 0; i < 5; i++) {
    const ang = G.deg(90 + (i - 2) * 24 + (r() - 0.5) * 14), L = (70 + r() * 70) * k;
    const bend = (i - 2) * 0.3 + (r() - 0.5) * 0.4;
    if (view === 'top') {
      const a = G.deg(i * 72 + r() * 30), pts = [base, G.add(base, { x: Math.cos(a) * L * 0.5, y: Math.sin(a) * L * 0.5 }), G.add(base, { x: Math.cos(a + bend) * L, y: Math.sin(a + bend) * L })];
      const rb = G.ribbon(pts, (u) => 22 * k * (1 - u * 0.7), 16, { roundEnd: true });
      c.path(rb.d, 'weed');
      continue;
    }
    const p1 = G.add(base, { x: Math.cos(ang) * L * 0.5, y: Math.sin(ang) * L * 0.5 });
    const p2 = G.add(p1, { x: Math.cos(ang - bend) * L * 0.5, y: Math.sin(ang - bend) * L * 0.5 - 10 });
    const rb = G.ribbon([base, p1, p2], (u) => 24 * k * (1 - u * 0.75), 16, { roundEnd: true });
    c.path(rb.d, 'weed');
    c.curve([base, p1, p2], 'fine');
  }
}
function tufts(c, view, pick = () => true) { TUFT.filter(pick).forEach((t) => tuft(c, proj(t, view), t.k, t.seed, view)); }

// ---------- vue de face : plan des bras, jas vu en bout ----------
function front(c) {
  const k = c.k;
  rockView(c, 'front', false);
  tufts(c, 'front', (t) => t.z < ZA);
  cord3(c, CAB3, 'front', CAB, { filter: (p) => p.dm < ZA - 10 });
  anchorFront(c);
  barnacles(c, 'front', (b) => b.n.z > 0.5 || b.n.y < -0.5);
  stockEnd(c, 0, STK.y);
  ringFront(c, 0, RY);
  eyeHead(c);
  rockView(c, 'front', true);
  tufts(c, 'front', (t) => t.z >= ZA);
  cord3(c, CAB3, 'front', CAB, { end: true, filter: (p) => p.dm >= ZA - 10 });
  cord3(c, END3, 'front', CAB, { end: true, filter: (p) => p.dm >= ZA - 10 });
  seizings(c, 'front');
  c.floor(RX[0] - 120, RX[1] + 160);

  const xL = RX[0] - 5 * k;
  c.dimV(RX[0], 0, 0, HT, xL - 6 * k, { label: String(HT) });
  c.dimV(0, YC, 0, YT, xL, { label: `${SH} ${T(c, 'VERGE', 'SHANK')}` });
  c.dimV(STK.c / 2, 0, STK.c / 2, STK.y, RX[1] + 6 * k, { label: `${STK.y} ${T(c, 'JAS', 'STOCK')}` });
  c.dimH(-SPAN / 2, BILL.y + 20, SPAN / 2, BILL.y + 20, BILL.y + 6 * k, { label: String(SPAN), textAt: 0.28 });
  c.dimH(RX[0], 0, RX[1], 0, -6 * k, { label: String(Math.round(RX[1] - RX[0])) });
  c.dimAng(0, YA, 300, 31, 90, '60°');
  c.dimV(-STK.c / 2, STK.y - STK.c / 2, -STK.c / 2, STK.y + STK.c / 2, -STK.c / 2 - 4 * k, { label: String(STK.c), smallSide: 'mid' });
  c.dimDia(0, RY, RO - RING.p, 145, `Ø ${RING.D}`, { len: 9 });
  c.level(RX[1] - 30, RHMAX, `+${Math.round(RHMAX)}`, { len: 9 });
  c.tagAuto(1, -wsy(1000) / 2 + 8, 1000, 'bottom');
  c.tagAuto(2, axis(300, -1).x, axis(300, -1).y, 'bottom');
  c.tagAuto(3, palP(LA * 0.78, -1).x, palP(LA * 0.78, -1).y - 6, 'top');
  c.tagAuto(4, -32, STK.y + 20, 'top');
  c.tagAuto(5, -STK.c / 2 + 2, STK.y - 60, 'top');
  c.tagAuto(6, -RC * 0.72, RY + RC * 0.7, 'top');
  c.tagAuto(7, CAB3[70].x, CAB3[70].y, 'top');
  c.tagAuto(8, COIL.x, rh(COIL.x, COIL.z) + 30, 'bottom');
  c.tagAuto(9, 70, RHMAX + 40, 'bottom');
  c.tagAuto(10, -430, 80, 'bottom');
  c.tagAuto(11, 0, 760, 'bottom');
  c.zoneTag('P1', -wsy(1000) / 2 + 8, 1000, 'bottom');
  c.zoneTag('P2', -20, STK.y + 30, 'top');
  c.zoneTag('P3', -STK.c / 2 + 2, STK.y - 60, 'top');
  c.zoneTag('P4', CAB3[70].x, CAB3[70].y, 'top');
  c.zoneTag('P5', TUFT[0].x, TUFT[0].y + 40, 'bottom');
  c.zoneTag('P6', 70, RHMAX + 40, 'bottom');
  c.zoneTag('P7', -430, 80, 'bottom');
}

// ---------- vue de gauche : jas en longueur, l'avant à droite ----------
function armLeft(c) {
  // les deux bras se projettent l'un sur l'autre : bande qui s'amincit vers le bec
  const L = [], R = [];
  for (let s = 0; s <= LA; s += 18) { L.push({ x: ZA - ta(s) / 2, y: lowP(s, 1).y }); R.push({ x: ZA + ta(s) / 2, y: (s >= LA / 2 ? palP(s, 1) : upP(s, 1)).y }); }
  const strip = [{ x: ZA - ta(0) / 2, y: YC + 6 }, ...L.slice(1), { x: ZA - 10, y: BILL.y + PAL.t1 + 14 }, { x: ZA + 10, y: BILL.y + PAL.t1 + 14 }, ...R.slice(1).reverse(), { x: ZA + ta(0) / 2, y: YC + 6 }];
  c.path(G.polyD(strip), 'iron');
  // patte : triangle isocèle vu en raccourci, base de 240 au milieu du bras
  const yb = palP(LA / 2, 1).y, yt = BILL.y + PAL.t1 + 18;
  const tri = [{ x: ZA - PAL.w / 2, y: yb - 6 }, { x: ZA - PAL.w / 2 + 14, y: yb + 10 }, { x: ZA - 12, y: yt - 10 }, { x: ZA, y: yt }, { x: ZA + 12, y: yt - 10 }, { x: ZA + PAL.w / 2 - 14, y: yb + 10 }, { x: ZA + PAL.w / 2, y: yb - 6 }, { x: ZA + 30, y: yb - 22 }, { x: ZA - 30, y: yb - 22 }];
  const td = G.crD(tri, true, 0.2);
  c.path(td, 'iron');
  c.poly([{ x: ZA - PAL.w / 2 + 10, y: yb - 6 }, { x: ZA, y: yt - 22 }, { x: ZA + PAL.w / 2 - 10, y: yb - 6 }], 'fine', {}, false);
  X.shade(c, td, [ZA - PAL.w / 2, yb - 22, ZA + PAL.w / 2, yt], { side: 'right', frac: 0.4, dark: 0.25, hi: 0.1 });
}
function shankLeft(c) {
  const pts = [];
  for (let y = YC + 20; y <= YT - 130; y += 100) pts.push({ x: ZA + wsy(y) / 2, y });
  pts.push({ x: ZA + WS[1] / 2, y: YT - 130 });
  const d = G.polyD([...pts, ...pts.slice().reverse().map((p) => ({ x: 2 * ZA - p.x, y: p.y }))]);
  c.path(d, 'iron');
  c.line(ZA - wsy(YC + 300) / 2 + 16, YC + 300, ZA - WS[1] / 2 + 12, YT - 150, 'fine');
  c.line(ZA + wsy(YC + 300) / 2 - 16, YC + 300, ZA + WS[1] / 2 - 12, YT - 150, 'fine');
  X.shade(c, d, [ZA - 60, YC, ZA + 60, YT], { side: 'right', frac: 0.45, dark: 0.28, hi: 0.12 });
}
function stockLeft(c) {
  const L = STK.L / 2, top = [], bot = [];
  for (let t = -1; t <= 1.0001; t += 0.1) { const z = ZA + t * L; top.push({ x: z, y: STK.y + stkH(t * L) / 2 }); bot.push({ x: z, y: STK.y - stkH(t * L) / 2 }); }
  const out = [...top.slice(1, -1), { x: ZA + L - 6, y: STK.y + STK.e / 2 - 4 }, { x: ZA + L, y: STK.y + 20 }, { x: ZA + L - 3, y: STK.y - STK.e / 2 + 8 }, ...bot.slice(1, -1).reverse(), { x: ZA - L + 4, y: STK.y - STK.e / 2 + 6 }, { x: ZA - L, y: STK.y - 18 }, { x: ZA - L + 6, y: STK.y + STK.e / 2 - 6 }];
  const d = G.crD(out, true, 0.2);
  c.path(d, 'woodDark');
  c.clip(d, () => {
    const r = G.rng(23);
    for (let i = 0; i < 7; i++) {
      const y0 = STK.y + (r() - 0.5) * STK.e * 0.8, z0 = ZA - L + r() * L * 0.6, z1 = z0 + L * (0.5 + r() * 0.8);
      c.curve([{ x: z0, y: y0 }, { x: (z0 + z1) / 2, y: y0 + (r() - 0.5) * 10 }, { x: z1, y: y0 + (r() - 0.5) * 6 }], 'grain');
    }
    // clous à tête large contre le taret, en quinconce
    for (let zz = -L + 50; zz < L - 30; zz += 62) for (const fy of [-0.25, 0.22]) {
      if (STK.bands.some((b) => Math.abs(Math.abs(zz) - b) < STK.bw / 2 + 14)) continue;
      c.circle(ZA + zz, STK.y + fy * stkH(zz) + (Math.round(zz / 62) % 2 ? 8 : -8), 7, 'nail');
    }
  });
  X.shade(c, d, [ZA - L, STK.y - STK.c / 2, ZA + L, STK.y + STK.c / 2], { side: 'bottom', frac: 0.45, dark: 0.28, hi: 0.12 });
  for (const b of STK.bands) for (const sg of [-1, 1]) {
    const z0 = ZA + sg * b - STK.bw / 2, h0 = stkH(b) + 2 * STK.bt;
    c.rect(z0, STK.y - h0 / 2, STK.bw, h0, 'band', {}, 3);
  }
  for (const zz of [-300, 300, -200, 200]) c.rect(ZA + zz - 20, STK.y - 20, 40, 40, 'band', {}, 6);
  return d;
}
function eyeLeft(c) {
  c.rect(ZA - WS[1] / 2, YT - 140, WS[1], 40, 'iron');
  c.circle(ZA, EYE.y, EYE.d / 2, 'iron');
  c.circle(ZA, EYE.y, EYE.hole / 2, 'black');
  c.circle(ZA, EYE.y, RING.d / 2, 'ringBar');
  // l'organeau vu par la tranche, au-dessus de l'œil
  const w = RING.d + 2 * RING.p;
  c.rect(ZA - w / 2, EYE.y + 30, w, RY + RO - (EYE.y + 30), 'rope', {}, w / 2);
  for (let y = EYE.y + 46; y < RY + RO - 18; y += 15) c.line(ZA - w / 2, y, ZA + w / 2, y + 8, 'fine');
}
function end(c) {
  const k = c.k;
  rockView(c, 'left', false);
  tufts(c, 'left', (t) => t.x > 0);
  cord3(c, CAB3, 'left', CAB, { end: true, filter: (p) => p.dm < -60 });
  cord3(c, END3, 'left', CAB, { end: true });
  seizings(c, 'left');
  armLeft(c);
  shankLeft(c);
  barnacles(c, 'left', (b) => b.n.x < -0.5 || Math.abs(b.n.z) > 0.5);
  stockLeft(c);
  eyeLeft(c);
  rockView(c, 'left', true);
  tufts(c, 'left', (t) => t.x <= 0);
  cord3(c, CAB3, 'left', CAB, { end: true, filter: (p) => p.dm >= -60 });
  c.floor(RZ[0] - 160, RZ[1] + 160);
  c.onlyTech(() => {
    for (const sg of [-1, 1]) c.line(ZA + sg * 30, 15, ZA + sg * 30, STK.y - 25, 'hidden');
    for (const sg of [-1, 1]) c.line(ZA - 600, STK.y + sg * 25, ZA + 600, STK.y + sg * 25, 'hidden');
  });

  c.dimH(ZA - STK.L / 2, STK.y + STK.e / 2, ZA + STK.L / 2, STK.y + STK.e / 2, STK.y + STK.c / 2 + 10 * k, { label: String(STK.L) });
  c.dimV(ZA + STK.L / 2, STK.y - STK.e / 2, ZA + STK.L / 2, STK.y + STK.e / 2, ZA + STK.L / 2 + 4 * k, { label: String(STK.e), smallSide: 'mid' });
  c.dimH(RZ[0], 0, RZ[1], 0, -6 * k, { label: String(Math.round(RZ[1] - RZ[0])) });
  const yb = palP(LA / 2, 1).y;
  c.dimH(ZA - PAL.w / 2, yb, ZA + PAL.w / 2, yb, BILL.y + 9 * k, { label: String(PAL.w) });
  const zl = ZA - STK.L / 2, yl = STK.y - STK.e / 2;
  c.dimH(zl, yl, ZA - STK.bands[1] - STK.bw / 2, STK.y - stkH(STK.bands[1]) / 2, STK.y - STK.c / 2 - 4 * k, { label: String(STK.L / 2 - STK.bands[1] - STK.bw / 2), smallSide: 'mid' });
  c.dimH(zl, yl, ZA - STK.bands[0] - STK.bw / 2, STK.y - stkH(STK.bands[0]) / 2, STK.y - STK.c / 2 - 8 * k, { label: String(STK.L / 2 - STK.bands[0] - STK.bw / 2) });
  c.text(ZA - STK.bands[0] + 40, STK.y - STK.c / 2 - 8 * k - 0.9 * k, T(c, 'BANDES SYM.', 'BANDS SYM.'), { size: 2.2, anchor: 'start' });
  c.tagAuto(4, ZA - 430, STK.y + 20, 'top');
  c.tagAuto(5, ZA + STK.bands[1], STK.y + 50, 'top');
  c.tagAuto(6, ZA, RY + 60, 'top');
  c.tagAuto(3, ZA - 70, yb + 10, 'bottom');
  c.tagAuto(8, COIL.z, rh(COIL.x, COIL.z) + 30, 'bottom');
  c.zoneTag('P2', ZA - 430, STK.y + 20, 'top');
  c.zoneTag('P3', ZA + STK.bands[1], STK.y + 50, 'top');
  c.zoneTag('P4', ZA, RY + 60, 'top');
  c.zoneTag('P1', ZA - 20, 1000, 'bottom');
  c.zoneTag('P7', 180, 70, 'bottom');
}

// ---------- vue de dessus : l'avant en bas ----------
function top(c) {
  const k = c.k;
  rockTop(c);
  cord3(c, CAB3, 'top', CAB, { end: true, filter: (p) => p.ym < 420 });
  tufts(c, 'top');
  for (const sg of [-1, 1]) {
    const L = [], R = [];
    for (let s = S_THROAT; s <= LA; s += 18) { const x = axis(s, sg).x; L.push({ x, y: -(ZA - ta(s) / 2) }); R.push({ x, y: -(ZA + ta(s) / 2) }); }
    c.path(G.crD([...L, { x: sg * (SPAN / 2 + PAL.r), y: -ZA }, ...R.reverse()], true, 0.2), 'iron');
    const xb = axis(LA / 2, sg).x, xt = sg * (SPAN / 2 + PAL.r);
    const tri = [{ x: xb, y: -ZA + PAL.w / 2 }, { x: xb + sg * 30, y: -ZA + PAL.w / 2 - 8 }, { x: xt - sg * 22, y: -ZA + 12 }, { x: xt, y: -ZA }, { x: xt - sg * 22, y: -ZA - 12 }, { x: xb + sg * 30, y: -ZA - PAL.w / 2 + 8 }, { x: xb, y: -ZA - PAL.w / 2 }];
    c.path(G.crD(tri, true, 0.2), 'iron');
    c.line(xb, -ZA + PAL.w / 2, xb, -ZA - PAL.w / 2, 'detail');
    c.poly([{ x: xb + sg * 20, y: -ZA }, { x: xt - sg * 30, y: -ZA }], 'fine', {}, false);
  }
  barnacles(c, 'top', (b) => Math.abs(b.n.x) > 0.5 || b.n.y > 0.3);
  cord3(c, CAB3, 'top', CAB, { filter: (p) => p.ym >= 420 && p.ym < 1540 });
  const L = STK.L / 2, sl = [], sr = [];
  for (let t = -1; t <= 1.0001; t += 0.1) { const z = ZA + t * L; sl.push({ x: -stkH(t * L) / 2, y: -z }); sr.push({ x: stkH(t * L) / 2, y: -z }); }
  const sd = G.crD([...sl, ...sr.reverse()], true, 0.15);
  c.path(sd, 'woodDark');
  c.line(0, -(ZA - L + 6), 0, -(ZA + L - 6), 'detail');
  for (const b of STK.bands) for (const sg of [-1, 1]) {
    const z0 = ZA + sg * b - STK.bw / 2, w = stkH(b) + 2 * STK.bt;
    c.rect(-w / 2, -(z0 + STK.bw), w, STK.bw, 'band', {}, 3);
  }
  c.clip(sd, () => { for (let zz = -L + 50; zz < L - 30; zz += 62) for (const fx of [-0.25, 0.25]) { if (STK.bands.some((b) => Math.abs(Math.abs(zz) - b) < STK.bw / 2 + 14)) continue; c.circle(fx * stkH(zz), -(ZA + zz), 7, 'nail'); } });
  c.rect(-EYE.l / 2, -ZA - EYE.d / 2, EYE.l, EYE.d, 'iron', {}, 14);
  const w = RING.d + 2 * RING.p;
  c.rect(-RO, -ZA - w / 2, 2 * RO, w, 'rope', {}, w / 2);
  for (let x = -RO + 10; x < RO - 6; x += 15) c.line(x, -ZA - w / 2, x + 8, -ZA + w / 2, 'fine');
  cord3(c, CAB3, 'top', CAB, { filter: (p) => p.ym >= 1540 });
  cord3(c, END3, 'top', CAB, { end: true });
  seizings(c, 'top');
  c.line(RX[0] - 40, -ZA, RX[1] + 40, -ZA, 'axis');
  c.line(0, -(ZA - L) + 40, 0, -(ZA + L) - 40, 'axis');

  c.dimH(-SPAN / 2, -ZA, SPAN / 2, -ZA, -RZ[0] + 4 * k, { label: String(SPAN) });
  c.dimV(RX[1], -RZ[1], RX[1], -RZ[0], RX[1] + 7 * k, { label: String(Math.round(RZ[1] - RZ[0])) });
  c.dimV(0, -(ZA + L), 0, -(ZA - L), RX[1] + 14 * k, { label: String(STK.L) });
  c.dimV(RX[1], -ZA, RX[1], -RZ[0], RX[1] + 2.5 * k, { label: String(Math.round(ZA - RZ[0])), smallSide: 'mid' });
  c.dimDia(COIL.x, -COIL.z, COIL.r0 + CAB / 2, -40, `Ø ${2 * COIL.r0 + CAB}`, { len: 6 });
}

// ---------- détails ----------
// A : organeau, emboudinure et étalingure, de face. Origine au centre de l'organeau.
function ringDetail(c) {
  const k = c.k;
  const sh = (p) => ({ x: p.x, y: p.y - RY });
  ringFront(c, 0, 0);
  const cx = -RC, R1 = RING.d / 2, R2 = R1 + RING.p;
  c.circle(cx, 0, R2, 'rope');
  c.circle(cx, 0, R1, 'iron');
  X.hatch(c, G.crD(G.blob(cx, 0, R1, R1, 32, 0, 1), true), [cx - R1, -R1, cx + R1, R1], 45, 1.2 * k);
  eyeHead(c, -RY);
  c.breakLine({ x: -WS[1] / 2 - 4, y: YT - 130 - RY }, { x: WS[1] / 2 + 4, y: YT - 130 - RY });
  const cab = CAB3.slice(0, 70).filter((p) => p.y > 1430);
  cord(c, cab.map(sh), CAB, {});
  cord(c, END3.map(sh), CAB, { end: true });
  for (const [a3, b3] of SEIZE) {
    const A = sh(a3), B = sh(b3), u = G.norm(G.sub(B, A)), n = G.perp(u), e = CAB / 2 + 5, w = 40;
    const a = G.add(A, G.mul(u, -e)), b = G.add(B, G.mul(u, e));
    c.poly([G.add(a, G.mul(n, w / 2)), G.add(b, G.mul(n, w / 2)), G.add(b, G.mul(n, -w / 2)), G.add(a, G.mul(n, -w / 2))], 'seize');
    for (let t = -w / 2 + 10; t < w / 2 - 4; t += 10) { const p = G.add(a, G.mul(n, t)), q = G.add(b, G.mul(n, t)); c.line(p.x, p.y, q.x, q.y, 'fine'); }
  }
  c.dimH(-RING.D / 2, 0, RING.D / 2, 0, RO + 7 * k, { label: `Ø ${RING.D}` });
  c.dimV(cx - R2, -R1, cx - R2, R1, cx - R2 - 4 * k, { label: `Ø ${RING.d}`, smallSide: 'mid' });
  c.note(cx + R1 + 4, R1 + 6, -RO + 10, RO + 30, `${T(c, 'EMBOUDINURE', 'PUDDENING')} ${RING.p}`);
  c.note(-EYE.l / 2 + 10, EYE.y - RY, -RO - 20, EYE.y - RY - 40, `${T(c, 'ŒIL', 'EYE')} Ø ${EYE.hole}`);
  const s2 = sh(SEIZE[2][0]);
  const s1 = sh(SEIZE[1][1]);
  c.note(s1.x + 10, s1.y + CAB / 2 + 2, s1.x + 70, s1.y + 150, T(c, '3 AMARRAGES DE 40', '3 SEIZINGS, 40 WIDE'));
  void s2;
  const e = sh(END3[END3.length - 1]);
  c.note(e.x + 20, e.y + 30, e.x + 40, e.y + 110, `${T(c, 'CÂBLE', 'CABLE')} Ø ${CAB}`);
}
// B : patte vraie grandeur dans son plan, et profil d'épaisseur. Origine au bec.
function palmDetail(c) {
  const k = c.k;
  const H = Math.round(LA / 2), W = PAL.w;
  const tri = [{ x: -H, y: -W / 2 }, { x: -H + 12, y: -W / 2 + 2 }, { x: -PAL.r * 1.6, y: -PAL.r * 0.9 }, { x: 0, y: 0 }, { x: -PAL.r * 1.6, y: PAL.r * 0.9 }, { x: -H + 12, y: W / 2 - 2 }, { x: -H, y: W / 2 }];
  c.path(G.crD(tri, true, 0.2), 'iron');
  c.rect(-H - 130, -ta(LA / 2) / 2, 130, ta(LA / 2), 'iron');
  c.breakLine({ x: -H - 130, y: -ta(LA / 2) / 2 - 4 }, { x: -H - 130, y: ta(LA / 2) / 2 + 4 });
  c.line(-H - 110, 0, 20, 0, 'axis');
  const y0 = -W / 2 - 90;
  const prof = [{ x: -H, y: y0 }, { x: -H, y: y0 + PAL.t0 }, { x: -PAL.r, y: y0 + PAL.t1 }, { x: 4, y: y0 + PAL.t1 * 0.4 }, { x: -PAL.r * 0.4, y: y0 }];
  c.poly([{ x: -H - 70, y: y0 - 6 }, { x: -H - 70, y: y0 }, ...prof, { x: -PAL.r * 0.4, y: y0 - 6 }], 'iron');
  X.hatch(c, G.polyD(prof), [-H, y0, 4, y0 + PAL.t0], 45, 1.2 * k);
  c.dimH(-H, -W / 2, 0, 0, -W / 2 - 5 * k, { label: String(H) });
  c.dimV(-H, -W / 2, -H, W / 2, -H - 4 * k, { label: String(W) });
  c.dimV(-H, y0, -H, y0 + PAL.t0, -H - 4 * k, { label: String(PAL.t0), smallSide: 'mid' });
  c.note(-PAL.r * 0.6, PAL.r * 0.4, 30, 70, `${T(c, 'BEC', 'BILL')} R ${PAL.r}`);
  c.note(-H + 40, W / 2 - 6, -H + 90, W / 2 + 40, T(c, 'BASE À MI-BRAS', 'BASE AT MID-ARM'));
  c.note(-H / 2, y0 + PAL.t0 * 0.5, 30, y0 + 40, T(c, `ÉP. ${PAL.t0} À ${PAL.t1}`, `TH. ${PAL.t0} TO ${PAL.t1}`));
}

const Z = (id, mats, day, uv, fr, en, ref, uvNote, tech, finish, extra = {}) => ({ id, mats, day, uv, name: { fr, en }, ref, uvNote, tech, finish, ...extra });

module.exports = {
  id: '07', key: 'ancre', size: 'M',
  name: { fr: 'Ancre et câble', en: 'Anchor and cable' },
  intro: {
    fr: "Ancre de type amirauté des années 1700-1750, debout, le diamant planté dans un rocher bas. Verge de 1,5 m, bras à 60° de la verge, pattes en triangle posées sur les bras, jas de chêne cerclé de fer, organeau garni de cordage. Le câble de chanvre frappé sur l'organeau descend en courbe, s'appuie sur un bec et se love sur le rocher : à cette époque, aucune ancre ne tient par une chaîne.",
    en: 'An Admiralty-type anchor of 1700-1750, standing, its crown planted in a low rock. 1.5 m shank, arms at 60° to the shank, triangular flukes laid on the arms, iron-banded oak stock, rope-wrapped ring. The hemp cable bent to the ring curves down, rests on a bill and coils on the rock: no anchor of that time hung from a chain.',
  },
  overall: { L: Math.round(RX[1] - RX[0]), W: STK.L, H: HT },
  details: [
    { n: 1, fr: `Verge ${SH}, section carrée ${WS[0]} à ${WS[1]}, pans abattus`, en: `Shank ${SH}, square section ${WS[0]} to ${WS[1]}, chamfered` },
    { n: 2, fr: `Bras à 60° de la verge, pointes à 30°, envergure ${SPAN}, diamant enfoui de ${Math.round(RHMAX - YC)}`, en: `Arms at 60° to the shank, points at 30°, span ${SPAN}, crown buried ${Math.round(RHMAX - YC)}` },
    { n: 3, fr: `Pattes en triangle isocèle sur la face haute des bras, base à mi-bras, bec R ${PAL.r} (détail B)`, en: `Isosceles flukes on the upper face of the arms, base at mid-arm, R ${PAL.r} bill (detail B)` },
    { n: 4, fr: `Jas de chêne ${STK.L}, 2 pièces boulonnées, section ${STK.c} au centre, ${STK.e} aux bouts`, en: `Oak stock ${STK.L}, 2 bolted halves, section ${STK.c} at centre, ${STK.e} at the ends` },
    { n: 5, fr: `4 bandes de fer ${STK.bw} × ${STK.bt}, 4 boulons à tête carrée, clous à tête large contre le taret`, en: `4 iron bands ${STK.bw} × ${STK.bt}, 4 square-head bolts, broad-head nails against shipworm` },
    { n: 6, fr: `Organeau Ø ${RING.D}, rond de ${RING.d}, emboudinure de cordage (détail A)`, en: `Ring Ø ${RING.D}, ${RING.d} round bar, rope puddening (detail A)` },
    { n: 7, fr: `Câble de chanvre 3 torons Ø ${CAB}, étalingure à 3 amarrages, appui sur le bec droit`, en: `Three-strand hemp cable Ø ${CAB}, clinch with 3 seizings, resting on the right bill` },
    { n: 8, fr: `Glène serrée de 1,5 tour, Ø ${2 * COIL.r0 + CAB}, sur le pan avant du rocher, bout surlié`, en: `Tight 1.5-turn coil, Ø ${2 * COIL.r0 + CAB}, on the front face of the rock, whipped end` },
    { n: 9, fr: 'Bernacles et touffes d’algues autour du diamant et des bras', en: 'Barnacles and weed tufts around the crown and arms' },
    { n: 10, fr: `Rocher bas ${Math.round(RX[1] - RX[0])} × ${Math.round(RZ[1] - RZ[0])} × ${Math.round(RHMAX)}, pans, strates, arêtes arrondies`, en: `Low rock ${Math.round(RX[1] - RX[0])} × ${Math.round(RZ[1] - RZ[0])} × ${Math.round(RHMAX)}, faces, strata, rounded edges` },
    { n: 11, fr: 'Âme acier cachée : tube 60 × 60 × 4 dans la verge, 50 × 50 × 4 dans les bras et le jas, platine au sol', en: 'Hidden steel core: 60 × 60 × 4 tube in the shank, 50 × 50 × 4 in the arms and stock, floor plate' },
  ],
  data: [
    { k: { fr: 'Encombrement', en: 'Overall size' }, v: `${Math.round(RX[1] - RX[0])} × ${STK.L} × ${HT}` },
    { k: { fr: 'Éléments', en: 'Parts' }, v: { fr: 'Ancre d’un bloc, jas en 2 demi-jas démontables, rocher. Jas démonté, l’ancre passe une porte de 900 × 2000, bras inclinés', en: 'One-piece anchor, stock in 2 removable halves, rock. With the stock off, the anchor passes a 900 × 2000 door, arms tilted' } },
    { k: { fr: 'Poids visé', en: 'Target weight' }, v: { fr: '120 kg max (ancre 70, jas 20, rocher 30)', en: '120 kg max (anchor 70, stock 20, rock 30)' } },
    { k: { fr: 'Charge', en: 'Load' }, v: { fr: '150 kg sur un bras, 150 kg suspendus au jas', en: '150 kg on one arm, 150 kg hanging from the stock' } },
    { k: { fr: 'Fixation', en: 'Fixing' }, v: { fr: 'Platine acier 400 × 400 × 15 sous le rocher, 4 chevilles chimiques M12, vis cachées sous la glène', en: 'Steel plate 400 × 400 × 15 under the rock, 4 M12 chemical anchors, screws hidden under the coil' } },
    { k: { fr: 'Électricité', en: 'Electrics' }, v: { fr: 'Aucune', en: 'None' } },
    { k: { fr: 'Quantité', en: 'Quantity' }, v: '1' },
  ],
  notes: [
    { fr: 'Ancre de type amirauté 1700-1750 : bras à 60° de la verge, pattes posées sur la face haute des bras (vues par la tranche en face), jas de bois plus long que l’envergure. Une ancre à jas de fer ou à verge courte (après 1813) est refusée.', en: 'Admiralty-type anchor of 1700-1750: arms at 60° to the shank, flukes laid on the upper face of the arms (seen edge-on in front view), wooden stock longer than the span. An iron-stock or short-shank anchor (after 1813) is rejected.' },
    { fr: 'Pas de chaîne : la chaîne d’ancre n’entre dans la Royal Navy qu’à partir de 1808. Câble de chanvre à 3 torons commis à droite, torons à 45°.', en: 'No chain: chain cable enters the Royal Navy only from 1808. Three-strand right-hand-laid hemp cable, strands at 45°.' },
    { fr: 'Escalade attendue : âme acier continue de la platine aux bras et au jas. Entre câble, ancre et rocher, tout jeu est nul (collé) ou supérieur à 230 ; le vide de l’organeau est fermé par l’étalingure.', en: 'Climbing expected: continuous steel core from the plate to the arms and stock. Between cable, anchor and rock every gap is nil (bonded) or over 230; the ring opening is closed by the clinch.' },
    { fr: `Becs et arêtes arrondis R ${PAL.r} mini, sur le fer comme sur le rocher.`, en: `Bills and edges rounded R ${PAL.r} min, on the iron as on the rock.` },
  ],
  fab: { front: 'front', left: 'end', top: 'top', colFree: 60 },
  detailViews: {
    ring: { title: { fr: 'Organeau et étalingure', en: 'Ring and clinch' }, bbox: [-RO - 60, 1430 - RY - 25, 430, RO + 40], pad: { l: 22, r: 22, t: 9, b: 4 }, on: ['front', 150, RY - 50, 270], draw: ringDetail },
    palm: { title: { fr: 'Patte vraie grandeur', en: 'Fluke, true shape' }, bbox: [-Math.round(LA / 2) - 135, -PAL.w / 2 - 100, 40, PAL.w / 2 + 50], pad: { l: 8, r: 22, t: 8, b: 6 }, on: ['front', palP(LA * 0.75, 1).x, palP(LA * 0.75, 1).y - 20, 180], draw: palmDetail },
  },
  paint: {
    views: ['front', 'end'],
    zones: [
      Z('P1', ['iron', 'ringBar'], '#25282b', '#0a0b0d', 'Fer de l’ancre', 'Anchor iron', { fr: 'fer forgé, noir RAL 9005', en: 'wrought iron, black RAL 9005' }, { fr: 'ne fluoresce pas, silhouette noire', en: 'does not glow, black silhouette' }, { fr: 'rouille RAL 8023 brossée sur les arêtes et au diamant', en: 'RAL 8023 rust dry-brushed on edges and crown' }, { fr: 'satiné', en: 'satin' }),
      Z('P2', ['woodDark', 'woodEnd'], '#3a2c22', '#0b0907', 'Jas de chêne', 'Oak stock', { fr: 'chêne noirci, RAL 8022', en: 'blackened oak, RAL 8022' }, { fr: 'ne fluoresce pas', en: 'does not glow' }, { fr: 'glacis brun dans le fil, bois de bout plus clair', en: 'brown glaze in the grain, lighter end grain' }, { fr: 'mat', en: 'matt' }, { colors: { woodEnd: { day: '#6a4e36', uv: '#120d09' } } }),
      Z('P3', ['band', 'nail'], '#2f3236', '#0a0a0c', 'Bandes, boulons, clous', 'Bands, bolts, nails', { fr: 'fer, gris noir RAL 7021', en: 'iron, black grey RAL 7021' }, { fr: 'ne fluoresce pas', en: 'does not glow' }, { fr: 'rouille brossée autour des têtes', en: 'rust dry-brushed around the heads' }, { fr: 'satiné', en: 'satin' }),
      Z('P4', ['rope', 'seize'], '#a8875a', '#ff8a1f', 'Câble et emboudinure', 'Cable and puddening', { fr: 'chanvre goudronné clair', en: 'light tarred hemp' }, { fr: 'orange vif, le câble dessine la pièce', en: 'bright orange, the cable draws the piece' }, { fr: 'orange fluo UV sur sous-couche blanche, creux des torons au brun', en: 'fluorescent UV orange over white undercoat, brown in the strand grooves' }, { fr: 'mat, vernis Blacklight Clear', en: 'matt, Blacklight Clear varnish' }, { colors: { seize: { day: '#7d6342', uv: '#c9561a' } } }),
      Z('P5', ['weed'], '#3f5a2a', '#46ff5a', 'Algues', 'Weed', { fr: 'vert algue sombre', en: 'dark weed green' }, { fr: 'vert vif', en: 'bright green' }, { fr: 'vert fluo UV sur sous-couche blanche, pointes plus sombres', en: 'fluorescent UV green over white undercoat, darker tips' }, { fr: 'satiné, vernis Blacklight Clear', en: 'satin, Blacklight Clear varnish' }),
      Z('P6', ['barn'], '#bdb6a6', '#9dff6e', 'Bernacles', 'Barnacles', { fr: 'gris coquille, RAL 7044', en: 'shell grey, RAL 7044' }, { fr: 'vert clair', en: 'light green' }, { fr: 'vert fluo UV dilué au pinceau sec, cœurs noirs', en: 'diluted fluorescent UV green dry-brush, black centres' }, { fr: 'mat', en: 'matt' }),
      Z('P7', ['rock'], '#3b3f45', '#101218', 'Rocher', 'Rock', { fr: 'roche gris ardoise, RAL 7015', en: 'slate grey rock, RAL 7015' }, { fr: 'sombre, arêtes bleutées', en: 'dark, bluish edges' }, { fr: 'lavis noir dans les fissures, arêtes brossées bleu fluo UV', en: 'black wash in the cracks, edges dry-brushed fluorescent UV blue' }, { fr: 'mat', en: 'matt' }, { uvEdge: '#3f6dff' }),
    ],
  },
  views: {
    front: { title: { fr: 'Vue de face', en: 'Front view' }, bbox: [RX[0] - 20, 0, RX[1] + 30, HT], pad: { l: 26, r: 18, t: 16, b: 21 }, paintPad: { t: 15, b: 13 }, draw: front },
    end: { title: { fr: 'Vue de gauche', en: 'Left view' }, bbox: [ZA - STK.L / 2 - 10, 0, ZA + STK.L / 2 + 10, HT], pad: { l: 14, r: 12, t: 16, b: 21 }, paintPad: { l: 10, t: 15, b: 13 }, draw: end },
    top: { title: { fr: 'Vue de dessus', en: 'Top view' }, bbox: [RX[0] - 20, -(ZA + STK.L / 2) - 10, RX[1] + 30, -(ZA - STK.L / 2) + 10], pad: { l: 26, r: 22, t: 6, b: 16 }, draw: top },
  },
};
