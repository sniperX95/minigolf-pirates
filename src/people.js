// Silhouettes humaines d'échelle, de face, debout. Proportions anthropométriques en fraction de la stature.
// Adulte : homme de 1830. Enfant : environ 5 ans, 1100 (le parcours accueille dès 3 ans).
const G = require('./geo');
const { union } = require('./parts');

const BODY = {
  adult: {
    head: { cy: 0.936, rx: 0.044, ry: 0.064 },
    neck: { y0: 0.82, y1: 0.89, hw: 0.031 },
    torso: [[0.031, 0.885], [0.036, 0.842], [0.088, 0.828], [0.122, 0.808], [0.128, 0.775], [0.106, 0.735], [0.1, 0.68], [0.088, 0.622], [0.094, 0.565], [0.101, 0.52], [0.097, 0.475]],
    crotch: 0.468,
    legOut: [[0.101, 0.5], [0.094, 0.42], [0.072, 0.3], [0.068, 0.22], [0.05, 0.08], [0.046, 0.045]],
    legIn: [[0.006, 0.468], [0.012, 0.42], [0.013, 0.3], [0.016, 0.22], [0.02, 0.08], [0.02, 0.045]],
    foot: { cx: 0.04, hw: 0.034, h: 0.045 },
    arm: [[0.118, 0.795], [0.126, 0.705], [0.128, 0.625], [0.124, 0.555], [0.12, 0.49], [0.118, 0.44], [0.114, 0.392]],
    armW: [0.052, 0.046, 0.042, 0.038, 0.03, 0.044, 0.03],
  },
  child: {
    head: { cy: 0.905, rx: 0.068, ry: 0.093 },
    neck: { y0: 0.77, y1: 0.83, hw: 0.04 },
    torso: [[0.04, 0.83], [0.045, 0.79], [0.09, 0.775], [0.118, 0.76], [0.12, 0.73], [0.103, 0.69], [0.098, 0.64], [0.09, 0.59], [0.094, 0.53], [0.097, 0.49], [0.093, 0.45]],
    crotch: 0.44,
    legOut: [[0.097, 0.47], [0.09, 0.39], [0.074, 0.27], [0.07, 0.19], [0.055, 0.07], [0.052, 0.045]],
    legIn: [[0.008, 0.44], [0.014, 0.39], [0.016, 0.27], [0.018, 0.19], [0.022, 0.07], [0.022, 0.045]],
    foot: { cx: 0.044, hw: 0.036, h: 0.045 },
    arm: [[0.11, 0.755], [0.12, 0.67], [0.123, 0.6], [0.12, 0.535], [0.117, 0.475], [0.115, 0.43], [0.112, 0.39]],
    armW: [0.062, 0.054, 0.05, 0.046, 0.036, 0.052, 0.036],
  },
};

// Dessine une silhouette de stature H centrée en x, pieds au sol (y = 0).
function figure(c, x, H, kind = 'adult') {
  const B = BODY[kind];
  const P = (p, sg = 1) => ({ x: x + sg * p[0] * H, y: p[1] * H });
  const shapes = [];
  // tête
  shapes.push({ ellipse: [x, B.head.cy * H, B.head.rx * H, B.head.ry * H] });
  // cou
  shapes.push({ rect: [x - B.neck.hw * H, B.neck.y0 * H, 2 * B.neck.hw * H, (B.neck.y1 - B.neck.y0) * H] });
  // buste : contour droit puis gauche en miroir
  const right = B.torso.map((p) => P(p, 1));
  const left = B.torso.slice().reverse().map((p) => P(p, -1));
  shapes.push({ d: G.crD([...right, P([0, B.crotch + 0.01]), ...left], true, 0.5) });
  // jambes
  for (const sg of [1, -1]) {
    const out = B.legOut.map((p) => P(p, sg));
    const inn = B.legIn.slice().reverse().map((p) => P(p, sg));
    shapes.push({ d: G.crD([...out, ...inn], true, 0.5) });
    // pied vu de face : semelle arrondie légèrement tournée vers l'extérieur
    const f = B.foot;
    shapes.push({ d: G.crD([P([f.cx - f.hw, f.h], sg), P([f.cx + f.hw, f.h], sg), P([f.cx + f.hw * 1.25, 0.012], sg), P([f.cx + f.hw * 0.9, 0], sg), P([f.cx - f.hw * 0.9, 0], sg), P([f.cx - f.hw * 1.1, 0.012], sg)], true, 0.6) });
    // bras
    const pts = B.arm.map((p) => P(p, sg));
    const rb = G.ribbon(pts, (u) => {
      const i = Math.min(B.armW.length - 2, Math.floor(u * (B.armW.length - 1)));
      const t = u * (B.armW.length - 1) - i;
      return G.lerp(B.armW[i], B.armW[i + 1], t) * H;
    }, 48, { roundEnd: true });
    shapes.push({ d: rb.d });
  }
  union(c, 'figure', shapes);
}

// Les deux silhouettes côte à côte : renvoie la largeur occupée (monde).
function scaleFigures(c, x0, o = {}) {
  const A = o.adult || 1830, C = o.child || 1100;
  const wa = 0.27 * A, wc = 0.26 * C;
  figure(c, x0 + wa / 2, A, 'adult');
  figure(c, x0 + wa + 0.08 * A + wc / 2, C, 'child');
  return wa + 0.08 * A + wc;
}

module.exports = { figure, scaleFigures, BODY };
