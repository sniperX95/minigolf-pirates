// 01 · Le Galion : trois-mâts posé sur un socle de vagues, la piste passe sous la coque.
const G = require('../geo');
const X = require('../parts');

// --- Cotes de référence (mm) ---
const WL = 500;          // flottaison (dessus du socle de vagues)
const BASE = { x0: -300, x1: 6300, h: 450, half: 1600 };
const TUN = { x0: 2400, x1: 3500, h: 300 };   // passage de la balle sous la coque
const BEAM = 2200;
const MAST = { miz: { x: 1050, foot: 2450, top: 3600 }, main: { x: 2950, foot: 1750, top: 4300, hune: 3050 }, fore: { x: 4850, foot: 2100, top: 3950, hune: 2900 } };
const BOW = 5800, STERN = -150, SPRIT_TIP = 7400;

// Lisse de plat-bord (dessus de rambarde), avec les décrochements de gaillards.
const RAIL = [[-150, 2550], [700, 2510], [1400, 2470], [1400, 2150], [1480, 2120], [2400, 1960], [3000, 1930], [3700, 1960], [4150, 2030], [4150, 2230], [5000, 2280], [5750, 2330]];
const smooth = (pts) => (x) => {
  const p = G.toPts(pts);
  for (let i = 1; i < p.length; i++) if (x <= p[i].x) { const t = (x - p[i - 1].x) / (p[i].x - p[i - 1].x); return G.lerp(p[i - 1].y, p[i].y, (1 - Math.cos(t * Math.PI)) / 2); }
  return p[p.length - 1].y;
};
const waleA = smooth([[-200, 1060], [1400, 985], [3000, 935], [4500, 990], [5900, 1130]]);
const waleB = (x) => waleA(x) + 470;
const sheerS = smooth([[-200, 2580], [1300, 2480], [1450, 2160], [3000, 1950], [4100, 2060], [4250, 2260], [5900, 2350]]);

function hullD() {
  const top = G.polyD(RAIL, false);
  const bow = G.crD([[5750, 2330], [5860, 1900], [5845, 1400], [5765, 900], [5600, WL]], false).replace(/^M[^C]*/, '');
  const stern = G.crD([[140, WL], [60, 800], [-40, 1300], [-130, 2000], [-150, 2550]], false).replace(/^M[^C]*/, '');
  return `${top}${bow}L${G.fx(140)} ${G.fy(WL)}${stern}Z`;
}

function mast(c, x, y0, y1, w0, w1) {
  c.poly([{ x: x - w0 / 2, y: y0 }, { x: x - w1 / 2, y: y1 }, { x: x + w1 / 2, y: y1 }, { x: x + w0 / 2, y: y0 }], 'woodDark');
  c.line(x, y0 + 40, x, y1 - 20, c.uv ? 'detail' : 'fine');
}

function shrouds(c, x, yTop, xs, yCh, rat = true) {
  const lines = xs.map((xx) => [{ x: xx, y: yCh }, { x, y: yTop }]);
  lines.forEach(([a, b]) => c.line(a.x, a.y, b.x, b.y, 'rig'));
  if (rat) {
    const xa = xs[0], xb = xs[xs.length - 1];
    for (let y = yCh + 220; y < yTop - 120; y += 240) {
      const t = (y - yCh) / (yTop - yCh);
      c.line(G.lerp(xa, x, t), y, G.lerp(xb, x, t), y, 'rig');
    }
  }
}

function profile(c) {
  // ---- socle de vagues et tunnel ----
  const baseTop = [];
  for (let x = BASE.x0; x <= BASE.x1; x += 150) baseTop.push({ x, y: BASE.h + Math.sin(x / 260) * 28 + Math.sin(x / 97) * 12 });
  c.poly([{ x: BASE.x0, y: 0 }, ...baseTop, { x: BASE.x1, y: 0 }], 'water');
  c.clip(G.polyD([{ x: BASE.x0, y: 0 }, ...baseTop, { x: BASE.x1, y: 0 }]), () => {
    for (let y = 90; y < BASE.h; y += 110) {
      const pts = []; for (let x = BASE.x0; x <= BASE.x1; x += 120) pts.push({ x, y: y + Math.sin(x / 180 + y) * 22 });
      c.curve(pts, c.uv ? 'detailCool' : 'fine');
    }
  });
  // ---- coque ----
  const hd = hullD();
  c.path(hd, 'wood');
  X.strakes(c, { x0: -200, x1: 5900, top: sheerS, bottom: () => WL - 30, n: 17, clipD: hd, seed: 4, plankLen: 1300 });
  // couples (membrures) visibles en léger relief
  c.clip(hd, () => { for (let x = 300; x < 5600; x += 450) c.line(x, WL, x, sheerS(x) - 60, c.uv ? 'grain' : 'grain'); });
  // préceintes
  c.clip(hd, () => {
    X.wale(c, waleA, -250, 5950, 95, 'trim');
    X.wale(c, waleB, -250, 5950, 80, 'trim');
    X.wale(c, (x) => waleA(x) - 230, -250, 5950, 40, 'woodDark');
  });
  // lisse de plat-bord
  for (let i = 1; i < RAIL.length; i++) {
    const [a, b] = [RAIL[i - 1], RAIL[i]];
    if (a[0] === b[0]) continue;
    c.poly([{ x: a[0], y: a[1] + 25 }, { x: b[0], y: b[1] + 25 }, { x: b[0], y: b[1] - 45 }, { x: a[0], y: a[1] - 45 }], 'trim');
  }
  // balustres des gaillards
  for (let x = -60; x < 1380; x += 120) { const y = G.lerp(2550, 2470, (x + 150) / 1550); c.rect(x - 14, y - 170, 28, 120, 'woodLight', {}, 10); }
  for (let x = 4230; x < 5700; x += 120) { const y = G.lerp(2230, 2330, (x - 4150) / 1600); c.rect(x - 14, y - 150, 28, 100, 'woodLight', {}, 10); }
  // sabords et canons
  const ports = [1880, 2400, 2920, 3440, 3960, 4620];
  ports.forEach((px) => {
    const y = (waleA(px) + waleB(px)) / 2;
    const slope = (waleA(px + 50) - waleA(px - 50)) / 100;
    X.gunport(c, px, y, 250, 220, { ang: (Math.atan(slope) * 180) / Math.PI });
  });
  // galerie de poupe
  const gal = [[140, 1660], [930, 1660], [960, 1760], [960, 2330], [900, 2420], [170, 2420], [110, 2330], [110, 1760]];
  c.poly(G.toPts(gal), 'woodLight');
  c.path(G.crD([[160, 1660], [330, 1560], [520, 1480], [710, 1560], [880, 1660]], false) + 'Z', 'trim');
  X.skull(c, 520, 1585, 150, { mat: 'bone' });
  [300, 535, 770].forEach((wx) => {
    c.glow('gM', () => c.path(G.P().M(wx - 80, 1840).L(wx - 80, 2120).A(80, 80, 0, 0, 1, wx + 80, 2120).L(wx + 80, 1840).Z().d(), 'led'));
    c.path(G.P().M(wx - 80, 1840).L(wx - 80, 2120).A(80, 80, 0, 0, 1, wx + 80, 2120).L(wx + 80, 1840).Z().d(), 'none', { fill: 'none', stroke: c.uv ? '#ffb35c' : '#1b1b1b', 'stroke-width': c.k * 0.3 });
    c.line(wx, 1840, wx, 2200, 'iron'); c.line(wx - 80, 2000, wx + 80, 2000, 'iron');
  });
  c.rect(110, 2330, 850, 90, 'trim');
  for (let x = 160; x < 930; x += 110) c.circle(x, 2375, 22, 'gold');
  // fanal de poupe
  X.lantern(c, -60, 2600, 470);
  // ancre au bossoir + chaîne
  X.anchor(c, 5400, 1010, 760, { span: 0.4, stock: 0.32 });
  X.chain(c, [{ x: 5400, y: 1780 }, { x: 5480, y: 1700 }, { x: 5600, y: 1660 }], 70);
  c.circle(5610, 1650, 55, 'iron'); c.circle(5610, 1650, 30, 'black');
  // planche de nom
  c.rect(4470, 1850, 1070, 140, 'black', {}, 30);
  c.rect(4490, 1868, 1030, 104, 'none', { fill: 'none', stroke: c.uv ? '#ffd21a' : '#1b1b1b', 'stroke-width': c.uv ? 12 : c.k * 0.2 }, 20);
  c.paintText(5005, 1882, 'FUN GALAXY', { size: 86, spacing: 16 });
  // ---- mâture ----
  mast(c, MAST.main.x, MAST.main.foot, MAST.main.hune + 80, 210, 150);
  mast(c, MAST.main.x, MAST.main.hune - 120, MAST.main.top, 130, 70);
  mast(c, MAST.fore.x, MAST.fore.foot, MAST.fore.hune + 80, 190, 140);
  mast(c, MAST.fore.x, MAST.fore.hune - 120, MAST.fore.top, 120, 65);
  mast(c, MAST.miz.x, MAST.miz.foot, MAST.miz.top, 150, 80);
  // haubans
  shrouds(c, MAST.main.x, MAST.main.hune, [2620, 2730, 2840, 3060, 3170, 3280], 1990);
  shrouds(c, MAST.fore.x, MAST.fore.hune, [4560, 4660, 4760, 4950, 5050, 5140], 2290);
  shrouds(c, MAST.miz.x, 3400, [820, 920, 1180, 1280], 2520);
  shrouds(c, MAST.main.x, 4150, [2650, 3250], MAST.main.hune + 40);
  shrouds(c, MAST.fore.x, 3820, [4600, 5100], MAST.fore.hune + 40);
  // étais
  c.line(MAST.main.x, MAST.main.hune, MAST.fore.x, 2200, 'rig');
  c.line(MAST.main.x, 4200, MAST.fore.x, 3850, 'rig');
  c.line(MAST.fore.x, MAST.fore.hune, 6600, 2450, 'rig');
  c.line(MAST.fore.x, 3880, 7300, 2620, 'rig');
  c.line(MAST.miz.x, 3550, MAST.main.x, 2500, 'rig');
  // hunes
  c.rect(MAST.main.x - 380, MAST.main.hune, 760, 70, 'woodDark');
  c.rect(MAST.main.x - 330, MAST.main.hune + 70, 660, 210, 'wood');
  for (let x = MAST.main.x - 300; x <= MAST.main.x + 300; x += 100) c.line(x, MAST.main.hune + 70, x, MAST.main.hune + 280, 'detail');
  c.rect(MAST.fore.x - 320, MAST.fore.hune, 640, 60, 'woodDark');
  // voiles (rabattues dans le plan, convention de plan de voilure)
  X.squareSail(c, { xl: 1850, xr: 4050, yt: 2900, yb: 2060, belly: 130, panels: 7, reef: 1, jolly: true, seed: 3 });
  X.squareSail(c, { xl: 2200, xr: 3700, yt: 3950, yb: 3170, belly: 110, panels: 6, reef: 2, taper: 120, seed: 8, holes: 1 });
  X.squareSail(c, { xl: 3980, xr: 5720, yt: 2850, yb: 2340, belly: 100, panels: 6, reef: 1, seed: 12, holes: 1 });
  X.squareSail(c, { xl: 4220, xr: 5480, yt: 3720, yb: 3040, belly: 90, panels: 5, reef: 2, taper: 100, seed: 15 });
  // vergues
  [[1800, 4100, 2900], [2150, 3750, 3950], [3930, 5770, 2850], [4170, 5530, 3720]].forEach(([a, b, y]) => c.rect(a, y - 30, b - a, 60, 'woodDark', {}, 30));
  // voile latine d'artimon
  const lat = [{ x: 330, y: 2760 }, { x: 1790, y: 3560 }, { x: 1180, y: 2640 }];
  c.path(G.crD([lat[0], { x: 1060, y: 3170 }, lat[1]], false) + G.crD([lat[1], { x: 1520, y: 3020 }, lat[2]], false).replace(/^M[^C]*/, '') + G.crD([lat[2], { x: 760, y: 2660 }, lat[0]], false).replace(/^M[^C]*/, '') + 'Z', 'sail');
  for (let t = 0.2; t < 0.95; t += 0.16) { const a = G.lerpP(lat[0], lat[1], t); c.line(a.x, a.y, G.lerp(lat[2].x, a.x, 0.25), G.lerp(lat[2].y, a.y, 0.25), c.uv ? 'detailCool' : 'fine'); }
  c.line(260, 2720, 1860, 3600, 'woodDark', { 'stroke-width': c.uv ? 50 : c.k * 0.9 });
  // beaupré et civadière
  c.poly([{ x: 5600, y: 2100 }, { x: SPRIT_TIP, y: 2600 }, { x: SPRIT_TIP, y: 2680 }, { x: 5600, y: 2250 }], 'woodDark');
  X.squareSail(c, { xl: 6150, xr: 7050, yt: 2340, yb: 1820, belly: 80, panels: 4, reef: 0, seed: 21 });
  c.rect(6100, 2310, 1000, 50, 'woodDark', {}, 25);
  figurehead(c);
  // bannières
  X.jollyRoger(c, 2060, 4040, 820, 540, { seed: 5, holes: 2 });
  c.poly([{ x: MAST.fore.x, y: 3950 }, { x: 4200, y: 3900 }, { x: MAST.fore.x, y: 3850 }], 'gemRed');
  c.poly([{ x: MAST.miz.x, y: 3600 }, { x: 560, y: 3560 }, { x: MAST.miz.x, y: 3510 }], 'gemCyan');
  // ---- vagues sculptées devant la flottaison ----
  X.wavesBand(c, BASE.x0 - 50, BASE.x1 + 80, 300, 360, { n: 9, seed: 6 });
  X.waveCurl(c, 5450, 380, 820, 520, { dir: 1 });
  // tunnel (ouverture vue de face)
  c.path(G.P().M(TUN.x0, 0).L(TUN.x0, TUN.h - 60).Q(TUN.x0, TUN.h, TUN.x0 + 60, TUN.h).L(TUN.x1 - 60, TUN.h).Q(TUN.x1, TUN.h, TUN.x1, TUN.h - 60).L(TUN.x1, 0).Z().d(), 'black');
  c.path(G.P().M(TUN.x0 - 70, 0).L(TUN.x0 - 70, TUN.h).Q(TUN.x0 - 70, TUN.h + 80, TUN.x0 + 20, TUN.h + 80).L(TUN.x1 - 20, TUN.h + 80).Q(TUN.x1 + 70, TUN.h + 80, TUN.x1 + 70, TUN.h).L(TUN.x1 + 70, 0).L(TUN.x1, 0).L(TUN.x1, TUN.h - 60).Q(TUN.x1, TUN.h, TUN.x1 - 60, TUN.h).L(TUN.x0 + 60, TUN.h).Q(TUN.x0, TUN.h, TUN.x0, TUN.h - 60).L(TUN.x0, 0).Z().d(), 'foam');
  X.laneBorderElev(c, TUN.x0 - 120, TUN.x0, { L: 120 });
  X.laneBorderElev(c, TUN.x1, TUN.x1 + 120, { L: 120 });
  X.ball(c, 2950);
  X.barnacles(c, [[600, 620], [660, 660], [1700, 600], [3900, 640], [3960, 610], [5200, 660]], 22, 4);
  c.floor(BASE.x0 - 400, SPRIT_TIP + 200);

  // ---- cotes ----
  const k = c.k;
  c.dimH(BASE.x0, 0, SPRIT_TIP, 2600, -15 * k);
  c.dimH(BASE.x0, 0, BASE.x1, 0, -9.5 * k);
  c.dimH(BASE.x0, 0, TUN.x0, 0, -4 * k);
  c.dimH(TUN.x0, 0, TUN.x1, 0, -4 * k, { label: '1100 tunnel' });
  c.dimH(STERN, 2550, BOW, 2330, MAST.main.top + 8 * k, { label: '5950 coque' });
  c.dimV(SPRIT_TIP, 0, SPRIT_TIP, 2680, SPRIT_TIP + 7 * k);
  const LX = SPRIT_TIP + 15 * k;
  [[MAST.main.top, '+4300'], [MAST.fore.top, '+3950'], [MAST.miz.top, '+3600'], [2550, '+2550'], [1930, '+1930'], [WL, '+500']].forEach(([y, t]) => c.level(LX, y, t, { len: 9 }));
  c.line(MAST.main.x, MAST.main.top, LX, MAST.main.top, 'axis');
  c.line(MAST.fore.x, MAST.fore.top, LX, MAST.fore.top, 'axis');
  c.line(MAST.miz.x, MAST.miz.top, MAST.main.x - 120, MAST.miz.top, 'axis');
  c.dimV(BASE.x0, 0, BASE.x0, 2550, BASE.x0 - 8 * k);
  c.dimV(BASE.x0, 0, BASE.x0, BASE.h, BASE.x0 - 3 * k);
  // repères de détail
  c.tag(1, 2400, 4320, 1700, 4700);
  c.tag(2, 2350, 2600, 1350, 3350);
  c.tag(3, MAST.main.x + 300, MAST.main.hune + 150, 3650, 3350);
  c.tag(4, 900, 3000, 300, 3350);
  c.tag(5, 535, 2000, -400, 1800);
  c.tag(6, -60, 2900, -600, 3150);
  c.tag(7, 2920, 1220, 2650, 700 + 0 * k);
  c.tag(8, 4300, waleB(4300), 4300, 1350);
  c.tag(9, 1200, 1300, 1300, 800);
  c.tag(10, 2720, 2300, 2300, 3200);
  c.tag(11, 6600, 2100, 6900, 1500);
  c.tag(12, 6100, 2000, 6550, 1650);
  c.tag(13, 5400, 1300, 5000, 700);
  c.tag(14, 5300, 2100, 5650, 2900);
  c.tag(15, 4400, 450, 4700, 120 + 0 * k);
  c.tag(16, 2700, 150, 1950, -2 * k + 0);
}

// Vue de proue : largeur, gréement, sabords de chaque bord, tunnel en pointillé.
function bow(c) {
  const H = BASE.half;
  c.poly([{ x: -H, y: 0 }, { x: -H, y: BASE.h }, { x: H, y: BASE.h }, { x: H, y: 0 }], 'water');
  // tunnel en vue longitudinale (caché sous la coque)
  c.line(-H, TUN.h, H, TUN.h, 'hidden');
  // coque (maître-couple et gaillards)
  const hullFront = [[-950, WL], [-1100, 1200], [-1080, 1700], [-960, 2100], [-880, 2330], [-780, 2560], [780, 2560], [880, 2330], [960, 2100], [1080, 1700], [1100, 1200], [950, WL]];
  c.path(G.crD(hullFront, false) + 'Z', 'wood');
  c.clip(G.crD(hullFront, false) + 'Z', () => {
    for (let y = WL + 120; y < 2560; y += 120) c.line(-1200, y, 1200, y, 'detail');
    X.wale(c, () => 960, -1200, 1200, 95, 'trim');
    X.wale(c, () => 1430, -1200, 1200, 80, 'trim');
  });
  // canons qui dépassent de chaque bord
  for (const sg of [-1, 1]) {
    c.rect(sg > 0 ? 1080 : -1400, 1130, 320, 150, 'iron', {}, 40);
    c.circle(sg * 1400, 1205, 95, 'iron');
    c.circle(sg * 1400, 1205, 48, 'black');
  }
  // étrave, figure de proue, beaupré en bout
  c.rect(-70, WL, 140, 1900, 'woodDark', {}, 30);
  c.path(G.crD([[-90, 1800], [0, 2060], [90, 1800], [60, 1600], [-60, 1600]], true), 'skin');
  c.circle(0, 2140, 72, 'skin');
  c.circle(0, 2200, 75, 'woodDark');
  // mâts alignés
  c.poly([{ x: -105, y: 1750 }, { x: -35, y: MAST.main.top }, { x: 35, y: MAST.main.top }, { x: 105, y: 1750 }], 'woodDark');
  // haubans en éventail
  for (const sg of [-1, 1]) {
    [1080, 1000, 920].forEach((z) => c.line(sg * z, 1990, 0, MAST.main.hune, 'rig'));
    [1000, 860].forEach((z) => c.line(sg * z, 2290, 0, MAST.fore.hune, 'rig'));
    c.line(sg * 380, MAST.main.hune, 0, 4150, 'rig');
  }
  // voiles vues de face : misaine devant, grand-voile qui dépasse
  X.squareSail(c, { xl: -1100, xr: 1100, yt: 2900, yb: 2060, belly: 60, panels: 7, reef: 1, seed: 3 });
  X.squareSail(c, { xl: -750, xr: 750, yt: 3950, yb: 3170, belly: 50, panels: 6, reef: 2, taper: 60, seed: 8 });
  X.squareSail(c, { xl: -900, xr: 900, yt: 2850, yb: 2230, belly: 50, panels: 6, reef: 1, seed: 12, jolly: true });
  X.squareSail(c, { xl: -630, xr: 630, yt: 3720, yb: 3040, belly: 40, panels: 5, reef: 2, taper: 50, seed: 15 });
  X.squareSail(c, { xl: -450, xr: 450, yt: 2340, yb: 1820, belly: 40, panels: 4, reef: 0, seed: 21 });
  [[-1150, 1150, 2900], [-800, 800, 3950], [-950, 950, 2850], [-680, 680, 3720], [-500, 500, 2335]].forEach(([a, b, y]) => c.rect(a, y - 30, b - a, 60, 'woodDark', {}, 30));
  c.rect(-380, MAST.main.hune, 760, 70, 'woodDark');
  X.lantern(c, 0, 2600, 470);
  X.wavesBand(c, -H - 40, H + 40, 300, 330, { n: 4, seed: 2 });
  // piste qui traverse (bordures vues de profil)
  c.rect(-H - 700, 0, 700, 100, 'rock', {}, 14);
  c.rect(H, 0, 700, 100, 'rock', {}, 14);
  X.ball(c, -H - 400);
  X.ballPath(c, [{ x: -H - 600, y: 60 }, { x: -H - 200, y: 60 }]);
  c.floor(-H - 800, H + 800);
  const k = c.k;
  c.dimH(-H, 0, H, 0, -7 * k);
  c.dimH(-1100, 1200, 1100, 1200, 4300 + 5 * k, { label: `${BEAM} (bau)` });
  c.dimH(-1100, 2900, 1100, 2900, 4300 + 11 * k);
  c.dimV(H, 0, H, BASE.h, H + 6 * k);
  c.dimV(-H, 0, -H, TUN.h, -H - 6 * k);
  c.tag(17, H - 200, BASE.h, H + 300, BASE.h + 500);
}

// Vue de dessus : emprise du socle, coque, mâts, vergues, piste qui traverse.
function plan(c) {
  const H = BASE.half;
  // socle en rectangle arrondi organique, crêtes de vagues en relief
  const baseD = G.crD([[BASE.x0, -H + 200], [BASE.x0 + 300, -H], [2000, -H - 20], [4500, -H + 10], [BASE.x1 - 250, -H], [BASE.x1, -H + 300], [BASE.x1 + 20, 0], [BASE.x1, H - 300], [BASE.x1 - 250, H], [4500, H - 10], [2000, H + 20], [BASE.x0 + 300, H], [BASE.x0, H - 200], [BASE.x0 - 20, 0]], true);
  c.path(baseD, 'water');
  c.clip(baseD, () => {
    for (let i = 0; i < 26; i++) {
      const x = BASE.x0 + 150 + (i % 13) * 510 + (i > 12 ? 250 : 0);
      const z = i > 12 ? H - 220 : -H + 220;
      c.curve([{ x: x - 200, y: z }, { x, y: z + (i > 12 ? -90 : 90) }, { x: x + 200, y: z }], c.uv ? 'detailCool' : 'fine');
    }
  });
  // piste et bordures : pleines hors socle, cachées dessous
  for (const [z0, z1] of [[-H - 700, -H], [H, H + 700]]) {
    c.rect(TUN.x0 - 120, z0, 120, z1 - z0, 'rock', {}, 10);
    c.rect(TUN.x1, z0, 120, z1 - z0, 'rock', {}, 10);
  }
  c.line(TUN.x0, -H, TUN.x0, H, 'hidden');
  c.line(TUN.x1, -H, TUN.x1, H, 'hidden');
  // coque
  const deck = [[STERN, -820], [300, -1020], [1500, -1100], [3500, -1100], [4800, -900], [5500, -500], [5800, 0], [5500, 500], [4800, 900], [3500, 1100], [1500, 1100], [300, 1020], [STERN, 820]];
  c.path(G.crD(deck, true, 0.8), 'wood');
  const inner = deck.map(([x, z]) => [x + (x < 2000 ? 90 : x > 4000 ? -60 : 0), z * 0.9]);
  c.path(G.crD(inner, true, 0.8), 'woodLight');
  c.clip(G.crD(inner, true, 0.8), () => { for (let z = -1100; z < 1100; z += 110) c.line(-200, z, 5800, z, 'detail'); });
  c.line(1400, -1000, 1400, 1000, 'detail'); c.line(4150, -930, 4150, 930, 'detail');
  // caillebotis, cabestan
  [[2150, 2650], [3250, 3650]].forEach(([a, b]) => { c.rect(a, -300, b - a, 600, 'woodDark'); for (let x = a + 60; x < b; x += 70) c.line(x, -300, x, 300, 'detail'); for (let z = -240; z < 300; z += 70) c.line(a, z, b, z, 'detail'); });
  c.circle(3900, 0, 190, 'wood'); c.circle(3900, 0, 70, 'iron');
  // canons de chaque bord
  [1880, 2400, 2920, 3440, 3960, 4620].forEach((x) => { for (const sg of [-1, 1]) c.rect(x - 60, sg > 0 ? 1050 : -1350, 120, 300, 'iron', {}, 40); });
  // vergues brassées carré et mâts
  [[MAST.main.x, 1100], [MAST.fore.x, 950]].forEach(([x, hw]) => c.rect(x - 35, -hw, 70, hw * 2, 'woodDark', {}, 30));
  c.rect(300, -35, 1500, 70, 'woodDark', {}, 30);
  [[MAST.miz.x, 75], [MAST.main.x, 105], [MAST.fore.x, 95]].forEach(([x, r]) => { c.circle(x, 0, r * 2.4, 'woodDark'); c.circle(x, 0, r, 'wood'); });
  c.rect(5600, -75, SPRIT_TIP - 5600, 150, 'woodDark', {}, 60);
  c.rect(6600, -500, 60, 1000, 'woodDark', {}, 25);
  // trappes de visite du tunnel
  for (const sg of [-1, 1]) c.rect(TUN.x0 + 350, sg > 0 ? H - 450 : -H + 50, 400, 400, 'mech');
  X.ballPath(c, [{ x: 2950, y: -H - 600 }, { x: 2950, y: -H - 100 }, { x: 2950, y: H + 100 }, { x: 2950, y: H + 600 }]);
  X.ball(c, 2950, -H - 450);
  const k = c.k;
  c.dimH(BASE.x0, -H, SPRIT_TIP, 0, -H - 700 - 7 * k);
  c.dimH(BASE.x0, -H, BASE.x1, -H, -H - 700 - 2.5 * k);
  // positions des mâts et du tunnel depuis l'arrière du socle
  const yc = H + 700 + 4 * k;
  [[BASE.x0, MAST.miz.x], [MAST.miz.x, MAST.main.x], [MAST.main.x, MAST.fore.x]].forEach(([a, b]) => c.dimH(a, 0, b, 0, yc + 6 * k));
  c.dimH(BASE.x0, H, TUN.x0, H + 700, yc);
  c.dimH(TUN.x0, H + 700, TUN.x1, H + 700, yc);
  c.dimV(BASE.x1, -H, BASE.x1, H, SPRIT_TIP + 7 * k);
  c.dimV(SPRIT_TIP, -1100, SPRIT_TIP, 1100, SPRIT_TIP + 2.5 * k, { label: `${BEAM} bau` });
  c.line(3300, 1100, SPRIT_TIP + 300, 1100, 'axis'); c.line(3300, -1100, SPRIT_TIP + 300, -1100, 'axis');
  c.dimH(TUN.x0 + 350, H - 450, TUN.x0 + 750, H - 450, H - 450 - 3 * k, { label: '400', smallSide: 'mid' });
  c.note(MAST.main.x + 120, 0, MAST.main.x + 900, -H - 300, 'grand mât Ø 210');
  c.tag(17, TUN.x0 + 550, -H + 250, TUN.x0 + 1500, -H - 400);
  c.tag(16, TUN.x0 + 60, -H - 350, TUN.x0 - 700, -H - 450);
}

// Figure de proue : sirène sculptée penchée sous le beaupré.
function figurehead(c) {
  // console dorée sous la figure
  c.path(G.crD([[5835, 1520], [5930, 1560], [6010, 1650], [6040, 1760], [5990, 1720], [5920, 1640], [5840, 1600]], true), 'trim');
  // queue écaillée, nageoire en bas
  const tail = [{ x: 5770, y: 1290 }, { x: 5760, y: 1390 }, { x: 5815, y: 1500 }, { x: 5885, y: 1620 }, { x: 5945, y: 1740 }];
  const rb = G.ribbon(tail, (u) => G.lerp(55, 175, u), 50, { roundEnd: false });
  c.path(rb.d, 'scale');
  c.clip(rb.d, () => {
    for (let i = 2; i < rb.frames.length - 2; i += 3) {
      const f = rb.frames[i];
      for (const o of [-0.3, 0.3]) {
        const p = G.add(f.p, G.mul(f.n, o * 70));
        c.path(G.P().M(p.x - 22, p.y).Q(p.x, p.y - 28, p.x + 22, p.y).d(), c.uv ? 'detailCool' : 'fine');
      }
    }
  });
  c.path(G.crD([[5770, 1300], [5690, 1250], [5650, 1170], [5740, 1210], [5790, 1250], [5830, 1180], [5880, 1150], [5840, 1240]], true), 'scale');
  // buste
  c.path(G.crD([[5925, 1775], [6030, 1790], [6065, 1880], [6120, 1950], [6115, 2020], [6085, 2060], [6015, 2045], [5980, 1955], [5935, 1860]], true), 'skin');
  c.ellipse(6098, 1960, 36, 26, 'gold', {}, 25);
  // bras replié vers l'étrave
  const arm = G.ribbon([{ x: 6060, y: 2010 }, { x: 5990, y: 1975 }, { x: 5915, y: 1905 }], (u) => G.lerp(52, 36, u), 20);
  c.path(arm.d, 'skin');
  // tête levée, chevelure qui file le long du beaupré
  c.circle(6128, 2118, 66, 'skin');
  c.path(G.crD([[6185, 2125], [6205, 2105], [6190, 2080]], false), c.uv ? 'detailPink' : 'detail');
  const hair = G.ribbon([{ x: 6110, y: 2175 }, { x: 6020, y: 2190 }, { x: 5930, y: 2150 }, { x: 5850, y: 2080 }, { x: 5800, y: 1990 }], (u) => G.lerp(95, 22, u), 40);
  c.path(hair.d, 'gemPink');
  c.curve([{ x: 6090, y: 2180 }, { x: 5980, y: 2165 }, { x: 5880, y: 2100 }], c.uv ? 'detailPink' : 'fine');
}

// Détail A : demi-coupe transversale sur l'axe du tunnel (bord bâbord).
function detailTunnel(c) {
  const H = BASE.half;
  // dalle du socle au-dessus du tunnel, coupée
  c.rect(-H, TUN.h, H + 100, BASE.h - TUN.h, 'water');
  c.rect(-H, TUN.h, H + 100, BASE.h - TUN.h, 'none', { fill: 'url(#hatch)' });
  // trappe de visite dans la dalle
  c.rect(-H + 60, TUN.h, 400, BASE.h - TUN.h, 'mech');
  c.line(-H + 60, BASE.h + 6, -H + 460, BASE.h + 6, 'mechLine');
  // coque au-dessus (coupée en tête par un trait de rupture)
  const hull = [[-1080, 1250], [-1100, 1150], [-1020, 820], [-760, 600], [-380, 515], [100, 500]];
  c.path(G.crD(hull, false) + `L${G.fx(100)} ${G.fy(1250)}Z`, 'wood');
  c.path(G.crD(hull, false) + `L${G.fx(100)} ${G.fy(1250)}Z`, 'none', { fill: 'url(#hatch)', opacity: 0.5 });
  c.poly([{ x: -1150, y: 1250 }, { x: -700, y: 1250 }, { x: -650, y: 1300 }, { x: -600, y: 1200 }, { x: -550, y: 1250 }, { x: 150, y: 1250 }], 'detail', {}, false);
  // bordures de piste à l'entrée, balle dans le tunnel
  c.rect(-H - 600, 0, 600, 100, 'rock', {}, 12);
  X.ball(c, -H + 500);
  c.line(-H, 0, -H, TUN.h, 'detail');
  c.floor(-H - 650, 150);
  const k = c.k;
  c.dimV(-H, 0, -H, TUN.h, -H - 4 * k);
  c.dimV(100, 0, 100, BASE.h, 100 + 5 * k);
  c.dimV(-H - 600, 0, -H - 600, 100, -H - 600 - 3 * k, { label: '100', smallSide: 'mid' });
  c.dimH(-H + 60, BASE.h, -H + 460, BASE.h, BASE.h + 5 * k, { label: '400' });
  c.note(-H + 500, 21, -H + 900, 820, 'balle Ø 42,7');
  c.note(-H + 260, BASE.h, -H - 200, 1050, 'trappe 400 × 400');
  c.note(-700, 600, -300, 1500, 'coque');
  c.text(-500, 120, '← tunnel : 3200 au total →', { size: 2.2 });
}

module.exports = {
  id: '01', key: 'galion',
  name: { fr: 'Le Galion', en: 'The Galleon' },
  intro: {
    fr: "La pièce maîtresse du parcours : un galion pirate trois-mâts posé sur une mer sculptée. La piste passe sous la coque, d'un bord à l'autre. C'est l'équivalent pirate de la mezzanine LABO de Libramont : la structure qu'on voit en entrant.",
    en: 'The centrepiece of the course: a three-masted pirate galleon resting on a sculpted sea. The lane runs under the hull from one side to the other. It is the structure players see first when they walk in.',
  },
  heroCaption: { fr: 'Élévation bâbord · rendu lumière noire', en: 'Port elevation · blacklight render' },
  overall: { L: 7700, W: 3200, H: 4300 },
  inGame: [
    { fr: 'La balle passe sous le navire dans un tunnel droit : passage libre 1100 × 300, longueur 3200.', en: 'The ball runs under the ship through a straight tunnel: clear opening 1100 × 300, length 3200.' },
    { fr: 'Sol du tunnel = sol de la salle, sans marche ni pente.', en: 'Tunnel floor = room floor, no step, no slope.' },
    { fr: 'Le navire repose sur un socle de vagues de 450 de haut qui ferme les côtés.', en: 'The ship rests on a 450 high wave plinth that closes the sides.' },
    { fr: 'Deux trappes de visite 400 × 400 sur le dessus du socle pour récupérer une balle.', en: 'Two 400 × 400 access hatches on top of the plinth to retrieve a ball.' },
  ],
  effects: [
    { fr: 'Fenêtres de la galerie de poupe et fanal : éclairage LED blanc chaud.', en: 'Stern gallery windows and lantern: warm white LED lighting.' },
    { fr: 'Option : capteur dans le tunnel, coup de canon sonore et flash orange dans les sabords.', en: 'Option: sensor in the tunnel triggers a cannon sound and an orange flash in the gun ports.' },
    { fr: 'Pièces fixes, aucune pièce mobile à la portée des joueurs.', en: 'Fixed parts only, nothing moving within players’ reach.' },
  ],
  palette: [
    { name: 'Or UV', hex: '#ffd21a' }, { name: 'Orange UV', hex: '#ff6a00' }, { name: 'Blanc UV', hex: '#f2f6ff' },
    { name: 'Cyan UV', hex: '#00f0ff' }, { name: 'Bleu UV', hex: '#2f6bff' }, { name: 'Magenta UV', hex: '#ff2bd6' },
    { name: 'Rouge UV', hex: '#ff2340' }, { name: 'Violet nuit (fond)', hex: '#2a1546' },
  ],
  details: [
    { n: 1, fr: 'Pavillon noir 820 × 540 en tête de grand mât', en: 'Jolly Roger flag 820 × 540 at the main masthead' },
    { n: 2, fr: 'Grand-voile 2200 × 840, tête de mort peinte', en: 'Main course 2200 × 840 with painted skull' },
    { n: 3, fr: 'Hune de grand mât avec garde-corps', en: 'Main top platform with rail' },
    { n: 4, fr: "Voile latine d'artimon", en: 'Lateen mizzen sail' },
    { n: 5, fr: 'Galerie de poupe : 3 fenêtres cintrées éclairées', en: 'Stern gallery: 3 arched lit windows' },
    { n: 6, fr: 'Fanal de poupe, hauteur 470', en: 'Stern lantern, height 470' },
    { n: 7, fr: 'Sabords 250 × 220, mantelets ouverts, bouches de canon (6 par bord)', en: 'Gun ports 250 × 220, lids open, cannon muzzles (6 per side)' },
    { n: 8, fr: 'Préceintes en relief, peintes or', en: 'Raised wales, painted gold' },
    { n: 9, fr: 'Bordé : planches et clous apparents', en: 'Planking with visible nails' },
    { n: 10, fr: 'Haubans et enfléchures en cordage', en: 'Shrouds and ratlines in rope' },
    { n: 11, fr: 'Beaupré et civadière', en: 'Bowsprit and spritsail' },
    { n: 12, fr: 'Figure de proue : sirène', en: 'Figurehead: mermaid' },
    { n: 13, fr: 'Ancre au bossoir avec chaîne, hauteur 760', en: 'Anchor at the cathead with chain, height 760' },
    { n: 14, fr: 'Planche de nom (texte au choix de Fun Galaxy)', en: 'Name board (text to be confirmed)' },
    { n: 15, fr: 'Socle de vagues sculptées et écume, hauteur 450', en: 'Sculpted wave plinth with foam, height 450' },
    { n: 16, fr: 'Tunnel de la balle, passage libre 1100 × 300', en: 'Ball tunnel, clear opening 1100 × 300' },
    { n: 17, fr: 'Trappes de visite 400 × 400 (balle coincée)', en: 'Access hatches 400 × 400 (stuck ball)' },
  ],
  notes: [
    { fr: "Voiles carrées dessinées rabattues dans le plan sur l'élévation (convention de plan de voilure).", en: 'Square sails drawn folded into the elevation plane (sail plan convention).' },
    { fr: 'Hauteur des mâts à ajuster à la hauteur sous plafond (garder 300 de garde).', en: 'Mast heights to suit the ceiling height (keep 300 clearance).' },
    { fr: 'Arêtes arrondies sur tout ce qui est à hauteur d’enfant.', en: 'Rounded edges on everything within children’s reach.' },
  ],
  hero: { view: 'profile', bbox: [-700, -1500, 7900, 4800] },
  pages: [
    { views: ['profile'] },
    { views: ['plan'] },
    { views: ['bow'], legend: true, details: true, notes: true },
  ],
  views: {
    profile: { title: { fr: 'Élévation bâbord', en: 'Port elevation' }, bbox: [-500, 0, 7750, 4700], pad: { l: 20, r: 40, t: 16, b: 26 }, draw: profile },
    bow: { title: { fr: 'Vue de proue', en: 'Bow view' }, bbox: [-2400, 0, 2400, 4700], pad: { l: 16, r: 16, t: 18, b: 16 }, draw: bow },
    plan: { title: { fr: 'Vue de dessus', en: 'Plan view' }, bbox: [-500, -2300, 7750, 2300], pad: { l: 16, r: 22, t: 26, b: 20 }, floor: false, draw: plan },
  },
  detailViews: [{ title: { fr: 'demi-coupe sur le tunnel', en: 'half-section through tunnel' }, scale: 25, bbox: [-1950, 0, -250, 1350], draw: detailTunnel }],
};
