// 04 · Petit canon sur pivot (pierrier), petite pièce grandeur réelle.
// Fût de bronze de 1100, calibre 51 (canon d'une livre : 2,019 in), 21,6 calibres de long,
// tourillons dans un chandelier de fer dont la broche tourne dans un poteau de bastingage.
// Repère : x le long du fût (bouche vers +x), origine sur l'axe de pivot ; y vers le haut ; z vers l'avant.
const G = require('../geo');
const X = require('../parts');
const K = require('../kit');

const CAL = 51, LB = 1100;
const X0 = -(3 / 7) * LB;                        // plate-bande de culasse : tourillons sur l'axe de pivot
const Y0 = 1050;                                 // axe de l'âme
const YT = Y0 - CAL / 2;                         // axe des tourillons, un demi-calibre sous l'âme
const ST = K.cannonStations(LB, CAL);
const RT = ST.find((p) => p.x >= (3 / 7) * LB).r; // rayon du fût aux tourillons
const ARM = { w: 40, t: 25, z0: RT + 8, eye: 34 };// branches du chandelier
const YD = 900;                                  // dessus du poteau et plateau tournant
const POST = { w: 200, h: 880, ch: 20 };
const DECK = { s: 700, h: 50 };
const TIL = { x0: X0 - CAL * 1.7, x1: -862, drop: 38, w: 28, knob: 24 };
const XMIN = Math.round(TIL.x1 - TIL.knob - 6), XMAX = Math.round(X0 + LB);
const HT = Math.round(Y0 + 1.8 * CAL);

function deckFront(c, w) {
  c.rect(-w / 2, 0, w, DECK.h, 'deck');
  X.shade(c, K.rectD(-w / 2, 0, w, DECK.h), [-w / 2, 0, w / 2, DECK.h], { side: 'bottom', frac: 0.6, dark: 0.3, hi: 0 });
  c.line(-w / 2 + 230, 0, -w / 2 + 230, DECK.h, 'detail');
}
function post(c) {
  const d = K.rectD(-POST.w / 2, DECK.h, POST.w, POST.h - DECK.h);
  c.path(d, 'wood');
  c.clip(d, () => { for (const x of [-POST.w / 2 + POST.ch, POST.w / 2 - POST.ch]) c.line(x, DECK.h, x, POST.h, 'detailEdge'); for (let i = 0; i < 6; i++) c.curve([{ x: -60 + i * 22, y: 120 + i * 40 }, { x: -55 + i * 22, y: 400 + i * 30 }, { x: -62 + i * 22, y: 760 }], 'grain'); });
  X.shade(c, d, [-POST.w / 2, DECK.h, POST.w / 2, POST.h], { side: 'right', frac: 0.42, dark: 0.32, hi: 0.18 });
  K.strap(c, -POST.w / 2 - 3, POST.h - 60, POST.w + 6, 60, { rivets: 4 });
  c.rect(-80, POST.h, 160, YD - POST.h + 20, 'iron');      // plateau tournant
}
function tiller(c, sideways = 0) {
  const p = [{ x: TIL.x0, y: Y0 }, { x: (TIL.x0 + TIL.x1) / 2, y: Y0 - TIL.drop * 0.4 }, { x: TIL.x1, y: Y0 - TIL.drop }];
  c.path(G.ribbon(p, () => TIL.w, 30, { roundEnd: false }).d, 'iron');
  X.rope(c, [{ x: -700, y: Y0 - 23 }, { x: -770, y: Y0 - 30 }, { x: -835, y: Y0 - 36 }], 40);
  c.circle(TIL.x1 - 6, Y0 - TIL.drop - 1, TIL.knob, 'iron');
}

function front(c) {
  const k = c.k;
  deckFront(c, DECK.s);
  post(c);
  K.cannonBarrel(c, X0, Y0, LB, CAL, { view: 'side', mat: 'bronze', lineMat: 'detailRing' });
  c.paintText(X0 + 175, Y0 - 14, '1702', { size: 40, font: "Georgia, serif", weight: 700, spacing: 6, mat: 'relief' });
  tiller(c);
  // branche avant du chandelier, devant le fût, et son œil autour du tourillon
  c.rect(-ARM.w / 2, YD + 10, ARM.w, YT - YD - 10, 'iron');
  c.circle(0, YT, ARM.eye, 'iron');
  c.circle(0, YT, CAL / 2, 'bronze');
  c.circle(0, YT, 7, 'iron');
  c.floor(XMIN - 80, XMAX + 80);

  c.dimH(XMIN, Y0 - 40, XMAX, Y0, -6 * k, { label: String(XMAX - XMIN) });
  c.tagAuto(1, 300, Y0 + 40, 'top');
  c.tagAuto(2, X0 + 232, Y0 - 4, 'top');
  c.tagAuto(3, 0, YT + 20, 'top');
  c.tagAuto(4, -780, Y0 - 30, 'top');
  c.tagAuto(5, TIL.x1 - 6, Y0 - TIL.drop, 'top');
  c.tagAuto(6, -40, 260, 'bottom');
  c.tagAuto(7, 70, POST.h - 30, 'bottom');
  c.tagAuto(8, 200, 25, 'bottom');
  c.zoneTag('P1', 300, Y0 + 40, 'top');
  c.zoneTag('P6', X0 + 232, Y0 - 4, 'top');
  c.zoneTag('P5', -780, Y0 - 30, 'top');
  c.zoneTag('P2', TIL.x1 - 6, Y0 - TIL.drop, 'bottom');
  c.zoneTag('P3', -40, 260, 'bottom');
  c.zoneTag('P4', 200, 25, 'bottom');
}

// Le chandelier vu en bout : fourche en U, deux yeux, broche dans le poteau.
function yokeU(c, o = {}) {
  const z1 = ARM.z0 + ARM.w;
  c.path(G.ribbon([{ x: -ARM.z0 - ARM.w / 2, y: YD + 70 }, { x: -ARM.z0 * 0.55, y: YD + 22 }, { x: 0, y: YD + 16 }, { x: ARM.z0 * 0.55, y: YD + 22 }, { x: ARM.z0 + ARM.w / 2, y: YD + 70 }], () => 34, 40, { roundEnd: false }).d, 'iron');
  for (const sg of [-1, 1]) {
    c.rect(sg > 0 ? ARM.z0 : -z1, YD + 60, ARM.w, YT - YD - 60, 'iron');
    c.circle(sg * (ARM.z0 + ARM.w / 2), YT, ARM.eye, 'iron');
  }
  if (o.pin) {
    c.rect(-25, YD - 150, 50, 166, 'hidden');
    c.line(0, YD - 170, 0, YT + 60, 'axis');
  }
}

// Vue de gauche : depuis la queue du pierrier ; l'avant est à droite.
function end(c) {
  const k = c.k;
  deckFront(c, DECK.s);
  post(c);
  yokeU(c);
  // tourillons, de profil, entre le fût et les yeux
  for (const sg of [-1, 1]) c.rect(sg > 0 ? RT - 4 : -RT - 54, YT - CAL / 2, 58, CAL, 'bronze');
  for (const sg of [-1, 1]) c.circle(sg * (ARM.z0 + ARM.w / 2), YT, ARM.eye, 'iron');
  c.circle(0, Y0, 1.8 * CAL, 'bronze');
  X.shade(c, K.circleD(0, Y0, 1.8 * CAL), [-1.8 * CAL, Y0 - 1.8 * CAL, 1.8 * CAL, Y0 + 1.8 * CAL], { side: 'right', frac: 0.4, dark: 0.34 });
  c.circle(0, Y0, 1.6 * CAL, 'detailRing');
  c.circle(0, Y0, CAL * 0.5, 'bronze');                     // bouton de culasse
  c.circle(0, Y0 - TIL.drop - 1, TIL.knob, 'iron');          // pommeau de la queue, au premier plan
  c.floor(-DECK.s / 2 - 80, DECK.s / 2 + 80);

  c.dimH(-DECK.s / 2, 0, DECK.s / 2, 0, -6 * k, { label: String(DECK.s) });
  c.dimH(-POST.w / 2, 300, POST.w / 2, 300, -11.5 * k, { label: String(POST.w) });
  c.dimV(DECK.s / 2, 0, POST.w / 2, POST.h, DECK.s / 2 + 4 * k, { label: String(POST.h) });
  c.dimV(DECK.s / 2, 0, 1.8 * CAL, Y0, DECK.s / 2 + 8.5 * k, { label: `${Y0} AXE` });
  c.dimV(DECK.s / 2, 0, 0, HT, DECK.s / 2 + 13 * k, { label: String(HT) });
  c.dimH(-ARM.z0 - ARM.w, YT, ARM.z0 + ARM.w, YT, HT + 6 * k, { label: String(Math.round(2 * (ARM.z0 + ARM.w))) });
  c.dimDia(0, Y0, 1.8 * CAL, 40, `Ø ${Math.round(3.6 * CAL)}`, { len: 10 });
}

// Vue de dessus : l'avant en bas ; débattement du pivot ±40°.
function top(c) {
  const k = c.k;
  c.rect(-DECK.s / 2, -DECK.s / 2, DECK.s, DECK.s, 'deck');
  for (const z of [-175, 0, 175]) c.line(-DECK.s / 2, z, DECK.s / 2, z, 'pitch');
  c.rect(-POST.w / 2, -POST.w / 2, POST.w, POST.w, 'wood');
  c.circle(0, 0, 80, 'iron');
  K.cannonBarrel(c, X0, 0, LB, CAL, { view: 'top', mat: 'bronze', lineMat: 'detailRing' });
  for (const sg of [-1, 1]) c.rect(-ARM.w / 2, sg > 0 ? ARM.z0 : -ARM.z0 - ARM.w, ARM.w, ARM.w, 'iron');
  c.path(G.ribbon([{ x: TIL.x0, y: 0 }, { x: TIL.x1, y: 0 }], () => TIL.w, 10, { roundEnd: false }).d, 'iron');
  X.rope(c, [{ x: -700, y: 0 }, { x: -835, y: 0 }], 40);
  c.circle(TIL.x1 - 6, 0, TIL.knob, 'iron');
  for (const a of [-40, 40]) c.line(0, 0, Math.cos(G.deg(a)) * 620, Math.sin(G.deg(a)) * 620, 'axis');

  c.dimAng(0, 0, 560, -40, 40, '±40°', { at: 26 });
  c.dimH(XMIN, 0, XMAX, 0, -DECK.s / 2 - 6 * k, { label: String(XMAX - XMIN) });
  c.dimH(X0, 1.8 * CAL, XMAX, 1.36 * CAL, DECK.s / 2 + 4.5 * k, { label: String(LB) });
  c.dimH(X0, 1.8 * CAL, 0, 0, DECK.s / 2 + 9 * k, { label: String(Math.round(-X0)) });
}

// Détail A : la bouche, demi-coupe (moitié haute coupée, moitié basse vue).
function muzzle(c) {
  const k = c.k;
  const pts = ST.filter((p) => p.x >= LB - 4.2 * CAL);
  const up = pts.map((p) => ({ x: p.x - LB, y: p.r })), dn = pts.map((p) => ({ x: p.x - LB, y: -p.r }));
  const sec = [{ x: up[0].x, y: CAL / 2 }, ...up, { x: 0, y: CAL / 2 }];
  c.poly(sec, 'bronze');
  X.hatch(c, G.polyD(sec), [up[0].x, CAL / 2, 0, 1.4 * CAL], 45, 1.3 * k);
  c.poly([{ x: dn[0].x, y: 0 }, ...dn, { x: 0, y: 0 }], 'bronze');
  pts.forEach((p, i) => { if (i > 0 && Math.abs(p.x - pts[i - 1].x) < 0.01) c.line(p.x - LB, -Math.max(p.r, pts[i - 1].r), p.x - LB, 0, 'detail'); });
  c.breakLine({ x: up[0].x, y: 1.3 * CAL }, { x: up[0].x, y: -1.3 * CAL });
  c.line(up[0].x - 20, 0, 30, 0, 'axis');
  c.dimV(0, -1.3 * CAL, 0, 1.3 * CAL, 30 + 3 * k, { label: `Ø ${Math.round(2.6 * CAL)}` });
  c.dimV(-0.25 * CAL, -1.36 * CAL, -0.25 * CAL, 1.36 * CAL, 30 + 9 * k, { label: `Ø ${Math.round(2.72 * CAL)}` });
  c.dimV(up[0].x + 20, -CAL / 2, up[0].x + 20, CAL / 2, up[0].x - 4 * k, { label: `Ø ${CAL}` });
  c.dimH(-3 * CAL, -1.22 * CAL, 0, -1.3 * CAL, -1.4 * CAL - 5 * k, { label: String(3 * CAL) });
  c.note(-2.85 * CAL, 1.22 * CAL, -2.4 * CAL, 2.1 * CAL, 'ASTRAGALE');
  c.note(-0.6 * CAL, 1.34 * CAL, 0.2 * CAL, 2.1 * CAL, 'BOURRELET');
}

// Détail B : chandelier et broche, vus en bout, avec la douille du poteau.
function yokeDetail(c) {
  const k = c.k;
  c.rect(-POST.w / 2, YD - 260, POST.w, 260 - (YD - POST.h), 'wood');
  X.hatch(c, K.rectD(-POST.w / 2, YD - 260, POST.w, 260 - (YD - POST.h)), [-POST.w / 2, YD - 260, POST.w / 2, POST.h], 45, 2 * k);
  c.rect(-28, YD - 170, 56, 170, 'iron');
  c.rect(-80, POST.h, 160, YD - POST.h + 20, 'iron');
  yokeU(c, { pin: true });
  c.breakLine({ x: -POST.w / 2 - 4, y: YD - 260 }, { x: POST.w / 2 + 4, y: YD - 260 });
  c.dimH(-ARM.z0, YT, ARM.z0, YT, YT + 9 * k, { label: String(Math.round(2 * ARM.z0)) });
  c.dimH(ARM.z0, YT, ARM.z0 + ARM.w, YT, YT + 9 * k, { label: String(ARM.w), smallSide: 'mid' });
  c.dimV(ARM.z0 + ARM.w, YD + 20, ARM.z0 + ARM.w, YT, ARM.z0 + ARM.w + 6 * k, { label: String(Math.round(YT - YD - 20)) });
  c.dimV(-25, YD - 150, -25, YD, -POST.w / 2 - 5 * k, { label: '150' });
  c.note(0, YD - 80, 130, YD - 160, 'BROCHE Ø 50');
  c.note(-60, YD + 10, -130, YD + 90, 'BAGUE DE FRICTION');
  c.note(ARM.z0 + 20, YD + 120, 190, YD + 160, 'BUTÉES ±40°');
}

const Z = (id, mats, day, uv, fr, en, ref, uvNote, tech, finish, extra = {}) => ({ id, mats, day, uv, name: { fr, en }, ref, uvNote, tech, finish, ...extra });

module.exports = {
  id: '04', key: 'pierrier', size: 'S',
  name: { fr: 'Canon sur pivot', en: 'Swivel gun' },
  intro: {
    fr: "Pierrier de bronze d'une livre sur son chandelier, planté dans un poteau de bastingage. On le saisit par la queue et il pivote de 40° de chaque côté : les enfants visent la piste. Sous la lumière noire, le bronze reste sombre et ses moulures, patinées de vert-de-gris, se dessinent en vert.",
    en: 'A one-pounder bronze swivel gun in its yoke, set into a rail post. You grab the tiller and it swings 40° each way: children aim down the lane. Under blacklight the bronze stays dark and its verdigris mouldings draw it in green.',
  },
  overall: { L: XMAX - XMIN, W: DECK.s, H: HT },
  details: [
    { n: 1, fr: 'Fût de bronze 1100, calibre 51, renforts et moulures d’après Armstrong', en: 'Bronze barrel 1100, bore 51, reinforces and mouldings after Armstrong' },
    { n: 2, fr: 'Millésime 1702 coulé en relief sur le premier renfort', en: '1702 date cast in relief on the first reinforce' },
    { n: 3, fr: 'Tourillons Ø 51 dans les yeux du chandelier (détail B)', en: 'Ø 51 trunnions in the yoke eyes (detail B)' },
    { n: 4, fr: 'Poignée gainée de corde goudronnée', en: 'Grip wrapped in tarred rope' },
    { n: 5, fr: 'Queue de fer Ø 28 et pommeau Ø 48', en: 'Iron tiller Ø 28 and Ø 48 knob' },
    { n: 6, fr: 'Poteau de bastingage 200 × 200 chanfreiné', en: '200 × 200 chamfered rail post' },
    { n: 7, fr: 'Frette de fer et plateau tournant Ø 160', en: 'Iron band and Ø 160 turning plate' },
    { n: 8, fr: 'Fragment de pont 700 × 700 × 50', en: 'Deck fragment 700 × 700 × 50' },
  ],
  data: [
    { k: { fr: 'Encombrement', en: 'Overall size' }, v: `${XMAX - XMIN} × ${DECK.s} × ${HT}` },
    { k: { fr: 'Éléments', en: 'Parts' }, v: { fr: 'Socle et poteau, canon et chandelier : 2 éléments', en: 'Base and post, gun and yoke: 2 parts' } },
    { k: { fr: 'Mouvement', en: 'Motion' }, v: { fr: 'Pivot vertical ±40°, freiné, butées ; élévation fixe', en: 'Vertical pivot ±40°, braked, end stops; fixed elevation' } },
    { k: { fr: 'Poids visé', en: 'Target weight' }, v: { fr: '50 kg max', en: '50 kg max' } },
    { k: { fr: 'Charge', en: 'Load' }, v: { fr: '80 kg suspendus à la queue ; pas d’escalade', en: '80 kg hanging from the tiller; no climbing' } },
    { k: { fr: 'Fixation', en: 'Fixing' }, v: { fr: '4 vis dans le sol par le pont, têtes noyées sous bouchons', en: '4 floor screws through the deck, heads under plugs' } },
    { k: { fr: 'Électricité', en: 'Electrics' }, v: { fr: 'Aucune', en: 'None' } },
    { k: { fr: 'Quantité', en: 'Quantity' }, v: '1' },
  ],
  notes: [
    { fr: 'Entre le plateau tournant et le poteau : jeu de 4 mm maxi, aucun interstice de 8 à 25 mm où un doigt entre.', en: 'Between turning plate and post: 4 mm play max, no 8 to 25 mm gap a finger can enter.' },
    { fr: 'Âme borgne de 300, fond arrondi, peinte noir mat. Rien ne doit pouvoir être glissé dans la bouche et y rester.', en: 'Blind bore 300 deep with a rounded end, painted matt black. Nothing slipped into the muzzle may get stuck.' },
    { fr: 'Pivot : broche Ø 50 dans une douille acier, plateau Ø 160 sur bague de friction réglable. Le canon tourne sous la main et ne part pas seul.', en: 'Pivot: Ø 50 pin in a steel bush, Ø 160 turntable on an adjustable friction ring. The gun turns under the hand and never swings on its own.' },
  ],
  fab: { front: 'front', left: 'end', top: 'top', colFree: 74 },
  detailViews: {
    muzzle: { title: { fr: 'Bouche, demi-coupe', en: 'Muzzle, half section' }, bbox: [-4.4 * CAL, -1.9 * CAL, 2.2 * CAL, 2.3 * CAL], pad: { l: 12, r: 18, t: 8, b: 12 }, on: ['front', XMAX - 90, Y0, 120], draw: muzzle },
    yoke: { title: { fr: 'Chandelier et broche', en: 'Yoke and pin' }, bbox: [-400, YD - 270, 400, YT + 110], pad: { l: 6, r: 6, t: 8, b: 6 }, on: ['front', 0, YD + 60, 130], draw: yokeDetail },
  },
  paint: {
    views: ['front', 'end'],
    zones: [
      Z('P1', ['bronze'], '#5d4b27', '#110d07', 'Fût de bronze', 'Bronze barrel', { fr: 'bronze patiné, base RAL 8000', en: 'patinated bronze, base RAL 8000' }, { fr: 'le fût reste sombre, les moulures s’allument en vert', en: 'the barrel stays dark, the mouldings glow green' }, { fr: 'vert-de-gris RAL 6033 dans les moulures en glacis vert fluo UV, frottis or sur les reliefs', en: 'RAL 6033 verdigris in the mouldings as a fluorescent green glaze, gold rubbed on the raised parts' }, { fr: 'satiné', en: 'satin' }),
      Z('P2', ['iron'], '#2b2f32', '#0a0a0c', 'Fer : chandelier, queue, frette', 'Iron: yoke, tiller, band', { fr: 'gris noir RAL 7021', en: 'black grey RAL 7021' }, { fr: 'ne fluoresce pas', en: 'does not glow' }, { fr: 'rouille RAL 8023 brossée, usure brillante sur le pommeau', en: 'RAL 8023 rust dry-brushed, polished wear on the knob' }, { fr: 'satiné', en: 'satin' }),
      Z('P3', ['wood'], '#6b4e36', '#1a1009', 'Poteau', 'Post', { fr: 'chêne vieilli, base RAL 8025', en: 'aged oak, base RAL 8025' }, { fr: 'sombre, arêtes en orange', en: 'dark, edges in orange' }, { fr: 'glacis brun dans le fil, brossage orange fluo sur les chanfreins', en: 'brown glaze in the grain, fluorescent orange dry-brush on the chamfers' }, { fr: 'mat', en: 'matt' }),
      Z('P4', ['deck', 'pitch'], '#6e6558', '#100e0c', 'Pont', 'Deck', { fr: 'bordé gris vieilli RAL 7006, coutures au brai', en: 'weathered grey planks RAL 7006, pitch seams' }, { fr: 'ne fluoresce pas', en: 'does not glow' }, { fr: 'lavis gris clair dans le fil, brai noir brillant', en: 'light grey wash in the grain, glossy black pitch' }, { fr: 'mat', en: 'matt' }, { colors: { pitch: { day: '#111111', uv: '#000000' } } }),
      Z('P5', ['rope'], '#7c6a4c', '#ffb24d', 'Poignée de corde', 'Rope grip', { fr: 'chanvre goudronné', en: 'tarred hemp' }, { fr: 'orange doux', en: 'soft orange' }, { fr: 'glacis orange fluo dilué sur les torons, creux goudron', en: 'diluted fluorescent orange glaze on the strands, tar in the lays' }, { fr: 'mat', en: 'matt' }),
      Z('P6', ['relief'], '#a88b46', '#2cff86', 'Millésime 1702', '1702 date', { fr: 'bronze clair, relief frotté', en: 'light bronze, rubbed relief' }, { fr: 'vert vif', en: 'bright green' }, { fr: 'chiffres rehaussés or, glacis vert fluo UV', en: 'figures picked out in gold, fluorescent green glaze' }, { fr: 'satiné', en: 'satin' }),
    ],
    uvLines: { detailRing: '#2cff86', detailEdge: '#ff7a1a' },
  },
  views: {
    front: { title: { fr: 'Vue de face', en: 'Front view' }, bbox: [XMIN - 10, 0, XMAX + 10, HT], pad: { l: 4, r: 4, t: 10, b: 20 }, paintPad: { l: 4, r: 4, t: 15, b: 13 }, draw: front },
    end: { title: { fr: 'Vue de gauche', en: 'Left view' }, bbox: [-DECK.s / 2 - 20, 0, DECK.s / 2 + 20, HT], pad: { l: 4, r: 16, t: 10, b: 20 }, paintPad: { l: 4, r: 4, t: 15, b: 13 }, draw: end },
    top: { title: { fr: 'Vue de dessus', en: 'Top view' }, bbox: [XMIN - 10, -DECK.s / 2 - 70, XMAX + 10, DECK.s / 2 + 110], pad: { l: 4, r: 4, t: 2, b: 14 }, draw: top },
  },
};
