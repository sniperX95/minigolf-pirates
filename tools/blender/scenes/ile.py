# Pièce 12, l'île au trésor. Un îlot de sable bas, fermé en talus (comme le socle du rocher), un palmier à noix de coco
# penché dessus (« Tropical Palm », Šimon Ustal, Sketchfab, CC BY : tronc épaissi, frondes relevées), des noix de coco
# scannées (« Coconut », matousekfoto, CC BY), une croix « X » de deux planches d'épave peintes en rouge, une pelle plantée
# à côté (« Rusted Spade 01 », Poly Haven, CC0), des doublons à moitié enfouis (photos de vraies pièces, domaine public)
# et une conque (Poly Haven, CC0). Rien ne flotte : le pied du palmier est dans le sable, la lame de la pelle aussi, les
# planches sont enfoncées. Pour le plan, les frondes (des cartes à photo détourée) sont découpées selon leur enveloppe :
# Freestyle trace une fronde, pas un rectangle. Garnie le 2026-10-27 : des pas de bottes qui mènent à la croix, deux
# noix de coco de plus, une pioche couchée près de la pelle (« Picke Dirty 01 », Poly Haven, CC0), une bouteille de rhum.
#   blender -b -Y --factory-startup -P tools/blender/scenes/ile.py -- [--out dir] [--size 2000x1500] [--samples 256] [--nolines] [--lines-only] [--measure]
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix
import lib, lib_epaves as E, treasure as T

A = lib.args()
OUT = os.path.abspath(A.get('out', os.path.join(lib.ROOT, 'out', 'blender', 'ile')))
os.makedirs(OUT, exist_ok=True)
W, H = [int(v) for v in A.get('size', '2000x1500').split('x')]
SAMPLES = int(A.get('samples', '256'))
f = lambda k, d: float(A.get(k, d))
PALM = os.path.join(lib.DL, 'sketchfab', '08ccca74a0594fd999acaf4cfbd597e0', 'model.glb')     # Tropical Palm, Šimon Ustal, CC BY 4.0
COCO = os.path.join(lib.DL, 'sketchfab', 'afe3221922ef4bdbb0cb25a2656e1afb', 'model.glb')     # Coconut, matousekfoto, CC BY 4.0
COINS = os.path.join(lib.DL, 'commons', 'coins')
lib.reset()


def co(o):
    a = np.empty(len(o.data.vertices) * 3, dtype=np.float32); o.data.vertices.foreach_get('co', a)
    return a.reshape(-1, 3).astype(np.float64)


def put(o, a):
    o.data.vertices.foreach_set('co', a.astype(np.float32).ravel()); o.data.update()


def mat4(a, M):
    m = np.array(M)
    return a @ m[:3, :3].T + m[:3, 3]


def rodrigues(p, c, axis, ang):
    """Tourne les points p autour de l'axe passant par c."""
    k = np.array(axis, dtype=float); k /= np.linalg.norm(k)
    v = p - c
    return c + v * math.cos(ang) + np.cross(k, v) * math.sin(ang) + np.outer(v @ k, k) * (1 - math.cos(ang))


def smoothstep(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


# ---------- le sable : grain Poly Haven, teinte blonde, plaques plus claires ou plus brunes, rides de vent ----------
def sand_mat():
    d = os.path.join(lib.DL, 'polyhaven', 'coast_sand_02')
    m = bpy.data.materials.new('sable'); m.use_nodes = True
    nt = m.node_tree; N, Lk = nt.nodes, nt.links
    p = N.get('Principled BSDF')
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / 0.9,) * 3
    Lk.new(tc.outputs['Object'], mp.inputs['Vector'])
    def tex(fn, color=True):
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(d, fn), check_existing=True)
        if not color: t.image.colorspace_settings.name = 'Non-Color'
        t.projection = 'BOX'; t.projection_blend = 0.25
        Lk.new(mp.outputs['Vector'], t.inputs['Vector']); return t
    bw = N.new('ShaderNodeRGBToBW'); Lk.new(tex('coast_sand_02_diff_2k.jpg').outputs['Color'], bw.inputs['Color'])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = f('sand_lo', '0.10'); mr.inputs['From Max'].default_value = f('sand_hi', '0.30')
    Lk.new(bw.outputs['Val'], mr.inputs['Value'])
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.30, 0.205, 0.10, 1)
    ramp.color_ramp.elements[1].position = 1.0; ramp.color_ramp.elements[1].color = (0.72, 0.56, 0.32, 1)
    Lk.new(mr.outputs['Result'], ramp.inputs['Fac'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 4.0; nz.inputs['Roughness'].default_value = 0.6
    Lk.new(tc.outputs['Object'], nz.inputs['Vector'])
    pt = N.new('ShaderNodeMix'); pt.data_type = 'RGBA'; pt.blend_type = 'MULTIPLY'; pt.inputs['Factor'].default_value = 1.0
    Lk.new(ramp.outputs['Color'], lib.sock(pt.inputs, 'A', 'RGBA'))
    pr_ = N.new('ShaderNodeValToRGB'); pr_.color_ramp.elements[0].color = (0.82, 0.76, 0.68, 1); pr_.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1)
    Lk.new(nz.outputs['Fac'], pr_.inputs['Fac']); Lk.new(pr_.outputs['Color'], lib.sock(pt.inputs, 'B', 'RGBA'))
    # le pied du talus, tassé par l'humidité : plus sombre sur les premiers centimètres
    sx = N.new('ShaderNodeSeparateXYZ'); Lk.new(tc.outputs['Object'], sx.inputs['Vector'])
    wet = N.new('ShaderNodeMapRange'); wet.inputs['From Min'].default_value = 0.0; wet.inputs['From Max'].default_value = 0.09
    wet.inputs['To Min'].default_value = f('wet', '0.60'); wet.inputs['To Max'].default_value = 1.0
    Lk.new(sx.outputs['Z'], wet.inputs['Value'])
    dk = N.new('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'; dk.inputs['Factor'].default_value = 1.0
    Lk.new(lib.sock(pt.outputs, 'Result', 'RGBA'), lib.sock(dk.inputs, 'A', 'RGBA'))
    cw = N.new('ShaderNodeCombineColor'); Lk.new(wet.outputs['Result'], cw.inputs['Red']); Lk.new(wet.outputs['Result'], cw.inputs['Green']); Lk.new(wet.outputs['Result'], cw.inputs['Blue'])
    Lk.new(cw.outputs['Color'], lib.sock(dk.inputs, 'B', 'RGBA'))
    Lk.new(lib.sock(dk.outputs, 'Result', 'RGBA'), p.inputs['Base Color'])
    Lk.new(tex('coast_sand_02_rough_2k.jpg', False).outputs['Color'], p.inputs['Roughness'])
    nm = N.new('ShaderNodeNormalMap'); Lk.new(tex('coast_sand_02_nor_gl_2k.jpg', False).outputs['Color'], nm.inputs['Color'])
    nm.inputs['Strength'].default_value = 0.8
    # rides de vent : bandes bruitées, quelques millimètres de relief
    m2 = N.new('ShaderNodeMapping'); m2.inputs['Rotation'].default_value = (0, 0, math.radians(28)); Lk.new(tc.outputs['Object'], m2.inputs['Vector'])
    wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'; wv.wave_profile = 'SIN'
    wv.inputs['Scale'].default_value = 9.0; wv.inputs['Distortion'].default_value = 9.0; wv.inputs['Detail'].default_value = 2.0
    wv.inputs['Detail Scale'].default_value = 1.5; wv.inputs['Detail Roughness'].default_value = 0.6
    Lk.new(m2.outputs['Vector'], wv.inputs['Vector'])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = f('ripple', '0.6'); bump.inputs['Distance'].default_value = 0.004
    Lk.new(wv.outputs['Fac'], bump.inputs['Height']); Lk.new(nm.outputs['Normal'], bump.inputs['Normal'])
    Lk.new(bump.outputs['Normal'], p.inputs['Normal'])
    return m


# ---------- l'îlot : un banc fermé en talus, des dunes douces dans le même maillage ----------
IL, IW, IH = f('il', '2.40'), f('iw', '1.80'), f('ih', '0.20')
sable = sand_mat()
bank = E.sand_bank('ile', IL, IW, IH, sable, seed=int(f('seed', '5')), shoulder=f('shoulder', '0.30'), wob=f('wob', '0.05'), bumps=f('bumps', '0.22'))
BX, BY = f('px', '-0.62'), f('py', '0.26')                 # pied du palmier
SX, SY = f('sx', '0.76'), f('sy', '0.14')                  # pelle
DUNES = [(BX, BY, 0.30, 0.095), (-0.50, -0.38, 0.38, 0.045), (0.78, 0.42, 0.40, 0.05), (0.10, 0.50, 0.30, 0.03), (SX, SY, 0.10, 0.028)]
A_ = co(bank)
w = smoothstep(A_[:, 2] / (IH * 0.85)) ** 1.5
for (dx, dy, sg, am) in DUNES:
    A_[:, 2] += am * np.exp(-((A_[:, 0] - dx) ** 2 + (A_[:, 1] - dy) ** 2) / (2 * sg * sg)) * w
# des pas de bottes qui viennent du bord gauche jusqu'à la croix : creux de 22 mm, bourrelet de sable autour, moulés
# avec le sable. Semelle et talon en deux ellipses, pied gauche et pied droit en alternance.
FOOT = []
for k in range(int(f('pas', '5'))):
    u0 = -1.02 + 0.15 * k
    FOOT.append((Vector((u0, -0.40 + (0.062 if k % 2 else -0.062) + 0.012 * math.sin(k * 1.7))), math.radians(4 + 3 * math.sin(k))))
top = A_[:, 2] > IH * 0.55
PAS_ = np.zeros(len(A_))
for (fc, fa) in FOOT:
    ca_, sa_ = math.cos(fa), math.sin(fa)
    du = (A_[:, 0] - fc.x) * ca_ + (A_[:, 1] - fc.y) * sa_; dv = -(A_[:, 0] - fc.x) * sa_ + (A_[:, 1] - fc.y) * ca_
    sole = 1 - ((du - 0.035) / 0.10) ** 2 - (dv / 0.048) ** 2
    heel = 1 - ((du + 0.088) / 0.05) ** 2 - (dv / 0.040) ** 2
    sh = np.maximum(sole, heel)
    dent = -0.022 * np.clip(sh * 10, 0, 1) + 0.006 * np.exp(-((sh + 0.15) / 0.12) ** 2) * (sh < 0)      # bord franc, fond plat
    A_[:, 2] += np.where(top, dent, 0.0)
    PAS_ = np.maximum(PAS_, np.where(top, np.clip(sh * 10, 0, 1), 0.0))
put(bank, A_)
# le creux des pas reçoit un jus plus sombre, comme au parc (sable sec, rendu doux : sans lui le pas ne se voit pas)
ca_ = bank.data.color_attributes.new('pas', 'FLOAT_COLOR', 'POINT')
cv_ = np.ones((len(A_), 4), dtype=np.float32); cv_[:, 0] = cv_[:, 1] = cv_[:, 2] = PAS_
ca_.data.foreach_set('color', cv_.ravel())
nt_ = sable.node_tree; pbs_ = next(n for n in nt_.nodes if n.type == 'BSDF_PRINCIPLED')
src_ = pbs_.inputs['Base Color'].links[0].from_socket
at_ = nt_.nodes.new('ShaderNodeAttribute'); at_.attribute_name = 'pas'
gm_ = nt_.nodes.new('ShaderNodeMath'); gm_.operation = 'MULTIPLY'; gm_.inputs[1].default_value = f('pas_jus', '0.55')
mx_ = nt_.nodes.new('ShaderNodeMix'); mx_.data_type = 'RGBA'; mx_.blend_type = 'MULTIPLY'
nt_.links.new(at_.outputs['Fac'], gm_.inputs[0]); nt_.links.new(gm_.outputs['Value'], mx_.inputs['Factor'])
nt_.links.new(src_, lib.sock(mx_.inputs, 'A', 'RGBA')); lib.sock(mx_.inputs, 'B', 'RGBA').default_value = (0.62, 0.52, 0.40, 1)
nt_.links.new(lib.sock(mx_.outputs, 'Result', 'RGBA'), pbs_.inputs['Base Color'])
bpy.context.view_layer.update()
ground = [bank]
lo, hi = lib.bbox(ground); print('ILE', [round(v * 1000) for v in (hi - lo)])


def sz(x, y):
    return E.surface_z(ground, x, y)


# ---------- le palmier : tronc épaissi, penché, frondes relevées au-dessus de la tête ----------
class Frond:
    """Une fronde : carte de 3 x 8 sommets portant une photo détourée ; sa grille et ses UV servent à tracer son enveloppe."""
    NU, NV = 24, 30


def load_palm():
    pm = lib.load(PALM, 'palmier')
    tr0 = next(o for o in pm.meshes if o.name.endswith('Material.001_0'))
    lf0 = next(o for o in pm.meshes if o.name.endswith('Material.002_0'))
    trunk = E.weld([tr0], 'tronc'); leaves = E.weld([lf0], 'frondes')
    for o in [o for o in bpy.data.objects if o.type == 'EMPTY']: bpy.data.objects.remove(o)
    return trunk, leaves


def frond_grids(leaves):
    """Par fronde : les 24 indices de sommets rangés en grille [v][u] (8 x 3) et leurs UV."""
    bm = bmesh.new(); bm.from_mesh(leaves.data); bm.verts.ensure_lookup_table()
    uvl = bm.loops.layers.uv.active
    out = []
    for comp in E.islands(bm):
        ids = [v.index for v in comp]
        uv = {i: tuple(bm.verts[i].link_loops[0][uvl].uv) for i in ids}
        vs = sorted(set(round(u[1], 4) for u in uv.values()))
        g = [[None] * 3 for _ in vs]
        for i in ids:
            g[vs.index(round(uv[i][1], 4))][int(round(uv[i][0] * 2))] = i
        out.append((np.array(g), np.array([[uv[i] for i in row] for row in g])))   # (8,3) indices ; (8,3,2) uv
    bm.free()
    return out


def envelope(leaves, blur=3, thr=0.25, smooth=14):
    """Enveloppe de la photo de fronde : l'alpha un peu flouté donne, ligne par ligne, le premier et le dernier pixel
    de feuille ; ces deux bords, lissés le long de la fronde, tracent une lame sans trous ni dents."""
    img = next(n.image for n in leaves.data.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE' and n.image.size[1] == 1024)
    w_, h_ = img.size
    px = np.empty(w_ * h_ * 4, dtype=np.float32); img.pixels.foreach_get(px)
    a = px.reshape(h_, w_, 4)[..., 3].astype(np.float64)
    for ax in (0, 1):
        n = 2 * blur + 1; pad = [(0, 0), (0, 0)]; pad[ax] = (blur + 1, blur)
        c = np.cumsum(np.pad(a, pad, mode='edge'), axis=ax)
        hi_ = [slice(None)] * 2; lo_ = [slice(None)] * 2; hi_[ax] = slice(n, n + a.shape[ax]); lo_[ax] = slice(0, a.shape[ax])
        a = (c[tuple(hi_)] - c[tuple(lo_)]) / n
    on = a > thr
    lo = np.full(h_, np.nan); hi = np.full(h_, np.nan)
    for iy in range(h_):
        xs = np.flatnonzero(on[iy])
        if xs.size: lo[iy], hi[iy] = xs[0], xs[-1]
    ok = ~np.isnan(lo); idx = np.arange(h_)
    first, last = idx[ok][0], idx[ok][-1]
    lo = np.interp(idx, idx[ok], lo[ok]); hi = np.interp(idx, idx[ok], hi[ok])
    ker = np.ones(2 * smooth + 1) / (2 * smooth + 1)
    lo = np.convolve(np.pad(lo, smooth, mode='edge'), ker, mode='valid'); hi = np.convolve(np.pad(hi, smooth, mode='edge'), ker, mode='valid')
    X = np.arange(w_)[None, :]
    return (X >= lo[:, None]) & (X <= hi[:, None]) & ((idx >= first) & (idx <= last))[:, None]


def lattice(P, UV, mask):
    """Treillis fin d'une fronde : sommets (x, y, z) et quadrilatères dont le centre tombe dans l'enveloppe de la photo."""
    nu, nv = Frond.NU, Frond.NV
    a = np.arange(2 * nu + 1); b = np.arange(7 * nv + 1)
    qi = np.minimum(a // nu, 1); s = (a - qi * nu) / nu
    qj = np.minimum(b // nv, 6); t = (b - qj * nv) / nv
    QI, QJ = np.meshgrid(qi, qj, indexing='ij'); S, Tt = np.meshgrid(s, t, indexing='ij')
    def bil(G):
        return ((1 - S) * (1 - Tt))[..., None] * G[QJ, QI] + (S * (1 - Tt))[..., None] * G[QJ, QI + 1] \
            + (S * Tt)[..., None] * G[QJ + 1, QI + 1] + ((1 - S) * Tt)[..., None] * G[QJ + 1, QI]
    X, U = bil(P), bil(UV)
    cu = (U[:-1, :-1] + U[1:, :-1] + U[1:, 1:] + U[:-1, 1:]) / 4
    h_, w_ = mask.shape
    ix = np.clip((cu[..., 0] * w_).astype(int), 0, w_ - 1); iy = np.clip((cu[..., 1] * h_).astype(int), 0, h_ - 1)
    keep = mask[iy, ix]
    return X, keep


def crown_points(leaves_xyz, grids, mask):
    """Tous les sommets du treillis qui touchent une facette gardée : l'étendue visible des frondes."""
    pts = []
    for g, uv in grids:
        X, keep = lattice(leaves_xyz[g], uv, mask)
        used = np.zeros(X.shape[:2], bool)
        used[:-1, :-1] |= keep; used[1:, :-1] |= keep; used[1:, 1:] |= keep; used[:-1, 1:] |= keep
        pts.append(X[used])
    return np.concatenate(pts)


def build_palm(base, height, lean, yaw, thick, clear):
    trunk, leaves = load_palm()
    grids = frond_grids(leaves); mask = envelope(leaves)
    T0, L0 = co(trunk), co(leaves)
    zb = np.arange(0.0, 3.7, 0.1); cx = []; cy = []
    for z in zb:
        s = T0[(T0[:, 2] >= z) & (T0[:, 2] < z + 0.1)]
        cx.append(s[:, 0].mean() if len(s) else np.nan); cy.append(s[:, 1].mean() if len(s) else np.nan)
    cx = np.array(cx); cy = np.array(cy); ok = ~np.isnan(cx)
    axc = lambda z: (np.interp(z, zb[ok] + 0.05, cx[ok]), np.interp(z, zb[ok] + 0.05, cy[ok]))
    k = 1 + (thick - 1) * (1 - np.clip((T0[:, 2] - 3.2) / 0.5, 0, 1))      # un jeune palmier de 2,4 m a un tronc plus gros que la réduction d'un grand
    ax, ay = axc(T0[:, 2])
    T0[:, 0] = ax + (T0[:, 0] - ax) * k; T0[:, 1] = ay + (T0[:, 1] - ay) * k
    base0 = np.array([axc(0.0)[0], axc(0.0)[1], 0.0])

    def place(s):
        M = Matrix.Translation(base) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(lean), 4, 'Y') \
            @ Matrix.Scale(s, 4) @ Matrix.Translation(-Vector(base0))
        t, l = mat4(T0, M), mat4(L0, M)
        cc = np.array([t[t[:, 2] > t[:, 2].max() - 0.10][:, 0].mean(), t[t[:, 2] > t[:, 2].max() - 0.10][:, 1].mean(), t[:, 2].max()])
        lifted = 0
        for g, uv in grids:                          # les frondes qui pendent sous clear sont relevées autour de leur racine
            ids = g.ravel(); P = l[ids]
            root = P[np.argmin(np.linalg.norm(P - np.array([cc[0], cc[1], P[:, 2].mean()]), axis=1))]
            tip = P[np.argmax(np.linalg.norm(P - root, axis=1))]
            d = tip - root; d /= np.linalg.norm(d)
            ar = np.cross(d, [0, 0, 1.0])
            if np.linalg.norm(ar) < 1e-6: continue
            ar /= np.linalg.norm(ar)
            for deg in range(0, int(f('maxlift', '55')) + 1):
                Q = rodrigues(P, root, ar, math.radians(deg))
                l[ids] = Q
                if crown_points(l, [(g, uv)], mask)[:, 2].min() >= clear: break
            if deg: lifted += 1
        return t, l, lifted

    s = height / 4.48
    for _ in range(3):                               # la hauteur hors tout, mesurée sur ce qui se voit, fixe l'échelle
        t, l, lifted = place(s)
        vis = crown_points(l, grids, mask)
        top = max(t[:, 2].max(), vis[:, 2].max())
        s *= (height - base[2]) / (top - base[2])
    t, l, lifted = place(s)
    vis = crown_points(l, grids, mask)
    print('PALMIER échelle', round(s, 3), 'frondes relevées', lifted, '/', len(grids), 'bas des frondes', round(vis[:, 2].min() * 1000), 'haut', round(max(t[:, 2].max(), vis[:, 2].max()) * 1000))
    put(trunk, t); put(leaves, l)
    return trunk, leaves, grids, mask


base = Vector((BX, BY, sz(BX, BY) - f('bury', '0.07')))
trunk, leaves, grids, mask = build_palm(base, f('palmh', '2.45'), f('lean', '9'), f('pyaw', '0'), f('thick', '1.32'), f('clear', '1.93'))
bpy.context.view_layer.update()

# matières du palmier : tronc gris-brun, frondes d'un vert franc
lib.tint_wood(trunk.data.materials[0], (f('tr', '0.58'), f('tg', '0.47'), f('tb', '0.36')))
lmat = leaves.data.materials[0]
nt = lmat.node_tree; N, Lk = nt.nodes, nt.links
pr = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); bc = pr.inputs['Base Color']
hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Hue'].default_value = f('lhue', '0.49'); hs.inputs['Saturation'].default_value = f('lsat', '1.15'); hs.inputs['Value'].default_value = f('lval', '1.25')
Lk.new(bc.links[0].from_socket, hs.inputs['Color']); Lk.new(hs.outputs['Color'], bc)

# ---------- une noix de coco scannée, tombée au pied du palmier ----------
def coconuts():
    cp = lib.load(COCO, 'coco')
    husk = E.weld(cp.meshes, 'coco')
    for o in [o for o in bpy.data.objects if o.type == 'EMPTY']: bpy.data.objects.remove(o)
    lo_, hi_ = lib.bbox([husk])
    husk.data.transform(Matrix.Translation(-((lo_ + hi_) / 2)))                  # centrée à l'origine
    for m in husk.data.materials: lib.lit(m, 0.8)                                # un scan sans ombrage : sa texture devient la couleur d'une matière mate
    return husk


fall = coconuts()
fall.rotation_euler = (math.radians(15), math.radians(8), math.radians(35))
FX, FY = f('cx', '-0.30'), f('cy', '0.12')
bpy.context.view_layer.update()
fl, fh = lib.bbox([fall])
fall.location = Vector((FX, FY, sz(FX, FY) + (fh.z - fl.z) / 2 * 0.62))                  # à moitié dans le sable
bpy.context.view_layer.update()
cocos = [fall]


# ---------- quelques galets de grès, à moitié enfouis, au pied du palmier ----------
pebbles = []
for k, (asset, mm, x, y, yaw, sink) in enumerate((('namaqualand_boulder_06', 120, -0.88, 0.02, 40, 0.38), ('namaqualand_boulder_05', 95, -0.74, -0.14, 100, 0.40),
                                                  ('namaqualand_boulder_06', 70, -0.56, -0.05, 200, 0.35), ('namaqualand_boulder_05', 80, 0.96, 0.42, 20, 0.40),
                                                  ('namaqualand_boulder_06', 60, 0.20, 0.52, 300, 0.35))):
    r = lib.load(lib.ph(asset), f'galet_{k}').rotz(yaw).fit('L', mm)
    rl, rh = r.bbox()
    r.root.location += Vector((x - (rl.x + rh.x) / 2, y - (rl.y + rh.y) / 2, sz(x, y) - rl.z - (rh.z - rl.z) * sink))
    bpy.context.view_layer.update()
    pebbles += r.meshes


# ---------- la croix : deux planches d'épave peintes en rouge, enfoncées dans le sable ----------
def peeled_red():
    d = os.path.join(lib.DL, 'polyhaven', 'wood_peeling_paint_weathered')
    m = bpy.data.materials.new('planche_x'); m.use_nodes = True
    nt = m.node_tree; N, Lk = nt.nodes, nt.links
    p = N.get('Principled BSDF')
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / 0.55,) * 3
    Lk.new(tc.outputs['Object'], mp.inputs['Vector'])
    def tex(fn, color=True):
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(d, fn), check_existing=True)
        if not color: t.image.colorspace_settings.name = 'Non-Color'
        t.projection = 'BOX'; t.projection_blend = 0.2
        Lk.new(mp.outputs['Vector'], t.inputs['Vector']); return t
    dif = tex('wood_peeling_paint_weathered_diff_2k.jpg')
    sep = N.new('ShaderNodeSeparateColor'); Lk.new(dif.outputs['Color'], sep.inputs['Color'])
    sub = N.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; Lk.new(sep.outputs['Red'], sub.inputs[0]); Lk.new(sep.outputs['Blue'], sub.inputs[1])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.03; mr.inputs['From Max'].default_value = 0.20      # 1 : la peinture a sauté
    Lk.new(sub.outputs[0], mr.inputs['Value'])
    lum = N.new('ShaderNodeRGBToBW'); Lk.new(dif.outputs['Color'], lum.inputs['Color'])
    shade = N.new('ShaderNodeValToRGB'); shade.color_ramp.elements[0].position = 0.02; shade.color_ramp.elements[0].color = (0.62, 0.62, 0.62, 1)
    shade.color_ramp.elements[1].position = 0.45; shade.color_ramp.elements[1].color = (1, 1, 1, 1)
    Lk.new(lum.outputs['Val'], shade.inputs['Fac'])
    paint = N.new('ShaderNodeMix'); paint.data_type = 'RGBA'; paint.blend_type = 'MULTIPLY'; paint.inputs['Factor'].default_value = 1.0
    lib.sock(paint.inputs, 'A', 'RGBA').default_value = (f('pr', '0.34'), f('pg', '0.032'), f('pb', '0.024'), 1); Lk.new(shade.outputs['Color'], lib.sock(paint.inputs, 'B', 'RGBA'))
    wood = N.new('ShaderNodeMix'); wood.data_type = 'RGBA'; wood.blend_type = 'MULTIPLY'; wood.inputs['Factor'].default_value = 1.0
    lib.sock(wood.inputs, 'A', 'RGBA').default_value = (0.17, 0.15, 0.13, 1); Lk.new(shade.outputs['Color'], lib.sock(wood.inputs, 'B', 'RGBA'))
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; Lk.new(mr.outputs['Result'], mix.inputs['Factor'])
    Lk.new(lib.sock(paint.outputs, 'Result', 'RGBA'), lib.sock(mix.inputs, 'A', 'RGBA')); Lk.new(lib.sock(wood.outputs, 'Result', 'RGBA'), lib.sock(mix.inputs, 'B', 'RGBA'))
    Lk.new(lib.sock(mix.outputs, 'Result', 'RGBA'), p.inputs['Base Color'])
    Lk.new(tex('wood_peeling_paint_weathered_rough_2k.jpg', False).outputs['Color'], p.inputs['Roughness'])
    nm = N.new('ShaderNodeNormalMap'); Lk.new(tex('wood_peeling_paint_weathered_nor_gl_2k.jpg', False).outputs['Color'], nm.inputs['Color'])
    Lk.new(nm.outputs['Normal'], p.inputs['Normal'])
    p.inputs['Specular IOR Level'].default_value = 0.25                                  # une peinture mate : pas de voile blanc
    return m


plank_mat = peeled_red()
iron = lib.principled('clou', (0.05, 0.045, 0.04), 0.9, 0.55)


def plank(name, length, width, thick, loc, yaw, seed):
    """Une planche d'épave : bout irrégulier, gauchie, enfoncée dans le sable ; construite à l'origine, le grain suit sa longueur."""
    rnd = random.Random(seed)
    nx, ny = 28, 4
    bm = bmesh.new()
    xs = [(-0.5 + i / nx) * length for i in range(nx + 1)]
    ys = [(-0.5 + j / ny) * width for j in range(ny + 1)]
    top = [[bm.verts.new((x, y, thick)) for y in ys] for x in xs]
    bot = [[bm.verts.new((x, y, 0.0)) for y in ys] for x in xs]
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]))
            bm.faces.new((bot[i][j], bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j]))
    for i in range(nx):
        bm.faces.new((top[i][0], bot[i][0], bot[i + 1][0], top[i + 1][0])); bm.faces.new((top[i][ny], top[i + 1][ny], bot[i + 1][ny], bot[i][ny]))
    for j in range(ny):
        bm.faces.new((top[0][j], top[0][j + 1], bot[0][j + 1], bot[0][j])); bm.faces.new((top[nx][j], bot[nx][j], bot[nx][j + 1], top[nx][j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ph = [rnd.uniform(0, 6.28) for _ in range(3)]
    for v in bm.verts:                                   # gauchissement léger, bouts rongés
        v.co.z += 0.004 * math.sin(v.co.x * 5.0 + ph[0]) + 0.003 * math.sin(v.co.x * 11 + v.co.y * 20 + ph[1])
        e = abs(v.co.x) / (length / 2)
        if e > 0.93: v.co.x += (1 if v.co.x > 0 else -1) * -0.014 * rnd.random() * (v.co.y / width + 0.6)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = False
    me.materials.append(plank_mat)
    o = lib.link(bpy.data.objects.new(name, me))
    bv = o.modifiers.new('chanfrein', 'BEVEL'); bv.width = 0.004; bv.segments = 2; bv.limit_method = 'ANGLE'
    o.location = loc; o.rotation_euler = (0, 0, math.radians(yaw))
    return o


PL, PW, PT = f('pl', '1.00'), f('pw', '0.13'), f('pt', '0.034')
XC = Vector((f('xx', '0.06'), f('xy', '-0.40')))
pl = []
for k, (yaw, dz, off) in enumerate(((f('x1', '38'), 0.0, (0, 0)), (f('x2', '-34'), PT * 0.9, (0.01, -0.012)))):
    cx_, cy_ = XC.x + off[0], XC.y + off[1]
    zs = [sz(cx_ + dx * math.cos(math.radians(yaw)), cy_ + dx * math.sin(math.radians(yaw))) for dx in (-0.45, -0.3, -0.15, 0.0, 0.15, 0.3, 0.45)]
    z0 = max(zs) if k == 0 else max(zs[1:-1])
    pl.append(plank(f'planche_{k}', PL, PW, PT, Vector((cx_, cy_, z0 - 0.016 + dz)), yaw, 11 + k))
bpy.context.view_layer.update()
nails = []                                                                          # clous de fer aux deux bouts de chaque planche
for o in pl:
    yaw = o.rotation_euler.z
    for dx in (-PL * 0.4, PL * 0.4):
        for dy in (-PW * 0.25, PW * 0.25):
            p = o.location + Vector((dx * math.cos(yaw) - dy * math.sin(yaw), dx * math.sin(yaw) + dy * math.cos(yaw), PT + 0.0))
            nails.append(lib.cyl('clou', (p.x, p.y, p.z - 0.002), (p.x, p.y, p.z + 0.006), 0.0075, iron, verts=8, bevel_mm=1))
bpy.context.view_layer.update()

# ---------- la pelle, plantée à côté : la lame est enfoncée dans le sable ----------
sp = lib.load(lib.ph('rusted_spade_01'), 'pelle')
sv = lib.verts_world(sp.meshes)
zlo, zhi = min(p.z for p in sv), max(p.z for p in sv)
wlo = max(p.x for p in sv if p.z < zlo + 0.15) - min(p.x for p in sv if p.z < zlo + 0.15)
whi = max(p.x for p in sv if p.z > zhi - 0.15) - min(p.x for p in sv if p.z > zhi - 0.15)
if wlo < whi: sp.root.rotation_euler.x = math.pi                                    # la lame vers le bas
sp.root.rotation_euler.y = math.radians(f('stilt', '13'))
sp.root.rotation_euler.z = math.radians(f('sraz', '25'))
bpy.context.view_layer.update()
lo, hi = sp.bbox()
sp.root.location += Vector((SX - (lo.x + hi.x) / 2, SY - (lo.y + hi.y) / 2, (sz(SX, SY) - f('sdepth', '0.15')) - lo.z))
bpy.context.view_layer.update()
spade = sp.meshes

# ---------- doublons : une poignée à droite de la croix, posés à plat, appuyés les uns aux autres ou à moitié debout ----------
coins = []
spec = [(0.70, -0.28, 0, 20, 0.106, 0.004), (0.745, -0.265, 28, 75, 0.098, -0.004), (0.82, -0.38, 4, 200, 0.098, 0.004), (0.90, -0.20, 58, 130, 0.106, 0.020),
        (0.66, -0.43, 12, 300, 0.098, 0.005), (0.90, -0.40, 32, 40, 0.106, 0.012), (0.62, -0.17, 0, 80, 0.106, 0.004)]
photos = [os.path.join(COINS, 'Spain_1687_8_Escudo.jpg'), os.path.join(COINS, 'Portugal_1729_8_Escudos.jpg')]
for k, (x, y, tilt, yaw, d, depth) in enumerate(spec):
    c = T.coin(f'doublon_{k}', photos[k % 2], d * 1000, 7.0)
    lib.link(c)
    R, tt = d / 2, 0.007
    c.rotation_euler = (math.radians(tilt), 0, math.radians(yaw))
    pts = [(x + R * 0.6 * math.cos(a), y + R * 0.6 * math.sin(a)) for a in (0, 1.57, 3.14, 4.71)] + [(x, y)]
    base_z = sum(sz(px_, py_) for px_, py_ in pts) / len(pts)
    c.location = Vector((x, y, base_z + R * math.sin(math.radians(tilt)) + tt / 2 * math.cos(math.radians(tilt)) - depth))
    coins.append(c)
bpy.context.view_layer.update()


# ---------- garni (2026-10-27, Movsar sur la porte : « je le voyais plus garni ») ----------
srgb = lambda h: tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5))
rnd = random.Random(12)
# deux noix de coco de plus au pied du palmier, à moitié dans le sable (copies du scan)
for k, (x, y, rot) in enumerate(((-0.40, -0.02, (40, 10, 120)), (-0.78, 0.50, (70, 30, 250)))):
    o = lib.link(fall.copy()); o.rotation_euler = tuple(math.radians(v) for v in rot)
    bpy.context.view_layer.update(); ol, oh = lib.bbox([o])
    o.location = Vector((x, y, sz(x, y) + (oh.z - ol.z) / 2 * 0.55)); cocos.append(o)
bpy.context.view_layer.update()
# la pioche, couchée à plat près de la pelle, à moitié dans le sable
pk = lib.load(lib.ph('picke_dirty_01'), 'pioche')
PV = lib.verts_world(pk.meshes); pz0 = min(q.z for q in PV); pz1 = max(q.z for q in PV)
pk.fit('H', 900)
PYAW = math.radians(f('pyaw', '26')); hd = Vector((math.cos(PYAW), math.sin(PYAW), 0)); pd = Vector((-hd.y, hd.x, 0))
pk.root.matrix_world = Matrix((pd, Vector((0, 0, 1)), hd)).transposed().to_4x4() @ pk.root.matrix_world
bpy.context.view_layer.update()
pl_, ph_ = pk.bbox(); PC = Vector((f('pkx', '0.42'), f('pky', '0.30'), 0))
pk.root.location += Vector((PC.x - (pl_.x + ph_.x) / 2, PC.y - (pl_.y + ph_.y) / 2, 0)); bpy.context.view_layer.update()
PV = lib.verts_world(pk.meshes)
lift = max(sz(q.x, q.y) - q.z for q in PV[::max(1, len(PV) // 400)])
pk.root.location.z += lift - 0.008; bpy.context.view_layer.update()
pickaxe = pk.meshes
# une bouteille de rhum vide, couchée et à moitié enfouie, le goulot vers les doublons
glass = lib.principled('verre_rhum', srgb('#1f4a2c'), 0.0, 0.12, **{'Transmission Weight': 0.55, 'IOR': 1.5})
cork = lib.principled('bouchon_rhum', srgb('#8a6440'), 0.0, 0.8)
prof = [(0.0, 0.0), (0.037, 0.0), (0.040, 0.006), (0.040, 0.135), (0.036, 0.155), (0.017, 0.180), (0.013, 0.195),
        (0.013, 0.238), (0.0155, 0.242), (0.0155, 0.250), (0.0, 0.250)]
bm = bmesh.new(); NS = 36; rings_ = []
for r_, z_ in prof:
    rings_.append([bm.verts.new((r_ * math.cos(2 * math.pi * k / NS), r_ * math.sin(2 * math.pi * k / NS), z_)) for k in range(NS)])
for i in range(len(rings_) - 1):
    for k in range(NS):
        try: bm.faces.new((rings_[i][k], rings_[i][(k + 1) % NS], rings_[i + 1][(k + 1) % NS], rings_[i + 1][k]))
        except ValueError: pass
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new('rhum'); bm.to_mesh(me); bm.free(); me.materials.append(glass)
for pg in me.polygons: pg.use_smooth = True
bottle = lib.link(bpy.data.objects.new('bouteille_rhum', me))
plug = lib.cyl('bouchon', (0, 0, 0.236), (0, 0, 0.262), 0.0112, cork, verts=20, bevel_mm=1)
plug.parent = bottle
BXY = Vector((f('bx', '0.60'), f('by', '0.04'), 0)); BYAW = math.radians(f('byaw', '-20'))      # sur le dessus plat, entre doublons et pelle
bottle.rotation_euler = (0, math.radians(78), BYAW)
bottle.location = Vector((BXY.x, BXY.y, sz(BXY.x, BXY.y) - 0.012)); bpy.context.view_layer.update()
rum = [bottle, plug]
GARNI = pickaxe + rum
print('GARNI pioche', [round(v * 1000) for v in (pk.bbox()[1] - pk.bbox()[0])], 'pas', len(FOOT))

# ---------- le contour des frondes, pour le plan : les cartes détourées selon leur enveloppe (caché au rendu du décor) ----------
def crown_mesh(leaves, grids, mask):
    L = co(leaves)
    V, F, base_ = [], [], 0
    for g, uv in grids:
        X, keep = lattice(L[g], uv, mask)
        nu1, nv1 = X.shape[:2]
        idx = np.arange(nu1 * nv1).reshape(nu1, nv1) + base_
        ii, jj = np.nonzero(keep)
        F.append(np.stack([idx[ii, jj], idx[ii + 1, jj], idx[ii + 1, jj + 1], idx[ii, jj + 1]], axis=1))
        V.append(X.reshape(-1, 3)); base_ += nu1 * nv1
    V, F = np.concatenate(V), np.concatenate(F)
    used = np.unique(F); remap = -np.ones(len(V), dtype=int); remap[used] = np.arange(len(used))
    me = bpy.data.meshes.new('frondes_trait'); me.from_pydata(V[used].tolist(), [], remap[F].tolist())
    me.update()
    o = lib.link(bpy.data.objects.new('frondes_trait', me)); o.hide_render = True
    return o


crown = crown_mesh(leaves, grids, mask)
bpy.context.view_layer.update()

# ---------- mesure ----------
piece = ground + [trunk, crown] + cocos + pebbles + pl + nails + spade + coins + GARNI
lo, hi = lib.bbox(piece)
vis = co(crown)
print('EMPRISE', [round(v * 1000) for v in (hi - lo)], [round(v * 1000) for v in (*lo, *hi)])
print('FRONDES visibles x', round(vis[:, 0].min() * 1000), round(vis[:, 0].max() * 1000), 'y', round(vis[:, 1].min() * 1000), round(vis[:, 1].max() * 1000), 'z', round(vis[:, 2].min() * 1000), round(vis[:, 2].max() * 1000))
if A.get('measure'): sys.exit(0)

# ---------- studio et rendu ----------
lib.studio('studio_small_09', f('env', '0.22'), rot=40)
c = Vector((0, 0, 1.0))
lib.area('key', (2.6, -5.0, 4.4), c, 1800, 1.2, (1.0, 0.93, 0.84))
lib.area('rim', (-3.8, 4.0, 3.6), c, 1200, 1.8, (0.88, 0.94, 1.0))
lib.area('fill', (-5.0, -3.0, 1.4), c, 240, 3.5)
lib.shadow_catcher(40)
dev = lib.cycles(W, H, SAMPLES, exposure=f('exposure', '0'))
print('DEVICE', dev)
cam = lib.camera(f('lens', '55'))
E.frame_tight(cam, piece, az=f('az', '-30'), el=f('el', '18'), margin=0.04)
if not A.get('lines-only'):
    lib.render(os.path.join(OUT, 'hero.png'), white=True)
    if A.get('close'):                                  # gros plan de contrôle : la croix, la pelle, les doublons
        E.frame_tight(cam, pl + spade + coins + nails + cocos, az=f('caz', '-25'), el=f('cel', '28'), margin=0.1)
        lib.render(os.path.join(OUT, 'gros-plan.png'), white=True)
        E.frame_tight(cam, [crown, trunk], az=f('caz', '-25'), el=f('cel', '10'), margin=0.1)
        lib.render(os.path.join(OUT, 'gros-plan-couronne.png'), white=True)

# ---------- les vues au trait : le contour des frondes remplace leurs cartes ; galets et noix de coco au contour seul ----------
if not A.get('nolines'):
    for o in pebbles + cocos:                          # un scan en triangles séparés se dessine en gribouillis : recousu, allégé
        E.merge(o, 0.0004 / max(o.matrix_world.to_scale()))
    E.decimated(pebbles + cocos, 0.25)
    crown.hide_render = False; leaves.hide_render = True
    TV = co(trunk)
    def diam(z, dz=0.025):                            # le tronc penche vers +X : son diamètre est l'étendue en Y d'une tranche
        s = TV[(TV[:, 2] > z - dz) & (TV[:, 2] < z + dz)]
        return float(s[:, 1].max() - s[:, 1].min())
    zs = sz(BX, BY)
    z0_, z1_ = zs + 0.12, float(vis[:, 2].max()) - 0.35
    c0 = TV[(TV[:, 2] > z0_ - 0.03) & (TV[:, 2] < z0_ + 0.03)][:, :2].mean(axis=0)
    c1 = TV[(TV[:, 2] > z1_ - 0.03) & (TV[:, 2] < z1_ + 0.03)][:, :2].mean(axis=0)
    lean_deg = math.degrees(math.atan2(float(np.hypot(*(c1 - c0))), z1_ - z0_))
    print('TRONC Ø sable', round(diam(zs + 0.05) * 1000), 'à 1000', round(diam(1.0) * 1000), 'à 1800', round(diam(1.8) * 1000), 'penche', round(lean_deg, 1))
    marks = lib.marks_mm(ile=bank, palmier=[trunk, crown], tronc=trunk, frondes=crown, croix=pl, pelle=spade, pieces=coins, coco=[fall], cocos=cocos,
                         galets=pebbles, bas_frondes=float(vis[:, 2].min()), haut_frondes=float(vis[:, 2].max()),
                         tronc_d0=diam(zs + 0.05), tronc_d1=diam(1.0), tronc_d2=diam(1.8), penche=lean_deg / 1000.0,
                         planche_l=PL, planche_w=PW, planche_e=PT, doublon_d=sum(s_[4] for s_ in spec) / len(spec), pelle_prof=f('sdepth', '0.15'),
                         pioche=pickaxe, bouteille=rum)
    lib.line_views(OUT, piece, views=tuple(A.get('views', 'front,left,top').split(',')), marks=marks, outline_only=pebbles + cocos)
print('OK', OUT)
