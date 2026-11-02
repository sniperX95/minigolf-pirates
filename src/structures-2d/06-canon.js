// 06 · Canon sur affût qui « tire » (pièce moyenne, grandeur réelle).
// Fût de fer de 4 livres : calibre 81 (3,2 in), 1680 de long (5 ft 6 in), proportions d'Armstrong.
// Affût de marine à flasques et roues pleines, sur un fragment de pont qui cache les effets.
// D'après R1 (Shanghai Disneyland) : la culasse sort de la mer, couverte de balanes ; la bouche reste nette.
// Repère : x le long du fût (bouche vers +x), origine sur l'axe des tourillons ; y vers le haut ; z vers l'avant.
const G = require('../geo');
const X = require('../parts');
const K = require('../kit');

const CAL = 81, LB = 1680;
const X0 = -(3 / 7) * LB;                       // plate-bande de culasse
const DECK = { x0: -1000, x1: 1100, w: 1100, h: 150 };
const Y0 = 720;                                 // axe de l'âme
const YT = Y0 - CAL / 2;                        // axe des tourillons
const ST = K.cannonStations(LB, CAL);
const rAt = (x) => { for (let i = 1; i < ST.length; i++) if (x - X0 <= ST[i].x) return ST[i].r; return ST[ST.length - 1].r; };
const RT = rAt(0);
const TRUCK = { front: { x: 60, r: 150 }, rear: { x: -720, r: 130 }, t: 100 };
const AXLE = 120;
const CHEEK = { t: CAL, zi: RT + 6 };           // épaisseur ; face intérieure à zi de l'axe
const ZO = CHEEK.zi + CHEEK.t;                  // face extérieure
const ZT = ZO + 20 + TRUCK.t / 2;               // plan médian des roues
const XB = -900, XF = 180;                      // arrière et avant des flasques
const STEPS = [[XF, -80, YT + 50], [-80, -330, 650], [-330, -600, 570], [-600, XB, 490]];
const ybot = (x) => G.lerp(DECK.h + TRUCK.rear.r + AXLE / 2, DECK.h + TRUCK.front.r + AXLE / 2, (x - XB) / (XF - XB));
const CRUST = { x1: X0 + 0.62 * LB, seed: 7 };   // la croûte s'arrête après les tourillons
const STAR = { x: X0 + 0.74 * LB, s: 62 };
const XMUZ = X0 + LB;
const HT = Math.round(Y0 + 1.8 * CAL + 34);     // dessus de la croûte
const LED = 150;                                 // profondeur du diffuseur dans l'âme

// ---------- éléments ----------
function deckSide(c, x0, x1) {
  c.rect(x0, 0, x1 - x0, DECK.h, 'deck');
  c.line(x0, DECK.h - 50, x1, DECK.h - 50, 'detail');                      // bordé de pont de 50 sur un caisson
  for (const x of [x0 + 520, x0 + 1290, x0 + 1820]) if (x < x1) c.line(x, DECK.h - 50, x, DECK.h, 'pitch');
  c.rect(x0 + 60, 25, 420, 70, 'hidden');                                   // trappe d'accès, côté culasse
}

function cheekProfile() {
  const top = [];
  for (const [xa, xb, y] of STEPS) top.push({ x: xa, y }, { x: xb, y });
  return [{ x: XF, y: ybot(XF) }, ...top, { x: XB, y: ybot(XB) }];
}

function truck(c, x, r, y0 = DECK.h) {
  const cy = y0 + r;
  c.circle(x, cy, r, 'wood');
  c.circle(x, cy, r - 14, 'detail');
  for (const dy of [-0.38, 0.38]) c.line(x - Math.sqrt(1 - dy * dy) * (r - 14), cy + dy * (r - 14), x + Math.sqrt(1 - dy * dy) * (r - 14), cy + dy * (r - 14), 'detail');
  c.rect(x - AXLE / 2 + 20, cy - AXLE / 2 + 20, AXLE - 40, AXLE - 40, 'woodDark');  // bout d'essieu
  c.circle(x, cy, 16, 'ironFit');                                                     // esse
}

function capsquare(c) {
  const r0 = CAL / 2 + 4, r1 = r0 + 14;
  const arc = (r) => { const p = []; for (let a = 0; a <= 180; a += 10) p.push({ x: Math.cos(G.deg(a)) * r, y: YT + Math.sin(G.deg(a)) * r }); return p; };
  const o = arc(r1), i = arc(r0).reverse();
  c.poly([{ x: r1 + 50, y: YT }, ...o, { x: -r1 - 50, y: YT }, { x: -r1 - 50, y: YT + 14 }, ...i.map((p) => p), { x: r1 + 50, y: YT + 14 }].filter(Boolean), 'ironFit');
  for (const sg of [-1, 1]) c.circle(sg * (r1 + 30), YT + 7, 9, 'ironFit');
}

// Croûte de balanes et coquillages : bosses sur la silhouette et volcans semés sur le fût.
function crustSide(c) {
  const r = G.rng(CRUST.seed);
  const xs = [];
  for (let x = X0 - CAL * 0.7; x <= CRUST.x1; x += 22) xs.push(x);
  for (const sg of [1, -1]) {
    const edge = xs.map((x) => {
      const fade = Math.min(1, (CRUST.x1 - x) / 260);
      const rr = x < X0 ? Math.sqrt(Math.max(0, 1 - ((X0 - x) / (CAL * 0.92)) ** 2)) * 1.6 * CAL : rAt(x);
      return { x, y: Y0 + sg * (rr + fade * (12 + r() * 22)) };
    });
    const base = xs.slice().reverse().map((x) => ({ x, y: Y0 + sg * (x < X0 ? 0 : rAt(x) * 0.55) }));
    c.path(G.crD([...edge, ...base], true, 0.6), 'barnacle');
  }
  for (let n = 0; n < 150; n++) {
    const x = X0 - CAL * 0.5 + r() ** 1.35 * (CRUST.x1 - X0 + CAL * 0.5);
    const rr = x < X0 ? 1.2 * CAL : rAt(x);
    const y = Y0 + (r() * 2 - 1) * rr * 0.92;
    const s = 7 + r() * 13;
    c.circle(x, y, s, 'barnacle');
    c.circle(x, y, s * 0.42, 'detail');
  }
  for (const [x, y, a] of [[X0 + 120, Y0 + 0.9 * CAL, 20], [X0 + 360, Y0 - 1.1 * CAL, -30], [X0 + 560, Y0 + 0.5 * CAL, 60]]) shell(c, x, y, 34, a);
}
function shell(c, x, y, s, a) {
  c.ellipse(x, y, s, s * 0.55, 'shell', {}, a);
  for (const t of [-0.5, 0, 0.5]) c.line(x - Math.cos(G.deg(a)) * s * 0.9 + t * 4, y - Math.sin(G.deg(a)) * s * 0.9, x + Math.cos(G.deg(a + t * 30)) * s * 0.8, y + Math.sin(G.deg(a + t * 30)) * s * 0.5, 'detail');
}
function starfish(c, x, y, s, rot = 18) {
  const p = [];
  for (let k = 0; k < 10; k++) {
    const a = G.deg(rot + 90 + k * 36), rr = k % 2 === 0 ? s : s * 0.38;
    p.push({ x: x + Math.cos(a) * rr, y: y + Math.sin(a) * rr * 0.62 });
  }
  c.path(G.crD(p, true, 0.35), 'starfish');
  for (let k = 0; k < 5; k++) { const a = G.deg(rot + 90 + k * 72); c.line(x, y, x + Math.cos(a) * s * 0.7, y + Math.sin(a) * s * 0.7 * 0.62, 'detail'); }
}

function breeching(c, z = 0) {
  X.rope(c, [{ x: X0 - CAL * 1.7, y: Y0 + 12 }, { x: -520, y: 600 }, { x: -260, y: 548 }, { x: 260, y: 300 }, { x: 560, y: DECK.h + 12 }], 40);
  c.circle(560, DECK.h + 12, 18, 'ironFit');
}

function coil(c, x, w) {
  for (let i = 0; i < 4; i++) c.ellipse(x, DECK.h + 12 + i * 22, w / 2 - i * 14, 14, 'rope');
}

// ---------- vue de face : le canon de flanc, la bouche à droite ----------
function front(c) {
  const k = c.k;
  deckSide(c, DECK.x0, DECK.x1);
  truck(c, TRUCK.rear.x, TRUCK.rear.r);
  c.rect(XB + 40, ybot(XB + 40) - 40, XF - XB - 120, 40, 'woodDark');                 // coussin, entre les essieux
  c.poly(cheekProfile(), 'wood');
  for (const [x, y] of [[XF - 60, 700], [-200, 630], [-470, 550], [-760, 470], [XF - 60, 420], [-470, 420]]) c.circle(x, y, 11, 'ironFit');
  c.path(G.polyD([{ x: -810, y: ybot(-810) }, { x: -470, y: ybot(-470) }, { x: -470, y: Y0 - rAt(-470) - 2 }, { x: -810, y: Y0 - 1.75 * CAL }]), 'woodDark');  // coin de mire
  truck(c, TRUCK.front.x, TRUCK.front.r);
  const g = K.cannonBarrel(c, X0, Y0, LB, CAL, { view: 'side', mat: 'iron', lineMat: 'detail' });
  crustSide(c);
  starfish(c, STAR.x, Y0 + rAt(STAR.x) + 6, STAR.s);
  capsquare(c);
  breeching(c);
  coil(c, 860, 300);
  // effets : diffuseur LED et tube de fumée, cachés dans l'âme
  c.line(XMUZ - LED, Y0 - CAL / 2, XMUZ - LED, Y0 + CAL / 2, 'hidden');
  c.line(XMUZ, Y0 - CAL / 2, XMUZ - LED, Y0 - CAL / 2, 'hidden');
  c.line(XMUZ, Y0 + CAL / 2, XMUZ - LED, Y0 + CAL / 2, 'hidden');
  c.poly([{ x: XMUZ - LED, y: Y0 - 18 }, { x: 300, y: Y0 - 18 }, { x: 40, y: YT - 50 }, { x: 40, y: DECK.h - 40 }], 'hidden', {}, false);
  c.floor(DECK.x0 - 120, DECK.x1 + 120);

  c.dimH(DECK.x0, 0, DECK.x1, 0, -6 * k, { label: String(DECK.x1 - DECK.x0) });
  c.dimH(X0 - CAL * 1.75, Y0, XMUZ, Y0, HT + 5 * k, { label: String(Math.round(XMUZ - X0 + CAL * 1.75)) });
  c.dimH(X0, Y0 + 1.8 * CAL, XMUZ, Y0 + 1.3 * CAL, HT + 10 * k, { label: String(LB) });
  c.tagAuto(1, 640, Y0 + 50, 'top');
  c.tagAuto(2, X0 + 220, Y0 + 1.6 * CAL, 'top');
  c.tagAuto(3, STAR.x, Y0 + rAt(STAR.x) + 10, 'top');
  c.tagAuto(6, 0, YT + CAL / 2 + 14, 'top');
  c.tagAuto(10, XMUZ - 20, Y0 + 10, 'top');
  c.tagAuto(4, -420, 520, 'bottom');
  c.tagAuto(5, TRUCK.front.x + 40, DECK.h + 120, 'bottom');
  c.tagAuto(7, -640, 460, 'bottom');
  c.tagAuto(8, 300, 300, 'bottom');
  c.tagAuto(9, -800, 60, 'bottom');
  c.tagAuto(11, 860, DECK.h + 30, 'bottom');
}

// ---------- vue de gauche : depuis la culasse ; l'avant est à droite ----------
function end(c) {
  const k = c.k;
  const W = DECK.w;
  c.rect(-W / 2, 0, W, DECK.h, 'deck');
  c.line(-W / 2, DECK.h - 50, W / 2, DECK.h - 50, 'detail');
  for (const z of [-275, 0, 275]) c.line(z, DECK.h - 50, z, DECK.h, 'pitch');
  // essieu arrière, roues et flasques vues par l'arrière
  const ya = DECK.h + TRUCK.rear.r;
  c.rect(-ZT - 60, ya - AXLE / 2, 2 * (ZT + 60), AXLE, 'woodDark');
  for (const sg of [-1, 1]) {
    c.rect(sg > 0 ? ZT - TRUCK.t / 2 : -ZT - TRUCK.t / 2, DECK.h, TRUCK.t, 2 * TRUCK.rear.r, 'wood', {}, 8);
    c.circle(sg * (ZT + 70), ya, 14, 'ironFit');
    c.rect(sg > 0 ? CHEEK.zi : -ZO, ybot(XB), CHEEK.t, STEPS[3][2] - ybot(XB), 'wood');
    // les redans plus hauts, derrière, à la même épaisseur
    for (const [, , y] of STEPS.slice(0, 3)) c.line(sg > 0 ? CHEEK.zi : -ZO, y, sg > 0 ? ZO : -CHEEK.zi, y, 'detail');
    c.rect(sg > 0 ? CHEEK.zi : -ZO, STEPS[3][2], CHEEK.t, STEPS[0][2] - STEPS[3][2], 'wood');
  }
  // fût vu par la culasse : plate-bande, bouton, croûte autour
  const r = G.rng(3);
  const ring = [];
  for (let a = 0; a < 360; a += 10) { const rr = 1.8 * CAL + 10 + r() * 24; ring.push({ x: Math.cos(G.deg(a)) * rr, y: Y0 + Math.sin(G.deg(a)) * rr }); }
  c.path(G.crD(ring, true, 0.6), 'barnacle');
  c.circle(0, Y0, 1.8 * CAL, 'iron');
  c.circle(0, Y0, 1.6 * CAL, 'detail');
  for (let n = 0; n < 34; n++) { const a = r() * 360, rr = (0.6 + r() * 0.35) * 1.8 * CAL, s = 7 + r() * 11; const x = Math.cos(G.deg(a)) * rr, y = Y0 + Math.sin(G.deg(a)) * rr; c.circle(x, y, s, 'barnacle'); c.circle(x, y, s * 0.42, 'detail'); }
  c.circle(0, Y0, CAL * 0.5, 'iron');
  X.rope(c, [{ x: -ZO - 60, y: 560 }, { x: -CAL * 0.6, y: Y0 + 4 }, { x: CAL * 0.6, y: Y0 + 4 }, { x: ZO + 60, y: 560 }], 40);
  c.floor(-W / 2 - 120, W / 2 + 120);

  c.dimH(-W / 2, 0, W / 2, 0, -6 * k, { label: String(W) });
  c.dimH(-ZT - 60, ya, ZT + 60, ya, -11 * k, { label: String(Math.round(2 * (ZT + 60))) });
  c.dimV(W / 2, 0, W / 2, DECK.h, W / 2 + 4 * k, { label: String(DECK.h) });
  c.dimV(W / 2, 0, 0, Y0, W / 2 + 8.5 * k, { label: `${Y0} AXE` });
  c.dimV(W / 2, 0, 0, HT, W / 2 + 13 * k, { label: String(HT) });
}

// ---------- vue de dessus : l'avant en bas ----------
function top(c) {
  const k = c.k;
  const W = DECK.w;
  c.rect(DECK.x0, -W / 2, DECK.x1 - DECK.x0, W, 'deck');
  for (const z of [-275, 0, 275]) c.line(DECK.x0, z, DECK.x1, z, 'pitch');
  c.rect(DECK.x0 + 60, -W / 2 + 90, 420, 300, 'hidden');
  for (const t of [TRUCK.rear, TRUCK.front]) {
    c.rect(t.x - AXLE / 2, -ZT - 60, AXLE, 2 * (ZT + 60), 'woodDark');
    for (const sg of [-1, 1]) c.rect(t.x - t.r, sg > 0 ? ZT - TRUCK.t / 2 : -ZT - TRUCK.t / 2, 2 * t.r, TRUCK.t, 'wood', {}, 8);
  }
  for (const sg of [-1, 1]) c.rect(XB, sg > 0 ? CHEEK.zi : -ZO, XF - XB, CHEEK.t, 'wood');
  K.cannonBarrel(c, X0, 0, LB, CAL, { view: 'top', mat: 'iron', lineMat: 'detail' });
  const r = G.rng(11);
  for (let n = 0; n < 120; n++) {
    const x = X0 - CAL * 0.5 + r() ** 1.35 * (CRUST.x1 - X0 + CAL * 0.5);
    const rr = x < X0 ? 1.2 * CAL : rAt(x);
    const z = (r() * 2 - 1) * rr * 0.95, s = 7 + r() * 13;
    c.circle(x, z, s, 'barnacle');
    c.circle(x, z, s * 0.42, 'detail');
  }
  starfish(c, STAR.x, 0, STAR.s, 40);
  for (const sg of [-1, 1]) X.rope(c, [{ x: X0 - CAL * 1.7, y: 0 }, { x: -520, y: sg * (ZO + 40) }, { x: 560, y: sg * (ZO + 140) }], 40);
  for (let i = 0; i < 4; i++) c.circle(860, 0, 150 - i * 30, 'rope');

  c.dimH(DECK.x0, -W / 2, DECK.x1, -W / 2, -W / 2 - 6 * k, { label: String(DECK.x1 - DECK.x0) });
  c.dimV(DECK.x1, -W / 2, DECK.x1, W / 2, DECK.x1 + 5 * k, { label: String(W) });
  c.dimH(XB, ZO, XF, ZO, W / 2 + 4 * k, { label: String(XF - XB) });
  c.dimV(XF, -ZO, XF, ZO, XF + 4 * k, { label: String(Math.round(2 * ZO)) });
}

// Détail A : la bouche, demi-coupe, diffuseur LED et sortie de fumée.
function muzzle(c) {
  const k = c.k;
  const pts = ST.filter((p) => p.x >= LB - 4.2 * CAL);
  const up = pts.map((p) => ({ x: p.x - LB, y: p.r })), dn = pts.map((p) => ({ x: p.x - LB, y: -p.r }));
  const sec = [{ x: up[0].x, y: CAL / 2 }, ...up, { x: 0, y: CAL / 2 }];
  c.poly(sec, 'iron');
  X.hatch(c, G.polyD(sec), [up[0].x, CAL / 2, 0, 1.4 * CAL], 45, 1.3 * k);
  c.poly([{ x: dn[0].x, y: 0 }, ...dn, { x: 0, y: 0 }], 'iron');
  pts.forEach((p, i) => { if (i > 0 && Math.abs(p.x - pts[i - 1].x) < 0.01) c.line(p.x - LB, -Math.max(p.r, pts[i - 1].r), p.x - LB, 0, 'detail'); });
  // diffuseur polycarbonate à LED, et tube de fumée qui débouche sous l'axe
  c.rect(-LED - 8, 0, 8, CAL / 2, 'glass');
  c.rect(-LED - 40, 6, 32, CAL / 2 - 12, 'mech');
  c.rect(-LED + 20, 4, 70, 14, 'mech');
  c.breakLine({ x: up[0].x, y: 1.3 * CAL }, { x: up[0].x, y: -1.3 * CAL });
  c.line(up[0].x - 20, 0, 30, 0, 'axis');
  c.dimV(up[0].x + 20, -CAL / 2, up[0].x + 20, CAL / 2, up[0].x - 4 * k, { label: `Ø ${CAL}` });
  c.dimH(-LED, CAL / 2, 0, CAL / 2, 1.4 * CAL + 4 * k, { label: String(LED) });
  c.note(-LED - 4, CAL * 0.3, -LED - 60, 1.9 * CAL, 'DIFFUSEUR PC 8');
  c.note(-LED + 50, 11, -40, -1.7 * CAL, 'SORTIE DE FUMÉE');
  c.note(-LED - 24, 20, -LED - 120, -1.7 * CAL, 'LED 20 W');
}

// Détail B : sus-bande sur le tourillon, flasque coupée.
function trunnion(c) {
  const k = c.k;
  c.rect(-150, YT - 140, 300, 140 + 50 + CAL / 2 - CAL / 2, 'wood');
  c.circle(0, YT, CAL / 2, 'iron');
  c.circle(0, YT, CAL / 2 - 10, 'detail');
  capsquare(c);
  c.breakLine({ x: -154, y: YT - 140 }, { x: 154, y: YT - 140 });
  c.dimDia(0, YT, CAL / 2, 225, `Ø ${CAL}`, { len: 9 });
  c.dimH(-CAL / 2 - 68, YT, CAL / 2 + 68, YT, YT - 140 - 6 * k, { label: String(Math.round(CAL + 136)) });
  c.note(-CAL / 2 - 16, YT + 50, -170, YT + 120, 'SUS-BANDE 50 × 14');
  c.note(CAL / 2 + 30, YT + 7, 150, YT + 120, 'CLAVETTE');
}

const Z = (id, mats, day, uv, fr, en, ref, uvNote, tech, finish, extra = {}) => ({ id, mats, day, uv, name: { fr, en }, ref, uvNote, tech, finish, ...extra });
const OVL = DECK.x1 - DECK.x0;

module.exports = {
  id: '06', key: 'canon', size: 'M',
  name: { fr: 'Canon sur affût qui « tire »', en: 'Carriage gun that "fires"' },
  intro: {
    fr: "Canon de 4 livres remonté de la mer sur son affût de marine : la culasse est couverte de balanes et de coquillages, une étoile de mer s'est posée sur la volée, la bouche est restée nette. Quand on s'approche, il tire : éclair dans la bouche, fumée, détonation. Sous la lumière noire, la croûte s'allume en vert pâle.",
    en: 'A 4-pounder brought up from the sea on its naval carriage: the breech is covered in barnacles and shells, a starfish has settled on the chase, the muzzle stayed clean. When you come close it fires: flash in the muzzle, smoke, bang. Under blacklight the crust glows pale green.',
  },
  overall: { L: OVL, W: DECK.w, H: HT },
  details: [
    { n: 1, fr: `Fût de fer de 4 livres, L ${LB}, calibre ${CAL}, proportions d'Armstrong`, en: `4-pounder iron barrel, L ${LB}, calibre ${CAL}, Armstrong proportions` },
    { n: 2, fr: 'Croûte de balanes et de coquillages sur la culasse et le 1er renfort, relief 10 à 35', en: 'Crust of barnacles and shells over the breech and 1st reinforce, 10 to 35 relief' },
    { n: 3, fr: 'Étoile de mer posée sur la volée, Ø 124', en: 'Starfish resting on the chase, Ø 124' },
    { n: 4, fr: `Flasques à trois redans, épaisseur ${CAL}, chevillées et boulonnées`, en: `Stepped cheeks, ${CAL} thick, pegged and bolted` },
    { n: 5, fr: 'Roues pleines Ø 300 à l\'avant et Ø 260 à l\'arrière, essieux 120 × 120, esses de fer', en: 'Solid trucks Ø 300 front and Ø 260 rear, 120 × 120 axletrees, iron linchpins' },
    { n: 6, fr: 'Sus-bandes de fer sur les tourillons (détail B)', en: 'Iron capsquares over the trunnions (detail B)' },
    { n: 7, fr: 'Coussin et coin de mire sous la culasse', en: 'Stool bed and quoin under the breech' },
    { n: 8, fr: 'Brague de chanvre Ø 40 passée au bouton de culasse, amarrée au pont', en: 'Ø 40 hemp breeching round the cascabel, lashed to the deck' },
    { n: 9, fr: `Socle technique en pont, ${OVL} × ${DECK.w} × ${DECK.h}, trappe d'accès vissée`, en: `Technical deck base, ${OVL} × ${DECK.w} × ${DECK.h}, screwed access hatch` },
    { n: 10, fr: `Éclair LED derrière un diffuseur à ${LED} dans l'âme (détail A)`, en: `LED flash behind a diffuser ${LED} inside the bore (detail A)` },
    { n: 11, fr: 'Glène de cordage sur le pont, haut-parleur dessous', en: 'Rope coil on the deck, loudspeaker underneath' },
  ],
  data: [
    { k: { fr: 'Encombrement', en: 'Overall size' }, v: `${OVL} × ${DECK.w} × ${HT}` },
    { k: { fr: 'Éléments', en: 'Parts' }, v: { fr: '3 : socle, affût, fût', en: '3: base, carriage, barrel' } },
    { k: { fr: 'Poids visé', en: 'Target weight' }, v: { fr: '120 kg max', en: '120 kg max' } },
    { k: { fr: 'Charge', en: 'Load' }, v: { fr: 'Enfant appuyé sur le fût : 80 kg. Pas d\'escalade', en: 'Child leaning on the barrel: 80 kg. No climbing' } },
    { k: { fr: 'Fixation', en: 'Fixing' }, v: { fr: 'Socle vissé au sol, 6 vis, têtes cachées', en: 'Base screwed to the floor, 6 screws, heads hidden' } },
    { k: { fr: 'Électricité', en: 'Electrics' }, v: { fr: 'TBTS 24 V : LED 20 W, machine à brouillard à l\'eau, haut-parleur 30 W, détecteur de présence, coffret dans le socle ; alimentation hors de la pièce', en: '24 V SELV: 20 W LED, water-based haze machine, 30 W loudspeaker, presence sensor, control box in the base; power supply outside the piece' } },
    { k: { fr: 'Effet', en: 'Effect' }, v: { fr: 'Un tir de 3 s, 45 s au moins entre deux tirs, son ≤ 85 dB(A) à 1 m', en: 'One 3 s shot, at least 45 s between shots, sound ≤ 85 dB(A) at 1 m' } },
    { k: { fr: 'Quantité', en: 'Quantity' }, v: '1' },
  ],
  notes: [
    { fr: 'Âme borgne : le diffuseur en polycarbonate est à 150 de la bouche, rien ne peut entrer plus loin.', en: 'Blind bore: the polycarbonate diffuser sits 150 from the muzzle, nothing can go further in.' },
    { fr: 'La fumée ne doit pas déclencher la détection incendie de la salle : débit et emplacement validés avec l\'exploitant.', en: 'The haze must not trigger the room fire detection: output and position approved with the operator.' },
    { fr: 'Croûte, étoile et cordages font corps avec la pièce : rien d\'arrachable, rien de coupant.', en: 'Crust, starfish and ropes are one with the piece: nothing to pull off, nothing sharp.' },
    { fr: 'Trappe à vis inviolables : accès au coffret, à la machine à fumée et au haut-parleur.', en: 'Hatch with tamper-proof screws: access to the control box, the haze machine and the speaker.' },
  ],
  fab: { front: 'front', left: 'end', top: 'top', colFree: 70 },
  detailViews: {
    muzzle: { title: { fr: 'Bouche, demi-coupe, effet de tir', en: 'Muzzle, half section, firing effect' }, bbox: [-4.4 * CAL, -2.2 * CAL, 1.4 * CAL, 2.4 * CAL], pad: { l: 14, r: 10, t: 8, b: 10 }, on: ['front', XMUZ - 120, Y0, 150], draw: muzzle },
    trunnion: { title: { fr: 'Sus-bande et tourillon', en: 'Capsquare and trunnion' }, bbox: [-200, YT - 160, 200, YT + 140], pad: { l: 10, r: 8, t: 6, b: 10 }, on: ['front', 0, YT, 110], draw: trunnion },
  },
  paint: {
    views: ['front', 'end'],
    zones: [
      Z('P1', ['iron'], '#2a2b2d', '#0a0a0c', 'Fût', 'Barrel', { fr: 'fer noir patiné, base RAL 9005', en: 'patinated black iron, base RAL 9005' }, { fr: 'ne fluoresce pas : la bouche reste noire', en: 'does not glow: the muzzle stays black' }, { fr: 'rouille RAL 8023 brossée sous la croûte, bouche polie graphite', en: 'RAL 8023 rust dry-brushed under the crust, muzzle polished graphite' }, { fr: 'satiné', en: 'satin' }),
      Z('P2', ['barnacle', 'shell'], '#b9ae98', '#c8ffd2', 'Balanes et coquillages', 'Barnacles and shells', { fr: 'gris coquille, base RAL 1019', en: 'shell grey, base RAL 1019' }, { fr: 'vert pâle, la croûte dessine la culasse', en: 'pale green, the crust draws the breech' }, { fr: 'glacis brun dans les creux, brossage à sec vert fluo UV sur les crêtes', en: 'brown glaze in the hollows, fluorescent green dry-brush on the crests' }, { fr: 'mat', en: 'matt' }),
      Z('P3', ['starfish'], '#d6672a', '#ff7a1a', 'Étoile de mer', 'Starfish', { fr: 'orange corail', en: 'coral orange' }, { fr: 'orange vif', en: 'bright orange' }, { fr: 'orange fluo UV sur sous-couche blanche, piqué au pinceau', en: 'fluorescent orange over a white undercoat, stippled by brush' }, { fr: 'satiné', en: 'satin' }),
      Z('P4', ['wood', 'woodDark'], '#7c3324', '#160a08', 'Affût, roues, coin', 'Carriage, trucks, quoin', { fr: 'rouge ocre de marine, base RAL 3009', en: 'naval red ochre, base RAL 3009' }, { fr: 'reste sombre', en: 'stays dark' }, { fr: 'usure jusqu\'au bois RAL 8024 sur les arêtes, glacis sombre dans les joints', en: 'worn back to RAL 8024 wood on the edges, dark glaze in the joints' }, { fr: 'mat', en: 'matt' }),
      Z('P5', ['ironFit'], '#2b2f32', '#0a0a0c', 'Ferrures', 'Ironwork', { fr: 'fer, gris noir RAL 7021', en: 'iron, black grey RAL 7021' }, { fr: 'ne fluoresce pas', en: 'does not glow' }, { fr: 'rouille brossée autour des boulons', en: 'rust dry-brushed around the bolts' }, { fr: 'satiné', en: 'satin' }),
      Z('P6', ['rope'], '#8a7350', '#ffb24d', 'Brague et glène', 'Breeching and coil', { fr: 'chanvre goudronné', en: 'tarred hemp' }, { fr: 'orange doux', en: 'soft orange' }, { fr: 'glacis orange fluo UV dilué sur les torons', en: 'diluted fluorescent orange glaze on the strands' }, { fr: 'mat', en: 'matt' }),
      Z('P7', ['deck', 'pitch'], '#6e665c', '#0d0c0b', 'Pont', 'Deck', { fr: 'bordé gris vieilli RAL 7006, coutures au brai', en: 'weathered grey planking RAL 7006, pitch seams' }, { fr: 'ne fluoresce pas', en: 'does not glow' }, { fr: 'lavis gris clair dans le fil, brai noir brillant', en: 'light grey wash in the grain, glossy black pitch' }, { fr: 'mat', en: 'matt' }),
    ],
  },
  views: {
    front: { title: { fr: 'Vue de face', en: 'Front view' }, bbox: [DECK.x0 - 20, 0, DECK.x1 + 20, HT], pad: { l: 4, r: 4, t: 22, b: 20 }, draw: front },
    end: { title: { fr: 'Vue de gauche', en: 'Left view' }, bbox: [-DECK.w / 2 - 20, 0, DECK.w / 2 + 20, HT], pad: { l: 4, r: 18, t: 10, b: 20 }, draw: end },
    top: { title: { fr: 'Vue de dessus', en: 'Top view' }, bbox: [DECK.x0 - 20, -DECK.w / 2 - 20, DECK.x1 + 20, DECK.w / 2 + 20], pad: { l: 4, r: 12, t: 12, b: 14 }, draw: top },
  },
};
