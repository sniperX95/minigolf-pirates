// 03 · Pyramide de boulets et baril de poudre (petite pièce, grandeur réelle).
// Boulets de 24 livres, Ø 141 (5,55 in), empilés en pyramide carrée de 4 × 4 : 30 boulets.
// Entre deux couches, les centres montent de r√2 (empilement en quinconce). Petit baril de poudre
// à cercles de bois, sur un fragment de pont calfaté.
// Repère : x en long, y vers le haut, z vers l'avant (dos du socle en z = 0).
const G = require('../geo');
const X = require('../parts');
const K = require('../kit');

const R = 70.5;                                  // rayon du boulet
const STEP = R * Math.SQRT2;                     // montée d'une couche à l'autre
const BASE = { L: 1300, D: 800, H: 50 };         // fragment de pont
const FR = { x0: 60, z0: 56, side: 688, b: 60 }; // cadre à boulets, battens 60 × 60
const IN = FR.side - 2 * FR.b;                   // 568 intérieur
const KEG = { x: 1065, z: 400, H: 460, rb: 180, rh: 150 };
const TOPB = BASE.H + R + 3 * STEP;              // centre du boulet du sommet
const HT = Math.round(BASE.H + KEG.H + 32);      // sommet de la mèche lovée

// centres des boulets : couche i (0 en bas), rangée j (x), rangée m (z)
function balls() {
  const out = [];
  for (let i = 0; i < 4; i++) {
    const n = 4 - i;
    for (let j = 0; j < n; j++) for (let m = 0; m < n; m++) {
      out.push({ i, x: FR.x0 + FR.b + 2 + R + i * R + j * 2 * R, z: FR.z0 + FR.b + 2 + R + i * R + m * 2 * R, y: BASE.H + R + i * STEP });
    }
  }
  return out;
}
const kr = (t) => KEG.rh + (KEG.rb - KEG.rh) * (1 - (2 * t - 1) ** 2);
const HOOPS = [0.05, 0.27, 0.73, 0.95];

// Baril debout, de profil : douelles verticales, groupes de 3 cercles de bois liés.
function kegSide(c, cx) {
  const k = c.k;
  const y0 = BASE.H, H = KEG.H;
  const right = [], left = [];
  for (let i = 0; i <= 30; i++) { const t = i / 30; right.push({ x: cx + kr(t), y: y0 + t * H }); left.push({ x: cx - kr(t), y: y0 + t * H }); }
  const d = G.polyD([...right, ...left.reverse()]);
  c.path(d, 'wood');
  c.clip(d, () => {
    for (let s = 1; s < 12; s++) {
      const sn = Math.sin(G.deg(-90 + s * (180 / 12)));
      const pts = []; for (let i = 0; i <= 30; i++) { const t = i / 30; pts.push({ x: cx + kr(t) * sn, y: y0 + t * H }); }
      c.poly(pts, 'fine', c.uvf ? { 'stroke-opacity': G.R(0.1 + 0.7 * Math.max(0, -sn)) } : {}, false);
    }
  });
  X.shade(c, d, [cx - KEG.rb, y0, cx + KEG.rb, y0 + H], { side: 'right', frac: 0.45, dark: 0.36, hi: 0.2 });
  for (const t of HOOPS) for (let h = -1; h <= 1; h++) {
    const yc = y0 + t * H + h * 18;
    const w = kr((yc - y0) / H) + 4;
    c.rect(cx - w, yc - 7, 2 * w, 14, 'hoop', {}, 4);
  }
  c.paintText(cx, y0 + H * 0.46, 'POUDRE', { size: 64, font: "Stencil, 'Bahnschrift Condensed', Impact, sans-serif", weight: 400, spacing: 6, mat: 'stencil' });
  return d;
}

// Mèche lente lovée sur le fond du baril, un bout qui pend sur le flanc.
function fuseSide(c, cx) {
  const yT = BASE.H + KEG.H;
  for (let i = 0; i < 2; i++) X.rope(c, [{ x: cx - 70 + i * 8, y: yT + 8 + i * 14 }, { x: cx, y: yT + 12 + i * 14 }, { x: cx + 72 - i * 8, y: yT + 8 + i * 14 }], 16);
  X.rope(c, [{ x: cx + 70, y: yT + 8 }, { x: cx + KEG.rh + 14, y: yT - 20 }, { x: cx + KEG.rh + 24, y: yT - 110 }], 16);
}

function deckFront(c) {
  c.rect(0, 0, BASE.L, BASE.H, 'deck');
  X.shade(c, K.rectD(0, 0, BASE.L, BASE.H), [0, 0, BASE.L, BASE.H], { side: 'bottom', frac: 0.6, dark: 0.3, hi: 0 });
  // abouts des bordages du pont, décalés
  for (const x of [380, 910]) c.line(x, 0, x, BASE.H, 'detail');
}

function front(c) {
  const k = c.k;
  deckFront(c);
  // baril derrière ? non : il est à côté. Cadre, couches de boulets de l'arrière vers l'avant.
  c.rect(FR.x0, BASE.H, FR.side, FR.b, 'woodDark');
  X.shade(c, K.rectD(FR.x0, BASE.H, FR.side, FR.b), [FR.x0, BASE.H, FR.x0 + FR.side, BASE.H + FR.b], { side: 'bottom', frac: 0.5, dark: 0.28 });
  for (const x of [FR.x0, FR.x0 + FR.side - 40]) c.rect(x, BASE.H, 40, FR.b, 'metal');
  for (const x of [FR.x0 + 20, FR.x0 + FR.side - 20]) for (const y of [BASE.H + 18, BASE.H + 42]) c.circle(x, y, 5, 'metal');
  const vis = balls().filter((b) => b.z === Math.max(...balls().filter((q) => q.i === b.i).map((q) => q.z)));
  vis.sort((a, b) => a.i - b.i).forEach((b) => K.sphere(c, b.x, b.y, R, 'iron'));
  // le cadre passe devant la couche du bas
  c.rect(FR.x0, BASE.H, FR.side, FR.b * 0.72, 'woodDark');
  for (const x of [FR.x0, FR.x0 + FR.side - 40]) c.rect(x, BASE.H, 40, FR.b * 0.72, 'metal');
  kegSide(c, KEG.x);
  fuseSide(c, KEG.x);
  c.floor(-120, BASE.L + 120);

  c.dimH(0, 0, BASE.L, 0, -6 * k, { label: String(BASE.L) });
  c.dimH(FR.x0, BASE.H, FR.x0 + FR.side, BASE.H, -11.5 * k, { label: String(FR.side) });
  c.dimV(FR.x0, 0, FR.x0 + FR.side / 2, TOPB + R, FR.x0 - 7 * k, { label: String(Math.round(TOPB + R)) });
  c.dimV(FR.x0, 0, FR.x0, BASE.H, FR.x0 - 2.5 * k, { label: String(BASE.H), smallSide: 'mid' });
  c.dimH(KEG.x - KEG.rb, BASE.H + KEG.H / 2, KEG.x + KEG.rb, BASE.H + KEG.H / 2, BASE.H + KEG.H + 6 * k, { label: `Ø ${2 * KEG.rb}` });
  c.dimDia(vis[vis.length - 1].x, vis[vis.length - 1].y, R, 40, 'Ø 141', { len: 12 });
  c.tagAuto(1, FR.x0 + FR.b + 2 + R + 2 * R, BASE.H + R + 20, 'top');
  c.tagAuto(2, FR.x0 + FR.side / 2, BASE.H + 30, 'bottom');
  c.tagAuto(3, FR.x0 + 20, BASE.H + 30, 'bottom');
  c.tagAuto(4, KEG.x - 120, BASE.H + 120, 'bottom');
  c.tagAuto(5, KEG.x - 40, BASE.H + KEG.H * 0.27, 'top');
  c.tagAuto(6, KEG.x + 60, BASE.H + KEG.H * 0.46 + 20, 'top');
  c.tagAuto(7, KEG.x + KEG.rh + 22, BASE.H + KEG.H - 80, 'top');
  c.tagAuto(8, 300, 25, 'bottom');
  c.zoneTag('P1', FR.x0 + FR.b + 2 + R + 2 * R, BASE.H + R + 20, 'top');
  c.zoneTag('P5', KEG.x - 120, BASE.H + 120, 'bottom');
  c.zoneTag('P6', KEG.x - 40, BASE.H + KEG.H * 0.27, 'top');
  c.zoneTag('P7', KEG.x + 60, BASE.H + KEG.H * 0.46 + 20, 'top');
  c.zoneTag('P8', KEG.x + KEG.rh + 22, BASE.H + KEG.H - 80, 'top');
  c.zoneTag('P2', FR.x0 + FR.side / 2, BASE.H + 30, 'bottom');
  c.zoneTag('P3', FR.x0 + 20, BASE.H + 30, 'bottom');
  c.zoneTag('P4', 300, 25, 'bottom');
}

// Vue de gauche : l'avant à droite. Le baril est derrière la pyramide.
function end(c) {
  const k = c.k;
  c.rect(0, 0, BASE.D, BASE.H, 'deck');
  X.shade(c, K.rectD(0, 0, BASE.D, BASE.H), [0, 0, BASE.D, BASE.H], { side: 'bottom', frac: 0.6, dark: 0.3, hi: 0 });
  for (const z of [160, 320, 480, 640]) c.line(z, 0, z, BASE.H, 'detail');
  kegSide(c, KEG.z);
  fuseSide(c, KEG.z);
  c.rect(FR.z0, BASE.H, FR.side, FR.b, 'woodDark');
  for (const z of [FR.z0, FR.z0 + FR.side - 40]) c.rect(z, BASE.H, 40, FR.b, 'metal');
  const all = balls();
  const vis = all.filter((b) => b.x === Math.min(...all.filter((q) => q.i === b.i).map((q) => q.x)));
  vis.sort((a, b) => a.i - b.i).forEach((b) => K.sphere(c, b.z, b.y, R, 'iron'));
  c.rect(FR.z0, BASE.H, FR.side, FR.b * 0.72, 'woodDark');
  for (const z of [FR.z0, FR.z0 + FR.side - 40]) c.rect(z, BASE.H, 40, FR.b * 0.72, 'metal');
  c.floor(-120, BASE.D + 120);

  c.dimH(0, 0, BASE.D, 0, -6 * k, { label: String(BASE.D) });
  c.dimH(FR.z0, BASE.H, FR.z0 + FR.side, BASE.H, -11.5 * k, { label: String(FR.side) });
  c.dimV(BASE.D, 0, KEG.z + KEG.rh, BASE.H + KEG.H, BASE.D + 4.5 * k, { label: String(BASE.H + KEG.H) });
  c.dimV(BASE.D, 0, KEG.z, HT, BASE.D + 9.5 * k, { label: String(HT) });
}

function top(c) {
  const k = c.k;
  const v = (z) => -z;
  // pont : bordages de 160, coutures calfatées au brai
  c.rect(0, -BASE.D, BASE.L, BASE.D, 'deck');
  for (const z of [160, 320, 480, 640]) c.line(0, v(z), BASE.L, v(z), 'pitch');
  for (const [x, z] of [[380, 0], [910, 160], [240, 320], [700, 480], [1100, 640]]) c.line(x, v(z), x, v(z + 160), 'pitch');
  for (const [x, z] of [[120, 80], [560, 240], [980, 400], [300, 560], [800, 720], [1200, 240]]) c.circle(x, v(z), 9, 'woodDark');
  // cadre
  c.rect(FR.x0, v(FR.z0 + FR.side), FR.side, FR.side, 'woodDark');
  c.rect(FR.x0 + FR.b, v(FR.z0 + FR.side - FR.b), IN, IN, 'deck');
  for (const [x, z] of [[FR.x0, FR.z0], [FR.x0 + FR.side - 40, FR.z0], [FR.x0, FR.z0 + FR.side - 40], [FR.x0 + FR.side - 40, FR.z0 + FR.side - 40]]) c.rect(x, v(z + 40), 40, 40, 'metal');
  balls().sort((a, b) => a.i - b.i).forEach((b) => K.sphere(c, b.x, v(b.z), R, 'iron'));
  // baril vu de dessus : jable, fond, mèche lovée
  c.circle(KEG.x, v(KEG.z), KEG.rb, 'wood');
  c.circle(KEG.x, v(KEG.z), KEG.rh + 4, 'hoop');
  c.circle(KEG.x, v(KEG.z), KEG.rh - 14, 'head');
  for (const dz of [-60, 0, 60]) c.line(KEG.x - Math.sqrt((KEG.rh - 14) ** 2 - dz * dz), v(KEG.z) + dz, KEG.x + Math.sqrt((KEG.rh - 14) ** 2 - dz * dz), v(KEG.z) + dz, 'detail');
  const spiral = []; for (let a = 0; a <= 640; a += 20) { const rr = 64 - (a / 640) * 34; spiral.push({ x: KEG.x + Math.cos(G.deg(a)) * rr, y: v(KEG.z) + Math.sin(G.deg(a)) * rr }); }
  X.rope(c, spiral, 16, { n: 120 });
  X.rope(c, [{ x: KEG.x + 62, y: v(KEG.z) }, { x: KEG.x + KEG.rh + 14, y: v(KEG.z) - 30 }, { x: KEG.x + KEG.rh + 26, y: v(KEG.z) - 60 }], 16);

  c.dimH(0, -BASE.D, BASE.L, -BASE.D, -BASE.D - 6 * k, { label: String(BASE.L) });
  c.dimH(FR.x0, -BASE.D, FR.x0 + FR.side, -BASE.D, -BASE.D - 11.5 * k, { label: String(FR.side) });
  c.dimH(FR.x0 + FR.side, -BASE.D, KEG.x, -BASE.D, -BASE.D - 11.5 * k, { label: String(KEG.x - FR.x0 - FR.side) });
  c.dimV(BASE.L, -BASE.D, BASE.L, 0, BASE.L + 3.5 * k, { label: String(BASE.D) });
  c.dimV(FR.x0, v(FR.z0 + FR.side), FR.x0, v(FR.z0), -5 * k, { label: String(FR.side) });
  c.text(FR.x0 + FR.side / 2, v(FR.z0) + 3 * k, `30 BOULETS Ø 141 · 4 × 4, 3 × 3, 2 × 2, 1`, { size: 2.2 });
}

// Détail A : coin du cadre, enture à mi-bois et équerre de fer (vue de dessus).
function frameCorner(c) {
  const k = c.k;
  const b = FR.b;
  c.rect(0, -b, 300, b, 'woodDark');
  c.rect(0, -300, b, 300, 'woodDark');
  c.line(0, -b, b, -b, 'hidden');
  c.line(b, -b, b, 0, 'hidden');
  c.poly([{ x: 0, y: 0 }, { x: 150, y: 0 }, { x: 150, y: -40 }, { x: 40, y: -40 }, { x: 40, y: -150 }, { x: 0, y: -150 }], 'metal');
  for (const [x, y] of [[20, -20], [120, -20], [20, -120]]) c.circle(x, y, 6, 'metal');
  c.breakLine({ x: 300, y: 4 }, { x: 300, y: -b - 4 });
  c.breakLine({ x: -4, y: -300 }, { x: b + 4, y: -300 });
  c.dimH(0, 0, b, 0, 5 * k, { label: String(b), smallSide: 'mid' });
  c.dimH(0, 0, 150, 0, 10 * k, { label: '150' });
  c.dimV(b, -b, b, 0, 300 + 5 * k, { label: String(b) });
  c.note(b / 2, -b / 2, 160, -130, 'ENTURE À MI-BOIS, CACHÉE');
  c.note(20, -100, 120, -220, 'ÉQUERRE 40 × 3, 3 RIVETS Ø 12');
}

// Détail B : groupe de trois cercles de bois liés, en coupe sur la douelle.
function hoopDetail(c) {
  const k = c.k;
  c.rect(0, -60, 22, 160, 'wood');
  X.hatch(c, K.rectD(0, -60, 22, 160), [0, -60, 22, 100], 45, 1.3 * k);
  for (let h = -1; h <= 1; h++) {
    const y = h * 18;
    c.ellipse(29, y, 7, 7, 'hoop');
    X.hatch(c, K.circleD(29, y, 7), [21, y - 8, 37, y + 8], -45, 1.1 * k);
  }
  c.rect(36, -30, 4, 60, 'rope');
  c.breakLine({ x: -3, y: 100 }, { x: 25, y: 100 });
  c.breakLine({ x: -3, y: -60 }, { x: 25, y: -60 });
  c.dimV(29, -25, 29, 25, 60, { label: '50' });
  c.dimV(29, -7, 29, 7, 75, { label: 'Ø 14', smallSide: 'mid' });
  c.dimH(0, 100, 22, 100, 100 + 4 * k, { label: '22', smallSide: 'mid' });
  c.note(38, 20, 90, 70, 'LIGATURE OSIER');
  c.note(10, -45, 70, -80, 'DOUELLE 22');
}

const Z = (id, mats, day, uv, fr, en, ref, uvNote, tech, finish, extra = {}) => ({ id, mats, day, uv, name: { fr, en }, ref, uvNote, tech, finish, ...extra });

module.exports = {
  id: '03', key: 'boulets', size: 'S',
  name: { fr: 'Pyramide de boulets et baril de poudre', en: 'Cannonball pyramid and powder keg' },
  intro: {
    fr: "Trente boulets de 24 livres empilés comme à bord, dans leur cadre, à côté d'un petit baril de poudre lié de cercles de bois. Le tout pose sur un fragment de pont calfaté. Sous la lumière noire, chaque boulet est dessiné par un reflet bleu froid, et le mot POUDRE s'allume en rouge.",
    en: 'Thirty 24-pound balls stacked as on board, in their frame, beside a small powder keg bound with wooden hoops. All on a caulked deck fragment. Under blacklight each ball is drawn by a cold blue glint and the word POUDRE glows red.',
  },
  overall: { L: BASE.L, W: BASE.D, H: HT },
  details: [
    { n: 1, fr: '30 boulets Ø 141 en pyramide 4 × 4, pas vertical 99,7', en: '30 balls Ø 141 in a 4 × 4 pyramid, vertical pitch 99.7' },
    { n: 2, fr: 'Cadre à boulets 688 × 688, battens 60 × 60 (détail A)', en: 'Shot frame 688 × 688, 60 × 60 battens (detail A)' },
    { n: 3, fr: '4 équerres de fer aux angles du cadre', en: '4 iron corner plates on the frame' },
    { n: 4, fr: 'Baril H 460, Ø bouge 360, Ø fond 300, 24 douelles', en: 'Keg H 460, bilge Ø 360, head Ø 300, 24 staves' },
    { n: 5, fr: '4 groupes de 3 cercles de bois Ø 14 liés (détail B)', en: '4 groups of 3 bound wooden hoops Ø 14 (detail B)' },
    { n: 6, fr: 'Pochoir POUDRE sur le flanc', en: 'POUDRE stencil on the side' },
    { n: 7, fr: 'Mèche lente Ø 16 lovée sur le fond, un bout pendant', en: 'Ø 16 slow match coiled on the head, one end hanging' },
    { n: 8, fr: 'Fragment de pont 1300 × 800 × 50, bordages de 160 calfatés', en: 'Deck fragment 1300 × 800 × 50, caulked 160 planks' },
  ],
  data: [
    { k: { fr: 'Encombrement', en: 'Overall size' }, v: `${BASE.L} × ${BASE.D} × ${HT}` },
    { k: { fr: 'Éléments', en: 'Parts' }, v: { fr: 'Un seul bloc sur son socle', en: 'One block on its base' } },
    { k: { fr: 'Poids visé', en: 'Target weight' }, v: { fr: '45 kg max', en: '45 kg max' } },
    { k: { fr: 'Charge', en: 'Load' }, v: { fr: 'On peut marcher sur le pont : 120 kg. Pas d’escalade sur la pyramide', en: 'The deck may be stepped on: 120 kg. No climbing on the pyramid' } },
    { k: { fr: 'Fixation', en: 'Fixing' }, v: { fr: '4 vis dans le sol par le pont, têtes noyées sous bouchons', en: '4 floor screws through the deck, heads under plugs' } },
    { k: { fr: 'Électricité', en: 'Electrics' }, v: { fr: 'Aucune', en: 'None' } },
    { k: { fr: 'Quantité', en: 'Quantity' }, v: '1' },
  ],
  notes: [
    { fr: 'Les boulets sont collés entre eux et au cadre : aucun boulet ne se détache ni ne roule.', en: 'The balls are bonded to each other and to the frame: none comes loose or rolls.' },
    { fr: 'Cercles du baril en bois (pas de fer près de la poudre).', en: 'Keg hoops in wood (no iron near the powder).' },
  ],
  fab: { front: 'front', left: 'end', top: 'top', colFree: 72 },
  detailViews: {
    corner: { title: { fr: 'Coin du cadre', en: 'Frame corner' }, bbox: [-20, -310, 320, 120], pad: { l: 6, r: 22, t: 6, b: 6 }, draw: frameCorner },
    hoop: { title: { fr: 'Cercles de bois', en: 'Wooden hoops' }, bbox: [-10, -95, 200, 130], pad: { l: 6, r: 6, t: 8, b: 6 }, draw: hoopDetail },
  },
  paint: {
    views: ['front', 'end'],
    zones: [
      Z('P1', ['iron'], '#26292d', '#0b0c10', 'Boulets', 'Cannonballs', { fr: 'fonte, noir RAL 9005', en: 'cast iron, black RAL 9005' }, { fr: 'le noir reste noir, un reflet bleu dessine chaque boulet', en: 'black stays black, a blue glint draws each ball' }, { fr: 'rouille RAL 8023 entre les boulets, reflet bleu fluo UV brossé sur le haut', en: 'RAL 8023 rust between the balls, fluorescent blue glint dry-brushed on top' }, { fr: 'satiné', en: 'satin' }),
      Z('P2', ['woodDark'], '#4a3a2c', '#0b0908', 'Cadre', 'Frame', { fr: 'bois brun sépia RAL 8014', en: 'sepia brown wood RAL 8014' }, { fr: 'ne fluoresce pas', en: 'does not glow' }, { fr: 'teinte unie, arêtes usées', en: 'flat colour, worn edges' }, { fr: 'mat', en: 'matt' }),
      Z('P3', ['metal'], '#3c4045', '#0d0e11', 'Équerres', 'Corner plates', { fr: 'fer, gris RAL 7024', en: 'iron, grey RAL 7024' }, { fr: 'ne fluoresce pas', en: 'does not glow' }, { fr: 'rouille brossée autour des rivets', en: 'rust dry-brushed around the rivets' }, { fr: 'satiné', en: 'satin' }),
      Z('P4', ['deck', 'pitch'], '#6e6558', '#100e0c', 'Pont', 'Deck', { fr: 'bordé gris vieilli RAL 7006, coutures au brai noir', en: 'weathered grey planks RAL 7006, black pitch seams' }, { fr: 'ne fluoresce pas', en: 'does not glow' }, { fr: 'lavis gris clair dans le fil, brai noir brillant dans les coutures', en: 'light grey wash in the grain, glossy black pitch in the seams' }, { fr: 'mat', en: 'matt' }, { colors: { pitch: { day: '#111111', uv: '#000000' } } }),
      Z('P5', ['wood', 'head'], '#7a553b', '#20120a', 'Baril', 'Keg', { fr: 'chêne, base RAL 8024', en: 'oak, base RAL 8024' }, { fr: 'sombre, arêtes des douelles en orange', en: 'dark, stave edges in orange' }, { fr: 'glacis brun dans les joints, brossage orange fluo sur les arêtes', en: 'brown glaze in the joints, fluorescent orange dry-brush on the edges' }, { fr: 'mat', en: 'matt' }),
      Z('P6', ['hoop'], '#a8865a', '#ff9a3c', 'Cercles de bois', 'Wooden hoops', { fr: 'osier écorcé, beige RAL 1001', en: 'peeled willow, beige RAL 1001' }, { fr: 'orange doux', en: 'soft orange' }, { fr: 'glacis orange fluo UV dilué, ligatures plus sombres', en: 'diluted fluorescent orange glaze, darker bindings' }, { fr: 'mat', en: 'matt' }),
      Z('P7', ['stencil'], '#c93a2a', '#ff3b2f', 'Pochoir POUDRE', 'POUDRE stencil', { fr: 'rouge vermillon', en: 'vermilion red' }, { fr: 'rouge vif', en: 'bright red' }, { fr: 'rouge fluo UV au pochoir sur sous-couche blanche, bords usés', en: 'fluorescent UV red through a stencil over white, worn edges' }, { fr: 'mat', en: 'matt' }),
      Z('P8', ['rope'], '#b89a66', '#ffb24d', 'Mèche', 'Slow match', { fr: 'chanvre naturel', en: 'natural hemp' }, { fr: 'orange doux', en: 'soft orange' }, { fr: 'glacis orange fluo dilué, bout noirci', en: 'diluted fluorescent orange glaze, blackened tip' }, { fr: 'mat', en: 'matt' }),
    ],
    uvLines: { glint: '#4a7dff', fine: '#ff7a1a' },
  },
  views: {
    front: { title: { fr: 'Vue de face', en: 'Front view' }, bbox: [-30, 0, BASE.L + 30, HT], pad: { l: 13, r: 6, t: 15, b: 25 }, paintPad: { l: 10, r: 10, t: 15, b: 13 }, draw: front },
    end: { title: { fr: 'Vue de gauche', en: 'Left view' }, bbox: [-30, 0, BASE.D + 30, HT], pad: { l: 6, r: 14, t: 15, b: 25 }, paintPad: { l: 10, r: 10, t: 15, b: 13 }, draw: end },
    top: { title: { fr: 'Vue de dessus', en: 'Top view' }, bbox: [-30, -BASE.D, BASE.L + 30, 0], pad: { l: 13, r: 8, t: 6, b: 24 }, draw: top },
  },
};
