// Vues du plan tirées de la 3D : les vues au trait de Blender (Freestyle, 1 px = 1 mm) posées à l'échelle dans le
// repère monde, les cotes et les repères dessinés par-dessus par le moteur du plan.
// Dossier : out/blender/<dir>/ (meta.json, front.png, left.png, top.png), écrit par tools/blender/lib.py line_views.
const fs = require('fs');
const path = require('path');

const OUT = path.join(__dirname, '..', 'out');
const ROW = 7;                      // pas entre deux lignes de cote, mm papier

// Repère de chaque vue (premier dièdre) : face (x, z), gauche (-y, z), dessus (x, y). Le sol est à z = 0.
function toView(key, b) {
  const [x0, y0, z0, x1, y1, z1] = b;
  if (key === 'front') return [x0, Math.max(0, z0), x1, z1];
  if (key === 'left') return [-y1, Math.max(0, z0), -y0, z1];
  return [x0, y0, x1, y1];
}
const R = (v) => Math.round(v);

function load(dir) {
  const f = path.join(OUT, 'blender', dir, 'meta.json');
  if (!fs.existsSync(f)) throw new Error(`3D pas encore rendue : ${f}`);
  const m = JSON.parse(fs.readFileSync(f, 'utf8'));
  const b = m.bbox_mm;
  const mark = (name) => {
    if (!m.marks || m.marks[name] == null) throw new Error(`repère « ${name} » absent de ${f} : relancer la scène avec ses vues`);
    return m.marks[name];
  };
  // Les tailles se prennent entre bornes arrondies, comme les cotes que le moteur tire de box : sinon le texte dit
  // 1843 là où la cote dit 1842 (bornes à -698,5 et 1144,3).
  const span = (q) => ({ L: R(q[3]) - R(q[0]), W: R(q[4]) - R(q[1]), H: R(q[5]) - R(Math.max(0, q[2])) });
  return {
    dir, m,
    overall: span(b),
    // boîte d'un repère nommé (ou de la pièce) dans le repère d'une vue
    box: (key, name) => toView(key, (name ? mark(name) : b).map(R)),
    val: (name) => R(mark(name)),
    size: (name) => span(mark(name)),
  };
}

// Cotes : fonctions (c, b) ; b = boîte de la pièce dans la vue. Rang 0 au plus près de la pièce.
const dim = {
  below: (x0, x1, row = 0, o) => (c, b) => c.dimH(x0, b[1], x1, b[1], b[1] - (8 + ROW * row) * c.k, o),
  above: (x0, x1, row = 0, o) => (c, b) => c.dimH(x0, b[3], x1, b[3], b[3] + (6 + ROW * row) * c.k, o),
  right: (y0, y1, row = 0, o) => (c, b) => c.dimV(b[2], y0, b[2], y1, b[2] + (8 + ROW * row) * c.k, o),
  left: (y0, y1, row = 0, o) => (c, b) => c.dimV(b[0], y0, b[0], y1, b[0] - (8 + ROW * row) * c.k, o),
  // repère numéroté posé sur un point de la vue, rangé en haut ou en bas par le moteur
  tag: (n, x, y, row = 'top') => (c) => c.tagAuto(n, x, y, row),
};

// Les trois vues d'un rendu, prêtes pour fabLayout : titre, boîte, marges, dessin = image + cotes.
function views(P, { titles, dims = {}, pads = {} }) {
  const out = {};
  for (const key of Object.keys(P.m.views)) {
    const w = P.m.views[key].world_mm;
    const bbox = P.box(key);
    out[key] = {
      title: titles[key], bbox, pad: pads[key],
      draw(c) {
        c.image(`blender/${P.dir}/${key}.png`, w[0], w[1], w[2], w[3]);
        (dims[key] || []).forEach((f) => f(c, bbox));
      },
    };
  }
  return out;
}

module.exports = { load, views, dim, toView };
