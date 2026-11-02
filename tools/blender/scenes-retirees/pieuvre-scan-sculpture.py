# Pièce 11, la pieuvre géante. Le scan « Tide Pool Kraken » (jtressle, Sketchfab, CC BY 4.0) : une pieuvre de bronze
# entière, manteau, yeux, palmure et huit bras, agrippée à un rocher bas, les bras qui coulent sur la roche et
# s'enroulent au bout. Le scan ne fait qu'un maillage (la bête, la roche, le sable) et sa texture est trouée : la pieuvre
# s'en détache par son épaisseur, sa patine et sa hauteur, puis elle est peinte comme une vraie pieuvre ; la roche et le
# sable prennent des textures Poly Haven. Le drap de sable du scan est taillé en îlot et fermé par un talus.
# Rien n'est sculpté en code.
#   blender -b -Y --factory-startup -P tools/blender/scenes/pieuvre.py -- [--size 2000x1500] [--samples 256] [--nolines] [--lines-only]
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import lib, lib_epaves as E

A = lib.args()
OUT = os.path.abspath(A.get('out', os.path.join(lib.ROOT, 'out', 'blender', 'pieuvre')))
os.makedirs(OUT, exist_ok=True)
W, H = [int(v) for v in A.get('size', '2000x1500').split('x')]
SAMPLES = int(A.get('samples', '256'))
SRC = os.path.join(lib.DL, 'sketchfab', 'ddc6a5baec3c444ca61f066c15e15b30', 'model.glb')
f = lambda k, d: float(A.get(k, d))
ENV = (3.5, 2.5)                            # l'îlot remplit l'enveloppe en plan ; la hauteur reste celle du scan
SKIRT = 0.12                                # largeur du talus de sable (± 30 %)
SANDZ = 0.07                                # sous 7 cm : le sable du scan
# Repères relevés sur ce scan, dans son repère recadré (avant la mise à l'échelle finale) :
EYES = (((0.083, 0.061, 1.182), (0.8, 0.56, 0.24)), ((-0.017, -0.112, 1.168), (-0.03, -0.96, -0.28)))   # yeux pointés à l'image
COLOUR = (-2.968, -1.831, 2.166, 0.224, 0.909, 0.465)   # (L*, b*) -> log-rapport pieuvre / roche, appris sur ce scan
lib.reset()


def lab_of(rgb):
    """sRGB (0-1) -> L*, a*, b* (D65)."""
    c = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883])
    t = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * t[:, 1] - 16, 500 * (t[:, 0] - t[:, 1]), 200 * (t[:, 1] - t[:, 2])], 1)


def face_pairs(tri, nv):
    """Paires de faces voisines par arête partagée, et l'arête commune."""
    e = np.concatenate([np.sort(tri[:, [0, 1]], 1), np.sort(tri[:, [1, 2]], 1), np.sort(tri[:, [2, 0]], 1)])
    fi = np.tile(np.arange(len(tri)), 3)
    key = e[:, 0].astype(np.int64) * (nv + 1) + e[:, 1]
    o = np.argsort(key, kind='stable'); ks = key[o]; same = ks[1:] == ks[:-1]
    return fi[o][:-1][same], fi[o][1:][same], e[o][:-1][same]


def components(mask, a, b):
    """Composante connexe de chaque face du masque (propagation du minimum, saut de pointeur)."""
    lab = np.arange(len(mask)); m = mask[a] & mask[b]; a, b = a[m], b[m]
    while True:
        lo = np.minimum(lab[a], lab[b])
        new = lab.copy(); np.minimum.at(new, a, lo); np.minimum.at(new, b, lo)
        new = new[new]; new = new[new]
        if np.array_equal(new, lab): return lab
        lab = new


def grow(mask, a, b, n):
    m = mask.copy()
    for _ in range(n):
        g = m.copy(); g[a[m[b]]] = True; g[b[m[a]]] = True; m = g
    return m


def segment(obj):
    """Chaque face du scan : pieuvre ou non. Votes, dans le repère du scan recadré : l'épaisseur (un rayon tiré vers
    l'intérieur traverse un bras en moins de 12 cm, il ne ressort pas d'une roche), la patine (plus froide et plus
    sombre que la roche ; les trous noirs de la texture ne disent rien), la hauteur (au-dessus de 0,9 m c'est le
    manteau), le sable plat. Les votes sont lissés sur la surface (champ moyen ; la frontière passe volontiers dans les
    plis concaves où un bras touche la roche), puis nettoyés : la bête d'un seul tenant et les bras plaqués qui s'en
    détachent, trous bouchés, échancrures refermées (5 cm, 15 cm dans la palmure sous la tête)."""
    me = obj.data; nv, nf = len(me.vertices), len(me.polygons)
    co = np.empty(nv * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    tri = np.empty(nf * 3, np.int32); me.polygons.foreach_get('vertices', tri); tri = tri.reshape(-1, 3)
    pn = np.empty(nf * 3, np.float32); me.polygons.foreach_get('normal', pn); pn = pn.reshape(-1, 3)
    pa = np.empty(nf, np.float32); me.polygons.foreach_get('area', pa)
    ls = np.empty(nf, np.int32); me.polygons.foreach_get('loop_start', ls)
    pm = np.empty(nf, np.int32); me.polygons.foreach_get('material_index', pm)
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv)
    uv = uv.reshape(-1, 2)[ls[:, None] + np.arange(3)[None, :]]
    fc = co[tri].mean(1); z = fc[:, 2]
    rgb = np.zeros((nf, 3), np.float32)
    bary = np.array([[1 / 3] * 3, [0.6, 0.2, 0.2], [0.2, 0.6, 0.2], [0.2, 0.2, 0.6]], np.float32)
    for k, mt in enumerate(me.materials):
        im = next(n.image for n in mt.node_tree.nodes if n.type == 'TEX_IMAGE')
        w, h = im.size; px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(h, w, 4)[:, :, :3]
        s = pm == k
        for b in bary:
            p = (uv[s] * b[None, :, None]).sum(1)
            x = np.clip((p[:, 0] % 1.0) * w, 0, w - 1).astype(np.int32); y = np.clip((p[:, 1] % 1.0) * h, 0, h - 1).astype(np.int32)
            rgb[s] += px[y, x] / len(bary)
    lab = lab_of(rgb)
    print('SABLE b* %.1f (attendu vers 10,7)' % lab[z < 0.05, 2].mean())
    # épaisseur : médiane de 5 rayons tirés vers l'intérieur, -1 si le rayon ne ressort pas
    bvh = BVHTree.FromPolygons(co.tolist(), tri.tolist(), all_triangles=True)
    sdf = np.full(nf, -1.0, np.float32); tilt = math.radians(30)
    for i in np.nonzero(z > 0.05)[0]:
        n = Vector(pn[i]); p = Vector(fc[i]) - n * 0.002
        t = n.orthogonal().normalized(); bb = n.cross(t); ds = []
        for k in range(5):
            if k == 0: dv = -n
            else:
                a = (k - 1) * math.pi / 2
                dv = (-n * math.cos(tilt) + (t * math.cos(a) + bb * math.sin(a)) * math.sin(tilt)).normalized()
            hit = bvh.ray_cast(p, dv, 1.5)
            if hit[0] is not None: ds.append(hit[3])
        if len(ds) >= 3: sdf[i] = float(np.median(ds))
    # votes, en log-rapport pieuvre / roche
    Lp, bp = lab[:, 0] / 50.0 - 1.0, lab[:, 2] / 10.0
    c0, c1, c2, c3, c4, c5 = COLOUR
    col = c0 * Lp + c1 * bp + c2 * Lp * Lp + c3 * bp * bp + c4 * Lp * bp + c5
    col *= np.clip((lab[:, 0] - 25.0) / 20.0, 0, 1)            # un trou noir de la texture ou une ombre ne disent rien
    llr = np.where(sdf < 0, col - 0.5, np.where(sdf < 0.12, np.maximum(col, 3.5), col))
    llr = np.where(z > 0.90, np.maximum(llr, 3.5), llr)
    llr[z < 0.05] = -7.0
    # champ moyen : coupe chère sur une surface lisse, bon marché dans un pli concave
    a, b, ev = face_pairs(tri, nv)
    elen = np.linalg.norm(co[ev[:, 0]] - co[ev[:, 1]], axis=1)
    ang = np.arccos(np.clip((pn[a] * pn[b]).sum(1), -1, 1)); concave = ((fc[b] - fc[a]) * pn[a]).sum(1) > 0
    wb = (elen / elen.mean()) * np.where(concave, np.exp(-(ang / 0.35) ** 2), 1.0)
    u = llr * pa / pa.mean()
    q = 1 / (1 + np.exp(-np.clip(llr, -30, 30)))
    for _ in range(60):
        s = 2 * q - 1
        msg = np.bincount(a, weights=wb * s[b], minlength=nf) + np.bincount(b, weights=wb * s[a], minlength=nf)
        q = 0.5 * q + 0.5 / (1 + np.exp(-np.clip(u + msg, -30, 30)))
    L = q > 0.5
    # nettoyage
    thin = (sdf >= 0) & (sdf < 0.12)
    cl = components(L, a, b)
    area = np.bincount(cl, weights=pa * L, minlength=nf); tarea = np.bincount(cl, weights=pa * L * thin, minlength=nf)
    L &= (cl == np.argmax(area)) | ((area[cl] > 0.03) & (tarea[cl] > 0.5 * area[cl]))
    cl = components(~L, a, b); area = np.bincount(cl, weights=pa * ~L, minlength=nf)
    L |= (~L) & (area[cl] < 0.12)
    step = float(np.median(np.linalg.norm(fc[a] - fc[b], axis=1)))
    n = int(round(0.05 / step)); L |= ~grow(~grow(L, a, b, n), a, b, n)
    head = (Vector(EYES[0][0]) + Vector(EYES[1][0])) / 2
    web = np.linalg.norm(fc - np.array((head.x, head.y, head.z - 0.33)), axis=1) < 0.5
    n = int(round(0.15 / step)); L = np.where(web, L | ~grow(~grow(L, a, b, n), a, b, n), L)
    print('PIEUVRE_FACES', int(L.sum()), 'sur', nf, 'aire %.2f m2' % pa[L].sum())
    return L


def eye_apex(obj, p, n, r=0.025):
    """Le sommet du dôme de l'œil près du point pointé : le sommet qui avance le plus selon la normale."""
    best, bv = -1e9, None
    for v in obj.data.vertices:
        d = v.co - p
        if d.length < r and d.dot(n) > best: best, bv = d.dot(n), v
    return bv.co.copy(), bv.normal.copy()


def hull2d(p):
    """Enveloppe convexe d'un nuage de points du plan (chaîne monotone), dans le sens direct."""
    p = sorted(set(map(tuple, np.round(p, 4))))
    def half(pts):
        h = []
        for q in pts:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 0: h.pop()
            h.append(q)
        return h
    lo, up = half(p), half(p[::-1])
    return np.array(lo[:-1] + up[:-1])


def crop(obj, c, ax, ay, pw, zs, margin, wob=0.03, seed=3):
    """Taille le drap de sable du scan en îlot : une superellipse au bord ondulé, élargie là où une roche ou un bras
    dépasse (l'enveloppe de tout ce qui dépasse le drap, plus margin). Le bord brut du scan, relevé sur le dernier
    décimètre, part avec le reste ; le contour coupé face par face, en dents de scie, est adouci."""
    me = obj.data; nv = len(me.vertices)
    co = np.empty(nv * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    hull = hull2d(co[co[:, 2] > zs + 0.02, :2])
    a, ab = hull, np.roll(hull, -1, 0) - hull
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    p = np.array([fa.calc_center_median()[:2] for fa in bm.faces]); d = np.full(len(p), np.inf)
    for i in range(len(a)):                                   # distance au bord de l'enveloppe
        t = np.clip(((p - a[i]) @ ab[i]) / (ab[i] @ ab[i]), 0, 1)
        d = np.minimum(d, np.linalg.norm(p - (a[i] + t[:, None] * ab[i]), axis=1))
    near = np.all(ab[None, :, 0] * (p[:, None, 1] - a[None, :, 1]) - ab[None, :, 1] * (p[:, None, 0] - a[None, :, 0]) >= 0, axis=1) | (d <= margin)
    rnd = np.random.default_rng(seed); ph = rnd.uniform(0, 2 * math.pi, 4)
    dx, dy = (p[:, 0] - c[0]) / ax, (p[:, 1] - c[1]) / ay; th = np.arctan2(dy, dx)
    inner = (np.abs(dx) ** pw + np.abs(dy) ** pw) ** (1 / pw) <= 1 + wob * sum(np.sin(k * th + ph[k - 2]) / (k - 1) for k in range(2, 6))
    bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(~(near | inner))[0]], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.verts.ensure_lookup_table()
    rim = [bm.verts[i] for i in max(E.boundary_loops(bm), key=len)]
    n = len(rim)
    for _ in range(6):
        xy = [Vector((v.co.x, v.co.y)) for v in rim]
        for i, v in enumerate(rim):
            q = 0.5 * xy[i] + 0.25 * (xy[i - 1] + xy[(i + 1) % n])
            v.co.x, v.co.y = q.x, q.y
    bm.to_mesh(me); bm.free()


# ---------- le scan entier, en un maillage ----------
m = lib.load(SRC, 'pieuvre')
m.rotz(90).fit('L', 4500).ground()
oc = E.weld(m.objs, 'pieuvre')
if m.root.name in bpy.data.objects: bpy.data.objects.remove(m.root)
E.unify_materials(oc)
E.merge(oc, 0.0005)
lo, hi = lib.bbox([oc])
cx, cy = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2
crop(oc, (cx, cy), f('ia', '1.40'), f('ib', '0.90'), 3.0, lo.z + 0.06, f('margin', '0.09'))
E.drop_islands(oc, lambda a, b: (b - a).length < 0.20)          # miettes du drap restées dehors
oc.data.transform(Matrix.Translation(Vector((-cx, -cy, -lo.z))))
bpy.context.view_layer.update()
# ---------- la pieuvre détachée du rocher ----------
fm = segment(oc)
eyes = [eye_apex(oc, Vector(p), Vector(n).normalized()) for p, n in EYES]
# ---------- à l'échelle : l'îlot (talus compris) remplit 3,5 × 2,5 m en plan, la hauteur reste celle du scan ----------
lo, hi = lib.bbox([oc])
room = 2 * SKIRT * 1.3
sh = min(1.25, (ENV[0] - room) / (hi.x - lo.x), (ENV[1] - room) / (hi.y - lo.y))       # même échelle en x et en y
S = Vector((sh, sh, f('sz', '1.05')))
M = Matrix.Diagonal((*S, 1.0)) @ Matrix.Translation(Vector((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, 0)))
oc.data.transform(M)
eyes = [(M @ p, (Matrix.Diagonal(S).inverted().transposed() @ n).normalized()) for p, n in eyes]
me = oc.data
nv = len(me.vertices)
co = np.empty(nv * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
tri = np.empty(len(me.polygons) * 3, np.int32); me.polygons.foreach_get('vertices', tri)
pv = co[np.unique(tri.reshape(-1, 3)[fm])]
print('ECHELLE', [round(v, 3) for v in S], 'YEUX', [[round(c * 1000) for c in p] for p, n in eyes],
      'BETE', [round(v * 1000) for v in (*pv.min(0), *pv.max(0))])
vm = np.bincount(tri, weights=np.repeat(fm.astype(np.float64), 3), minlength=nv) / np.maximum(np.bincount(tri, minlength=nv), 1)
ed = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
deg = np.maximum(np.bincount(ed.ravel(), minlength=nv), 1)
for _ in range(2):
    nb = np.bincount(ed[:, 0], weights=vm[ed[:, 1]], minlength=nv) + np.bincount(ed[:, 1], weights=vm[ed[:, 0]], minlength=nv)
    vm = 0.5 * vm + 0.5 * nb / deg
me.attributes.new('poulpe', 'FLOAT', 'POINT').data.foreach_set('value', vm.astype(np.float32))
BETE = [round(float(v) * 1000, 1) for v in (*pv.min(0), *pv.max(0))]            # la bête seule, pour les cotes
ROCHE = float(co[vm < 0.5, 2].max())                                              # le haut de la roche
OEIL = float(sum(p.z for p, n in eyes) / len(eyes))
SANDTINT = tuple(float(v) for v in A.get('sandtint', '0.95,0.86,0.72').split(','))
sable = lib.pbr('sable', 'coast_sand_02', 1.2, tint=SANDTINT)


# ---------- la peinture : roche, sable, pieuvre ----------
def node(N, kind, **kw):
    n = N.new(kind)
    for k, v in kw.items(): setattr(n, k, v)
    return n


def pbr_nodes(N, Lk, asset, size, tint):
    """Les cartes d'une texture Poly Haven projetées en boîte (comme lib.pbr), dans un arbre existant."""
    d = os.path.join(lib.DL, 'polyhaven', asset)
    fl = {k: next(os.path.join(d, x) for x in sorted(os.listdir(d)) if k in x) for k in ('_diff_', '_nor_gl_', '_arm_')}
    tc = node(N, 'ShaderNodeTexCoord'); mp = node(N, 'ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1 / size,) * 3; Lk.new(tc.outputs['Object'], mp.inputs['Vector'])
    def tex(path, colour=True):
        t = node(N, 'ShaderNodeTexImage', projection='BOX', projection_blend=0.2); t.image = bpy.data.images.load(path, check_existing=True)
        if not colour: t.image.colorspace_settings.name = 'Non-Color'
        Lk.new(mp.outputs['Vector'], t.inputs['Vector']); return t
    mul = node(N, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mul.inputs['Factor'].default_value = 1.0
    Lk.new(tex(fl['_diff_']).outputs['Color'], lib.sock(mul.inputs, 'A', 'RGBA')); lib.sock(mul.inputs, 'B', 'RGBA').default_value = (*tint, 1)
    sep = node(N, 'ShaderNodeSeparateColor'); Lk.new(tex(fl['_arm_'], False).outputs['Color'], sep.inputs['Color'])
    nm = node(N, 'ShaderNodeNormalMap'); Lk.new(tex(fl['_nor_gl_'], False).outputs['Color'], nm.inputs['Color'])
    return lib.sock(mul.outputs, 'Result', 'RGBA'), sep.outputs['Green'], nm.outputs['Normal']


def ramp(N, Lk, src, stops):
    r = node(N, 'ShaderNodeValToRGB'); Lk.new(src, r.inputs['Fac']); el = r.color_ramp.elements
    el[0].position, el[0].color = stops[0][0], (*stops[0][1], 1)
    el[1].position, el[1].color = stops[-1][0], (*stops[-1][1], 1)
    for p, c in stops[1:-1]: el.new(p).color = (*c, 1)
    return r.outputs['Color']


def maprange(N, Lk, src, a, b, c=0.0, d=1.0, smooth=True):
    m = node(N, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR')
    Lk.new(src, m.inputs['Value'])
    for k, v in (('From Min', a), ('From Max', b), ('To Min', c), ('To Max', d)): m.inputs[k].default_value = v
    return m.outputs['Result']


def math_(N, Lk, op, x, y=None):
    m = node(N, 'ShaderNodeMath', operation=op)
    for s, v in ((m.inputs[0], x), (m.inputs[1], y)):
        if v is None: continue
        if isinstance(v, (int, float)): s.default_value = v
        else: Lk.new(v, s)
    return m.outputs[0]


def mix(N, Lk, fac, a, b, kind='RGBA'):
    m = node(N, 'ShaderNodeMix', data_type=kind); st = {'FLOAT': 'VALUE'}.get(kind, kind)
    for s, v in ((lib.sock(m.inputs, 'Factor', 'VALUE'), fac), (lib.sock(m.inputs, 'A', st), a), (lib.sock(m.inputs, 'B', st), b)):
        if isinstance(v, (int, float)): s.default_value = v
        elif isinstance(v, tuple): s.default_value = (*v, 1) if kind == 'RGBA' else v
        else: Lk.new(v, s)
    return lib.sock(m.outputs, 'Result', st)


def multiply(N, Lk, col, fac):
    """Couleur multipliée par un facteur gris."""
    g = node(N, 'ShaderNodeCombineColor')
    for i in range(3): Lk.new(fac, g.inputs[i])
    m = node(N, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); m.inputs['Factor'].default_value = 1.0
    Lk.new(col, lib.sock(m.inputs, 'A', 'RGBA')); Lk.new(g.outputs['Color'], lib.sock(m.inputs, 'B', 'RGBA'))
    return lib.sock(m.outputs, 'Result', 'RGBA')


def eye_nodes(N, Lk, pos, c, n, R):
    """Iris, pupille en fente horizontale et paupière autour du sommet c (normale n), rayon R."""
    t = n.cross(Vector((0, 0, 1))).normalized(); bvec = n.cross(t).normalized()
    d = node(N, 'ShaderNodeVectorMath', operation='SUBTRACT'); Lk.new(pos, d.inputs[0]); d.inputs[1].default_value = c
    ln = node(N, 'ShaderNodeVectorMath', operation='LENGTH'); Lk.new(d.outputs[0], ln.inputs[0])
    def along(v):
        p = node(N, 'ShaderNodeVectorMath', operation='DOT_PRODUCT'); Lk.new(d.outputs[0], p.inputs[0]); p.inputs[1].default_value = v
        return math_(N, Lk, 'ABSOLUTE', p.outputs['Value'])
    r = ln.outputs['Value']
    iris = maprange(N, Lk, r, 0.88 * R, R, 1.0, 0.0)
    lid = math_(N, Lk, 'MULTIPLY', maprange(N, Lk, r, R, 1.45 * R, 1.0, 0.0), math_(N, Lk, 'SUBTRACT', 1.0, iris))
    pup = math_(N, Lk, 'MULTIPLY', maprange(N, Lk, along(bvec), 0.17 * R, 0.25 * R, 1.0, 0.0), maprange(N, Lk, along(t), 0.62 * R, 0.78 * R, 1.0, 0.0))
    return iris, math_(N, Lk, 'MULTIPLY', pup, iris), lid


mt = bpy.data.materials.new('pieuvre_peinte'); mt.use_nodes = True
N, Lk = mt.node_tree.nodes, mt.node_tree.links
bs = N.get('Principled BSDF')
geo = node(N, 'ShaderNodeNewGeometry'); tco = node(N, 'ShaderNodeTexCoord')
at = node(N, 'ShaderNodeAttribute', attribute_name='poulpe')
mask = maprange(N, Lk, at.outputs['Fac'], 0.35, 0.65)
pz = node(N, 'ShaderNodeSeparateXYZ'); Lk.new(geo.outputs['Position'], pz.inputs['Vector'])
sandf = maprange(N, Lk, pz.outputs['Z'], SANDZ * S.z + 0.02, SANDZ * S.z - 0.02)
rc, rr, rn = pbr_nodes(N, Lk, A.get('rock', 'rock_boulder_dry'), f('rocksize', '0.9'), tuple(float(v) for v in A.get('rocktint', '0.78,0.76,0.74').split(',')))
sc_, sr, sn = pbr_nodes(N, Lk, 'coast_sand_02', 1.2, SANDTINT)
# la peau : marbrure brun-rouge à orange, dos plus sombre, fines taches sombres et mouchetures claires,
# dessous et ventouses crème, creux assombris
nz1 = node(N, 'ShaderNodeTexNoise'); Lk.new(tco.outputs['Object'], nz1.inputs['Vector'])
nz1.inputs['Scale'].default_value = f('mottle', '2.6'); nz1.inputs['Detail'].default_value = 7.0; nz1.inputs['Roughness'].default_value = 0.62
nz2 = node(N, 'ShaderNodeTexNoise'); Lk.new(tco.outputs['Object'], nz2.inputs['Vector'])
nz2.inputs['Scale'].default_value = 11.0; nz2.inputs['Detail'].default_value = 4.0
blend = math_(N, Lk, 'ADD', math_(N, Lk, 'MULTIPLY', nz1.outputs['Fac'], 0.7), math_(N, Lk, 'MULTIPLY', nz2.outputs['Fac'], 0.3))
skin = ramp(N, Lk, blend, [(0.36, (0.040, 0.006, 0.004)), (0.47, (0.15, 0.019, 0.008)), (0.56, (0.32, 0.048, 0.016)), (0.66, (0.50, 0.125, 0.038))])
nzs = node(N, 'ShaderNodeSeparateXYZ'); Lk.new(geo.outputs['Normal'], nzs.inputs['Vector'])
skin = multiply(N, Lk, skin, maprange(N, Lk, nzs.outputs['Z'], 0.1, 0.8, 1.0, f('back', '0.7')))
vo = node(N, 'ShaderNodeTexVoronoi'); Lk.new(tco.outputs['Object'], vo.inputs['Vector']); vo.inputs['Scale'].default_value = f('spots', '38')
skin = multiply(N, Lk, skin, maprange(N, Lk, vo.outputs['Distance'], 0.06, 0.22, 0.5, 1.0))
vf = node(N, 'ShaderNodeTexVoronoi'); Lk.new(tco.outputs['Object'], vf.inputs['Vector']); vf.inputs['Scale'].default_value = f('flecks', '95')
skin = mix(N, Lk, maprange(N, Lk, vf.outputs['Distance'], 0.10, 0.04, 0.0, 0.8), skin, (0.72, 0.48, 0.36))
skin = mix(N, Lk, maprange(N, Lk, nzs.outputs['Z'], -0.05, -0.55), skin, (0.70, 0.40, 0.29))
skin = multiply(N, Lk, skin, maprange(N, Lk, geo.outputs['Pointiness'], 0.44, 0.56, f('cav', '0.35'), 1.3, smooth=False))
# les yeux : iris ambre, pupille noire en fente, paupière sombre
R_EYE = f('eye', '0.017') * S.x
for c, n in eyes:
    iris, pup, lid = eye_nodes(N, Lk, geo.outputs['Position'], c, n, R_EYE)
    skin = mix(N, Lk, lid, skin, (0.05, 0.010, 0.006))
    skin = mix(N, Lk, iris, skin, (0.62, 0.36, 0.05))
    skin = mix(N, Lk, pup, skin, (0.008, 0.006, 0.005))
Lk.new(mix(N, Lk, mask, mix(N, Lk, sandf, rc, sc_), skin), bs.inputs['Base Color'])
Lk.new(mix(N, Lk, mask, mix(N, Lk, sandf, rr, sr, 'FLOAT'), f('skinrough', '0.45'), 'FLOAT'), bs.inputs['Roughness'])
Lk.new(mix(N, Lk, mask, mix(N, Lk, sandf, rn, sn, 'VECTOR'), geo.outputs['Normal'], 'VECTOR'), bs.inputs['Normal'])
Lk.new(math_(N, Lk, 'MULTIPLY', mask, f('coat', '0.12')), bs.inputs['Coat Weight'])
bs.inputs['Coat Roughness'].default_value = 0.25
me.materials.clear(); me.materials.append(mt)
skirt = E.talus_skirt([oc], sable, width=SKIRT, seed=6)
ground = [skirt]
lo, hi = lib.bbox([oc] + ground); print('PIEUVRE', [round(v * 1000) for v in (hi - lo)], [round(v * 1000) for v in (*lo, *hi)])
if A.get('measure'): sys.exit(0)

# ---------- studio et rendu ----------
lib.studio('studio_small_09', f('env', '0.22'), rot=40)
c = Vector((0, 0, 0.6))
lib.area('key', (2.6, -5.0, 4.4), c, 1600, 1.2, (1.0, 0.93, 0.84))
lib.area('rim', (-3.8, 4.0, 3.6), c, 1100, 1.8, (0.88, 0.94, 1.0))
lib.area('fill', (-5.0, -3.0, 1.4), c, 200, 3.5)
lib.shadow_catcher(40)
dev = lib.cycles(W, H, SAMPLES, exposure=f('exposure', '-0.3'))
print('DEVICE', dev)
cam = lib.camera(f('lens', '55'))
objs = [oc] + ground
if A.get('zoom'):                                    # aperçu d'un détail : cadrer la boîte x0,y0,z0,x1,y1,z1
    z6 = [float(v) for v in A['zoom'].split(',')]
    zb = lib.box('zoom', z6[:3], z6[3:]); zb.hide_render = True
    lib.frame(cam, [zb], az=f('az', '35'), el=f('el', '24'), margin=0.04)
else:
    E.frame_tight(cam, objs, az=f('az', '35'), el=f('el', '24'), margin=0.05)
if not A.get('lines-only'):
    lib.render(os.path.join(OUT, 'hero.png'), white=True)
if not A.get('nolines'):
    marks = lib.marks_mm(pieuvre=oc, socle=ground, roche=ROCHE, oeil=OEIL)
    marks['bete'] = BETE
    lib.line_views(OUT, objs, views=tuple(A.get('views', 'front,left,top').split(',')), marks=marks, outline_only=objs)
print('OK', OUT)
