// 08 · Barre à roue (pièce moyenne, grandeur réelle).
// Roue de gouvernail du début du XVIIIe s. : 8 rayons tournés en balustre, jante en 8 jantes
// assemblées, poignées qui dépassent de 200, moyeu à plaque de laiton, rayon royal en haut.
// La roue est sur l'axe d'un tambour porté par deux montants ; la drosse fait 5 tours sur le
// tambour et descend vers deux poulies au pied (Falconer 1780 : tour du milieu cloué, repère de barre droite).
// La roue tourne (freinée) ; tambour et drosse sont fixes.
// Repère : x dans le plan de la roue, y vers le haut, z vers l'avant (axe de la roue suivant z).
const G = require('../geo');
const X = require('../parts');

const T = (c, fr, en) => c.t({ fr, en });
const DECK = { w: 1300, d: 1000, h: 60, plank: 186 };
const AX = DECK.h + 1150;                       // axe de la roue, 1150 au-dessus du pont
const R = { out: 600, in: 530, t: 50, hand: 800, hub: 150, plate: 125 };
const HUB = { l: 180 };                         // longueur du moyeu suivant z
const POST = { w: 150, ch: 24, top: AX + 170 };
const DRUM = { r: 160, l: 700, rope: 30, turns: 5 };
const Z = { postB: [-DECK.d / 2, -DRUM.l / 2], postF: [DRUM.l / 2, DECK.d / 2] };
const COLLAR = { r: 92, l: 70 };                // collier fixe en bronze, sur la face avant du montant
const GAP = { hub: 5 };                         // jeu entre moyeu et collier
const ZW = Z.postF[1] + COLLAR.l + GAP.hub + HUB.l / 2;   // plan moyen de la roue
const DISC = { r: R.in, t: 8, z: ZW - R.t / 2 - 8 };      // disque de fond, polycarbonate clair
GAP.wheel = Math.round(DISC.z - DISC.t / 2 - Z.postF[1]); // jeu entre la roue et le montant
const ZFRONT = ZW + HUB.l / 2 + 16;             // nez de l'écrou de moyeu
const HT = AX + R.hand;
const ROPEX = DRUM.r + DRUM.rope / 2;           // la drosse quitte le tambour sur ses flancs
const BLOCK = { y: DECK.h, h: 150, w: 90, t: 70, z: [-85, 85] };
const KNEE = { l: 200, h: 300, t: 70 };
const SPOKES = [...Array(8)].map((_, i) => 90 + i * 45); // rayon royal à 90°

// Profil du rayon tourné : [rayon depuis l'axe, diamètre]. Balustre entre moyeu et jante, poignée au-delà.
const PROF = [
  [140, 60], [150, 62], [152, 68], [170, 68], [172, 50], [186, 50], [205, 60], [228, 72], [252, 66], [268, 56], [272, 64], [286, 64],
  [288, 46], [300, 48], [470, 42], [472, 54], [486, 54], [488, 44], [540, 44],
  [590, 44], [600, 58], [612, 58], [614, 42], [624, 42], [626, 52], [638, 52], [640, 44], [700, 54], [756, 46], [760, 52], [772, 52], [774, 48],
  [786, 50], [796, 36], [800, 0],
];
const dAt = (r) => { for (let i = 1; i < PROF.length; i++) if (PROF[i][0] >= r) { const [r0, d0] = PROF[i - 1], [r1, d1] = PROF[i]; return G.lerp(d0, d1, (r - r0) / ((r1 - r0) || 1)); } return 0; };

// ---------- cordage commis à droite ----------
function plen(p) { let L = 0; for (let i = 1; i < p.length; i++) L += G.dist(p[i], p[i - 1]); return L; }
function cord(c, pts, d, o = {}) {
  if (pts.length < 2 || plen(pts) < 1) return null;
  const n = Math.max(6, Math.round(plen(pts) / (d * 0.4)));
  const rb = G.ribbon(pts, () => d, n, { roundEnd: o.end === true });
  c.path(rb.d, o.mat || 'rope');
  const fr = rb.frames, tot = fr.total, p = 1.1 * d;
  for (let s = 0.5 * p; s < tot - p * 0.3; s += p) {
    const f = G.at(fr, s / tot);
    const A = G.add(G.add(f.p, G.mul(f.n, 0.47 * d)), G.mul(f.t, -0.4 * d));
    const B = G.add(G.add(f.p, G.mul(f.n, -0.47 * d)), G.mul(f.t, 0.4 * d));
    c.line(A.x, A.y, B.x, B.y, 'fine');
  }
  return rb;
}

// ---------- roue, vue de face ----------
function spokeShape(cx, cy, ang, r0, r1) {
  const u = { x: Math.cos(G.deg(ang)), y: Math.sin(G.deg(ang)) }, n = G.perp(u);
  const L = [], Rr = [];
  for (const [r, d] of PROF) { if (r < r0 || r > r1) continue; const p = { x: cx + u.x * r, y: cy + u.y * r }; L.push(G.add(p, G.mul(n, d / 2))); Rr.push(G.add(p, G.mul(n, -d / 2))); }
  return { pts: [...L, ...Rr.reverse()], u, n };
}
function spoke(c, cx, cy, ang, king) {
  const { pts, u, n } = spokeShape(cx, cy, ang, 140, R.hand);
  c.path(G.polyD(pts), 'wheel');
  // filets du tournage
  for (const r of [152, 170, 186, 272, 286, 472, 486, 600, 612, 626, 638, 760, 772]) {
    const d = dAt(r + 0.5) * 0.5, p = { x: cx + u.x * r, y: cy + u.y * r };
    c.line(p.x + n.x * d, p.y + n.y * d, p.x - n.x * d, p.y - n.y * d, 'fine');
  }
  if (king) {
    // tête de Turc sur la poignée du rayon royal
    const r0 = 672, r1 = 728;
    const q = (r, s) => ({ x: cx + u.x * r + n.x * s, y: cy + u.y * r + n.y * s });
    const w = 33;
    c.poly([q(r0, w), q(r1, w), q(r1, -w), q(r0, -w)], 'turk');
    for (let i = 0; i < 4; i++) {
      const a = G.lerp(r0, r1, i / 4), b = G.lerp(r0, r1, (i + 1) / 4);
      c.line(q(a, w).x, q(a, w).y, q(b, -w).x, q(b, -w).y, 'detail');
      c.line(q(a, -w).x, q(a, -w).y, q(b, w).x, q(b, w).y, 'detail');
    }
  }
}
function annulus(cx, cy, ro, ri) {
  return `${G.crD(G.blob(cx, cy, ro, ro, 72, 0, 1), true)}${G.crD(G.blob(cx, cy, ri, ri, 72, 0, 1).reverse(), true)}`;
}
function wheelFront(c, cx, cy) {
  c.onlyTech(() => c.circle(cx, cy, DISC.r - 4, 'hidden', { fill: 'none' }));
  SPOKES.forEach((a) => spoke(c, cx, cy, a, a === 90));
  const d = annulus(cx, cy, R.out, R.in);
  c.path(d, 'rim', { 'fill-rule': 'evenodd' });
  c.circle(cx, cy, (R.out + R.in) / 2, 'fine', { fill: 'none' });
  // 8 jantes : joints à mi-chemin entre les rayons, chevilles
  SPOKES.forEach((a) => {
    const t = G.deg(a + 22.5);
    c.line(cx + Math.cos(t) * R.in, cy + Math.sin(t) * R.in, cx + Math.cos(t) * R.out, cy + Math.sin(t) * R.out, 'detail');
    const t2 = G.deg(a);
    c.circle(cx + Math.cos(t2) * (R.out + R.in) / 2, cy + Math.sin(t2) * (R.out + R.in) / 2, 9, 'brass');
  });
  X.shade(c, d, [cx - R.out, cy - R.out, cx + R.out, cy + R.out], { side: 'right', frac: 0.25, dark: 0.18, hi: 0.08 });
  // moyeu, plaque de laiton, vis, écrou d'axe
  c.circle(cx, cy, R.hub, 'wheel');
  c.circle(cx, cy, R.hub - 10, 'fine', { fill: 'none' });
  c.circle(cx, cy, R.plate, 'brass');
  for (let i = 0; i < 8; i++) { const t = G.deg(22.5 + i * 45); c.circle(cx + Math.cos(t) * 104, cy + Math.sin(t) * 104, 8, 'brass'); }
  c.circle(cx, cy, 70, 'fine', { fill: 'none' });
  c.circle(cx, cy, 45, 'brass');
  c.circle(cx, cy, 28, 'brass');
}

// ---------- montants, tambour, drosse ----------
function deckFront(c) {
  c.rect(-DECK.w / 2, 0, DECK.w, DECK.h, 'deck');
  for (let i = 1; i < 7; i++) c.line(-DECK.w / 2 + i * DECK.plank, 0, -DECK.w / 2 + i * DECK.plank, DECK.h, 'pitch');
  const r = G.rng(3);
  for (let i = 0; i < 7; i++) { const x = -DECK.w / 2 + (i + 0.5) * DECK.plank; c.ellipse(x + (r() - 0.5) * 40, DECK.h / 2, 26 + r() * 20, 11, 'grain', { fill: 'none' }); }
}
function postFront(c) {
  const w = POST.w / 2, ch = POST.ch, y0 = DECK.h, y1 = POST.top;
  // courbes au pied, pleines (aucun vide), bois de la même pièce que le montant
  for (const sg of [-1, 1]) {
    const k = [{ x: sg * w, y: y0 }];
    for (let t = 0; t <= 90.01; t += 10) k.push({ x: sg * (w + KNEE.l - KNEE.l * Math.sin(G.deg(t)) * 0.92), y: y0 + KNEE.h - KNEE.h * Math.cos(G.deg(t)) * 0.94 });
    k.push({ x: sg * w, y: y0 + KNEE.h });
    c.path(G.polyD(k), 'post');
    c.circle(sg * (w + 52), y0 + 62, 11, 'iron');
  }
  const d = G.polyD([{ x: -w, y: y0 }, { x: w, y: y0 }, { x: w, y: y1 - 40 }, { x: w - 14, y: y1 - 20 }, { x: 0, y: y1 + 12 }, { x: -w + 14, y: y1 - 20 }, { x: -w, y: y1 - 40 }]);
  c.path(d, 'post');
  c.line(-w + ch, y0 + KNEE.h, -w + ch, y1 - 40, 'fine');
  c.line(w - ch, y0 + KNEE.h, w - ch, y1 - 40, 'fine');
  c.line(-w, y1 - 40, w, y1 - 40, 'detail');
  // chapeau de palier en fer, deux boulons
  c.rect(-w - 8, AX + 40, POST.w + 16, 46, 'iron', {}, 6);
  for (const sg of [-1, 1]) c.circle(sg * (w - 22), AX + 63, 9, 'iron');
  X.shade(c, d, [-w, y0, w, y1], { side: 'right', frac: 0.4, dark: 0.22, hi: 0.1 });
}
function blockFront(c, x) {
  const y = BLOCK.y;
  c.rect(x - 10, y, 20, 26, 'iron', {}, 6);
  c.path(G.crD([{ x: x - BLOCK.w / 2, y: y + 40 }, { x: x - BLOCK.w / 2 + 6, y: y + BLOCK.h - 30 }, { x, y: y + BLOCK.h }, { x: x + BLOCK.w / 2 - 6, y: y + BLOCK.h - 30 }, { x: x + BLOCK.w / 2, y: y + 40 }, { x, y: y + 24 }], true, 0.5), 'block');
  c.circle(x, y + 80, 12, 'iron');
}
function ropesFront(c) {
  // les deux bouts de la drosse quittent les flancs du tambour et descendent aux poulies
  for (const sg of [-1, 1]) cord(c, [{ x: sg * ROPEX, y: AX }, { x: sg * ROPEX, y: AX - 400 }, { x: sg * ROPEX, y: DECK.h + BLOCK.h - 10 }], DRUM.rope);
  for (const sg of [-1, 1]) blockFront(c, sg * ROPEX);
}

function front(c) {
  const k = c.k;
  deckFront(c);
  c.rect(-DRUM.r, AX - DRUM.r, 2 * DRUM.r, 2 * DRUM.r, 'drum', {}, 10);
  ropesFront(c);
  postFront(c);
  wheelFront(c, 0, AX);
  c.floor(-DECK.w / 2 - 240, DECK.w / 2 + 240);
  c.line(-R.hand - 60, AX, R.hand + 60, AX, 'axis');
  c.line(0, AX - R.hand - 60, 0, HT + 40, 'axis');

  c.dimH(-R.hand, AX, R.hand, AX, HT + 8 * k, { label: `Ø ${2 * R.hand}`, textAt: 0.3 });
  c.dimH(-R.out, AX, R.out, AX, HT + 3.5 * k, { label: `Ø ${2 * R.out}`, textAt: 0.32 });
  c.dimH(-DECK.w / 2, 0, DECK.w / 2, 0, -6 * k, { label: String(DECK.w) });
  c.dimV(DECK.w / 2, 0, R.hand, HT, R.hand + 9 * k, { label: String(HT) });
  c.dimV(DECK.w / 2, DECK.h, DECK.w / 2, AX, R.hand + 4.5 * k, { label: `${AX - DECK.h} ${T(c, 'AXE', 'AXIS')}` });
  c.dimV(-DECK.w / 2, 0, -DECK.w / 2, DECK.h, -DECK.w / 2 - 3 * k, { label: String(DECK.h), smallSide: 'mid' });
  c.dimDia(0, AX, R.hub, 205, `Ø ${2 * R.hub}`, { len: 30 });
  c.dimAng(0, AX, 380, 45, 90, '45°');
  c.dimH(-POST.w / 2, DECK.h + 560, POST.w / 2, DECK.h + 560, DECK.h + 520, { label: String(POST.w), smallSide: 'mid' });
  c.tagAuto(1, Math.cos(G.deg(135)) * 380, AX + Math.sin(G.deg(135)) * 380, 'top');
  c.tagAuto(2, Math.cos(G.deg(60)) * 565, AX + Math.sin(G.deg(60)) * 565, 'top');
  c.tagAuto(3, -Math.cos(G.deg(45)) * 700, AX + Math.sin(G.deg(45)) * 700, 'top');
  c.tagAuto(4, 0, AX + 700, 'top');
  c.tagAuto(5, 60, AX - 60, 'top');
  c.tagAuto(6, 0, DECK.h + 900 - 400, 'bottom');
  c.tagAuto(7, -ROPEX, 480, 'bottom');
  c.tagAuto(8, ROPEX, DECK.h + 80, 'bottom');
  c.tagAuto(9, POST.w / 2 + 120, DECK.h + 90, 'bottom');
  c.tagAuto(10, -480, 30, 'bottom');
  c.zoneTag('P1', Math.cos(G.deg(135)) * 380, AX + Math.sin(G.deg(135)) * 380, 'top');
  c.zoneTag('P2', Math.cos(G.deg(60)) * 565, AX + Math.sin(G.deg(60)) * 565, 'top');
  c.zoneTag('P3', 60, AX - 60, 'top');
  c.zoneTag('P4', 0, AX + 700, 'top');
  c.zoneTag('P5', -ROPEX, 480, 'bottom');
  c.zoneTag('P6', 0, DECK.h + 500, 'bottom');
  c.zoneTag('P7', -480, 30, 'bottom');
  c.zoneTag('P8', ROPEX, DECK.h + 80, 'bottom');
}

// ---------- vue de gauche : l'avant à droite ----------
function drumLeft(c) {
  const z0 = -DRUM.l / 2, z1 = DRUM.l / 2;
  c.rect(z0, AX - DRUM.r, DRUM.l, 2 * DRUM.r, 'drum');
  for (const z of [z0 + 30, z1 - 30]) c.rect(z - 14, AX - DRUM.r - 6, 28, 2 * DRUM.r + 12, 'iron', {}, 4);
  // 5 tours de drosse, jointifs, centrés ; le tour du milieu cloué
  const p = DRUM.rope + 4, n = DRUM.turns, za = -((n - 1) / 2) * p;
  c.clip(G.polyD([{ x: z0, y: AX - DRUM.r - 20 }, { x: z1, y: AX - DRUM.r - 20 }, { x: z1, y: AX + DRUM.r + 20 }, { x: z0, y: AX + DRUM.r + 20 }]), () => {
    for (let i = 0; i < n; i++) {
      const z = za + i * p;
      cord(c, [{ x: z - p / 2, y: AX - DRUM.r - DRUM.rope / 2 + 2 }, { x: z, y: AX }, { x: z + p / 2, y: AX + DRUM.r + DRUM.rope / 2 - 2 }], DRUM.rope);
    }
  });
  c.circle(0, AX + 20, 9, 'brass');
  return { za, p };
}
function postLeft(c, z0, z1) {
  const y0 = DECK.h, y1 = POST.top;
  const d = G.polyD([{ x: z0, y: y0 }, { x: z1, y: y0 }, { x: z1, y: y1 - 40 }, { x: z1 - 14, y: y1 - 20 }, { x: (z0 + z1) / 2, y: y1 + 12 }, { x: z0 + 14, y: y1 - 20 }, { x: z0, y: y1 - 40 }]);
  c.path(d, 'post');
  c.line(z0 + POST.ch, y0 + 40, z0 + POST.ch, y1 - 40, 'fine');
  c.line(z1 - POST.ch, y0 + 40, z1 - POST.ch, y1 - 40, 'fine');
  c.line(z0, y1 - 40, z1, y1 - 40, 'detail');
  c.rect(z0 - 8, AX + 40, z1 - z0 + 16, 46, 'iron', {}, 6);
  c.circle((z0 + z1) / 2, AX, 35, 'iron');
  X.shade(c, d, [z0, y0, z1, y1], { side: 'right', frac: 0.4, dark: 0.22, hi: 0.1 });
}
function wheelLeft(c) {
  const z0 = ZW - R.t / 2, z1 = ZW + R.t / 2;
  // rayons vus par la tranche (le haut et le bas montrent leur profil complet)
  for (const a of SPOKES) {
    const s = Math.sin(G.deg(a));
    if (Math.abs(s) < 0.2) continue;
    const L = [], Rr = [];
    for (const [r, d] of PROF) { const y = AX + s * r; L.push({ x: ZW - d / 2, y }); Rr.push({ x: ZW + d / 2, y }); }
    c.path(G.polyD([...L, ...Rr.reverse()]), 'wheel');
  }
  c.rect(z0, AX - R.out, R.t, 2 * R.out, 'rim', {}, 10);
  c.line(z0 + 6, AX - R.in, z1 - 6, AX - R.in, 'fine');
  c.line(z0 + 6, AX + R.in, z1 - 6, AX + R.in, 'fine');
  // poignée du rayon royal, tête de Turc
  c.rect(ZW - 33, AX + 672, 66, 56, 'turk', {}, 8);
  c.line(ZW - 33, AX + 686, ZW + 33, AX + 714, 'detail');
  c.line(ZW - 33, AX + 714, ZW + 33, AX + 686, 'detail');
  c.rect(ZW - HUB.l / 2, AX - R.hub, HUB.l, 2 * R.hub, 'wheel', {}, 16);
  c.line(ZW - R.t / 2, AX - R.hub + 8, ZW - R.t / 2, AX + R.hub - 8, 'fine');
  c.line(ZW + R.t / 2, AX - R.hub + 8, ZW + R.t / 2, AX + R.hub - 8, 'fine');
  c.rect(ZW + HUB.l / 2, AX - R.plate, 6, 2 * R.plate, 'brass');
  c.rect(ZW + HUB.l / 2 + 6, AX - 45, 10, 90, 'brass', {}, 4);
  c.onlyTech(() => c.line(DISC.z + DISC.t / 2, AX - DISC.r, DISC.z + DISC.t / 2, AX + DISC.r, 'hidden'));
}
function end(c) {
  const k = c.k;
  c.rect(-DECK.d / 2, 0, DECK.d, DECK.h, 'deck');
  c.line(-DECK.d / 2 + 640, 0, -DECK.d / 2 + 640, DECK.h, 'pitch');
  const { za, p } = drumLeft(c);
  // bouts de drosse et poulies au pied
  const zA = za - p / 2, zB = za + (DRUM.turns - 1) * p + p / 2;
  for (const z of [zA, zB]) {
    cord(c, [{ x: z, y: AX - 40 }, { x: z, y: AX - 500 }, { x: z, y: DECK.h + BLOCK.h - 10 }], DRUM.rope);
    c.rect(z - BLOCK.t / 2, DECK.h + 30, BLOCK.t, BLOCK.h - 40, 'block', {}, 22);
    c.rect(z - 10, DECK.h, 20, 30, 'iron', {}, 6);
  }
  postLeft(c, Z.postB[0], Z.postB[1]);
  postLeft(c, Z.postF[0], Z.postF[1]);
  // courbes de pied vues de face, collier de bronze, axe
  for (const [z0, z1] of [Z.postB, Z.postF]) c.rect(z0, DECK.h, z1 - z0, KNEE.h, 'post');
  c.rect(Z.postF[1], AX - COLLAR.r, COLLAR.l, 2 * COLLAR.r, 'brass', {}, 8);
  c.rect(Z.postF[1] + COLLAR.l, AX - 35, ZW - HUB.l / 2 - Z.postF[1] - COLLAR.l, 70, 'iron');
  wheelLeft(c);
  c.floor(-DECK.d / 2 - 200, ZFRONT + 200);
  c.line(-DECK.d / 2 - 60, AX, ZFRONT + 60, AX, 'axis');

  c.dimH(-DECK.d / 2, 0, DECK.d / 2, 0, -6 * k, { label: String(DECK.d) });
  c.dimH(-DECK.d / 2, 0, ZFRONT, AX, -11.5 * k, { label: String(Math.round(ZFRONT + DECK.d / 2)) });
  c.dimH(-DRUM.l / 2, AX + DRUM.r, DRUM.l / 2, AX + DRUM.r, AX + DRUM.r + 5 * k, { label: String(DRUM.l) });
  c.dimV(-DRUM.l / 2 + 60, AX - DRUM.r, -DRUM.l / 2 + 60, AX + DRUM.r, -DRUM.l / 2 + 60, { label: `Ø ${2 * DRUM.r}` });
  c.dimH(Z.postF[1], AX - R.out - 60, DISC.z - DISC.t / 2, AX - R.out - 60, AX - R.out - 3 * k, { label: String(GAP.wheel), smallSide: 'mid' });
  c.dimH(Z.postF[0], DECK.h + 900, Z.postF[1], DECK.h + 900, DECK.h + 900, { label: String(POST.w), smallSide: 'mid' });
  c.dimV(ZFRONT, AX - R.hub, ZFRONT, AX + R.hub, ZFRONT + 4 * k, { label: `Ø ${2 * R.hub}` });
  c.tagAuto(11, 0, AX + DRUM.r - 30, 'top');
  c.tagAuto(12, zB, AX - 300, 'bottom');
  c.tagAuto(13, ZW - 20, AX - R.out - 100, 'bottom');
  c.zoneTag('P7', -200, AX + 80, 'top');
  c.zoneTag('P5', zB, AX - 300, 'bottom');
  c.zoneTag('P1', ZW, AX + 380, 'top');
}

// ---------- vue de dessus : l'avant en bas ----------
function top(c) {
  const k = c.k;
  const v = (z) => -z;
  c.rect(-DECK.w / 2, v(DECK.d / 2), DECK.w, DECK.d, 'deck');
  for (let i = 1; i < 7; i++) c.line(-DECK.w / 2 + i * DECK.plank, v(DECK.d / 2), -DECK.w / 2 + i * DECK.plank, v(-DECK.d / 2), 'pitch');
  for (const [x, z] of [[-DECK.w / 2 + 2.5 * DECK.plank, 140], [-DECK.w / 2 + 5.5 * DECK.plank, -210]]) c.line(x - DECK.plank / 2, v(z), x + DECK.plank / 2, v(z), 'pitch');
  for (let i = 0; i < 7; i++) for (const z of [-420, 0, 420]) c.circle(-DECK.w / 2 + (i + 0.5) * DECK.plank, v(z), 8, 'iron');
  for (const [z0, z1] of [Z.postB, Z.postF]) {
    for (const sg of [-1, 1]) c.rect(sg > 0 ? POST.w / 2 : -POST.w / 2 - KNEE.l, v(z1), KNEE.l, z1 - z0, 'post');
    c.rect(-POST.w / 2, v(z1), POST.w, z1 - z0, 'post');
    c.rect(-POST.w / 2 + POST.ch, v(z1) + POST.ch, POST.w - 2 * POST.ch, z1 - z0 - 2 * POST.ch, 'fine', { fill: 'none' });
  }
  c.rect(-DRUM.r, v(DRUM.l / 2), 2 * DRUM.r, DRUM.l, 'drum');
  const p = DRUM.rope + 4, za = -((DRUM.turns - 1) / 2) * p;
  for (let i = 0; i < DRUM.turns; i++) cord(c, [{ x: -DRUM.r - 8, y: v(za + i * p - p / 2) }, { x: DRUM.r + 8, y: v(za + i * p + p / 2) }], DRUM.rope);
  for (const z of [za - p / 2, za + (DRUM.turns - 1) * p + p / 2]) for (const sg of [-1, 1]) {
    if ((z < 0) !== (sg < 0)) continue;
    c.rect(sg * ROPEX - BLOCK.w / 2, v(z) - BLOCK.t / 2, BLOCK.w, BLOCK.t, 'block', {}, 22);
  }
  c.rect(-COLLAR.r, v(Z.postF[1] + COLLAR.l), 2 * COLLAR.r, COLLAR.l, 'brass', {}, 8);
  // roue par la tranche
  c.rect(-R.hand + 20, v(ZW + 25), 2 * R.hand - 40, 50, 'wheel', {}, 25);
  c.rect(-R.out, v(ZW + R.t / 2), 2 * R.out, R.t, 'rim', {}, 8);
  c.rect(-R.hub, v(ZW + HUB.l / 2), 2 * R.hub, HUB.l, 'wheel', {}, 16);
  c.rect(-R.plate, v(ZW + HUB.l / 2 + 6), 2 * R.plate, 6, 'brass');
  c.rect(-45, v(ZFRONT), 90, 10, 'brass', {}, 4);
  c.circle(0, v(ZW), 26, 'wheel');
  c.onlyTech(() => c.line(-DISC.r, v(DISC.z), DISC.r, v(DISC.z), 'hidden'));
  c.line(0, v(-DECK.d / 2) + 60, 0, v(ZFRONT) - 60, 'axis');

  c.dimH(-DECK.w / 2, v(-DECK.d / 2), DECK.w / 2, v(-DECK.d / 2), v(-DECK.d / 2) + 6 * k, { label: String(DECK.w) });
  c.dimH(-R.hand, v(ZW), R.hand, v(ZW), v(ZFRONT) - 6 * k, { label: String(2 * R.hand) });
  c.dimV(DECK.w / 2, v(DECK.d / 2), DECK.w / 2, v(-DECK.d / 2), R.hand + 6 * k, { label: String(DECK.d) });
  c.dimV(R.hand, v(ZFRONT), DECK.w / 2, v(-DECK.d / 2), R.hand + 11 * k, { label: String(Math.round(ZFRONT + DECK.d / 2)) });
  c.dimV(-POST.w / 2, v(DRUM.l / 2), -POST.w / 2, v(-DRUM.l / 2), -DECK.w / 2 - 4 * k, { label: String(DRUM.l) });
}

// ---------- détails ----------
// Profil du rayon tourné et de sa poignée, rayon couché. Origine sur l'axe de la roue.
function spokeDetail(c) {
  const k = c.k;
  const L = [], Rr = [];
  for (const [r, d] of PROF) { L.push({ x: r, y: d / 2 }); Rr.push({ x: r, y: -d / 2 }); }
  const rim = G.polyD([{ x: R.in, y: -70 }, { x: R.out, y: -70 }, { x: R.out, y: 70 }, { x: R.in, y: 70 }]);
  c.path(rim, 'rim');
  c.breakLine({ x: R.in - 4, y: 70 }, { x: R.out + 4, y: 70 });
  c.breakLine({ x: R.in - 4, y: -70 }, { x: R.out + 4, y: -70 });
  c.path(G.polyD([...L, ...Rr.reverse()]), 'wheel');
  for (const r of [152, 170, 186, 272, 286, 472, 486, 600, 612, 626, 638, 760, 772]) c.line(r, dAt(r + 0.5) / 2, r, -dAt(r + 0.5) / 2, 'fine');
  c.breakLine({ x: 141, y: -36 }, { x: 141, y: 36 });
  c.line(140, 0, R.hand + 4, 0, 'axis');
  c.dimH(R.hub, -40, R.in, -40, -75, { label: String(R.in - R.hub) });
  c.dimH(R.in, -40, R.out, -40, -75, { label: String(R.out - R.in), smallSide: 'mid' });
  c.dimH(R.out, -40, R.hand, -40, -75, { label: String(R.hand - R.out) });
  c.dimV(228, -36, 228, 36, 228, { label: 'Ø 72', smallSide: 'mid' });
  c.dimV(400, -22, 400, 22, 400, { label: 'Ø 44', smallSide: 'mid' });
  c.dimV(700, -27, 700, 27, 700, { label: 'Ø 54', smallSide: 'mid' });
  c.note(255, 32, 300, 72, T(c, 'BALUSTRE', 'BALUSTER'));
  c.note(795, 12, 745, 72, 'R 25');
}
// B : coupe dans l'axe, moyeu, collier fixe, montant et frein. Origine sur l'axe, z vers la droite.
function axleDetail(c) {
  const k = c.k;
  const zp = Z.postF[1];
  const sec = (pts, mat, ang = 45) => { const d = G.polyD(pts); c.path(d, mat); X.hatch(c, d, [Math.min(...pts.map((p) => p.x)) - 2, Math.min(...pts.map((p) => p.y)) - 2, Math.max(...pts.map((p) => p.x)) + 2, Math.max(...pts.map((p) => p.y)) + 2], ang, 1.3 * k); };
  sec([{ x: zp - POST.w, y: -180 }, { x: zp, y: -180 }, { x: zp, y: 180 }, { x: zp - POST.w, y: 180 }], 'post', 45);
  c.breakLine({ x: zp - POST.w - 4, y: 180 }, { x: zp + 4, y: 180 });
  c.breakLine({ x: zp - POST.w - 4, y: -180 }, { x: zp + 4, y: -180 });
  sec([{ x: zp, y: -COLLAR.r }, { x: zp + COLLAR.l, y: -COLLAR.r }, { x: zp + COLLAR.l, y: -40 }, { x: zp, y: -40 }], 'brass', -45);
  sec([{ x: zp, y: 40 }, { x: zp + COLLAR.l, y: 40 }, { x: zp + COLLAR.l, y: COLLAR.r }, { x: zp, y: COLLAR.r }], 'brass', -45);
  const h0 = ZW - HUB.l / 2, h1 = ZW + HUB.l / 2;
  sec([{ x: h0, y: 40 }, { x: h1, y: 40 }, { x: h1, y: R.hub }, { x: h0, y: R.hub }], 'wheel', 45);
  sec([{ x: h0, y: -R.hub }, { x: h1, y: -R.hub }, { x: h1, y: -40 }, { x: h0, y: -40 }], 'wheel', 45);
  c.rect(zp - POST.w - 30, -35, h1 + 26 - (zp - POST.w - 30), 70, 'iron');
  c.rect(h1, -R.plate, 6, 2 * R.plate, 'brass');
  c.rect(h1 + 6, -45, 12, 90, 'brass', {}, 4);
  // garniture de frein à friction, ressort réglable
  c.rect(zp + COLLAR.l - 2, 46, 8, 40, 'black');
  c.rect(zp + COLLAR.l - 2, -86, 8, 40, 'black');
  c.rect(zp - 60, -26, 40, 52, 'iron', {}, 4);
  c.line(-1, 0, 0, 0, 'axis');
  c.line(zp - POST.w - 40, 0, h1 + 40, 0, 'axis');
  // rayons et disque de fond, en vue
  c.rect(ZW - R.t / 2, R.hub, R.t, 90, 'wheel');
  c.rect(ZW - R.t / 2, -R.hub - 90, R.t, 90, 'wheel');
  c.rect(DISC.z - DISC.t / 2, -R.hub - 90, DISC.t, 2 * R.hub + 180, 'disc');
  c.breakLine({ x: DISC.z - DISC.t / 2 - 4, y: R.hub + 90 }, { x: ZW + R.t / 2 + 4, y: R.hub + 90 });
  c.breakLine({ x: DISC.z - DISC.t / 2 - 4, y: -R.hub - 90 }, { x: ZW + R.t / 2 + 4, y: -R.hub - 90 });
  c.dimH(zp, R.hub + 60, DISC.z - DISC.t / 2, R.hub + 60, R.hub + 100, { label: String(Math.round(DISC.z - DISC.t / 2 - zp)) });
  c.dimH(zp + COLLAR.l, -R.hub - 20, h0, -R.hub - 20, -R.hub - 60, { label: String(GAP.hub), smallSide: 'mid' });
  c.dimH(h0, R.hub, h1, R.hub, R.hub + 40, { label: String(HUB.l) });
  c.dimV(h1 + 18, -35, h1 + 18, 35, h1 + 60, { label: 'Ø 70' });
  c.note(zp + COLLAR.l + 2, 66, ZFRONT + 20, 235, T(c, 'GARNITURE DE FREIN', 'BRAKE LINING'));
  c.note(zp - 40, -20, ZFRONT + 20, -235, T(c, 'RESSORT RÉGLABLE', 'ADJUSTABLE SPRING'));
  c.note(DISC.z, R.hub + 50, ZFRONT + 20, 150, T(c, 'DISQUE PC 8', 'PC DISC 8'));
  c.note(zp + COLLAR.l / 2, -COLLAR.r + 10, ZFRONT + 20, -150, T(c, 'COLLIER BRONZE FIXE', 'FIXED BRONZE COLLAR'));
}

const Zn = (id, mats, day, uv, fr, en, ref, uvNote, tech, finish, extra = {}) => ({ id, mats, day, uv, name: { fr, en }, ref, uvNote, tech, finish, ...extra });

module.exports = {
  id: '08', key: 'barre', size: 'M',
  name: { fr: 'Barre à roue', en: 'Ship’s wheel' },
  intro: {
    fr: "Roue de gouvernail du début du XVIIIe siècle, sur l'axe de son tambour porté par deux montants, plantée sur un fragment de pont. Huit rayons tournés en balustre, jante en huit jantes assemblées, moyeu à plaque de laiton, rayon royal marqué d'une tête de Turc. La drosse fait ses cinq tours sur le tambour et descend aux poulies. Les enfants tournent la roue : elle tourne pour de vrai, freinée.",
    en: 'An early 18th-century steering wheel on the axle of its barrel, carried by two stanchions on a deck fragment. Eight baluster-turned spokes, a rim of eight felloes, a brass-plated nave, the king spoke marked with a Turk’s head. The tiller rope takes its five turns on the barrel and leads down to the blocks. Children turn the wheel: it really turns, braked.',
  },
  overall: { L: 2 * R.hand, W: Math.round(ZFRONT + DECK.d / 2), H: HT },
  details: [
    { n: 1, fr: '8 rayons tournés en balustre, à 45°, bois dur', en: '8 baluster-turned hardwood spokes at 45°' },
    { n: 2, fr: `Jante Ø ${2 * R.out} en 8 jantes chevillées, section 70 × 50`, en: `Rim Ø ${2 * R.out} in 8 pegged felloes, section 70 × 50` },
    { n: 3, fr: `8 poignées tournées, saillie 200, Ø hors tout ${2 * R.hand} (détail A)`, en: `8 turned handles, 200 proud, overall Ø ${2 * R.hand} (detail A)` },
    { n: 4, fr: 'Rayon royal en haut, tête de Turc en cordage sur la poignée', en: 'King spoke at the top, rope Turk’s head on the handle' },
    { n: 5, fr: `Moyeu Ø ${2 * R.hub} × ${HUB.l}, plaque de laiton Ø ${2 * R.plate}, 8 vis, écrou d'axe`, en: `Nave Ø ${2 * R.hub} × ${HUB.l}, brass plate Ø ${2 * R.plate}, 8 screws, axle nut` },
    { n: 6, fr: `Montants ${POST.w} × ${POST.w}, chanfreins ${POST.ch}, courbes pleines au pied, chapeaux de palier en fer`, en: `Stanchions ${POST.w} × ${POST.w}, ${POST.ch} chamfers, solid knees at the foot, iron bearing caps` },
    { n: 7, fr: `Drosse Ø ${DRUM.rope}, 5 tours jointifs, tour du milieu cloué`, en: `Tiller rope Ø ${DRUM.rope}, 5 close turns, middle turn nailed` },
    { n: 8, fr: '2 poulies simples crochées au pont, drosse qui entre dans le pont par une bague de laiton', en: '2 single blocks hooked to the deck, rope entering the deck through a brass bush' },
    { n: 9, fr: `Courbes de pied ${KNEE.l} × ${KNEE.h}, pleines`, en: `Foot knees ${KNEE.l} × ${KNEE.h}, solid` },
    { n: 10, fr: `Plate-forme de pont ${DECK.w} × ${DECK.d} × ${DECK.h}, bordés de ${DECK.plank} calfatés`, en: `Deck platform ${DECK.w} × ${DECK.d} × ${DECK.h}, caulked ${DECK.plank} planks` },
    { n: 11, fr: `Tambour Ø ${2 * DRUM.r} × ${DRUM.l}, 2 bandes de fer, fixe`, en: `Barrel Ø ${2 * DRUM.r} × ${DRUM.l}, 2 iron bands, fixed` },
    { n: 12, fr: 'Axe acier Ø 70, collier de bronze fixe, frein à friction réglable (détail B)', en: 'Steel axle Ø 70, fixed bronze collar, adjustable friction brake (detail B)' },
    { n: 13, fr: `Disque de fond en polycarbonate clair Ø ${2 * DISC.r} × ${DISC.t}, au dos des rayons`, en: `Clear polycarbonate back disc Ø ${2 * DISC.r} × ${DISC.t}, behind the spokes` },
  ],
  data: [
    { k: { fr: 'Encombrement', en: 'Overall size' }, v: `${2 * R.hand} × ${Math.round(ZFRONT + DECK.d / 2)} × ${HT}` },
    { k: { fr: 'Éléments', en: 'Parts' }, v: { fr: `Roue (passe une porte de 900 × 2000 de chant), ensemble montants et tambour, plate-forme. La roue déborde le pont de ${Math.round(ZFRONT - DECK.d / 2)}`, en: `Wheel (passes a 900 × 2000 door on edge), stanchions and barrel unit, platform. The wheel overhangs the deck by ${Math.round(ZFRONT - DECK.d / 2)}` } },
    { k: { fr: 'Poids visé', en: 'Target weight' }, v: { fr: '150 kg max (roue 35, montants et tambour 60, plate-forme 55)', en: '150 kg max (wheel 35, stanchions and barrel 60, platform 55)' } },
    { k: { fr: 'Charge', en: 'Load' }, v: { fr: '100 kg suspendus à une poignée ; plate-forme 200 kg', en: '100 kg hanging from a handle; platform 200 kg' } },
    { k: { fr: 'Mouvement', en: 'Motion' }, v: { fr: 'Rotation libre sur 360°, frein à friction réglable, couple 10 à 20 N·m', en: 'Free 360° rotation, adjustable friction brake, 10 to 20 N·m' } },
    { k: { fr: 'Fixation', en: 'Fixing' }, v: { fr: 'Plate-forme : 6 chevilles M10 sous bouchons ; montants sur platines cachées sous le pont', en: 'Platform: 6 M10 anchors under plugs; stanchions on plates hidden under the deck' } },
    { k: { fr: 'Électricité', en: 'Electrics' }, v: { fr: 'Aucune', en: 'None' } },
    { k: { fr: 'Quantité', en: 'Quantity' }, v: '1' },
  ],
  notes: [
    { fr: 'Roue du début du XVIIIe s. : 8 rayons en balustre, jante en 8 jantes, rayon royal en haut à barre droite. Drosse de 5 tours sur le tambour, tour du milieu cloué : c’est le repère de barre droite.', en: 'Early 18th-century wheel: 8 baluster spokes, rim of 8 felloes, king spoke up with the helm amidships. Tiller rope of 5 turns on the barrel, middle turn nailed: the amidships mark.' },
    { fr: `La roue tourne, tambour et drosse sont fixes. Jeu de ${GAP.wheel} entre la roue et le montant, de ${GAP.hub} entre moyeu et collier : aucun interstice de 8 à 25.`, en: `The wheel turns, barrel and rope are fixed. ${GAP.wheel} gap between wheel and stanchion, ${GAP.hub} between nave and collar: no gap of 8 to 25.` },
    { fr: 'Le disque de fond en polycarbonate clair, non fluorescent, ferme les V de 45° entre rayons, où une tête ou un cou d’enfant pourrait se coincer pendant la rotation.', en: 'The clear, non-fluorescent polycarbonate back disc closes the 45° V between spokes, where a child’s head or neck could be caught while turning.' },
    { fr: 'Arêtes de la jante et des poignées arrondies R 5 mini, vernis sans éclat.', en: 'Rim and handle edges rounded R 5 min, non-splintering varnish.' },
  ],
  fab: { front: 'front', left: 'end', top: 'top' },
  detailViews: {
    axle: { title: { fr: 'Coupe sur l’axe et le frein', en: 'Section through axle and brake' }, bbox: [Z.postF[1] - POST.w - 30, -R.hub - 150, ZFRONT + 50, R.hub + 110], pad: { l: 4, r: 40, t: 6, b: 4 }, on: ['front', 0, AX, 190], draw: axleDetail },
    spoke: { title: { fr: 'Rayon tourné et poignée', en: 'Turned spoke and handle' }, bbox: [138, -95, 806, 95], pad: { l: 1.5, r: 3, t: 8, b: 4 }, on: ['front', 0, AX + 560, 280], draw: spokeDetail },
  },
  paint: {
    views: ['front', 'end'],
    zones: [
      Zn('P1', ['wheel'], '#6b2f1f', '#1a0b07', 'Rayons et moyeu', 'Spokes and nave', { fr: 'acajou verni, RAL 3009', en: 'varnished mahogany, RAL 3009' }, { fr: 'sombre, reflets orange sur les tournages', en: 'dark, orange glints on the turnings' }, { fr: 'teinte acajou, vernis au tampon, filets du tournage brossés orange fluo', en: 'mahogany stain, padded varnish, turning rings dry-brushed fluorescent orange' }, { fr: 'satiné', en: 'satin' }),
      Zn('P2', ['rim'], '#5a2618', '#160906', 'Jante', 'Rim', { fr: 'acajou verni, un ton plus foncé', en: 'varnished mahogany, one shade darker' }, { fr: 'arêtes orange', en: 'orange edges' }, { fr: 'arêtes brossées orange fluo UV', en: 'edges dry-brushed fluorescent UV orange' }, { fr: 'satiné', en: 'satin' }, { uvEdge: '#ff7a1a' }),
      Zn('P3', ['brass'], '#b48f3e', '#e4f53a', 'Laiton', 'Brass', { fr: 'laiton, or métallisé type RAL 1036', en: 'brass, metallic gold type RAL 1036' }, { fr: 'jaune vif, le cœur de la roue', en: 'bright yellow, the heart of the wheel' }, { fr: 'glacis jaune fluo UV transparent sur l’or', en: 'transparent fluorescent yellow glaze over the gold' }, { fr: 'brillant', en: 'gloss' }),
      Zn('P4', ['turk'], '#c9a86a', '#ffb02e', 'Tête de Turc', 'Turk’s head', { fr: 'cordage blanchi', en: 'bleached cord' }, { fr: 'orange clair', en: 'light orange' }, { fr: 'orange fluo UV sur sous-couche blanche', en: 'fluorescent UV orange over white undercoat' }, { fr: 'mat', en: 'matt' }),
      Zn('P5', ['rope'], '#a8875a', '#ff8a1f', 'Drosse', 'Tiller rope', { fr: 'chanvre goudronné clair', en: 'light tarred hemp' }, { fr: 'orange vif', en: 'bright orange' }, { fr: 'orange fluo UV, creux des torons au brun', en: 'fluorescent UV orange, brown in the strand grooves' }, { fr: 'mat', en: 'matt' }),
      Zn('P6', ['post', 'drum', 'block'], '#4a3626', '#0d0906', 'Montants, tambour, poulies', 'Stanchions, barrel, blocks', { fr: 'chêne brun, RAL 8017', en: 'brown oak, RAL 8017' }, { fr: 'ne fluoresce pas', en: 'does not glow' }, { fr: 'glacis brun dans le fil, arêtes usées', en: 'brown glaze in the grain, worn edges' }, { fr: 'mat', en: 'matt' }),
      Zn('P7', ['deck', 'pitch'], '#6e6558', '#100e0c', 'Pont', 'Deck', { fr: 'bordé gris vieilli RAL 7006, coutures au brai', en: 'weathered grey planks RAL 7006, pitch seams' }, { fr: 'ne fluoresce pas', en: 'does not glow' }, { fr: 'lavis gris clair dans le fil, brai noir brillant', en: 'light grey wash in the grain, glossy black pitch' }, { fr: 'mat', en: 'matt' }, { colors: { pitch: { day: '#111111', uv: '#000000' } } }),
      Zn('P8', ['iron'], '#2b2f32', '#0a0a0c', 'Ferrures', 'Ironwork', { fr: 'fer, gris noir RAL 7021', en: 'iron, black grey RAL 7021' }, { fr: 'ne fluoresce pas', en: 'does not glow' }, { fr: 'rouille brossée autour des boulons', en: 'rust dry-brushed around the bolts' }, { fr: 'satiné', en: 'satin' }),
    ],
  },
  views: {
    front: { title: { fr: 'Vue de face', en: 'Front view' }, bbox: [-R.hand - 20, 0, R.hand + 20, HT], pad: { l: 14, r: 22, t: 18, b: 21 }, paintPad: { t: 15, b: 13 }, draw: front },
    end: { title: { fr: 'Vue de gauche', en: 'Left view' }, bbox: [-DECK.d / 2 - 20, 0, ZFRONT + 40, HT], pad: { l: 8, r: 14, t: 18, b: 21 }, paintPad: { l: 10, t: 15, b: 13 }, draw: end },
    top: { title: { fr: 'Vue de dessus', en: 'Top view' }, bbox: [-R.hand - 20, -ZFRONT - 20, R.hand + 20, DECK.d / 2 + 20], pad: { l: 14, r: 26, t: 6, b: 14 }, draw: top },
  },
};
