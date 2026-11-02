// Teintes du cahier : chaque zone de peinture d'une fiche reçoit un code RAL Classic, celui du nuancier le plus proche
// de sa teinte de jour (CIEDE2000), et une peinture UV quand elle doit s'allumer sous la lumière noire.
// Le nuancier vient de src/data/ral-classic.json (tools/colors/ral-import.js).
// Une zone peut imposer : ral (code de base), baseLabel et chips, uvLabel et uvChips (pierres de plusieurs couleurs).
// Les peintures UV se nomment par leur teinte : les six fluorescents RAL (1026, 2005, 2007, 3024, 3026, 6038) sont des
// couleurs de jour dont la réponse sous lumière noire n'est documentée nulle part ; l'usine propose son produit UV-A.
const RAL = require('./data/ral-classic.json').colours;

function hexToLab(hex) {
  const v = hex.replace('#', '');
  const c = [0, 2, 4].map((i) => parseInt(v.slice(i, i + 2), 16) / 255).map((u) => (u <= 0.04045 ? u / 12.92 : ((u + 0.055) / 1.055) ** 2.4));
  const X = (0.4124564 * c[0] + 0.3575761 * c[1] + 0.1804375 * c[2]) / 0.95047;
  const Y = 0.2126729 * c[0] + 0.7151522 * c[1] + 0.072175 * c[2];
  const Z = (0.0193339 * c[0] + 0.119192 * c[1] + 0.9503041 * c[2]) / 1.08883;
  const f = (t) => (t > 216 / 24389 ? Math.cbrt(t) : (24389 / 27 * t + 16) / 116);
  return [116 * f(Y) - 16, 500 * (f(X) - f(Y)), 200 * (f(Y) - f(Z))];
}

// CIEDE2000 (Sharma, Wu, Dalal 2005)
function de2000([L1, a1, b1], [L2, a2, b2]) {
  const rad = Math.PI / 180;
  const Cb = (Math.hypot(a1, b1) + Math.hypot(a2, b2)) / 2;
  const G = 0.5 * (1 - Math.sqrt(Cb ** 7 / (Cb ** 7 + 25 ** 7)));
  const a1p = (1 + G) * a1, a2p = (1 + G) * a2;
  const C1p = Math.hypot(a1p, b1), C2p = Math.hypot(a2p, b2);
  const hue = (b, a) => { if (a === 0 && b === 0) return 0; const x = Math.atan2(b, a) / rad; return x < 0 ? x + 360 : x; };
  const h1p = hue(b1, a1p), h2p = hue(b2, a2p);
  let dhp = 0;
  if (C1p * C2p !== 0) { dhp = h2p - h1p; if (dhp > 180) dhp -= 360; else if (dhp < -180) dhp += 360; }
  const dLp = L2 - L1, dCp = C2p - C1p, dHp = 2 * Math.sqrt(C1p * C2p) * Math.sin((dhp * rad) / 2);
  const Lbp = (L1 + L2) / 2, Cbp = (C1p + C2p) / 2;
  let hbp = h1p + h2p;
  if (C1p * C2p !== 0) { if (Math.abs(h1p - h2p) > 180) hbp += hbp < 360 ? 360 : -360; hbp /= 2; }
  const T = 1 - 0.17 * Math.cos((hbp - 30) * rad) + 0.24 * Math.cos(2 * hbp * rad) + 0.32 * Math.cos((3 * hbp + 6) * rad) - 0.2 * Math.cos((4 * hbp - 63) * rad);
  const dTh = 30 * Math.exp(-(((hbp - 275) / 25) ** 2));
  const Rc = 2 * Math.sqrt(Cbp ** 7 / (Cbp ** 7 + 25 ** 7));
  const Sl = 1 + (0.015 * (Lbp - 50) ** 2) / Math.sqrt(20 + (Lbp - 50) ** 2), Sc = 1 + 0.045 * Cbp, Sh = 1 + 0.015 * Cbp * T;
  const Rt = -Math.sin(2 * dTh * rad) * Rc;
  return Math.sqrt((dLp / Sl) ** 2 + (dCp / Sc) ** 2 + (dHp / Sh) ** 2 + Rt * (dCp / Sc) * (dHp / Sh));
}

// Le RAL le plus proche d'une teinte de jour, hors fluorescents, nacrés et aluminium.
function nearest(hex) {
  const lab = hexToLab(hex);
  let best = null;
  for (const k of Object.keys(RAL)) {
    if (/Luminous|Pearl|aluminium/i.test(RAL[k].en)) continue;
    const d = de2000(lab, RAL[k].lab);
    if (!best || d < best.de) best = { code: k, de: d };
  }
  return best;
}

function hsl(hex) {
  const v = hex.replace('#', ''); const [r, g, b] = [0, 2, 4].map((i) => parseInt(v.slice(i, i + 2), 16) / 255);
  const mx = Math.max(r, g, b), mn = Math.min(r, g, b), l = (mx + mn) / 2, d = mx - mn;
  if (!d) return { h: 0, s: 0, l };
  const s = d / (1 - Math.abs(2 * l - 1));
  let h = mx === r ? ((g - b) / d) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
  h *= 60; if (h < 0) h += 360;
  return { h, s, l };
}

const fr = (v) => (v && (v.fr || v)) || '';
const NAMED = {
  jaune: { fr: 'Jaune fluo UV', en: 'UV fluorescent yellow', hex: '#F2FF3A' },
  orange: { fr: 'Orange fluo UV', en: 'UV fluorescent orange', hex: '#FF8A1F' },
  rouge: { fr: 'Rouge fluo UV', en: 'UV fluorescent red', hex: '#FF2A3A' },
  vert: { fr: 'Vert fluo UV', en: 'UV fluorescent green', hex: '#39FF5A' },
  blanc: { fr: 'Blanc fluo UV', en: 'UV fluorescent white', hex: '#F4F6FF' },
  bleu: { fr: 'Bleu fluo UV', en: 'UV fluorescent blue', hex: '#3D6BFF' },
  cyan: { fr: 'Cyan fluo UV', en: 'UV fluorescent cyan', hex: '#2DE6FF' },
  rose: { fr: 'Rose fluo UV', en: 'UV fluorescent pink', hex: '#FF3FB4' },
  violet: { fr: 'Violet fluo UV', en: 'UV fluorescent violet', hex: '#9B3DFF' },
};
const pick = (k) => ({ label: { fr: NAMED[k].fr, en: NAMED[k].en }, hex: NAMED[k].hex });
// Teinte sous UV d'une zone qui s'allume en entier.
function byHue(hex) {
  const { h, s, l } = hsl(hex);
  if (s < 0.35 || l > 0.9) return 'blanc';
  if (h >= 330 || h < 12) return 'rouge';
  if (h < 40) return 'orange';
  if (h < 70) return 'jaune';
  if (h < 170) return 'vert';
  if (h < 200) return 'cyan';
  if (h < 265) return 'bleu';
  if (h < 290) return 'violet';
  return 'rose';
}
// Une zone sombre sous UV peut garder des arêtes qui s'allument : sa note le dit (« arêtes en orange »).
const ACCENT = [[/cyan/i, 'cyan'], [/orange|rouille/i, 'orange'], [/jaune|or chaud/i, 'jaune'], [/vert/i, 'vert'], [/rouge/i, 'rouge'],
  [/rose/i, 'rose'], [/violet/i, 'violet'], [/bleu/i, 'bleu'], [/blanc/i, 'blanc']];

function uvPaint(z) {
  if (z.uvLabel) return { label: z.uvLabel, hex: z.uv, hexes: z.uvChips };
  if (hsl(z.uv).l >= 0.25) return { ...pick(byHue(z.uv)), accent: false };
  const hit = ACCENT.find(([re]) => re.test(fr(z.uvNote)));
  return hit ? { ...pick(hit[1]), accent: true } : null;
}

const METALS = [[/laiton/i, 'Laiton métallisé', 'Metallic brass'], [/bronze/i, 'Bronze métallisé', 'Metallic bronze'],
  [/cuivre/i, 'Cuivre métallisé', 'Metallic copper'], [/acier|alumin|argent/i, 'Acier métallisé', 'Metallic steel'], [/./, 'Or métallisé', 'Metallic gold']];

// Ce que le cahier imprime pour une zone : la teinte de base (code RAL ou métal) et la peinture UV.
// Un code écrit dans la teinte (« chêne noirci, RAL 8022 ») est un choix de l'auteur : il passe avant le plus proche.
function spec(z) {
  const words = [z.name, z.ref, z.tech].map(fr).join(' ');
  const code = z.ral || (fr(z.ref).match(/RAL (\d{4})/) || [])[1];
  // « or » seul ne suffit pas : un plumage « jaune d'or » n'est pas un métal
  const metal = /métallis/i.test(`${fr(z.ref)} ${fr(z.tech)}`) || (!code && /\b(laiton|bronze|cuivre)\b/i.test(`${fr(z.name)} ${fr(z.ref)}`));
  let base;
  if (z.baseLabel) {
    base = { label: z.baseLabel, hex: z.day, hexes: z.chips, de: 0 };
  } else if (metal) {
    const m = METALS.find(([re]) => re.test(words));
    base = { label: { fr: m[1], en: m[2] }, hex: z.day, de: 0 };
  } else {
    const b = code ? { code, de: de2000(hexToLab(z.day), RAL[code].lab) } : nearest(z.day);
    base = { code: b.code, hex: RAL[b.code].hex, de: b.de };
  }
  return { base, uv: uvPaint(z) };
}

// La teinte décrite en clair, sans le code que la colonne RAL porte déjà.
const plain = (s) => s.replace(/\s*,?\s*RAL \d{4}/g, '').trim();

module.exports = { RAL, hexToLab, de2000, nearest, uvPaint, spec, plain };
