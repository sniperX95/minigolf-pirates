// 01 · Tonneau de rhum couché sur son chantier (petite pièce, grandeur réelle).
// Fût de 200 L au gabarit standard : longueur 889, Ø bouge 640, Ø des bouts 533.
// Repère : x le long du fût (bout côté robinet en x = 0), y vers le haut, z vers l'avant.
const G = require('../geo');
const X = require('../parts');

const L = 889, RB = 320, RH = 266.5;            // longueur, demi-diamètres bouge / bout
const AX = 505;                                   // hauteur d'axe : dessous du fût à 185
const ST = 25;                                    // épaisseur des douelles
const JAB = 22;                                   // retrait du fond derrière le bout des douelles
const HOOPS = [[18, 45], [165, 45], [300, 50]];  // depuis chaque bout : départ, largeur
const r = (x) => { const t = x / L; return RH + (RB - RH) * (1 - (2 * t - 1) ** 2); };
const SAD = { x: [154.5, 734.5], w: 90, z: 350, top: 330, base: 90 };
const RS = r(SAD.x[0] - SAD.w / 2) + 4;            // rayon de la découpe des berceaux
const RAIL = { x0: 69.5, x1: 819.5, z: 260, w: 90, h: 90 };
const TAP = { y: 360, out: 120 };
const BUNG = { x: L / 2, d0: 50, d1: 56, h: 20 };
const HT = AX + RB + BUNG.h;                      // 840 hors tout
const FONT_ST = "Stencil, 'Bahnschrift Condensed', Impact, sans-serif";
const FONT_BR = "'Bookman Old Style', Georgia, serif";

const hoopsAll = () => HOOPS.flatMap(([p, w]) => [[p, w], [L - p - w, w]]);
const profile = (sign, x0 = 0, x1 = L, n = 40) => {
  const pts = [];
  for (let i = 0; i <= n; i++) { const x = G.lerp(x0, x1, i / n); pts.push({ x, y: sign * r(x) }); }
  return pts;
};
// contour du fût en élévation (yc = hauteur d'axe ; 0 pour la vue de dessus)
const outline = (yc) => [...profile(1).map((p) => ({ x: p.x, y: yc + p.y })), ...profile(-1).reverse().map((p) => ({ x: p.x, y: yc + p.y }))];

function staves(c, yc, d) {
  c.clip(d, () => {
    for (let i = 1; i < 16; i++) {
      const s = Math.sin(G.deg(-90 + i * (180 / 16)));
      const ex = c.uvf ? { 'stroke-opacity': G.R(0.08 + 0.8 * Math.max(0, s) ** 1.5) } : {};
      c.poly(profile(1).map((p) => ({ x: p.x, y: yc + p.y * s })), 'fine', ex, false);
    }
    const rr = G.rng(7);
    for (let i = 0; i < 22; i++) {
      const y0 = yc + (rr() * 2 - 1) * RB * 0.86;
      const xa = 40 + rr() * (L - 380), len = 110 + rr() * 240;
      c.curve([{ x: xa, y: y0 }, { x: xa + len / 2, y: y0 + (rr() - 0.5) * 7 }, { x: xa + len, y: y0 + (rr() - 0.5) * 4 }], 'grain');
    }
  });
}

function hoopBands(c, yc, { rivets = true, hatch = true } = {}) {
  for (const [xa, w] of hoopsAll()) {
    const top = profile(1, xa, xa + w, 6).map((p) => ({ x: p.x, y: yc + p.y + 3 }));
    const bot = profile(-1, xa, xa + w, 6).map((p) => ({ x: p.x, y: yc + p.y - 3 }));
    const band = [...top, ...bot.reverse()];
    c.poly(band, 'iron');
    if (hatch) X.hatch(c, G.polyD(band), [xa, yc - RB - 4, xa + w, yc + RB + 4], 90, 1.15 * c.k);
    X.shade(c, G.polyD(band), [xa, yc - RB - 4, xa + w, yc + RB + 4], { side: 'bottom', frac: 0.5, dark: 0.3, hi: 0.12 });
    if (rivets) c.circle(xa + w / 2, yc + r(xa + w / 2) * 0.7, 6, 'iron');
  }
}

// Robinet de face (de profil sur l'élévation) : tout ce qui sort du bout des douelles, x <= 0.
function tapSide(c, y) {
  c.rect(-62, y - 17, 62, 34, 'brass');                  // corps Ø 34
  c.rect(-12, y - 20, 12, 40, 'brass', {}, 3);           // bague
  c.rect(-96, y - 24, 36, 48, 'brass', {}, 8);           // boisseau Ø 48
  const sp = G.ribbon([{ x: -88, y: y - 18 }, { x: -100, y: y - 40 }, { x: -106, y: y - 64 }], () => 24, 20, { roundEnd: false });
  c.path(sp.d, 'brass');                                  // bec
  c.ellipse(-106, y - 64, 12, 4, 'black');
  c.rect(-83, y + 24, 10, 34, 'brass');                  // tige de la clé
  c.rect(-87, y + 58, 18, 16, 'brass', {}, 5);           // clé vue par la tranche
  X.shade(c, G.polyD([{ x: -100, y: y - 24 }, { x: 0, y: y - 24 }, { x: 0, y: y + 24 }, { x: -100, y: y + 24 }]), [-100, y - 24, 0, y + 24], { side: 'bottom', frac: 0.5, dark: 0.3 });
}

function front(c) {
  const k = c.k;
  // lisse avant (la lisse arrière est cachée derrière elle)
  c.rect(RAIL.x0, 0, RAIL.x1 - RAIL.x0, RAIL.h, 'woodDark');
  X.shade(c, G.polyD([{ x: RAIL.x0, y: 0 }, { x: RAIL.x1, y: 0 }, { x: RAIL.x1, y: RAIL.h }, { x: RAIL.x0, y: RAIL.h }]), [RAIL.x0, 0, RAIL.x1, RAIL.h], { side: 'bottom', frac: 0.45, dark: 0.28 });
  for (const x of [RAIL.x0 + 30, RAIL.x1 - 30]) c.circle(x, RAIL.h / 2, 10, 'woodLight');
  // fût
  const d = G.polyD(outline(AX));
  c.path(d, 'wood');
  staves(c, AX, d);
  X.shade(c, d, [0, AX - RB, L, AX + RB], { side: 'bottom', frac: 0.46, s0: 2.6 * k, s1: 0.7 * k, dark: 0.36, hi: 0.22 });
  hoopBands(c, AX);
  c.line(0, AX - RH, 0, AX + RH, 'detail');
  c.line(L, AX - RH, L, AX + RH, 'detail');
  // bonde
  c.poly([{ x: BUNG.x - BUNG.d0 / 2, y: AX + RB - 3 }, { x: BUNG.x - BUNG.d1 / 2, y: AX + RB + BUNG.h }, { x: BUNG.x + BUNG.d1 / 2, y: AX + RB + BUNG.h }, { x: BUNG.x + BUNG.d0 / 2, y: AX + RB - 3 }], 'woodLight');
  // pochoir
  c.paintText(L / 2, AX + 4, 'RHUM', { size: 132, font: FONT_ST, weight: 400, spacing: 18, mat: 'stencil' });
  c.paintText(L / 2, AX - 104, 'X X X', { size: 66, font: FONT_ST, weight: 400, spacing: 10, mat: 'stencil' });
  tapSide(c, TAP.y);
  // berceaux, devant le fût
  for (const cx of SAD.x) {
    const sad = [{ x: cx - SAD.w / 2, y: SAD.base }, { x: cx - SAD.w / 2, y: SAD.top }, { x: cx + SAD.w / 2, y: SAD.top }, { x: cx + SAD.w / 2, y: SAD.base }];
    c.poly(sad, 'woodDark');
    X.shade(c, G.polyD(sad), [cx - SAD.w / 2, SAD.base, cx + SAD.w / 2, SAD.top], { side: 'right', frac: 0.42, dark: 0.3 });
    for (const y of [SAD.base + 40, SAD.top - 40]) c.circle(cx, y, 9, 'woodLight');
  }
  c.floor(-200, L + 140);

  // cotes
  c.dimH(-TAP.out, TAP.y - 64, L, 0, -7.5 * k, { label: String(L + TAP.out) });
  c.dimH(0, AX + RH, L, AX + RH, HT + 5.5 * k);
  c.dimV(L, 0, BUNG.x + BUNG.d1 / 2, HT, L + 12 * k, { label: String(HT) });
  c.dimV(L, 0, L, AX, L + 6.5 * k, { label: `${AX} AXE` });
  c.dimV(L, 0, L, AX - RB, L + 2.5 * k, { label: String(AX - RB) });
  c.dimV(-TAP.out, 0, -TAP.out, TAP.y, -TAP.out - 6.5 * k, { label: String(TAP.y) });
  c.dimV(0, AX - RH, 0, AX + RH, -TAP.out - 13 * k, { label: 'Ø 533' });
  // repères de nomenclature et zones de peinture
  c.tagAuto(1, 255, AX + 190, 'top');
  c.tagAuto(2, 342, AX + r(342) * 0.55, 'top');
  c.tagAuto(3, BUNG.x, AX + RB + 12, 'top');
  c.tagAuto(4, L / 2 + 150, AX + 50, 'top');
  c.tagAuto(5, -80, TAP.y + 66, 'top');
  c.tagAuto(7, SAD.x[1], SAD.top - 90, 'bottom');
  c.tagAuto(8, RAIL.x1 - 120, 45, 'bottom');
  c.zoneTag('P1', 230, AX + 200, 'top');
  c.zoneTag('P2', 342, AX + r(342) * 0.55, 'top');
  c.zoneTag('P4', L / 2 + 150, AX + 50, 'top');
  c.zoneTag('P3', -80, TAP.y + 66, 'top');
  c.zoneTag('P7', SAD.x[1], SAD.top - 90, 'bottom');
}

// Vue de gauche (premier dièdre : dessinée à droite de la face) : le bout côté robinet.
function end(c) {
  const k = c.k;
  for (const z of [-RAIL.z, RAIL.z]) c.rect(z - RAIL.w / 2, 0, RAIL.w, RAIL.h, 'woodDark');
  // bouge au fond
  c.circle(0, AX, RB, 'wood');
  X.shade(c, G.crD(G.blob(0, AX, RB, RB, 48, 0, 1), true), [-RB, AX - RB, RB, AX + RB], { side: 'right', frac: 0.35, dark: 0.32 });
  c.circle(0, AX, r(187.5) + 3, 'iron');                  // cercle de quart, visible au-dessus du berceau
  // berceau côté robinet
  const zc = Math.sqrt(RS * RS - (AX - SAD.top) ** 2);
  const sad = [{ x: -SAD.z, y: SAD.base }, { x: -SAD.z, y: SAD.top - 18 }, { x: -SAD.z + 18, y: SAD.top }];
  for (let a = 180 + G.R((Math.acos(zc / RS) * 180) / Math.PI); a <= 360 - (Math.acos(zc / RS) * 180) / Math.PI + 0.01; a += 4) {
    const t = G.deg(a);
    sad.push({ x: Math.cos(t) * RS, y: AX + Math.sin(t) * RS });
  }
  sad.push({ x: SAD.z - 18, y: SAD.top }, { x: SAD.z, y: SAD.top - 18 }, { x: SAD.z, y: SAD.base });
  c.poly(sad, 'woodDark');
  X.shade(c, G.polyD(sad), [-SAD.z, SAD.base, SAD.z, SAD.top], { side: 'right', frac: 0.3, dark: 0.3 });
  for (const z of [-SAD.z + 45, SAD.z - 45]) c.circle(z, SAD.base + 40, 9, 'woodLight');
  // bout du fût, devant le berceau
  c.circle(0, AX, r(SAD.x[0] - SAD.w / 2), 'wood');
  c.circle(0, AX, r(40.5) + 3, 'iron');                   // cercle de tête
  c.circle(0, AX, RH, 'woodLight');                      // bois de bout des douelles (jable)
  for (let i = 0; i < 32; i++) {
    const a = G.deg(i * (360 / 32) + 5.6);
    c.line(Math.cos(a) * (RH - ST), AX + Math.sin(a) * (RH - ST), Math.cos(a) * RH, AX + Math.sin(a) * RH, 'detail');
  }
  // fond en retrait, 5 pièces
  const R = RH - ST;
  const disc = G.crD(G.blob(0, AX, R, R, 56, 0, 1), true);
  c.path(disc, 'head');
  c.clip(disc, () => {
    for (const z of [-R * 0.62, -R * 0.2, R * 0.2, R * 0.62]) c.line(z, AX - R, z, AX + R, 'detail');
    // ombre portée du jable sur le fond (lumière en haut à gauche)
    c.onlyColor(() => c.path(`${G.crD(G.blob(0, AX, R, R, 56, 0, 1), true)}${G.crD(G.blob(10, AX - 10, R, R, 56, 0, 1), true)}`, 'none', { fill: '#000', 'fill-opacity': 0.28, 'fill-rule': 'evenodd', stroke: 'none' }));
  });
  c.paintText(0, AX + 92, 'TORTUGA', { size: 60, font: FONT_BR, weight: 700, spacing: 9, mat: 'brand' });
  c.paintText(0, AX + 6, '1717', { size: 84, font: FONT_BR, weight: 700, spacing: 8, mat: 'brand' });
  // robinet vu de bout
  const y = TAP.y;
  c.circle(0, y, 32, 'brass');                            // rosace sur le fond
  c.rect(-12, y - 64, 24, 46, 'brass');                  // bec
  c.ellipse(0, y - 64, 12, 4, 'black');
  c.circle(0, y, 24, 'brass');                            // boisseau
  c.circle(0, y, 9, 'brass');
  c.rect(-5, y + 24, 10, 34, 'brass');                   // tige
  c.rect(-35, y + 58, 70, 16, 'brass', {}, 6);           // clé en T
  c.floor(-SAD.z - 130, SAD.z + 130);

  c.dimH(-SAD.z, SAD.base, SAD.z, SAD.base, -7.5 * k, { label: String(2 * SAD.z) });
  c.dimDia(0, AX, RB, 36, 'Ø 640', { len: 9 });
  c.dimDia(0, AX, RH, 138, 'Ø 533', { len: 15 });
  c.dimDia(0, AX, R, 118, `Ø ${2 * R}`, { len: 26 });
  c.dimV(SAD.z, 0, SAD.z, SAD.top, SAD.z + 6 * k, { label: String(SAD.top) });
  c.dimV(SAD.z, 0, SAD.z, RAIL.h, SAD.z + 2.5 * k, { label: String(RAIL.h) });
  c.tagAuto(6, -60, AX + 150, 'top');
  c.zoneTag('P6', -120, AX - 120, 'bottom');
  c.zoneTag('P5', 70, AX + 110, 'top');
  c.zoneTag('P3', 0, y + 66, 'top');
}

// Vue de dessus (premier dièdre : sous la face). L'avant du fût est en bas.
function top(c) {
  const k = c.k;
  for (const z of [-RAIL.z, RAIL.z]) c.rect(RAIL.x0, z - RAIL.w / 2, RAIL.x1 - RAIL.x0, RAIL.w, 'woodDark');
  for (const cx of SAD.x) c.rect(cx - SAD.w / 2, -SAD.z, SAD.w, 2 * SAD.z, 'woodDark');
  const d = G.polyD(outline(0));
  c.path(d, 'wood');
  staves(c, 0, d);
  X.shade(c, d, [0, -RB, L, RB], { side: 'bottom', frac: 0.42, dark: 0.3, hi: 0.18 });
  hoopBands(c, 0, { rivets: false });
  c.line(0, -RH, 0, RH, 'detail');
  c.line(L, -RH, L, RH, 'detail');
  c.circle(BUNG.x, 0, BUNG.d0 / 2, 'woodLight');
  c.circle(BUNG.x, 0, BUNG.d1 / 2, 'woodLight');
  // robinet vu de dessus
  c.rect(-62, -17, 62, 34, 'brass');
  c.rect(-12, -20, 12, 40, 'brass', {}, 3);
  c.rect(-96, -24, 36, 48, 'brass', {}, 8);
  c.rect(-87, -35, 18, 70, 'brass', {}, 6);
  c.line(-140, 0, L + 60, 0, 'axis');

  c.dimH(-TAP.out, 0, 0, 0, SAD.z + 5 * k, { label: String(TAP.out) });
  c.dimH(SAD.x[0], SAD.z, SAD.x[1], SAD.z, SAD.z + 5 * k, { label: `${SAD.x[1] - SAD.x[0]}` });
  c.dimH(SAD.x[0] - SAD.w / 2, SAD.z, SAD.x[0] + SAD.w / 2, SAD.z, SAD.z + 5 * k, { label: String(SAD.w), smallSide: 'mid' });
  c.dimV(RAIL.x1, -SAD.z, RAIL.x1, SAD.z, L + 9 * k, { label: String(2 * SAD.z) });
  c.dimV(RAIL.x1, -RAIL.z, RAIL.x1, RAIL.z, L + 4 * k, { label: `${2 * RAIL.z}` });
  c.dimH(RAIL.x0, -RAIL.z, RAIL.x1, -RAIL.z, -SAD.z - 13 * k, { label: String(RAIL.x1 - RAIL.x0) });
  // positions des cercles depuis le bout des douelles, symétriques
  const xs = HOOPS.flatMap(([p, w]) => [p, p + w]);
  c.ordH(0, xs, xs.map(() => 0).concat([0]).map((_, i) => (i === 0 ? -RH : -r(xs[i - 1]))), -SAD.z - 2.5 * k);
  c.text(395, -SAD.z - 6.5 * k, 'CERCLES : SYM. DEPUIS CHAQUE BOUT', { size: 2.2, anchor: 'start' });
}

// Détail A : coupe verticale dans l'axe, au bout côté robinet. Origine sur l'axe du robinet.
// Le fond (24) est pris dans la rainure des douelles à 22 du bout ; le robinet traverse le fond.
function tapDetail(c) {
  const k = c.k;
  const yb = AX - RH - TAP.y;                              // dessous du bout de douelle, sous l'axe du robinet
  const bulge = r(150) - RH;
  const stave = [{ x: 0, y: yb }, { x: 0, y: yb + ST - 10 }, { x: 10, y: yb + ST }, { x: 150, y: yb + ST - bulge }, { x: 150, y: yb - bulge }];
  c.poly(stave, 'wood');
  X.hatch(c, G.polyD(stave), [0, yb - bulge - 2, 152, yb + ST + 2], 45, 1.3 * k);
  const head = [{ x: JAB, y: yb + ST - 7 }, { x: JAB + 24, y: yb + ST - 7 }, { x: JAB + 24, y: 96 }, { x: JAB, y: 96 }];
  c.poly(head, 'head');
  X.hatch(c, G.polyD(head), [JAB, yb, JAB + 24, 98], -45, 1.3 * k);
  c.breakLine({ x: JAB - 4, y: 96 }, { x: JAB + 28, y: 96 });
  c.breakLine({ x: 150, y: yb - bulge - 3 }, { x: 150, y: yb + ST - bulge + 3 });
  // cercle de tête, posé sur le bouge
  const hb = [{ x: 18, y: yb - (r(18) - RH) }, { x: 63, y: yb - (r(63) - RH) }, { x: 63, y: yb - (r(63) - RH) - 3 }, { x: 18, y: yb - (r(18) - RH) - 3 }];
  c.poly(hb, 'black');
  // robinet : rosace sur le fond, corps qui traverse le vide du jable
  c.rect(JAB - 8, -32, 8, 64, 'brass');
  c.rect(-62, -17, JAB - 8 + 62, 34, 'brass');
  c.rect(-12, -20, 12, 40, 'brass', {}, 3);
  c.rect(-96, -24, 36, 48, 'brass', {}, 8);
  const sp = G.ribbon([{ x: -88, y: -18 }, { x: -100, y: -40 }, { x: -106, y: -64 }], () => 24, 20, { roundEnd: false });
  c.path(sp.d, 'brass');
  c.ellipse(-106, -64, 12, 4, 'black');
  c.rect(-83, 24, 10, 34, 'brass');
  c.rect(-87, 58, 18, 16, 'brass', {}, 5);
  c.line(-128, 0, JAB + 44, 0, 'axis');
  c.line(0, yb - 12, 0, 96, 'hidden');
  // cotes
  c.dimH(-TAP.out + 2, -64, 0, yb - 12, yb - 9 * k, { label: String(TAP.out) });
  c.dimH(0, yb - 12, JAB, yb + ST - 7, yb - 9 * k, { label: String(JAB) });
  c.dimV(-96, -24, -96, 24, -126, { label: 'Ø 48' });
  c.dimV(-87, 0, -87, 74, -156, { label: '74' });
  c.dimV(-40, -17, -40, 17, -40, { label: 'Ø 34' });
  c.dimV(150, yb - bulge, 150, yb + ST - bulge, 150 + 5 * k, { label: String(ST) });
  // renvois, rangés dans la marge de droite et en bas à gauche
  c.note(-78, 74, -60, 112, 'CLÉ EN T 70 × 16');
  c.note(-106, -66, -90, -100, 'BEC Ø 24');
  c.note(JAB + 12, 40, 190, 60, 'FOND ÉP. 24, 5 PIÈCES');
  c.note(JAB + 12, yb + ST - 4, 190, -40, 'RAINURE 7 × 24');
  c.note(5, yb + ST - 4, -40, yb - 12, 'CHANFREIN 10 × 45°');
  c.note(40, yb - (r(40) - RH) - 2, 200, yb - 40, 'CERCLE DE TÊTE 45 × 3');
}

// Détail B : la bonde conique, coupe dans l'axe. Elle entre de 30 dans un trou Ø 50.
function bungDetail(c) {
  const k = c.k;
  const st = [{ x: -75, y: -ST }, { x: -75, y: 0 }, { x: -25, y: 0.4 }, { x: -25, y: -ST }];
  const st2 = st.map((p) => ({ x: -p.x, y: p.y }));
  for (const q of [st, st2]) {
    c.poly(q, 'wood');
    X.hatch(c, G.polyD(q), [-77, -ST - 2, 77, 4], 45, 1.3 * k);
  }
  const plug = [{ x: -23, y: -30 }, { x: -25, y: 0 }, { x: -28, y: BUNG.h - 4 }, { x: -24, y: BUNG.h }, { x: 24, y: BUNG.h }, { x: 28, y: BUNG.h - 4 }, { x: 25, y: 0 }, { x: 23, y: -30 }];
  c.poly(plug, 'woodLight');
  X.hatch(c, G.polyD(plug), [-30, -32, 30, BUNG.h + 2], -45, 1.3 * k);
  c.breakLine({ x: -75, y: 3 }, { x: -75, y: -ST - 3 });
  c.breakLine({ x: 75, y: 3 }, { x: 75, y: -ST - 3 });
  c.line(0, -40, 0, BUNG.h + 12, 'axis');
  c.dimH(-28, BUNG.h - 4, 28, BUNG.h - 4, BUNG.h + 5 * k, { label: 'Ø 56' });
  c.dimH(-23, -30, 23, -30, -30 - 6 * k, { label: 'Ø 46' });
  c.dimV(28, 0, 28, BUNG.h, 45, { label: String(BUNG.h) });
  c.dimV(-23, -30, -23, 0, -88, { label: '30' });
}

module.exports = {
  id: '01', key: 'tonneau', size: 'S',
  name: { fr: 'Tonneau de rhum', en: 'Rum barrel' },
  intro: {
    fr: "Fût de 200 litres au gabarit réel, couché sur son chantier, robinet en laiton sur le fond. Il se pose au bord d'une piste ou à l'entrée d'un trou, seul ou par trois. Sous la lumière noire, le pochoir et le robinet s'allument, les cercles découpent le bois en noir et le chantier disparaît : le fût semble flotter.",
    en: 'A full-size 200-litre barrel lying on its stand, brass tap on the head. It stands beside a lane or at a hole entrance, alone or in threes. Under blacklight the stencil and the tap light up, the hoops cut the wood in black and the stand disappears: the barrel seems to float.',
  },
  overall: { L: L + TAP.out, W: 2 * SAD.z, H: HT },
  details: [
    { n: 1, fr: '32 douelles, joints en creux 1,5, fil du bois sculpté léger', en: '32 staves, joints recessed 1.5, light carved wood grain' },
    { n: 2, fr: '6 cercles de fer 45 et 50 × 3, en relief, un rivet par cercle', en: '6 iron hoops 45 and 50 × 3, raised, one rivet each' },
    { n: 3, fr: 'Bonde conique Ø 46 à 56 dans un trou Ø 50, saillie 20 (détail B)', en: 'Tapered bung Ø 46 to 56 in a Ø 50 hole, projecting 20 (detail B)' },
    { n: 4, fr: 'Pochoir RHUM et XXX peint sur le flanc avant', en: 'RHUM and XXX stencil painted on the front side' },
    { n: 5, fr: 'Robinet en laiton avec clé en T, saillie 120 (détail A)', en: 'Brass tap with T key, projecting 120 (detail A)' },
    { n: 6, fr: 'Fond en 5 pièces, en retrait de 22 (détail A), marque TORTUGA 1717', en: 'Head in 5 boards, set back 22 (detail A), TORTUGA 1717 mark' },
    { n: 7, fr: 'Berceaux 90 × 700, découpe au rayon du fût', en: 'Saddles 90 × 700, cut to the barrel radius' },
    { n: 8, fr: 'Lisses 90 × 90 × 750, chevillées', en: 'Rails 90 × 90 × 750, pegged' },
  ],
  data: [
    { k: { fr: 'Encombrement', en: 'Overall size' }, v: `${L + TAP.out} × ${2 * SAD.z} × ${HT}` },
    { k: { fr: 'Éléments', en: 'Parts' }, v: { fr: 'Fût et chantier, livrés assemblés', en: 'Barrel and stand, delivered assembled' } },
    { k: { fr: 'Poids visé', en: 'Target weight' }, v: { fr: '40 kg max, porté à deux', en: '40 kg max, two-person lift' } },
    { k: { fr: 'Charge', en: 'Load' }, v: { fr: "Assise d'un adulte tolérée sur le bouge : 120 kg", en: 'An adult may sit on the bilge: 120 kg' } },
    { k: { fr: 'Fixation', en: 'Fixing' }, v: { fr: '4 vis dans le sol par les lisses, têtes noyées et bouchées', en: '4 floor screws through the rails, heads sunk and plugged' } },
    { k: { fr: 'Électricité', en: 'Electrics' }, v: { fr: 'Aucune', en: 'None' } },
    { k: { fr: 'Usage', en: 'Use' }, v: { fr: 'Intérieur, salle lumière noire, toucher autorisé', en: 'Indoor, blacklight room, touching allowed' } },
    { k: { fr: 'Quantité', en: 'Quantity' }, v: { fr: '1, chiffrer aussi 3', en: '1, also quote 3' } },
  ],
  notes: [
    { fr: 'Gabarit du fût : 200 L standard (longueur 889, Ø bouge 640, Ø des bouts 533). Galbe parabolique entre les bouts et le bouge.', en: 'Barrel gauge: standard 200 L (length 889, bilge Ø 640, ends Ø 533). Parabolic bulge between ends and bilge.' },
    { fr: 'Le fond est en retrait derrière le bout des douelles (détail A) : un fond plat au ras du fût est refusé.', en: 'The head sits back behind the stave ends (detail A): a flat head flush with the barrel is rejected.' },
    { fr: 'Coque creuse fermée admise. Les cercles, la bonde et le robinet restent en relief.', en: 'A closed hollow shell is accepted. Hoops, bung and tap stay in relief.' },
  ],
  fab: { front: 'front', left: 'end', top: 'top', colFree: 66 },
  detailViews: {
    tap: { title: { fr: 'Coupe sur le robinet et le jable', en: 'Section through tap and chime' }, bbox: [-130, -185, 340, 125], pad: { l: 8, r: 4, t: 8, b: 6 }, on: ['front', -40, TAP.y - 40, 110], draw: tapDetail },
    bung: { title: { fr: 'Bonde', en: 'Bung' }, bbox: [-80, -45, 80, 34], pad: { l: 12, r: 6, t: 9, b: 6 }, on: ['front', BUNG.x, AX + RB, 60], draw: bungDetail },
  },
  paint: {
    views: ['front', 'end'],
    zones: [
      { id: 'P1', mats: ['wood'], day: '#7a553b', uv: '#22130b', uvEdge: '#ff7a1a', name: { fr: 'Douelles', en: 'Staves' }, ref: { fr: 'chêne patiné, base RAL 8024', en: 'weathered oak, base RAL 8024' }, uvNote: { fr: 'le bois reste sombre, seules les arêtes brossées s’allument en orange', en: 'the wood stays dark, only the dry-brushed edges glow orange' }, tech: { fr: 'glacis brun RAL 8017 dans les joints, brossage à sec orange fluo sur les arêtes', en: 'RAL 8017 brown glaze in the joints, fluorescent orange dry-brush on the edges' }, finish: { fr: 'mat', en: 'matt' } },
      { id: 'P2', mats: ['iron'], day: '#2b2f32', uv: '#0a0a0c', name: { fr: 'Cercles et rivets', en: 'Hoops and rivets' }, ref: { fr: 'fer, gris noir RAL 7021', en: 'iron, black grey RAL 7021' }, uvNote: { fr: 'ne fluoresce pas, découpe le bois en noir', en: 'does not glow, cuts the wood in black' }, tech: { fr: 'rouille RAL 8023 brossée sur les bords et autour des rivets', en: 'RAL 8023 rust dry-brushed on the edges and around the rivets' }, finish: { fr: 'satiné', en: 'satin' } },
      { id: 'P3', mats: ['brass'], day: '#b48f3e', uv: '#e4f53a', name: { fr: 'Robinet', en: 'Tap' }, ref: { fr: 'laiton, or métallisé type RAL 1036', en: 'brass, metallic gold type RAL 1036' }, uvNote: { fr: 'jaune vif', en: 'bright yellow' }, tech: { fr: 'glacis jaune fluo UV transparent sur l’or, vert-de-gris dans les creux', en: 'transparent fluorescent yellow glaze over the gold, verdigris in the recesses' }, finish: { fr: 'brillant', en: 'gloss' } },
      { id: 'P4', mats: ['stencil'], day: '#e6dcc6', uv: '#eaf4ff', name: { fr: 'Pochoir RHUM, XXX', en: 'RHUM, XXX stencil' }, ref: { fr: 'blanc crème RAL 9001', en: 'cream white RAL 9001' }, uvNote: { fr: 'blanc lumineux, la lettre la plus forte de la pièce', en: 'bright white, the strongest glow of the piece' }, tech: { fr: 'blanc fluo UV au pochoir sur sous-couche blanche, bords usés au papier', en: 'fluorescent UV white through a stencil over a white undercoat, edges sanded worn' }, finish: { fr: 'mat', en: 'matt' } },
      { id: 'P5', mats: ['brand'], day: '#d8431e', uv: '#ff4a26', name: { fr: 'Marque TORTUGA 1717', en: 'TORTUGA 1717 mark' }, ref: { fr: 'rouge vermillon', en: 'vermilion red' }, uvNote: { fr: 'rouge orangé lumineux', en: 'bright orange red' }, tech: { fr: 'rouge fluo UV sur sous-couche blanche, au pochoir', en: 'fluorescent UV red over a white undercoat, stencilled' }, finish: { fr: 'mat', en: 'matt' } },
      { id: 'P6', mats: ['head'], day: '#9a7246', uv: '#1d130b', name: { fr: 'Fond', en: 'Head' }, ref: { fr: 'bois de bout clair, RAL 1011', en: 'light end grain, RAL 1011' }, uvNote: { fr: 'ne fluoresce pas', en: 'does not glow' }, tech: { fr: 'glacis brun dans les joints des 5 pièces', en: 'brown glaze in the joints of the 5 boards' }, finish: { fr: 'mat', en: 'matt' } },
      { id: 'P7', mats: ['woodDark', 'woodLight'], day: '#4a3a2c', uv: '#0b0908', name: { fr: 'Chantier', en: 'Stand' }, ref: { fr: 'bois brun sépia RAL 8014', en: 'sepia brown wood RAL 8014' }, uvNote: { fr: 'ne fluoresce pas, disparaît dans le noir', en: 'does not glow, vanishes in the dark' }, tech: { fr: 'teinte unie, chevilles d’un ton plus clair', en: 'flat colour, pegs one shade lighter' }, finish: { fr: 'mat', en: 'matt' } },
    ],
    uvLines: { fine: '#ff7a1a' },
  },
  views: {
    front: { title: { fr: 'Vue de face', en: 'Front view' }, bbox: [-130, 0, 900, HT], paintBox: [-130, 0, 900, HT], pad: { l: 22, r: 22, t: 17, b: 14 }, paintPad: { t: 15, b: 13 }, draw: front },
    end: { title: { fr: 'Vue de gauche', en: 'Left view' }, bbox: [-360, 0, 360, HT], paintBox: [-360, 0, 360, HT], pad: { l: 13, r: 14, t: 17, b: 14 }, paintPad: { l: 10, t: 15, b: 13 }, draw: end },
    top: { title: { fr: 'Vue de dessus', en: 'Top view' }, bbox: [-130, -360, 900, 360], pad: { l: 22, r: 22, t: 8, b: 19 }, draw: top },
  },
};
