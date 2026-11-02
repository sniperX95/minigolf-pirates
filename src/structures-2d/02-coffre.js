// 02 · Coffre au trésor ouvert (petite pièce, grandeur réelle).
// Coffre de marin du XVIIIe s. : 950 × 520 × 480, couvercle à pans (profil demi-octogone).
// Le coffre bombé des dessins animés n'est documenté nulle part : on ne le dessine pas.
// Repère : x le long du coffre, y vers le haut, z vers l'avant (dos du coffre en z = 0).
const G = require('../geo');
const X = require('../parts');
const K = require('../kit');

const L = 950, D = 520, H = 480, SK = 40, WALL = 20;
const OV = 15;                                    // débord du couvercle
const PIV = { z: -OV, y: H };                     // axe des charnières
const OPEN = 105;                                 // angle d'ouverture, couvercle fixé
const LID = [[0, 0], [0, 40], [80, 120], [470, 120], [550, 40], [550, 0]];            // section fermée, relative à l'axe
const LIN = [[20, 0], [20, 28], [88, 100], [462, 100], [530, 28], [530, 0]];         // intérieur (coque de 20)
const rot = ([u, v], a = OPEN) => { const t = G.deg(a); return { z: PIV.z + u * Math.cos(t) - v * Math.sin(t), y: PIV.y + u * Math.sin(t) + v * Math.cos(t) }; };
const LO = LID.map((p) => rot(p)), LI = LIN.map((p) => rot(p));
const HT = Math.round(Math.max(...LO.map((p) => p.y)));            // 1011
const ZB = Math.min(...LO.map((p) => p.z));                        // dos du couvercle ouvert
const BK = 45;                                                      // saillie des poignées de corde
// Façade à cadre et panneaux sculptés : montants de 60, montant central de 122 sous la serrure.
const RAIL = { b: SK + 45, t: H - 55 };                              // faces des traverses basse et haute
const PANELS = [[60, 222], [252, 414], [536, 698], [728, 890]];      // x0, x1 de chaque panneau
const MOTIFS = ['anchor', 'skull', 'compass', 'cutlass'];
const MOLD = 15;                                                      // saillie des moulures haute et basse

// ---------- vue de face ----------
function front(c) {
  const k = c.k;
  // couvercle ouvert, vu par l'intérieur
  c.rect(-OV, H, L + 2 * OV, HT - H, 'wood');
  c.rect(-OV + WALL, H, L + 2 * OV - 2 * WALL, LI[5].y - H, 'lining');
  const yP0 = LI[2].y, yP1 = LI[3].y;
  c.rect(-OV + WALL, yP0, L + 2 * OV - 2 * WALL, yP1 - yP0, 'lidFrame');
  lidPainting(c, -OV + WALL + 28, yP0 + 24, L + 2 * OV - 2 * WALL - 56, yP1 - yP0 - 48);
  for (const y of [LI[1].y, yP0, yP1, LI[4].y]) c.line(-OV + WALL, y, L + OV - WALL, y, 'detail');
  X.shade(c, K.rectD(-OV, H, L + 2 * OV, HT - H), [-OV, H, L + OV, HT], { side: 'right', frac: 0.25, dark: 0.22, hi: 0 });
  // trésor
  const mound = K.coinMound(c, [{ x: 25, y: 468 }, { x: 120, y: 556 }, { x: 300, y: 622 }, { x: 470, y: 648 }, { x: 640, y: 618 }, { x: 820, y: 560 }, { x: 925, y: 468 }], 380, { n: 170, r: 19, seed: 21 });
  K.ingot(c, 118, 500, 160, 48, 9);
  K.ingot(c, 205, 540, 150, 46, -6);
  K.chalice(c, 690, mound.yAt(690) - 60, 235, -12);
  K.gem(c, 335, mound.yAt(335) - 6, 62, 46, 'gemPink', 14);
  K.gem(c, 565, mound.yAt(565) - 4, 52, 40, 'gemCyan', -18);
  K.gem(c, 805, mound.yAt(805) - 10, 46, 36, 'gemGreen', 8);
  K.gem(c, 430, mound.yAt(430) - 18, 34, 28, 'gemGreen', -30);
  // caisse
  c.rect(0, SK, L, H - SK, 'wood');
  PANELS.forEach(([x0, x1], i) => carvedPanel(c, x0, x1, RAIL.b, RAIL.t, MOTIFS[i]));
  moulding(c, -MOLD, H - 32, L + 2 * MOLD, 32);
  moulding(c, -MOLD, SK, L + 2 * MOLD, 30);
  K.cornerPlate(c, 0, H, 115, 38, 1, -1);
  K.cornerPlate(c, L, H, 115, 38, -1, -1);
  K.cornerPlate(c, 0, SK, 115, 38, 1, 1);
  K.cornerPlate(c, L, SK, 115, 38, -1, 1);
  lockFront(c, L / 2, 0);
  // poignées de corde aux deux bouts, vues de face
  for (const sg of [-1, 1]) {
    const xe = sg < 0 ? 0 : L;
    c.rect(sg < 0 ? xe - 34 : xe, 338, 34, 66, 'woodDark');
    // la boucle de corde, vue par la tranche, pend sous les taquets
    X.rope(c, [{ x: xe + sg * 17, y: 360 }, { x: xe + sg * 21, y: 330 }, { x: xe + sg * 22, y: 312 }], 24);
  }
  // patins
  for (const x of [60, L - 130]) c.rect(x, 0, 70, SK, 'woodDark');
  // collier de perles jeté par-dessus le bord
  K.pearls(c, [{ x: 292, y: 610 }, { x: 300, y: 478 }, { x: 330, y: 400 }, { x: 392, y: 372 }, { x: 452, y: 402 }, { x: 472, y: 478 }, { x: 478, y: 620 }], 7.5);
  c.floor(-150, L + 150);

  c.dimH(0, SK, L, SK, -6 * k, { label: String(L) });
  c.dimH(-BK, 300, L + BK, 300, -11.5 * k, { label: String(L + 2 * BK) });
  c.dimV(L, 0, L, H, L + BK + 6 * k, { label: String(H) });
  c.dimV(L, 0, L + OV, HT, L + BK + 11.5 * k, { label: String(HT) });
  c.dimV(L, 0, L, SK, L + BK + 2 * k, { label: String(SK), smallSide: 'mid' });
  c.tagAuto(1, PANELS[2][0] + 30, RAIL.b + 40, 'bottom');
  c.tagAuto(2, L + MOLD - 6, SK + 15, 'bottom');
  c.tagAuto(3, L / 2, 400, 'bottom');
  c.tagAuto(4, 470, 640, 'top');
  c.tagAuto(5, 335, 600, 'top');
  c.tagAuto(6, 690, 760, 'top');
  c.tagAuto(7, 320, 470, 'bottom');
  c.tagAuto(8, 250, 780, 'top');
  c.tagAuto(9, -45, 300, 'bottom');
  c.zoneTag('P1', 560, 150, 'bottom');
  c.zoneTag('P2', L - 40, H - 40, 'bottom');
  c.zoneTag('P8', -45, 300, 'bottom');
  c.zoneTag('P5', 392, 375, 'bottom');
  c.zoneTag('P3', 470, 640, 'top');
  c.zoneTag('P4', 335, 600, 'top');
  c.zoneTag('P6', 250, 780, 'top');
  c.zoneTag('P7', 860, 960, 'top');
}

// Serrure à moraillon : platine, entrée de clé, crampillon, cadenas ouvert pendu au crampillon.
function lockFront(c, cx, y0, o = {}) {
  c.path(G.crD([{ x: cx - 55, y: y0 + 300 }, { x: cx + 55, y: y0 + 300 }, { x: cx + 55, y: y0 + 420 }, { x: cx + 30, y: y0 + 440 }, { x: cx, y: y0 + 444 }, { x: cx - 30, y: y0 + 440 }, { x: cx - 55, y: y0 + 420 }], true, 0.2), 'iron');
  X.skull(c, cx, y0 + 398, 62, { mat: 'iron' });
  c.path(G.crD([{ x: cx, y: y0 + 352 }, { x: cx + 9, y: y0 + 342 }, { x: cx + 4, y: y0 + 330 }, { x: cx + 7, y: y0 + 314 }, { x: cx - 7, y: y0 + 314 }, { x: cx - 4, y: y0 + 330 }, { x: cx - 9, y: y0 + 342 }], true, 0.4), 'black');
  for (const [dx, dy] of [[-42, 312], [42, 312], [-42, 416], [42, 416]]) c.circle(cx + dx, y0 + dy, 4, 'iron');
}

// Panneau sculpté : fond en creux de 12, moulure intérieure, motif en relief au centre.
function carvedPanel(c, x0, x1, y0, y1, motif) {
  c.rect(x0, y0, x1 - x0, y1 - y0, 'woodDark');
  const i = 14;
  c.poly([{ x: x0 + i, y: y0 + i }, { x: x1 - i, y: y0 + i }, { x: x1 - i, y: y1 - i }, { x: x0 + i, y: y1 - i }], 'detail');
  const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, w = x1 - x0 - 2 * i, h = y1 - y0 - 2 * i;
  MOTIF[motif](c, cx, cy, w, h);
}

// Moulure en saillie : un bandeau et son filet.
function moulding(c, x, y, w, h) {
  c.rect(x, y, w, h, 'wood');
  c.line(x, y + h * 0.55, x + w, y + h * 0.55, 'detail');
}

// Motifs des panneaux, en relief : l'usine les sculpte d'après R1, validés sur sa 3D.
const MOTIF = {
  anchor(c, cx, cy, w, h) { X.anchor(c, cx, cy - h * 0.36, h * 0.7, { mat: 'relief', span: 0.3, stock: 0.26 }); },
  skull(c, cx, cy, w, h) {
    for (const sg of [-1, 1]) {
      const a = { x: cx - w * 0.38, y: cy + sg * h * 0.3 }, b = { x: cx + w * 0.38, y: cy - sg * h * 0.3 };
      c.path(G.ribbon([a, b], () => w * 0.07, 12, { roundEnd: true }).d, 'relief');
      for (const p of [a, b]) for (const d of [-1, 1]) c.circle(p.x + d * w * 0.035, p.y + (p.y > cy ? 1 : -1) * w * 0.04, w * 0.05, 'relief');
    }
    X.skull(c, cx, cy + h * 0.06, w * 0.52, { mat: 'relief' });
  },
  compass(c, cx, cy, w, h) {
    const r = Math.min(w, h) * 0.44;
    c.circle(cx, cy, r * 0.78, 'reliefLow');
    const star = [];
    for (let k = 0; k < 16; k++) {
      const a = G.deg(90 - k * 22.5), rr = k % 4 === 0 ? r : k % 2 === 0 ? r * 0.62 : r * 0.17;
      star.push({ x: cx + Math.cos(a) * rr, y: cy + Math.sin(a) * rr });
    }
    c.poly(star, 'relief');
    for (let k = 0; k < 16; k += 2) {
      const a = G.deg(90 - k * 22.5), rr = k % 4 === 0 ? r : r * 0.62;
      c.line(cx, cy, cx + Math.cos(a) * rr, cy + Math.sin(a) * rr, 'detail');
    }
    c.circle(cx, cy, r * 0.07, 'relief');
  },
  cutlass(c, cx, cy, w, h) {
    for (const sg of [-1, 1]) {
      const hilt = { x: cx + sg * w * 0.32, y: cy - h * 0.34 };
      const blade = [hilt, { x: cx + sg * w * 0.05, y: cy - h * 0.02 }, { x: cx - sg * w * 0.2, y: cy + h * 0.26 }, { x: cx - sg * w * 0.36, y: cy + h * 0.42 }];
      c.path(G.ribbon(blade, (u) => w * (0.075 - u * 0.04), 30, { roundEnd: true }).d, 'relief');
      c.ellipse(hilt.x, hilt.y, w * 0.11, w * 0.045, 'relief', {}, sg * 35);
      c.path(G.ribbon([hilt, { x: hilt.x + sg * w * 0.07, y: hilt.y - h * 0.09 }], () => w * 0.045, 6).d, 'relief');
      c.circle(hilt.x + sg * w * 0.08, hilt.y - h * 0.105, w * 0.04, 'relief');
    }
  },
};

// Peinture de marine dans le couvercle : ciel, mer, trois-mâts sous voiles, filet doré.
function lidPainting(c, x, y, w, h) {
  c.rect(x, y, w, h, 'lidSky');
  const sea = [{ x, y }, { x, y: y + h * 0.34 }];
  for (let i = 0; i <= 12; i++) sea.push({ x: x + (w * i) / 12, y: y + h * 0.34 + Math.sin(i * 1.7) * h * 0.025 });
  sea.push({ x: x + w, y });
  c.poly(sea, 'lidSea');
  for (let i = 0; i < 5; i++) c.curve([{ x: x + w * (0.08 + i * 0.19), y: y + h * 0.2 }, { x: x + w * (0.12 + i * 0.19), y: y + h * 0.23 }, { x: x + w * (0.16 + i * 0.19), y: y + h * 0.2 }], 'fine');
  // navire de profil : coque, trois mâts, voiles carrées gonflées
  const sx = x + w * 0.5, sy = y + h * 0.3, s = h * 0.62;
  c.poly([{ x: sx - s * 0.62, y: sy + s * 0.12 }, { x: sx - s * 0.5, y: sy - s * 0.05 }, { x: sx + s * 0.42, y: sy - s * 0.05 }, { x: sx + s * 0.6, y: sy + s * 0.08 }, { x: sx + s * 0.66, y: sy + s * 0.16 }, { x: sx - s * 0.66, y: sy + s * 0.2 }], 'lidShip');
  for (const [mx, mh] of [[-0.32, 0.86], [0.02, 1.0], [0.34, 0.8]]) {
    c.line(sx + mx * s, sy + s * 0.12, sx + mx * s, sy + s * mh, 'detail');
    for (const [v, ww] of [[0.62, 0.15], [0.42, 0.18]]) {
      const yy = sy + s * v * mh, hw = s * ww;
      c.path(G.crD([{ x: sx + mx * s - hw, y: yy + s * 0.14 }, { x: sx + mx * s + hw, y: yy + s * 0.14 }, { x: sx + mx * s + hw * 1.1, y: yy }, { x: sx + mx * s - hw * 1.1, y: yy }], true, 0.3), 'lidShip');
    }
  }
  c.line(sx + s * 0.6, sy + s * 0.12, sx + s * 0.95, sy + s * 0.34, 'detail');
  c.rect(x - 10, y - 10, w + 20, h + 20, 'none', { fill: 'none', stroke: c.tech ? '#111' : '#1d1d24', 'stroke-width': c.k * 0.18 });
}

// ---------- vue de gauche : le bout du coffre, l'avant à droite ----------
function end(c) {
  const k = c.k;
  // couvercle ouvert, profil du bout
  const lo = LO.map((p) => ({ x: p.z, y: p.y }));
  c.poly(lo, 'wood');
  X.shade(c, G.polyD(lo), [ZB, H - 20, 0, HT], { side: 'left', frac: 0.4, dark: 0.25, hi: 0.1 });
  c.poly(LI.map((p) => ({ x: p.z, y: p.y })), 'hidden', {}, false);
  // trésor qui dépasse du bord
  const mound = K.coinMound(c, [{ x: 22, y: 470 }, { x: 110, y: 560 }, { x: 260, y: 640 }, { x: 400, y: 600 }, { x: 498, y: 470 }], 380, { n: 90, r: 19, seed: 5 });
  K.chalice(c, 300, mound.yAt(300) - 70, 235, 10);
  // bout de la caisse : deux planches, queues d'aronde aux angles
  c.rect(0, SK, D, H - SK, 'wood');
  carvedPanel(c, 60, D - 60, RAIL.b, 300, 'compass');
  moulding(c, -MOLD, H - 32, D + 2 * MOLD, 32);
  moulding(c, -MOLD, SK, D + 2 * MOLD, 30);
  for (const ze of [0, D]) {
    const sg = ze === 0 ? 1 : -1;
    for (let i = 0; i < 5; i++) {
      const y0 = SK + 10 + i * 88, y1 = y0 + 56;
      c.poly([{ x: ze, y: y0 + 8 }, { x: ze + sg * WALL, y: y0 }, { x: ze + sg * WALL, y: y1 }, { x: ze, y: y1 - 8 }], 'detail', {}, false);
    }
  }
  K.cornerPlate(c, 0, H, 115, 38, 1, -1);
  K.cornerPlate(c, D, H, 115, 38, -1, -1);
  K.cornerPlate(c, 0, SK, 115, 38, 1, 1);
  K.cornerPlate(c, D, SK, 115, 38, -1, 1);
  // poignée de corde entre deux taquets
  for (const z of [150, 370]) c.rect(z - 30, 338, 60, 66, 'woodDark');
  X.rope(c, [{ x: 150, y: 372 }, { x: 200, y: 318 }, { x: 260, y: 300 }, { x: 320, y: 318 }, { x: 370, y: 372 }], 24);
  // chaînette d'arrêt du couvercle
  X.chain(c, [{ x: 40, y: H - 10 }, { x: 10, y: 600 }, { x: -60, y: 700 }], 34, { w: 20 });
  // charnière
  c.circle(PIV.z, PIV.y, 16, 'iron');
  // patin, collier et cadenas vus par la tranche
  c.rect(-10, 0, D + 20, SK, 'woodDark');
  K.pearls(c, [{ x: D + 2, y: 600 }, { x: D + 8, y: 470 }, { x: D + 14, y: 380 }], 7.5);
  c.rect(D, 340, 6, 130, 'iron');
  c.path(G.crD([{ x: D + 6, y: 352 }, { x: D + 30, y: 350 }, { x: D + 34, y: 410 }, { x: D + 6, y: 418 }], true, 0.3), 'iron');
  c.floor(ZB - 120, D + 160);

  c.dimH(0, SK, D, SK, -6 * k, { label: String(D) });
  c.dimH(ZB, LO[3].y, D, 0, -11.5 * k, { label: String(Math.round(D - ZB)) });
  c.dimAng(PIV.z, PIV.y, 330, 0, OPEN, `${OPEN}°`);
  c.dimV(0, H, PIV.z, HT, ZB - 8 * k, { label: String(HT) });
  c.tagAuto(10, 160, 300, 'bottom');
  c.tagAuto(11, -40, 660, 'top');
  c.tagAuto(12, 60, 120, 'bottom');
}

// ---------- vue de dessus : l'avant en bas ----------
function top(c) {
  const k = c.k;
  // couvercle ouvert, derrière (v > 0)
  const v = (z) => -z;
  c.rect(-OV, v(-OV), L + 2 * OV, v(ZB) - v(-OV), 'wood');
  for (const p of [LO[5], LO[4], LO[3]]) c.line(-OV, v(p.z), L + OV, v(p.z), 'detail');
  c.rect(L / 2 - 20, v(LO[4].z) - 4, 40, 60, 'iron', {}, 6);
  // caisse : bords, intérieur plein de pièces
  c.rect(0, -D, L, D, 'wood');
  c.rect(WALL, -D + WALL, L - 2 * WALL, D - 2 * WALL, 'gold');
  const r = G.rng(31);
  c.clip(K.rectD(WALL, -D + WALL, L - 2 * WALL, D - 2 * WALL), () => {
    for (let i = 0; i < 260; i++) K.coin(c, WALL + r() * (L - 2 * WALL), -D + WALL + r() * (D - 2 * WALL), 19 * (0.85 + r() * 0.3), 0.75 + r() * 0.25, r() * 180);
    K.ingot(c, 120, -300, 160, 70, 80);
    K.gem(c, 335, -250, 62, 46, 'gemPink', 30);
    K.gem(c, 565, -230, 52, 40, 'gemCyan', -10);
    K.gem(c, 805, -280, 46, 36, 'gemGreen', 60);
  });
  c.circle(690, -260, 0.31 * 235, 'gold');
  c.circle(690, -260, 0.26 * 235, 'black');
  c.poly([{ x: -MOLD, y: -D - MOLD }, { x: L + MOLD, y: -D - MOLD }, { x: L + MOLD, y: MOLD }, { x: -MOLD, y: MOLD }], 'detail');
  // poignées vues de dessus
  for (const sg of [-1, 1]) {
    const xe = sg < 0 ? 0 : L;
    for (const z of [150, 370]) c.rect(sg < 0 ? xe - 34 : xe, -z - 30, 34, 60, 'woodDark');
    X.rope(c, [{ x: xe + sg * 17, y: -150 }, { x: xe + sg * 21, y: -260 }, { x: xe + sg * 17, y: -370 }], 24);
  }
  c.rect(L / 2 - 55, -D - 6, 110, 6, 'iron');
  K.pearls(c, [{ x: 292, y: -D + 10 }, { x: 330, y: -D - 10 }, { x: 392, y: -D - 14 }, { x: 452, y: -D - 10 }, { x: 478, y: -D + 10 }], 7.5);

  c.dimH(0, -D, L, -D, -D - 7 * k, { label: String(L) });
  c.dimH(-BK, -260, L + BK, -260, -D - 12 * k, { label: String(L + 2 * BK) });
  c.dimV(L, -D, L, 0, L + BK + 6 * k, { label: String(D) });
  c.dimV(L, -D, L + OV, v(ZB), L + BK + 11.5 * k, { label: String(Math.round(D - ZB)) });
  c.dimV(L + OV, v(-OV), L + OV, v(ZB), L + BK + 2 * k, { label: String(Math.round(-OV - ZB)) });
}

// Détail A : serrure, crampillon et cadenas, de face.
function lockDetail(c) {
  const k = c.k;
  lockFront(c, 0, 0);
  c.dimH(-55, 300, 55, 300, 284, { label: '110' });
  c.dimV(55, 300, 55, 444, 90, { label: '144' });
  c.note(0, 334, -95, 310, 'ENTRÉE DE CLÉ');
  c.note(-14, 412, -80, 440, 'RELIEF 6');
}

// Détail B : section du couvercle fermé, à pans, sur la caisse.
function lidDetail(c) {
  const k = c.k;
  const p = LID.map(([u, v]) => ({ x: PIV.z + u, y: v }));
  const q = LIN.map(([u, v]) => ({ x: PIV.z + u, y: v }));
  const shell = [...p, ...q.slice().reverse()];
  c.poly(shell, 'wood');
  X.hatch(c, G.polyD(shell), [PIV.z - 2, -2, PIV.z + 552, 122], 45, 1.4 * k);
  const box = [{ x: 0, y: -90 }, { x: 0, y: 0 }, { x: WALL, y: 0 }, { x: WALL, y: -90 }];
  const box2 = box.map((b) => ({ x: D - b.x, y: b.y }));
  for (const b of [box, box2]) { c.poly(b, 'wood'); X.hatch(c, G.polyD(b), [-2, -92, D + 2, 2], -45, 1.4 * k); }
  c.breakLine({ x: -4, y: -90 }, { x: WALL + 4, y: -90 });
  c.breakLine({ x: D - WALL - 4, y: -90 }, { x: D + 4, y: -90 });
  c.circle(PIV.z, 0, 14, 'iron');
  c.dimH(PIV.z, 120, PIV.z + 550, 120, 120 + 7 * k, { label: '550' });
  c.dimH(PIV.z + 80, 120, PIV.z + 470, 120, 120 + 3 * k, { label: '390' });
  c.dimV(PIV.z + 550, 0, PIV.z + 550, 120, PIV.z + 550 + 7 * k, { label: '120' });
  c.dimV(PIV.z + 550, 0, PIV.z + 550, 40, PIV.z + 550 + 3 * k, { label: '40' });
  c.dimH(D, 0, PIV.z + 550, 0, -90 - 5 * k, { label: String(OV), smallSide: 'mid' });
  c.note(PIV.z + 40, 80, PIV.z + 110, 190, 'PAN À 45°');
  c.note(PIV.z, 0, PIV.z + 110, -55, 'AXE DES CHARNIÈRES');
  c.note(PIV.z + 300, 110, 360, 55, 'COQUE 20');
}

const Z = (id, mats, day, uv, fr, en, ref, uvNote, tech, finish, extra = {}) => ({ id, mats, day, uv, name: { fr, en }, ref, uvNote, tech, finish, ...extra });

module.exports = {
  motifs: MOTIF, lockFront, PANELS, RAIL,
  id: '02', key: 'coffre', size: 'S',
  name: { fr: 'Coffre au trésor', en: 'Treasure chest' },
  intro: {
    fr: "Coffre de marin au gabarit d'époque, sculpté comme un coffre de capitaine : quatre panneaux en relief, entrée de serrure à tête de mort, vert-de-gris dans les creux. Couvercle à pans fixé ouvert, débordant de pièces, de lingots et de pierres, une marine peinte à l'intérieur. Sous la lumière noire, le trésor s'allume et le coffre s'efface autour.",
    en: 'A period sailor’s chest carved like a captain’s chest: four relief panels, a skull lock plate, verdigris in the recesses. Faceted lid fixed open, overflowing with coins, ingots and stones, a seascape painted inside. Under blacklight the treasure lights up and the chest fades away around it.',
  },
  overall: { L: L + 2 * BK, W: Math.round(D - ZB), H: HT },
  details: [
    { n: 1, fr: 'Caisse à cadre et panneaux : 4 panneaux sculptés en façade (ancre, tête de mort, rose des vents, sabres), relief 12', en: 'Frame-and-panel body: 4 carved front panels (anchor, skull, compass rose, cutlasses), 12 relief' },
    { n: 2, fr: 'Moulures haute et basse en saillie de 15, 4 équerres de coin en bronze', en: 'Top and base mouldings projecting 15, 4 bronze corner plates' },
    { n: 3, fr: 'Entrée de serrure à tête de mort en relief (détail A)', en: 'Lock plate with a skull in relief (detail A)' },
    { n: 4, fr: 'Tas de pièces Ø 38 en relief, crête à 650, moulé avec la caisse', en: 'Heap of Ø 38 coins in relief, crest at 650, moulded with the body' },
    { n: 5, fr: '4 pierres taillées et 2 lingots', en: '4 cut stones and 2 ingots' },
    { n: 6, fr: 'Coupe d’orfèvre H 235, plantée dans les pièces', en: 'Goldsmith’s cup H 235, set into the coins' },
    { n: 7, fr: 'Collier de perles Ø 15 jeté par-dessus le bord', en: 'Pearl necklace Ø 15 draped over the edge' },
    { n: 8, fr: 'Marine peinte dans le couvercle, filet doré', en: 'Seascape painted inside the lid, gold border' },
    { n: 9, fr: 'Poignées de corde Ø 24 entre deux taquets, aux deux bouts', en: 'Ø 24 rope handles between two cleats, both ends' },
    { n: 10, fr: 'Couvercle à pans, ouvert à 105° et fixé (détail B)', en: 'Faceted lid, open at 105° and fixed (detail B)' },
    { n: 11, fr: 'Chaînette d’arrêt, décorative', en: 'Lid stay chain, decorative' },
    { n: 12, fr: '2 patins 70 × 40 sous le fond', en: '2 skids 70 × 40 under the bottom' },
  ],
  data: [
    { k: { fr: 'Encombrement', en: 'Overall size' }, v: `${L + 2 * BK} × ${Math.round(D - ZB)} × ${HT}` },
    { k: { fr: 'Caisse seule', en: 'Body only' }, v: `${L} × ${D} × ${H}` },
    { k: { fr: 'Éléments', en: 'Parts' }, v: { fr: 'Un seul bloc : caisse, trésor et couvercle', en: 'One block: body, treasure and lid' } },
    { k: { fr: 'Poids visé', en: 'Target weight' }, v: { fr: '45 kg max', en: '45 kg max' } },
    { k: { fr: 'Charge', en: 'Load' }, v: { fr: 'Pas d’assise. Résiste à un enfant appuyé : 50 kg', en: 'Not a seat. Withstands a child leaning: 50 kg' } },
    { k: { fr: 'Fixation', en: 'Fixing' }, v: { fr: '4 vis dans le sol par les patins', en: '4 floor screws through the skids' } },
    { k: { fr: 'Électricité', en: 'Electrics' }, v: { fr: 'Option : ruban LED UV 24 V sous la lèvre du couvercle, vers le trésor', en: 'Option: 24 V UV LED strip under the lid lip, aimed at the treasure' } },
    { k: { fr: 'Quantité', en: 'Quantity' }, v: '1' },
  ],
  notes: [
    { fr: 'Proportions d’un coffre de marin du XVIIIe s. Couvercle à pans : un couvercle bombé est refusé.', en: '18th-century sailor’s chest proportions. Faceted lid: a domed lid is rejected.' },
    { fr: 'Le couvercle est fixé ouvert et ne peut pas se refermer : aucun point d’écrasement.', en: 'The lid is fixed open and cannot close: no crush point.' },
    { fr: 'Le trésor fait corps avec la caisse : aucune pièce détachable ni avalable.', en: 'The treasure is one with the body: no loose or swallowable part.' },
    { fr: 'Motifs des panneaux sculptés d’après la référence R1 de la feuille 1, dessinés en 3D par l’usine et validés avant le moule.', en: 'Carved panel motifs after reference R1 on sheet 1, modelled in 3D by the factory and approved before the mould.' },
  ],
  fab: { front: 'front', left: 'end', top: 'top', colFree: 70 },
  detailViews: {
    lock: { title: { fr: 'Serrure', en: 'Lock' }, bbox: [-180, 270, 110, 460], pad: { l: 6, r: 22, t: 8, b: 8 }, on: ['front', L / 2, 372, 90], draw: lockDetail },
    lid: { title: { fr: 'Section du couvercle fermé', en: 'Closed lid section' }, bbox: [-120, -95, 560, 210], pad: { l: 6, r: 12, t: 6, b: 12 }, draw: lidDetail },
  },
  paint: {
    views: ['front', 'end'],
    zones: [
      Z('P1', ['wood', 'woodDark', 'relief'], '#3b2c22', '#0c0a08', 'Caisse, couvercle et panneaux sculptés', 'Body, lid and carved panels', { fr: 'chêne sombre, base RAL 8022', en: 'dark oak, base RAL 8022' }, { fr: 'le bois reste sombre, les reliefs brossés luisent en vert pâle', en: 'the wood stays dark, the dry-brushed reliefs glow pale green' }, { fr: 'vert-de-gris RAL 6033 dans les creux, or frotté sur les reliefs des panneaux, brossage à sec vert fluo UV', en: 'RAL 6033 verdigris in the recesses, gold rubbed on the panel reliefs, fluorescent green dry-brush' }, { fr: 'satiné', en: 'satin' }),
      Z('P2', ['iron'], '#6f5d3a', '#10100c', 'Équerres et serrure', 'Corner plates and lock', { fr: 'bronze vieilli', en: 'aged bronze' }, { fr: 'ne fluoresce pas, sauf les orbites peintes', en: 'does not glow, except the painted eye sockets' }, { fr: 'vert-de-gris dans les creux, arêtes frottées or, orbites de la tête de mort en vert fluo', en: 'verdigris in the recesses, edges rubbed gold, skull eye sockets in fluorescent green' }, { fr: 'satiné', en: 'satin' }),
      Z('P3', ['gold'], '#caa23a', '#f0ff3a', 'Or : pièces, lingots, coupe', 'Gold: coins, ingots, cup', { fr: 'or riche métallisé', en: 'rich metallic gold' }, { fr: 'jaune très vif, cœur de la pièce', en: 'very bright yellow, the heart of the piece' }, { fr: 'glacis jaune fluo UV transparent, tranches rehaussées or clair', en: 'transparent fluorescent yellow glaze, edges picked out in light gold' }, { fr: 'brillant', en: 'gloss' }),
      Z('P4', ['gemPink', 'gemCyan', 'gemGreen'], '#c2357a', '#ff3fb4', 'Pierres', 'Stones', { fr: 'rubis, turquoise, émeraude', en: 'ruby, turquoise, emerald' }, { fr: 'rose, turquoise et vert vifs', en: 'bright pink, turquoise and green' }, { fr: 'fluo UV pur sur sous-couche blanche', en: 'pure fluorescent UV over a white undercoat' }, { fr: 'vernis brillant', en: 'gloss varnish' }, { colors: { gemPink: { day: '#c2357a', uv: '#ff3fb4' }, gemCyan: { day: '#1f9fb0', uv: '#3ff2ff' }, gemGreen: { day: '#2e8f4e', uv: '#4dff6a' } } }),
      Z('P5', ['pearl'], '#ece6da', '#e8f3ff', 'Perles', 'Pearls', { fr: 'blanc nacré', en: 'pearl white' }, { fr: 'blanc lumineux', en: 'bright white' }, { fr: 'blanc fluo UV, reflet nacré au pinceau', en: 'fluorescent UV white, pearly sheen by brush' }, { fr: 'satiné', en: 'satin' }),
      Z('P6', ['lidSky', 'lidSea', 'lidShip', 'lidFrame'], '#24486b', '#2a5cff', 'Marine du couvercle', 'Lid seascape', { fr: 'ciel et mer bleu nuit, navire blanc, filet or', en: 'night-blue sky and sea, white ship, gold border' }, { fr: 'mer bleue, navire blanc lumineux', en: 'blue sea, bright white ship' }, { fr: 'peinture à la main, bleus fluo UV dilués, navire en blanc fluo', en: 'hand painted, diluted fluorescent blues, ship in fluorescent white' }, { fr: 'mat, vernis Blacklight Clear', en: 'matt, Blacklight Clear varnish' }, { colors: { lidSky: { day: '#1b2647', uv: '#141f66' }, lidSea: { day: '#24486b', uv: '#2a5cff' }, lidShip: { day: '#e8e0cc', uv: '#eaf4ff' }, lidFrame: { day: '#caa23a', uv: '#f0ff3a' } } }),
      Z('P7', ['lining'], '#8e1f2a', '#ff2d4a', 'Doublure du couvercle', 'Lid lining', { fr: 'drap rouge', en: 'red cloth' }, { fr: 'rouge vif', en: 'bright red' }, { fr: 'rouge fluo UV, texture de drap au rouleau', en: 'fluorescent UV red, cloth texture by roller' }, { fr: 'mat', en: 'matt' }),
      Z('P8', ['rope'], '#b89a66', '#ffb24d', 'Corde des poignées', 'Rope handles', { fr: 'chanvre naturel', en: 'natural hemp' }, { fr: 'orange doux', en: 'soft orange' }, { fr: 'glacis orange fluo UV dilué sur les torons', en: 'diluted fluorescent orange glaze on the strands' }, { fr: 'mat', en: 'matt' }),
    ],
  },
  views: {
    front: { title: { fr: 'Vue de face', en: 'Front view' }, bbox: [-BK - 10, 0, L + BK + 10, HT], pad: { l: 12, r: 26, t: 13, b: 25 }, paintPad: { t: 15, b: 13 }, draw: front },
    end: { title: { fr: 'Vue de gauche', en: 'Left view' }, bbox: [ZB - 20, 0, D + 40, HT], pad: { l: 22, r: 10, t: 13, b: 25 }, paintPad: { l: 10, t: 15, b: 13 }, draw: end },
    top: { title: { fr: 'Vue de dessus', en: 'Top view' }, bbox: [-BK - 10, -D - 20, L + BK + 10, -ZB], pad: { l: 12, r: 26, t: 6, b: 24 }, draw: top },
  },
};
