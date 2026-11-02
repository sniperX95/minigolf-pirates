// Pièces réutilisables : bordé, cordage, chaîne, crâne, voiles, canons, vagues, rochers...
// Toutes en coordonnées monde (mm, Y vers le haut), dessinées dans un Ctx.

const G = require('./geo');

// Contour net d'un assemblage : on trace tout avec trait, puis tout en aplat sans trait par-dessus.
function union(c, mat, shapes) {
  for (const pass of [0, 1]) {
    const ex = pass ? { stroke: 'none' } : {};
    for (const s of shapes) {
      if (s.circle) c.circle(...s.circle, mat, ex);
      else if (s.ellipse) c.ellipse(s.ellipse[0], s.ellipse[1], s.ellipse[2], s.ellipse[3], mat, ex, s.ellipse[4] || 0);
      else if (s.d) c.path(s.d, mat, ex);
      else if (s.poly) c.poly(s.poly, mat, ex);
      else if (s.rect) c.rect(...s.rect, mat, ex, s.rx || 0);
    }
  }
}

// Fil de bordé : coutures qui suivent la tonture, abouts décalés, clous.
function strakes(c, o) {
  const { x0, x1, top, bottom, n = 9, clipD, seed = 3, plankLen = 1500, nails = true, step = 60 } = o;
  const r = G.rng(seed);
  c.clip(clipD, () => {
    for (let i = 1; i < n; i++) {
      const t = i / n;
      const pts = [];
      for (let x = x0; x <= x1 + 1; x += step) pts.push({ x, y: G.lerp(top(x), bottom(x), t) });
      c.poly(pts, 'detail', {}, false);
    }
    for (let i = 0; i < n; i++) {
      const tA = i / n, tB = (i + 1) / n;
      let x = x0 + (r() * 0.9 + 0.1) * plankLen * (i % 2 ? 0.5 : 1);
      while (x < x1 - 120) {
        const yA = G.lerp(top(x), bottom(x), tA), yB = G.lerp(top(x), bottom(x), tB);
        c.line(x, yA, x, yB, 'detail');
        if (nails) {
          const yy = [G.lerp(yA, yB, 0.3), G.lerp(yA, yB, 0.7)];
          const nr = Math.max(5, Math.abs(yB - yA) * 0.06);
          for (const dx of [-38, 38]) for (const y of yy) c.circle(x + dx, y, nr, c.uv ? 'gold' : 'iron', { 'stroke-width': c.k * 0.08 });
        }
        x += plankLen * (0.75 + r() * 0.5);
      }
    }
  });
}

// Lisse ou préceinte : bande épaisse qui suit une courbe y = f(x).
function wale(c, f, x0, x1, th, mat = 'trim', step = 80) {
  const up = [], dn = [];
  for (let x = x0; x <= x1 + 1; x += step) { up.push({ x, y: f(x) + th / 2 }); dn.push({ x, y: f(x) - th / 2 }); }
  c.poly([...up, ...dn.reverse()], mat);
}

function woodGrain(c, x0, y0, x1, y1, n, seed, mat = 'grain') {
  const r = G.rng(seed);
  for (let i = 0; i < n; i++) {
    const y = G.lerp(y0, y1, (i + 0.5) / n) + (r() - 0.5) * (y1 - y0) / n;
    const pts = [];
    const amp = (y1 - y0) / n * 0.35;
    const ph = r() * 6.28;
    for (let x = x0; x <= x1; x += (x1 - x0) / 14) pts.push({ x, y: y + Math.sin(x / ((x1 - x0) / 3) + ph) * amp });
    c.curve(pts, mat);
  }
}

// Cordage : ruban + torons en diagonale.
function rope(c, pts, w, o = {}) {
  const rb = G.ribbon(pts, () => w, o.n || 60, { roundEnd: true });
  c.path(rb.d, o.mat || 'rope');
  const fr = rb.frames;
  const pitch = w * 0.9;
  const total = fr.total;
  for (let s = pitch * 0.5; s < total - pitch * 0.3; s += pitch) {
    const f = G.at(fr, s / total);
    const a = G.add(G.add(f.p, G.mul(f.n, w * 0.45)), G.mul(f.t, -w * 0.28));
    const b = G.add(G.add(f.p, G.mul(f.n, -w * 0.45)), G.mul(f.t, w * 0.28));
    c.line(a.x, a.y, b.x, b.y, c.uv ? 'detail' : 'detail');
  }
  return rb;
}

// Chaîne : maillons de face et de chant en alternance.
function chain(c, pts, linkL, o = {}) {
  const s = G.sampleCR(pts, 120);
  const fr = G.frames(s);
  const step = linkL * 0.78;
  const w = o.w || linkL * 0.6;
  let i = 0;
  for (let d = linkL * 0.5; d < fr.total - linkL * 0.4; d += step, i++) {
    const f = G.at(fr, d / fr.total);
    const ang = (Math.atan2(f.t.y, f.t.x) * 180) / Math.PI;
    if (i % 2 === 0) {
      const cx = f.p.x, cy = f.p.y;
      c.rotate(ang, cx, cy, () => {
        c.rect(cx - linkL / 2, cy - w / 2, linkL, w, o.mat || 'iron', {}, w / 2);
        c.rect(cx - linkL / 2 + w * 0.32, cy - w * 0.17, linkL - w * 0.64, w * 0.34, c.uv ? 'black' : 'black', { 'stroke-width': c.k * 0.15 }, w * 0.17);
      });
    } else {
      c.rotate(ang, f.p.x, f.p.y, () => c.rect(f.p.x - linkL / 2, f.p.y - w * 0.16, linkL, w * 0.32, o.mat || 'iron', {}, w * 0.16));
    }
  }
}

function rivets(c, pts, spacing, r, mat = 'iron') {
  const fr = G.frames(G.toPts(pts));
  for (let d = spacing / 2; d < fr.total; d += spacing) {
    const f = G.at(fr, d / fr.total);
    c.circle(f.p.x, f.p.y, r, c.uv ? 'gold' : mat, { 'stroke-width': c.k * 0.1 });
  }
}

// Os : fût + deux renflements à chaque bout.
function boneShapes(a, b, w) {
  const d = G.norm(G.sub(b, a)), n = G.perp(d);
  const r = w * 0.62;
  const shapes = [];
  const quad = [G.add(a, G.mul(n, w / 2)), G.add(b, G.mul(n, w / 2)), G.add(b, G.mul(n, -w / 2)), G.add(a, G.mul(n, -w / 2))];
  shapes.push({ poly: quad });
  for (const e of [a, b]) {
    const out = e === a ? -1 : 1;
    const base = G.add(e, G.mul(d, out * r * 0.25));
    shapes.push({ circle: [base.x + n.x * r * 0.62, base.y + n.y * r * 0.62, r] });
    shapes.push({ circle: [base.x - n.x * r * 0.62, base.y - n.y * r * 0.62, r] });
  }
  return shapes;
}
function bone(c, a, b, w, mat = 'bone') { union(c, mat, boneShapes(a, b, w)); }

// Crâne de face. s = largeur du crâne. Options : yeux lumineux, fissures, bandana.
function skull(c, cx, cy, s, o = {}) {
  const S = (dx, dy) => ({ x: cx + dx * s, y: cy + dy * s });
  const outline = [S(0, 0.62), S(0.36, 0.53), S(0.5, 0.22), S(0.48, -0.08), S(0.37, -0.28), S(0.31, -0.5), S(0.13, -0.63), S(-0.13, -0.63), S(-0.31, -0.5), S(-0.37, -0.28), S(-0.48, -0.08), S(-0.5, 0.22), S(-0.36, 0.53)];
  c.path(G.crD(outline, true), o.mat || 'bone');
  // Pommettes et tempes
  c.curve([S(-0.46, -0.05), S(-0.33, -0.1), S(-0.25, -0.24)], 'detail');
  c.curve([S(0.46, -0.05), S(0.33, -0.1), S(0.25, -0.24)], 'detail');
  // Orbites
  for (const sg of [-1, 1]) {
    const eye = [S(sg * 0.06, 0.08), S(sg * 0.2, 0.14), S(sg * 0.34, 0.07), S(sg * 0.33, -0.07), S(sg * 0.2, -0.12), S(sg * 0.08, -0.06)];
    c.path(G.crD(eye, true), 'black');
    if (o.eyes) {
      c.glow('gL', () => c.circle(cx + sg * 0.2 * s, cy + 0.01 * s, 0.06 * s, o.eyes));
    }
  }
  // Nez
  c.path(G.crD([S(0, -0.12), S(0.075, -0.25), S(0.02, -0.3), S(0, -0.27), S(-0.02, -0.3), S(-0.075, -0.25)], true), 'black');
  // Dents
  const ty0 = -0.36, ty1 = -0.5;
  c.path(G.crD([S(-0.24, ty0 + 0.01), S(0, ty0 + 0.03), S(0.24, ty0 + 0.01), S(0.22, ty1 + 0.02), S(0, ty1 - 0.01), S(-0.22, ty1 + 0.02)], true), o.mat || 'bone');
  c.curve([S(-0.23, -0.43), S(0, -0.42), S(0.23, -0.43)], 'detail');
  for (let i = -3; i <= 3; i++) {
    const x = i * 0.064;
    c.line(cx + x * s, cy + (ty0 + 0.02) * s, cx + x * 1.02 * s, cy + (ty1 + 0.01) * s, 'detail');
  }
  if (o.cracks) {
    c.poly([S(0.05, 0.6), S(0.09, 0.45), S(0.04, 0.38), S(0.11, 0.27)], 'detail', {}, false);
    c.poly([S(-0.3, 0.45), S(-0.22, 0.38), S(-0.25, 0.3)], 'detail', {}, false);
  }
  if (o.bandana) {
    c.path(G.crD([S(-0.52, 0.2), S(-0.4, 0.5), S(0, 0.68), S(0.4, 0.5), S(0.52, 0.2), S(0.3, 0.32), S(0, 0.36), S(-0.3, 0.32)], true), o.bandana);
    for (let i = 0; i < 6; i++) c.circle(cx + (-0.3 + i * 0.12) * s, cy + (0.44 + (i % 2) * 0.06) * s, 0.025 * s, 'bone');
    c.path(G.crD([S(0.48, 0.28), S(0.68, 0.36), S(0.75, 0.18), S(0.6, 0.12), S(0.5, 0.2)], true), o.bandana);
    c.path(G.crD([S(0.52, 0.2), S(0.72, 0.02), S(0.8, -0.16), S(0.64, -0.06), S(0.5, 0.12)], true), o.bandana);
  }
}

// Pavillon noir : drapeau ondulé, battant déchiré, tête de mort et tibias.
function jollyRoger(c, x, y, w, h, o = {}) {
  const r = G.rng(o.seed || 11);
  const wave = (t) => Math.sin(t * Math.PI * 2) * h * 0.06;
  const topPts = [], botPts = [];
  for (let i = 0; i <= 10; i++) { const t = i / 10; topPts.push({ x: x + w * t, y: y + h + wave(t) }); botPts.push({ x: x + w * t, y: y + wave(t + 0.1) }); }
  const fly = G.tornEdge(topPts[10], botPts[10], 9, w * 0.05, o.seed || 11);
  const outline = [...topPts, ...fly.slice(1, -1), ...botPts.reverse()];
  c.poly(outline, 'flag');
  const cx = x + w * 0.48, cy = y + h * 0.56;
  bone(c, { x: cx - w * 0.28, y: cy - h * 0.36 }, { x: cx + w * 0.28, y: cy + h * 0.02 }, h * 0.07);
  bone(c, { x: cx - w * 0.28, y: cy + h * 0.02 }, { x: cx + w * 0.28, y: cy - h * 0.36 }, h * 0.07);
  skull(c, cx, cy + h * 0.06, w * 0.3, { eyes: o.eyes });
  if (o.holes) for (let i = 0; i < o.holes; i++) {
    const hx = x + w * (0.65 + r() * 0.28), hy = y + h * (0.15 + r() * 0.7);
    c.poly(G.blob(hx, hy, w * 0.03, h * 0.04, 7, 0.6, 30 + i), 'black');
  }
}

// Voile carrée entre deux vergues. belly = creux de la bordure basse (mm).
function squareSail(c, o) {
  const { xl, xr, yt, yb, belly = 120, seed = 5, panels = 6, reef = 1, torn = 0, patches = 0, jolly = false, mat = 'sail' } = o;
  const taper = o.taper || 0; // la voile s'élargit vers le bas
  const tl = { x: xl + taper, y: yt }, tr = { x: xr - taper, y: yt };
  const bl = { x: xl, y: yb + belly * 0.25 }, br = { x: xr, y: yb + belly * 0.25 };
  const bottom = [];
  for (let i = 0; i <= 12; i++) { const t = i / 12; bottom.push({ x: G.lerp(bl.x, br.x, t), y: G.lerp(bl.y, br.y, t) - Math.sin(t * Math.PI) * belly }); }
  let bottomEdge = bottom;
  if (torn) {
    const rr = G.rng(seed);
    bottomEdge = bottom.map((p, i) => (i > 0 && i < 12 ? { x: p.x, y: p.y + (rr() - 0.35) * torn } : p));
  }
  const left = [tl, { x: G.lerp(tl.x, bl.x, 0.5) - belly * 0.15, y: G.lerp(yt, bl.y, 0.5) }, bl];
  const right = [br, { x: G.lerp(tr.x, br.x, 0.5) + belly * 0.15, y: G.lerp(yt, br.y, 0.5) }, tr];
  const outline = [tl, ...G.sampleCR(left, 8).slice(1), ...bottomEdge.slice(1), ...G.sampleCR(right, 8).slice(1)];
  const d = G.polyD(outline);
  c.path(d, mat);
  c.clip(d, () => {
    if (c.uv) {
      c.rect(xl - 50, yb - belly * 1.3, xr - xl + 100, yt - yb + belly * 1.3, 'none', { fill: 'url(#gShadeSail)' });
      c.rect(xl - 50, yt - (yt - yb) * 0.07, xr - xl + 100, (yt - yb) * 0.07, 'none', { fill: '#06204a', opacity: 0.35 });
    }
    for (let i = 1; i < panels; i++) {
      const t = i / panels;
      const xa = G.lerp(tl.x, tr.x, t), xb = G.lerp(bl.x, br.x, t);
      c.curve([{ x: xa, y: yt }, { x: G.lerp(xa, xb, 0.5) + (t - 0.5) * belly * 0.3, y: G.lerp(yt, yb, 0.5) }, { x: xb, y: yb - belly * 1.2 }], c.uv ? 'detailCool' : 'fine');
    }
    for (let k2 = 0; k2 < reef; k2++) {
      const yy = yt - (yt - yb) * (0.14 + k2 * 0.12);
      c.line(xl, yy, xr, yy, c.uv ? 'detailCool' : 'detail');
      for (let x = xl + 60; x < xr - 40; x += 140) c.line(x, yy, x + 10, yy - 60, c.uv ? 'detailCool' : 'detail');
    }
    if (jolly) {
      const cx = (xl + xr) / 2, cy = (yt + yb) / 2 - belly * 0.2;
      const s = Math.min(xr - xl, yt - yb) * 0.34;
      bone(c, { x: cx - s * 0.95, y: cy - s * 0.95 }, { x: cx + s * 0.95, y: cy + s * 0.1 }, s * 0.2, c.uv ? 'bone' : 'bone');
      bone(c, { x: cx - s * 0.95, y: cy + s * 0.1 }, { x: cx + s * 0.95, y: cy - s * 0.95 }, s * 0.2);
      skull(c, cx, cy + s * 0.05, s, { eyes: o.eyes });
    }
  });
  const rr = G.rng(seed + 7);
  for (let i = 0; i < patches; i++) {
    const px = G.lerp(xl, xr, 0.15 + rr() * 0.7), py = G.lerp(yb, yt, 0.25 + rr() * 0.5);
    const pw = (xr - xl) * 0.12, ph = (yt - yb) * 0.12;
    c.rect(px, py, pw, ph, 'sailShade');
    c.rect(px + pw * 0.08, py + ph * 0.1, pw * 0.84, ph * 0.8, c.uv ? 'detailCool' : 'hidden');
  }
  for (let i = 0; i < (o.holes || 0); i++) {
    const hx = G.lerp(xl, xr, 0.2 + rr() * 0.6), hy = G.lerp(yb, yt, 0.3 + rr() * 0.45);
    c.poly(G.blob(hx, hy, (xr - xl) * 0.05, (yt - yb) * 0.06, 9, 0.7, 70 + i), c.uv ? 'black' : 'dark');
  }
  return { outline, d };
}

// Sabord avec mantelet ouvert et bouche de canon.
function gunport(c, cx, cy, w, h, o = {}) {
  const ang = o.ang || 0;
  c.rotate(ang, cx, cy, () => {
    c.rect(cx - w / 2 - 40, cy - h / 2 - 40, w + 80, h + 80, 'trim');
    c.rect(cx - w / 2, cy - h / 2, w, h, 'black');
    // mantelet relevé
    c.poly([{ x: cx - w / 2 - 20, y: cy + h / 2 + 50 }, { x: cx + w / 2 + 20, y: cy + h / 2 + 50 }, { x: cx + w / 2 + 50, y: cy + h / 2 + 50 + h * 0.55 }, { x: cx - w / 2 - 50, y: cy + h / 2 + 50 + h * 0.55 }], 'woodDark');
    c.line(cx - w / 2 - 10, cy + h / 2 + 50 + h * 0.27, cx + w / 2 + 10, cy + h / 2 + 50 + h * 0.27, 'detail');
    for (const sx of [-0.3, 0.3]) c.rect(cx + sx * w - 18, cy + h / 2 + 30, 36, h * 0.5, 'iron');
    if (o.cannon !== false) {
      const r = Math.min(w, h) * 0.34;
      c.circle(cx, cy - h * 0.02, r * 1.25, 'iron');
      c.circle(cx, cy - h * 0.02, r, 'metal');
      c.circle(cx, cy - h * 0.02, r * 0.55, 'black');
      if (o.flash) c.glow('gL', () => c.circle(cx, cy - h * 0.02, r * 0.4, 'flash'));
    }
  });
}

// Hublot : bague laiton boulonnée, vitre, reflet.
function porthole(c, cx, cy, rClear, o = {}) {
  const R1 = rClear * (o.ring || 1.85);
  c.circle(cx, cy, R1, 'brass');
  c.circle(cx, cy, R1 * 0.83, c.uv ? 'trim' : 'brass');
  const nb = o.bolts || 8;
  for (let i = 0; i < nb; i++) {
    const a = (i / nb) * Math.PI * 2 + Math.PI / nb;
    c.circle(cx + Math.cos(a) * R1 * 0.91, cy + Math.sin(a) * R1 * 0.91, R1 * 0.055, 'iron');
  }
  c.circle(cx, cy, rClear * 1.05, 'iron');
  c.circle(cx, cy, rClear, o.open ? 'black' : 'glass');
  if (!o.open) c.path(G.crD([{ x: cx - rClear * 0.55, y: cy + rClear * 0.25 }, { x: cx - rClear * 0.2, y: cy + rClear * 0.62 }, { x: cx + rClear * 0.1, y: cy + rClear * 0.66 }, { x: cx - rClear * 0.2, y: cy + rClear * 0.45 }], true), 'foam', { opacity: 0.8 });
  if (o.led) c.glow('gL', () => c.circle(cx, cy, rClear * 0.9, o.led, { opacity: 0.85 }));
}

// Fanal de navire suspendu. s = hauteur totale.
function lantern(c, x, y, s, o = {}) {
  const w = s * 0.5;
  c.rect(x - w * 0.15, y + s * 0.88, w * 0.3, s * 0.12, 'iron', {}, w * 0.1);
  c.circle(x, y + s * 0.98, s * 0.05, 'iron');
  c.poly([{ x: x - w * 0.55, y: y + s * 0.78 }, { x: x + w * 0.55, y: y + s * 0.78 }, { x: x + w * 0.2, y: y + s * 0.9 }, { x: x - w * 0.2, y: y + s * 0.9 }], 'iron');
  c.glow('gL', () => c.rect(x - w * 0.42, y + s * 0.18, w * 0.84, s * 0.6, o.led || 'led', {}, w * 0.08));
  for (const t of [-0.42, -0.14, 0.14, 0.42]) c.line(x + t * w, y + s * 0.18, x + t * w, y + s * 0.78, 'iron');
  c.rect(x - w * 0.5, y + s * 0.1, w, s * 0.1, 'iron');
  c.poly([{ x: x - w * 0.3, y: y + s * 0.1 }, { x: x + w * 0.3, y: y + s * 0.1 }, { x: x + w * 0.1, y }, { x: x - w * 0.1, y }], 'iron');
}

// Vague sculptée en élévation : rouleau + écume.
function waveCurl(c, x, y, w, h, o = {}) {
  const dir = o.dir || 1;
  const X = (t) => x + dir * t * w;
  const body = [{ x: X(0), y }, { x: X(0.12), y: y + h * 0.35 }, { x: X(0.35), y: y + h * 0.78 }, { x: X(0.6), y: y + h }, { x: X(0.82), y: y + h * 0.88 }, { x: X(0.92), y: y + h * 0.62 }, { x: X(0.8), y: y + h * 0.5 }, { x: X(0.72), y: y + h * 0.6 }, { x: X(0.78), y: y + h * 0.36 }, { x: X(1), y }];
  c.path(G.crD(body, true), 'water');
  const foam = [{ x: X(0.33), y: y + h * 0.76 }, { x: X(0.58), y: y + h * 1.02 }, { x: X(0.84), y: y + h * 0.9 }, { x: X(0.94), y: y + h * 0.6 }, { x: X(0.86), y: y + h * 0.7 }, { x: X(0.7), y: y + h * 0.86 }, { x: X(0.5), y: y + h * 0.86 }];
  c.path(G.crD(foam, true), 'foam');
  c.curve([{ x: X(0.15), y: y + h * 0.2 }, { x: X(0.35), y: y + h * 0.5 }, { x: X(0.55), y: y + h * 0.62 }], c.uv ? 'detailCool' : 'fine');
  c.curve([{ x: X(0.4), y: y + h * 0.12 }, { x: X(0.6), y: y + h * 0.35 }, { x: X(0.7), y: y + h * 0.42 }], c.uv ? 'detailCool' : 'fine');
  for (let i = 0; i < 3; i++) c.circle(X(0.9 + i * 0.05), y + h * (0.95 + i * 0.08), h * 0.035 * (1 - i * 0.2), 'foam');
}

function wavesBand(c, x0, x1, y, h, o = {}) {
  const n = o.n || Math.max(2, Math.round((x1 - x0) / (h * 2.2)));
  const w = (x1 - x0) / n;
  const r = G.rng(o.seed || 9);
  for (let i = 0; i < n; i++) {
    const hh = h * (0.75 + r() * 0.35);
    waveCurl(c, x0 + i * w - w * 0.1, y, w * 1.2, hh, { dir: o.dir || 1 });
  }
}

// Rocher : silhouette irrégulière, facettes, fissures, mousse en option.
function rock(c, cx, cy, rx, ry, seed, o = {}) {
  const pts = G.blob(cx, cy, rx, ry, o.n || 11, o.jag || 0.35, seed);
  if (o.flat !== false) pts.forEach((p) => { if (p.y < cy - ry * 0.55) p.y = cy - ry * 0.62; });
  c.path(G.crD(pts, true, 0.55), o.mat || 'rock');
  const r = G.rng(seed + 3);
  for (let i = 0; i < (o.facets || 4); i++) {
    const a = r() * Math.PI * 2;
    const p0 = { x: cx + Math.cos(a) * rx * 0.2, y: cy + Math.sin(a) * ry * 0.2 };
    const p1 = { x: cx + Math.cos(a + 0.4) * rx * 0.75, y: cy + Math.sin(a + 0.4) * ry * 0.75 };
    const pm = G.lerpP(p0, p1, 0.5);
    c.poly([p0, { x: pm.x + (r() - 0.5) * rx * 0.15, y: pm.y + (r() - 0.5) * ry * 0.15 }, p1], c.uv ? 'detailViolet' : 'detail', {}, false);
  }
  if (o.moss) {
    for (let i = 0; i < o.moss; i++) {
      const a = Math.PI * (0.2 + r() * 0.6);
      c.path(G.crD(G.blob(cx + Math.cos(a) * rx * 0.6, cy + Math.sin(a) * ry * 0.65, rx * 0.22, ry * 0.1, 9, 0.5, seed + 40 + i), true), 'moss');
    }
  }
  return pts;
}

// Pièce d'or vue de biais.
function coin(c, cx, cy, r, tilt = 0.45, rotDeg = 0) {
  c.ellipse(cx, cy - r * 0.08, r, r * tilt, 'gold', {}, rotDeg);
  c.ellipse(cx, cy, r, r * tilt, 'gold', {}, rotDeg);
  c.ellipse(cx, cy, r * 0.68, r * tilt * 0.68, c.uv ? 'detail' : 'detail', { fill: 'none' }, rotDeg);
}
function coinPile(c, cx, cy, w, h, seed = 4, o = {}) {
  const mound = [{ x: cx - w / 2, y: cy }, { x: cx - w * 0.32, y: cy + h * 0.55 }, { x: cx - w * 0.1, y: cy + h * 0.95 }, { x: cx + w * 0.12, y: cy + h }, { x: cx + w * 0.34, y: cy + h * 0.6 }, { x: cx + w / 2, y: cy }];
  c.path(G.crD(mound, false) + `L${G.fx(cx - w / 2)} ${G.fy(cy)}Z`, 'gold');
  const r = G.rng(seed);
  const cr = o.coinR || Math.max(28, w * 0.045);
  const n = o.n || Math.round((w * h) / (cr * cr * 7));
  for (let i = 0; i < n; i++) {
    const u = r();
    const x = cx - w / 2 + u * w;
    const top = cy + h * Math.pow(Math.sin(u * Math.PI), 0.9) * 0.98;
    const y = cy + (top - cy) * (0.25 + r() * 0.75);
    coin(c, x, y, cr * (0.8 + r() * 0.4), 0.35 + r() * 0.25, (r() - 0.5) * 40);
  }
}
function gem(c, cx, cy, s, kind = 'gemPink') {
  const p = [{ x: cx - s * 0.5, y: cy + s * 0.15 }, { x: cx - s * 0.25, y: cy + s * 0.45 }, { x: cx + s * 0.25, y: cy + s * 0.45 }, { x: cx + s * 0.5, y: cy + s * 0.15 }, { x: cx, y: cy - s * 0.5 }];
  c.glow('gS', () => c.poly(p, kind));
  c.poly([{ x: cx - s * 0.5, y: cy + s * 0.15 }, { x: cx + s * 0.5, y: cy + s * 0.15 }], 'detail', {}, false);
  c.poly([{ x: cx - s * 0.25, y: cy + s * 0.45 }, { x: cx - s * 0.12, y: cy + s * 0.15 }, { x: cx, y: cy - s * 0.5 }, { x: cx + s * 0.12, y: cy + s * 0.15 }, { x: cx + s * 0.25, y: cy + s * 0.45 }], 'detail', {}, false);
}

// Canon en élévation : fût (renforts, plates-bandes, bourrelet), affût à roues.
// (x, y) = centre de la bouche, angDeg = inclinaison, L = longueur du fût.
function cannonSide(c, o) {
  const { x, y, L, dB, dM, ang = 0, carriage = true, bore = dM * 0.42, flash = false } = o;
  const fr = (t) => G.lerp(dB, dM, t) / 2;
  const prof = [
    [0, dB * 0.62], [0.03, dB * 0.62], [0.05, dB / 2 * 1.04], [0.3, fr(0.3) * 1.0], [0.31, fr(0.31) * 1.12], [0.34, fr(0.34) * 1.12], [0.35, fr(0.35)],
    [0.56, fr(0.56)], [0.57, fr(0.57) * 1.1], [0.6, fr(0.6) * 1.1], [0.61, fr(0.61) * 0.98], [0.88, fr(0.88) * 0.96], [0.92, fr(0.92) * 1.08], [0.97, dM / 2 * 1.16], [1, dM / 2 * 1.16],
  ];
  // Repère local : axe du fût le long de -X depuis la bouche.
  const loc = (t, r2) => G.rotP({ x: x - L + t * L, y: y + r2 }, G.deg(ang), { x, y });
  const top = prof.map(([t, r2]) => loc(t, r2));
  const bot = prof.map(([t, r2]) => loc(t, -r2)).reverse();
  // bouton de culasse
  const knob = G.rotP({ x: x - L - dB * 0.22, y }, G.deg(ang), { x, y });
  if (carriage) cannonCarriage(c, { x: x - L * 0.42, y, L, dB, ang, wheels: o.wheels });
  c.circle(knob.x, knob.y, dB * 0.16, 'iron');
  const neck = G.rotP({ x: x - L - dB * 0.08, y }, G.deg(ang), { x, y });
  c.circle(neck.x, neck.y, dB * 0.1, 'iron');
  c.poly([...top, ...bot], 'iron');
  // plates-bandes et filets
  for (const t of [0.05, 0.31, 0.34, 0.57, 0.6, 0.92]) {
    const a = loc(t, fr(t) * 1.12), b = loc(t, -fr(t) * 1.12);
    c.line(a.x, a.y, b.x, b.y, c.uv ? 'detailCool' : 'detail');
  }
  const tr = loc(0.42, 0);
  c.circle(tr.x, tr.y, dB * 0.16, 'metal');
  const tip = loc(1, 0);
  if (o.boreShow) c.ellipse(tip.x, tip.y, bore * 0.18, bore / 2, 'black', {}, ang);
  if (flash) {
    const f = G.rotP({ x: x + dM * 0.9, y }, G.deg(ang), { x, y });
    c.glow('gL', () => {
      c.path(G.crD(G.blob(f.x, f.y, dM * 1.1, dM * 0.85, 12, 0.6, 21), true), 'flash');
      c.path(G.crD(G.blob(f.x + dM * 0.2, f.y, dM * 0.55, dM * 0.45, 9, 0.5, 22), true), 'led');
    });
  }
  return { tip, top, trunnion: tr };
}

function cannonCarriage(c, o) {
  const { x, y, L, dB } = o;
  const cl = L * 0.62;
  const hb = y - dB * 0.15;
  const wr = o.wheels || dB * 0.62;
  const y0 = wr * 0.2; // jeu au sol
  // flasques en escalier
  const steps = [[x - cl * 0.55, hb - dB * 0.25], [x - cl * 0.55, hb + dB * 0.05], [x - cl * 0.3, hb + dB * 0.05], [x - cl * 0.3, hb + dB * 0.22], [x - cl * 0.05, hb + dB * 0.22], [x - cl * 0.05, hb + dB * 0.38], [x + cl * 0.42, hb + dB * 0.38], [x + cl * 0.45, hb - dB * 0.1], [x + cl * 0.42, y0 + wr * 1.1], [x - cl * 0.5, y0 + wr * 1.1]];
  c.poly(G.toPts(steps), 'wood');
  woodGrain(c, x - cl * 0.5, y0 + wr * 1.15, x + cl * 0.4, hb + dB * 0.3, 4, 13);
  c.rect(x - cl * 0.56, y0 + wr * 0.85, cl * 1.02, wr * 0.3, 'woodDark');
  for (const wx of [x - cl * 0.36, x + cl * 0.3]) {
    c.circle(wx, y0 + wr, wr, 'woodDark');
    c.circle(wx, y0 + wr, wr * 0.88, 'wood');
    for (let i = 0; i < 6; i++) { const a = (i / 6) * Math.PI * 2; c.circle(wx + Math.cos(a) * wr * 0.62, y0 + wr + Math.sin(a) * wr * 0.62, wr * 0.06, 'iron'); }
    c.circle(wx, y0 + wr, wr * 0.22, 'iron');
    c.circle(wx, y0 + wr, wr * 0.08, 'metal');
  }
  c.rect(x - cl * 0.2, hb + dB * 0.38 - 30, 120, 60, 'iron');
}

// Gouvernail / roue de barre de face.
function helmWheel(c, cx, cy, rRim, n = 10, o = {}) {
  const hub = rRim * 0.2;
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2 + (o.rot || 0);
    const u = { x: Math.cos(a), y: Math.sin(a) };
    const nn = G.perp(u);
    const w = rRim * 0.055;
    const p0 = { x: cx + u.x * hub * 0.8, y: cy + u.y * hub * 0.8 };
    const p1 = { x: cx + u.x * rRim * 1.02, y: cy + u.y * rRim * 1.02 };
    c.poly([G.add(p0, G.mul(nn, w)), G.add(p1, G.mul(nn, w * 0.8)), G.add(p1, G.mul(nn, -w * 0.8)), G.add(p0, G.mul(nn, -w))], 'wood');
    // poignée tournée
    const hs = [1.08, 1.16, 1.24, 1.33];
    const pts = [];
    const prof = [0.9, 1.25, 0.8, 1.15, 0.7];
    for (let j = 0; j < 5; j++) { const rr = rRim * (1.04 + j * 0.075); pts.push({ r: rr, w: w * prof[j] }); }
    const L2 = [], R2 = [];
    pts.forEach((q) => { L2.push(G.add({ x: cx + u.x * q.r, y: cy + u.y * q.r }, G.mul(nn, q.w))); R2.push(G.add({ x: cx + u.x * q.r, y: cy + u.y * q.r }, G.mul(nn, -q.w))); });
    const tipP = { x: cx + u.x * rRim * 1.38, y: cy + u.y * rRim * 1.38 };
    c.path(G.crD([...L2, tipP, ...R2.reverse()], true), 'woodLight');
    void hs;
  }
  c.circle(cx, cy, rRim, 'wood', { fill: 'none', 'stroke-width': rRim * 0.09, stroke: c.uv ? '#2a1546' : '#1b1b1b' });
  c.circle(cx, cy, rRim * 1.045, 'none', {});
  // jante : deux cercles
  c.path(`M${G.fx(cx + rRim * 1.05)} ${G.fy(cy)}A${G.R(rRim * 1.05)} ${G.R(rRim * 1.05)} 0 1 0 ${G.fx(cx - rRim * 1.05)} ${G.fy(cy)}A${G.R(rRim * 1.05)} ${G.R(rRim * 1.05)} 0 1 0 ${G.fx(cx + rRim * 1.05)} ${G.fy(cy)}M${G.fx(cx + rRim * 0.93)} ${G.fy(cy)}A${G.R(rRim * 0.93)} ${G.R(rRim * 0.93)} 0 1 1 ${G.fx(cx - rRim * 0.93)} ${G.fy(cy)}A${G.R(rRim * 0.93)} ${G.R(rRim * 0.93)} 0 1 1 ${G.fx(cx + rRim * 0.93)} ${G.fy(cy)}Z`, 'wood', { 'fill-rule': 'evenodd' });
  for (let i = 0; i < n * 2; i++) { const a = (i / (n * 2)) * Math.PI * 2; c.circle(cx + Math.cos(a) * rRim * 0.99, cy + Math.sin(a) * rRim * 0.99, rRim * 0.018, c.uv ? 'gold' : 'iron'); }
  c.circle(cx, cy, hub, 'brass');
  c.circle(cx, cy, hub * 0.62, 'trim');
  c.circle(cx, cy, hub * 0.22, 'iron');
}

// Tonneau de profil : douelles, cercles de fer.
function barrel(c, x, y, w, h, o = {}) {
  const bulge = w * 0.09;
  const outline = [{ x: x - w / 2, y }, { x: x - w / 2 - bulge, y: y + h / 2 }, { x: x - w / 2, y: y + h }, { x: x + w / 2, y: y + h }, { x: x + w / 2 + bulge, y: y + h / 2 }, { x: x + w / 2, y }];
  const d = G.crD([outline[0], outline[1], outline[2]], false) + `L${G.fx(x + w / 2)} ${G.fy(y + h)}` + G.crD([outline[3], outline[4], outline[5]], false).replace(/^M[^C]*/, '') + 'Z';
  c.path(d, o.mat || 'wood');
  c.clip(d, () => {
    for (let i = 1; i < 6; i++) {
      const t = i / 6;
      const xx = x - w / 2 + t * w;
      c.curve([{ x: xx, y }, { x: xx + (t - 0.5) * bulge * 1.6, y: y + h / 2 }, { x: xx, y: y + h }], 'detail');
    }
    for (const t of [0.12, 0.3, 0.7, 0.88]) c.rect(x - w, y + h * t - h * 0.025, w * 2, h * 0.05, 'iron');
  });
  if (o.label) c.paintText(x, y + h * 0.45, o.label, { size: h * 0.11, mat: o.labelMat || 'trim' });
}

function crate(c, x, y, w, h, o = {}) {
  c.rect(x, y, w, h, 'wood');
  const n = o.planks || 3;
  for (let i = 1; i < n; i++) c.line(x, y + (h * i) / n, x + w, y + (h * i) / n, 'detail');
  c.rect(x, y, w * 0.1, h, 'woodDark'); c.rect(x + w * 0.9, y, w * 0.1, h, 'woodDark');
  c.poly([{ x: x + w * 0.1, y: y + h * 0.06 }, { x: x + w * 0.9, y: y + h * 0.94 }], 'woodDark', { 'stroke-width': w * 0.06, fill: 'none', stroke: c.uv ? '#2a1546' : '#9a8f7e' }, false);
  for (const [px, py] of [[0.05, 0.08], [0.05, 0.92], [0.95, 0.08], [0.95, 0.92]]) c.circle(x + w * px, y + h * py, w * 0.018, 'iron');
  if (o.label) c.paintText(x + w / 2, y + h * 0.42, o.label, { size: h * 0.14, mat: o.labelMat || 'trim' });
}

function seaweed(c, x, y, h, seed = 1, mat = 'moss') {
  const r = G.rng(seed);
  for (let i = 0; i < 3; i++) {
    const pts = [];
    const sx = x + (i - 1) * h * 0.08;
    for (let j = 0; j <= 5; j++) pts.push({ x: sx + Math.sin(j * 1.3 + r() * 2) * h * 0.08, y: y + (h * j) / 5 * (0.7 + i * 0.15) });
    const rb = G.ribbon(pts, (u) => h * 0.06 * (1 - u * 0.8), 40);
    c.path(rb.d, mat);
  }
}
function coral(c, x, y, s, seed = 2, mat = 'gemPink') {
  const r = G.rng(seed);
  const branch = (p, ang, L, w, depth) => {
    const e = { x: p.x + Math.cos(ang) * L, y: p.y + Math.sin(ang) * L };
    const rb = G.ribbon([p, G.lerpP(p, e, 0.5), e], (u) => w * (1 - u * 0.5), 12);
    c.path(rb.d, mat);
    if (depth > 0) {
      branch(e, ang + 0.4 + r() * 0.3, L * 0.7, w * 0.7, depth - 1);
      branch(e, ang - 0.4 - r() * 0.3, L * 0.7, w * 0.7, depth - 1);
    } else c.circle(e.x, e.y, w * 0.55, mat);
  };
  branch({ x, y }, Math.PI / 2, s * 0.38, s * 0.12, 2);
}
function starfish(c, cx, cy, r, rot = 0, mat = 'gemRed') {
  const pts = [];
  for (let i = 0; i < 10; i++) { const a = rot + (i / 10) * Math.PI * 2 + Math.PI / 2; const rr = i % 2 ? r * 0.42 : r; pts.push({ x: cx + Math.cos(a) * rr, y: cy + Math.sin(a) * rr }); }
  c.path(G.crD(pts, true, 0.5), mat);
  for (let i = 0; i < 5; i++) { const a = rot + (i / 5) * Math.PI * 2 + Math.PI / 2; for (let j = 1; j <= 3; j++) c.circle(cx + Math.cos(a) * r * j * 0.24, cy + Math.sin(a) * r * j * 0.24, r * 0.05, 'foam'); }
}
function barnacles(c, pts, s, seed = 5) {
  const r = G.rng(seed);
  G.toPts(pts).forEach((p) => {
    const rr = s * (0.6 + r() * 0.6);
    c.circle(p.x, p.y, rr, 'bone');
    c.circle(p.x, p.y, rr * 0.4, 'black');
  });
}

// Tentacule : ruban effilé, ventre clair, ventouses dégressives.
function tentacle(c, pts, w0, w1, o = {}) {
  const side = o.side || 1;
  const wf = (u) => G.lerp(w0, w1, Math.pow(u, o.pow || 0.85));
  const rb = G.ribbon(pts, wf, o.n || 90);
  c.path(rb.d, o.mat || 'tentacle');
  const fr = rb.frames;
  // ventre : bande décalée côté ventouses
  const bellyC = fr.map((f) => G.add(f.p, G.mul(f.n, side * wf(f.u) * 0.22)));
  const bellyPts = [];
  for (let i = 0; i < bellyC.length; i += 6) bellyPts.push(bellyC[i]);
  bellyPts.push(bellyC[bellyC.length - 1]);
  const rb2 = G.ribbon(bellyPts, (u) => wf(u) * 0.46, 70);
  c.path(rb2.d, 'belly');
  if (o.suckers !== false) {
    let s = fr.total * 0.04;
    while (s < fr.total * 0.95) {
      const f = G.at(fr, s / fr.total);
      const w = wf(f.u);
      const p = G.add(f.p, G.mul(f.n, side * w * 0.26));
      c.circle(p.x, p.y, w * 0.17, 'sucker');
      c.circle(p.x, p.y, w * 0.07, c.uv ? 'black' : 'detail', c.uv ? {} : { fill: 'none' });
      s += Math.max(w * 0.42, 18);
    }
  }
  // stries du dos
  for (let s = fr.total * 0.06; s < fr.total * 0.9; s += fr.total / 14) {
    const f = G.at(fr, s / fr.total);
    const w = wf(f.u);
    const a = G.add(f.p, G.mul(f.n, -side * w * 0.45));
    const b = G.add(f.p, G.mul(f.n, -side * w * 0.2));
    c.line(a.x, a.y, b.x, b.y, c.uv ? 'detailViolet' : 'fine');
  }
  return rb;
}

// Œil de créature : sclère, iris lumineux, pupille fendue, reflet.
function eye(c, cx, cy, r, o = {}) {
  c.ellipse(cx, cy, r, r * 0.82, o.sclera || 'bone');
  c.glow('gM', () => c.circle(cx, cy, r * 0.62, o.iris || 'gemGreen'));
  c.ellipse(cx, cy, r * 0.14, r * 0.5, 'black');
  c.circle(cx - r * 0.25, cy + r * 0.3, r * 0.12, 'foam');
  if (o.lid) c.path(G.crD([{ x: cx - r * 1.15, y: cy + r * 0.2 }, { x: cx, y: cy + r * 1.05 }, { x: cx + r * 1.15, y: cy + r * 0.2 }, { x: cx, y: cy + r * 0.62 }], true), o.lid);
}

// Balle de golf (Ø 42,7) et trajectoire.
function ball(c, x, y = 21.35, o = {}) {
  c.glow('gM', () => c.circle(x, y, 21.35, c.uv ? 'led' : 'ballFill'));
}
function ballPath(c, pts) {
  c.curve(pts, 'ballPath');
  const p = G.toPts(pts);
  const a = p[p.length - 2], b = p[p.length - 1];
  if (c.tech) c.arrow(b, G.sub(b, a), '#1f6fd6');
}

// Bordure de piste en élévation (100 mm de haut), blocs façon pierre taillée.
function laneBorderElev(c, x0, x1, o = {}) {
  const h = o.h || 100, L = o.L || 300;
  for (let x = x0; x < x1 - 1; x += L) {
    const w = Math.min(L - 6, x1 - x);
    c.rect(x, 0, w, h, o.mat || 'rock', {}, 14);
  }
}

// ---------- Ombrage au trait (plan seulement) ----------
// Lumière conventionnelle venant du haut à gauche : les ombres tombent en bas et à droite.

// Hachure parallèle dans une zone : angle en degrés, pas en mm monde.
function hatch(c, clipD, box, angDeg, step, mat = 'hatch') {
  if (!c.tech) return;
  const [x0, y0, x1, y1] = box;
  const a = G.deg(angDeg);
  const u = { x: Math.cos(a), y: Math.sin(a) }, n = { x: -u.y, y: u.x };
  const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
  const R2 = Math.hypot(x1 - x0, y1 - y0) / 2;
  let d = '';
  for (let t = -R2; t <= R2; t += step) {
    const p = { x: cx + n.x * t, y: cy + n.y * t };
    d += G.polyD([{ x: p.x - u.x * R2, y: p.y - u.y * R2 }, { x: p.x + u.x * R2, y: p.y + u.y * R2 }], false);
  }
  c.clip(clipD, () => c.path(d, mat));
}

// Ombrage dégradé : traits parallèles dont le pas se resserre vers le côté ombré.
// side : 'right' | 'left' | 'bottom' | 'top' ; frac : part de la zone ombrée (0..1).
// En peinture : ombre posée au feutre (dégradé noir translucide) et rehaut clair du côté de la lumière.
function shade(c, clipD, box, o = {}) {
  const [x0, y0, x1, y1] = box;
  const side = o.side || 'right', frac = o.frac || 0.4;
  if (c.paint) {
    const vertical = side === 'right' || side === 'left';
    const L = vertical ? x1 - x0 : y1 - y0;
    const at = (t) => (side === 'right' ? { x: x0 + t * L, y: y0 } : side === 'left' ? { x: x1 - t * L, y: y0 } : side === 'top' ? { x: x0, y: y0 + t * L } : { x: x0, y: y1 - t * L });
    const dark = o.dark != null ? o.dark : 0.34;
    const fillS = c.grad(at(1 - frac), at(1), [[0, '#000', 0], [0.55, '#000', dark * 0.55], [1, '#000', dark]]);
    const hi = o.hi != null ? o.hi : 0.2;
    const fillH = hi ? c.grad(at(0), at(Math.min(0.35, 1 - frac)), [[0, '#fff', hi], [1, '#fff', 0]]) : null;
    c.clip(clipD, () => {
      c.rect(x0 - 1, y0 - 1, x1 - x0 + 2, y1 - y0 + 2, 'none', { fill: fillS, stroke: 'none' });
      if (fillH) c.rect(x0 - 1, y0 - 1, x1 - x0 + 2, y1 - y0 + 2, 'none', { fill: fillH, stroke: 'none' });
    });
    return;
  }
  if (!c.tech) return;
  const s0 = o.s0 || 3.2 * c.k, s1 = o.s1 || 0.9 * c.k; // pas lâche -> serré (mm monde)
  let d = '';
  const vertical = side === 'right' || side === 'left';
  const L = vertical ? x1 - x0 : y1 - y0;
  const start = L * (1 - frac);
  let pos = start;
  while (pos < L) {
    const t = (pos - start) / (L - start || 1);
    const v = side === 'right' ? x0 + pos : side === 'left' ? x1 - pos : side === 'top' ? y0 + pos : y1 - pos;
    d += vertical ? G.polyD([{ x: v, y: y0 }, { x: v, y: y1 }], false) : G.polyD([{ x: x0, y: v }, { x: x1, y: v }], false);
    pos += G.lerp(s0, s1, t);
  }
  c.clip(clipD, () => c.path(d, o.mat || 'hatch'));
}

// Pointillé de texture (pierre, sable, rouille) : points semés, plus denses vers l'ombre.
function stipple(c, clipD, box, n, seed = 1, o = {}) {
  if (!c.tech) return;
  const r = G.rng(seed);
  const [x0, y0, x1, y1] = box;
  let d = '';
  const rr = (o.r || 0.18) * c.k;
  for (let i = 0; i < n; i++) {
    let x = G.lerp(x0, x1, r()), y = G.lerp(y0, y1, r());
    if (o.bias === 'bottomRight' && r() < 0.5) { x = G.lerp(x0, x1, 0.5 + r() * 0.5); y = G.lerp(y0, y1, r() * 0.5); }
    d += `M${G.fx(x - rr)} ${G.fy(y)}a${G.R(rr)} ${G.R(rr)} 0 1 0 ${G.R(rr * 2)} 0a${G.R(rr)} ${G.R(rr)} 0 1 0 ${G.R(-rr * 2)} 0`;
  }
  c.clip(clipD, () => c.path(d, 'none', { fill: '#111111', stroke: 'none' }));
}

// Ancre à jas, de face. (cx, yb) = bas du diamant, H = hauteur jusqu'au haut de l'organeau.
function anchor(c, cx, yb, H, o = {}) {
  const w = H * 0.06;               // section de la verge
  const span = H * (o.span || 0.42); // demi-écartement des bras
  const yc = yb + H * 0.04;
  const yStock = yb + H * 0.8;
  // bras en arc
  const armL = [{ x: cx, y: yc }, { x: cx - span * 0.55, y: yb + H * 0.02 }, { x: cx - span * 0.92, y: yb + H * 0.12 }, { x: cx - span, y: yb + H * 0.3 }];
  const armR = armL.map((p) => ({ x: 2 * cx - p.x, y: p.y }));
  const shapes = [];
  for (const arm of [armL, armR]) {
    const rb = G.ribbon(arm, (u) => w * (1.25 - u * 0.4), 40, { roundEnd: false });
    shapes.push({ d: rb.d });
    // patte (oreille)
    const tip = arm[arm.length - 1];
    const sg = tip.x < cx ? -1 : 1;
    shapes.push({ d: G.crD([{ x: tip.x - sg * w * 0.4, y: tip.y - H * 0.06 }, { x: tip.x + sg * w * 1.6, y: tip.y + H * 0.02 }, { x: tip.x + sg * w * 0.5, y: tip.y + H * 0.13 }, { x: tip.x - sg * w * 0.2, y: tip.y + H * 0.11 }, { x: tip.x - sg * w * 1.3, y: tip.y + H * 0.03 }], true) });
  }
  shapes.push({ poly: [{ x: cx - w * 0.7, y: yc }, { x: cx - w * 0.45, y: yStock }, { x: cx + w * 0.45, y: yStock }, { x: cx + w * 0.7, y: yc }] });
  shapes.push({ circle: [cx, yc + w * 0.2, w * 1.1] });
  union(c, o.mat || 'iron', shapes);
  // jas en bois cerclé
  const sl = H * (o.stock || 0.36);
  c.rect(cx - sl, yStock, sl * 2, w * 1.5, 'wood', {}, w * 0.4);
  for (const t of [-0.75, -0.35, 0.35, 0.75]) c.rect(cx + t * sl - w * 0.15, yStock - w * 0.1, w * 0.3, w * 1.7, 'iron');
  // organeau
  const rr = H * 0.075;
  c.circle(cx, yStock + w * 1.5 + rr, rr, 'none', { fill: 'none', stroke: c.uv ? '#4a7dff' : '#1b1b1b', 'stroke-width': c.uv ? w * 0.55 : c.k * 0.42 });
  if (c.tech) c.circle(cx, yStock + w * 1.5 + rr, rr - w * 0.28, 'none', { fill: 'none', stroke: '#1b1b1b', 'stroke-width': c.k * 0.2 });
  return { ringTop: { x: cx, y: yStock + w * 1.5 + rr * 2 }, ring: { x: cx, y: yStock + w * 1.5 + rr, r: rr } };
}

module.exports = {
  hatch, shade, stipple, anchor,
  union, strakes, wale, woodGrain, rope, chain, rivets, bone, boneShapes, skull, jollyRoger, squareSail,
  gunport, porthole, lantern, waveCurl, wavesBand, rock, coin, coinPile, gem, cannonSide, cannonCarriage,
  helmWheel, barrel, crate, seaweed, coral, starfish, barnacles, tentacle, eye, ball, ballPath, laneBorderElev,
};
