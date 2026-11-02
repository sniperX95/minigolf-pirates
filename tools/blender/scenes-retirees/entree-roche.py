# Pièce 16, l'entrée du minigolf : un crâne de roche dont la bouche ouverte fait l'entrée. Seb (2026-10-28) a refusé la porte
# de navire et montré ce qu'il veut : le rocher-crâne des Pirates Playmobil, un crâne de pierre grise moussue posé sur deux
# piliers de rochers, les dents du haut au-dessus du passage, des feux de chaque côté ; Movsar : « fais en fonction d'eux, un
# truc beaucoup, beaucoup plus quali ». Seb : « avec des dents », « un peu glauque », « une petite lumière sur une bougie »,
# « là, je ne trouve pas assez sale », « waouh, j'ai envie de rentrer dedans ».
# La porte double de 1,80 reste et s'ouvre vers le hall ; ses battants portent un sticker (la gorge, les dents du bas). Le crâne
# et ses rochers tiennent dans les 1,50 m libres au-dessus des portes (3,60 en tout) et les 40 cm de chaque côté ; rien ne
# descend dans la baie sous 2,10, et 7 cm restent libres contre chaque battant ouvert.
# Le crâne : « Human Male Skull » (Ruslan Gadzhiev, Sketchfab, CC BY 4.0), sculpté, refait en roche : le visage garde ses
# proportions, le dôme se tasse sous les rochers. Les rochers, les fougères et les racines : Poly Haven (CC0). Les bougies :
# « Melted Candles and Book Sculpt » (POLYCOSM, Sketchfab, CC BY 4.0), en LED.
#   blender -b -Y --factory-startup -P tools/blender/scenes/entree.py -- [--out dir] [--size 2000x1500] [--samples 256]
#       [--ambiance] [--nuit_seule] [--size_nuit 1500x2000] [--samples_nuit 256] [--sticker_px 3000] [--measure] [--nolines] [--lines-only]
import sys, os, math, random, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import lib, lib_epaves as E

A = lib.args()
OUT = os.path.abspath(A.get('out', os.path.join(lib.ROOT, 'out', 'blender', 'entree')))
os.makedirs(OUT, exist_ok=True)
W, H = [int(v) for v in A.get('size', '2000x1500').split('x')]
SAMPLES = int(A.get('samples', '256'))
f = lambda k, d: float(A.get(k, d))
SF = os.path.join(lib.DL, 'sketchfab')
RUSLAN = os.path.join(SF, 'f1eaaef50e5845c796d6834fd1b702e5', 'model.glb')   # Human Male Skull, Ruslan Gadzhiev, CC BY 4.0
CANDLES = os.path.join(SF, '3036de18fb6840c587c0f00c26bd88b5', 'model.glb')  # Melted Candles and Book Sculpt, POLYCOSM, CC BY 4.0
DW, DH, SIDE = f('baie', '1.80'), f('baie_h', '2.10'), f('cote', '0.40')   # la baie (deux battants de 0,90), sa hauteur, la place de chaque côté
TOPMAX = f('plafond', '3.60')                                                # 1,50 m libres au-dessus des portes (Movsar, 2026-10-28)
CLR = f('clr', '0.07')                                                       # contre chaque battant, 7 cm sans décor : un battant ouvert à 90° vers le hall y passe
YF, LT = f('yf', '0.02'), f('lt', '0.05')                                    # la face avant des battants, 2 cm en retrait du nu du mur, et leur épaisseur
XIN, XOUT = DW / 2 + CLR, DW / 2 + SIDE                                      # sous 2,10, le décor des côtés tient entre ces deux abscisses
DEPTH = f('prof', '0.55')                                                    # les piliers avancent de 55 cm devant le mur
rng = random.Random(int(A.get('seed', '7')))
lib.reset()


def bake(o):
    """Transformation monde cuite dans le maillage : objet sans parent, à l'identité."""
    M = o.matrix_world.copy(); o.parent = None
    o.data.transform(M); o.matrix_world = Matrix.Identity(4)
    return o


def world_co(o):
    co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    M = np.array(o.matrix_world); return co @ M[:3, :3].T + M[:3, 3]


def set_co(o, co):
    o.data.vertices.foreach_set('co', np.asarray(co, dtype=np.float64).ravel()); o.data.update()


def vbox(objs):
    co = np.concatenate([world_co(o) for o in objs if o.type == 'MESH' and len(o.data.vertices)])
    return Vector(co.min(0)), Vector(co.max(0))


def keep(o, test):
    """Garde du maillage les faces dont le centre passe le test (x, y, z) ; le reste est jeté."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    gone = [fc for fc in bm.faces if not test(fc.calc_center_median())]
    bmesh.ops.delete(bm, geom=gone, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(o.data); bm.free(); o.data.update()
    return o


def bvh_of(objs):
    vs, ps = [], []
    for o in objs:
        co = world_co(o); n0 = len(vs); vs += [tuple(v) for v in co]
        ps += [tuple(n0 + i for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(vs, ps)


def node(N, kind, **kw):
    n = N.new(kind)
    for k, v in kw.items():
        if k.startswith('in_'): n.inputs[k[3:].replace('_', ' ')].default_value = v
        else: setattr(n, k, v)
    return n


def hexc(h):
    h = h.lstrip('#'); return tuple(((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4)) + (1.0,)


def mix(N, L, a, b, fac=1.0, blend='MIX'):
    """Mélange de deux couleurs (prises de sorties ou données en valeurs) ; fac est un nombre ou une sortie."""
    m = node(N, 'ShaderNodeMix', data_type='RGBA', blend_type=blend)
    ins = {s.identifier: s for s in m.inputs}
    for key, v in (('A_Color', a), ('B_Color', b)):
        if isinstance(v, tuple): ins[key].default_value = v
        else: L.new(v, ins[key])
    if isinstance(fac, float): ins['Factor_Float'].default_value = fac
    else: L.new(fac, ins['Factor_Float'])
    return next(s for s in m.outputs if s.identifier == 'Result_Color')


# ---------- le mur et la baie ; les deux battants : la porte existante, plate, son sticker viendra dessus ----------
LX = ((-DW / 2 + 0.003, -0.002), (0.002, DW / 2 - 0.003))
leaf_m = lib.principled('battant', (0.012, 0.010, 0.009), 0.0, 0.55)
leaves = [lib.box(f'battant_{k}', (x0, YF, 0.010), (x1, YF + LT, DH - 0.012), leaf_m, bevel_mm=2) for k, (x0, x1) in enumerate(LX)]

# ---------- le crâne : celui de Ruslan Gadzhiev, sa mâchoire mise à part (elle servira au sticker et au sol) ----------
rs = lib.load(RUSLAN, 'ruslan')
extra = [o.name for o in rs.objs if o.type != 'MESH'] + [rs.root.name]
cr = E.weld(rs.objs, 'crane')
for n_ in extra:
    if n_ in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n_])
E.merge(cr, 0.0005)
co0 = world_co(cr)
bm = bmesh.new(); bm.from_mesh(cr.data)
isl = sorted(E.islands(bm), key=len, reverse=True)                           # le crâne, la mâchoire, puis les 32 dents
teeth = [np.array([v.index for v in c]) for c in isl[2:]]
tz = np.array([co0[t, 2].mean() for t in teeth])
srt = np.sort(tz); zsplit = srt[np.argmax(np.diff(srt))] + np.diff(srt).max() / 2   # les dents du haut et du bas, de part et d'autre du plus grand écart
up_t = [t for t, z in zip(teeth, tz) if z > zsplit]
cran_i = np.array([v.index for v in isl[0]]); jaw_i = np.concatenate([[v.index for v in isl[1]]] + [t for t, z in zip(teeth, tz) if z <= zsplit])
up_i = np.concatenate(up_t)
ZT = co0[up_i, 2].min()                                                      # la pointe des incisives
ZG = co0[cran_i, 2].min()                                                    # le bord des gencives
ZV = co0[cran_i, 2].max()                                                    # le vertex
ZB = f('zbrow_raw', '6.3')                                                   # le haut de l'arcade sourcilière, relevé sur la carte de face du modèle
cc = co0[cran_i]
WX = 2 * np.abs(cc[cc[:, 2] < ZB, 0]).max()                                  # la largeur du visage, sous l'arcade
jaw = cr.copy(); jaw.data = cr.data.copy(); lib.link(jaw); jaw.name = 'machoire_src'; jaw.hide_render = True
js = set(jaw_i.tolist())
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index in js], context='VERTS'); bm.to_mesh(cr.data); bm.free()
bj = bmesh.new(); bj.from_mesh(jaw.data)
bmesh.ops.delete(bj, geom=[v for v in bj.verts if v.index not in js], context='VERTS'); bj.to_mesh(jaw.data); bj.free()
print('RUSLAN dents', len(up_t), 'haut ; pointe', round(ZT, 2), 'gencive', round(ZG, 2), 'arcade', ZB, 'vertex', round(ZV, 2), 'largeur', round(WX, 2))

# l'échelle : le visage remplit le haut de l'entrée ; des incisives à l'arcade il garde ses proportions (KF près de 1),
# les dents s'allongent un peu (on les voit de loin), le dôme se tasse sous les rochers du haut
WSK = f('wsk', '2.05')
S = WSK / WX
ZTIP = DH + f('ztip', '0.015')                                               # les dents du haut juste au-dessus du passage
ZBT = f('zbrow', '3.48')                                                     # où arrive le haut de l'arcade
KTZ = f('ktz', '1.35')
HG, HB = ZG - ZT, ZB - ZT
KF = ((ZBT - ZTIP) / S - HG * KTZ) / (HB - HG)
KD = (TOPMAX - 0.03 - ZBT) / S / (ZV - ZB)
hs = np.linspace(-3.0, ZV - ZT + 1.0, 2401)
dg = np.where(hs < HG, KTZ, np.where(hs < HB, KF, KD))
kern = np.ones(41) / 41; dg = np.convolve(np.pad(dg, 20, mode='edge'), kern, mode='valid')
gz = np.concatenate([[0], np.cumsum((dg[1:] + dg[:-1]) / 2 * np.diff(hs))]); gz -= np.interp(0.0, hs, gz)
KM, KDX = f('kmouth', '1.18'), f('kdome', '0.88')                            # la bouche s'élargit un peu, le dôme se resserre
HN1, HN2 = f('hn1', '3.3'), f('hn2', '5.0')                                  # du bas du nez à son milieu, l'élargissement s'efface
YC, KY = f('ycut_raw', '-1.6'), f('ky', '0.68')                              # la coupe arrière (unités du modèle) et l'écrasement en profondeur


def xform(p):
    """Du modèle à la scène : un point (n, 3) du crâne de Ruslan, face vers le hall (-Y)."""
    h = p[:, 2] - ZT
    kx = (1 + (KM - 1) * np.clip((HN2 - h) / (HN2 - HN1), 0, 1)) * (1 + (KDX - 1) * np.clip((h - HB) / 1.5, 0, 1))
    return np.stack([p[:, 0] * S * kx, -0.004 - (YC - p[:, 1]) * S * KY, ZTIP + S * np.interp(h, hs, gz)], 1)


co = xform(world_co(cr))
over = np.abs(co[:, 0]) < XIN
co[:, 2] = np.where(over, np.maximum(co[:, 2], DH + 0.004), co[:, 2])         # rien ne descend dans la baie
set_co(cr, co)
keep(cr, lambda c: c.y < -0.002)
set_co(jaw, xform(world_co(jaw)))
print('CRÂNE KF', round(KF, 3), 'KD', round(KD, 3), 'arcade à', round(float(xform(np.array([[0, -6, ZB]]))[0, 2]), 3),
      'boîte', [round(v * 1000) for v in (*vbox([cr])[0], *vbox([cr])[1])])
bvh_s = bvh_of([cr])

# ---------- la roche : le crâne taillé dans une pierre grise, verdie de mousse sur le dessus, noircie de crasse au fond des
# creux et de coulures sous les orbites ; Seb : « pas assez sale » ----------
PH = os.path.join(lib.DL, 'polyhaven')


def maps(asset):
    d = os.path.join(PH, asset)
    return {k: next((os.path.join(d, x) for x in sorted(os.listdir(d)) if k in x), None) for k in ('_diff_', '_disp_', '_arm_', '_rough_')}


def stone_mat(name, base=A.get('pierre', 'rock_boulder_dry'), moss=A.get('mousse', 'mossy_rock'), size=f('grain', '0.85'), tint=A.get('teinte', '#8c877c'), teeth=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N, L = nt.nodes, nt.links
    pb = N.get('Principled BSDF')
    geo = N.new('ShaderNodeNewGeometry')

    def img(path, sc, color=True):
        mp = node(N, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / sc,) * 3
        L.new(geo.outputs['Position'], mp.inputs['Vector'])
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True)
        if not color: t.image.colorspace_settings.name = 'Non-Color'
        t.projection = 'BOX'; t.projection_blend = 0.3
        L.new(mp.outputs['Vector'], t.inputs['Vector']); return t
    b, mo = maps(base), maps(moss)
    col = mix(N, L, img(b['_diff_'], size).outputs['Color'], hexc(tint), 1.0, 'MULTIPLY')
    if teeth:                                                                 # sous teeth, la pierre tourne à l'os : les dents
        sp_ = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sp_.inputs[0])
        tm = node(N, 'ShaderNodeMapRange', in_From_Min=teeth + 0.03, in_From_Max=teeth - 0.03); L.new(sp_.outputs['Z'], tm.inputs['Value'])
        col = mix(N, L, col, mix(N, L, img(b['_diff_'], size).outputs['Color'], hexc(A.get('os', '#c9bc9e')), 1.0, 'MULTIPLY'), tm.outputs['Result'])
    # la mousse sur ce qui regarde le ciel, par plaques
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], sep.inputs[0])
    up = node(N, 'ShaderNodeMapRange', in_From_Min=0.25, in_From_Max=0.8); L.new(sep.outputs['Z'], up.inputs['Value'])
    nz = node(N, 'ShaderNodeTexNoise', in_Scale=2.2, in_Detail=8.0, in_Roughness=0.65); L.new(geo.outputs['Position'], nz.inputs['Vector'])
    pm = node(N, 'ShaderNodeMath', operation='MULTIPLY'); L.new(up.outputs['Result'], pm.inputs[0]); L.new(nz.outputs['Fac'], pm.inputs[1])
    gate = node(N, 'ShaderNodeMapRange', in_From_Min=f('mmin', '0.16'), in_From_Max=f('mmax', '0.30')); L.new(pm.outputs['Value'], gate.inputs['Value'])
    col = mix(N, L, col, mix(N, L, img(mo['_diff_'], size * 0.8).outputs['Color'], hexc(A.get('vert', '#9fbf5a')), 1.0, 'MULTIPLY'), gate.outputs['Result'])
    li = maps(A.get('lichen', 'lichen_rock'))                                # du lichen sombre, par plaques
    nzl = node(N, 'ShaderNodeTexNoise', in_Scale=1.3, in_Detail=6.0, in_Roughness=0.6); L.new(geo.outputs['Position'], nzl.inputs['Vector'])
    gl = node(N, 'ShaderNodeMapRange', in_From_Min=0.52, in_From_Max=0.62); L.new(nzl.outputs['Fac'], gl.inputs['Value'])
    col = mix(N, L, col, img(li['_diff_'], size * 0.9).outputs['Color'], gl.outputs['Result'])
    # la crasse au fond des creux
    ao = node(N, 'ShaderNodeAmbientOcclusion', samples=12); ao.inputs['Distance'].default_value = f('aod', '0.14')
    rp = N.new('ShaderNodeValToRGB'); e0, e1 = rp.color_ramp.elements
    e0.position, e0.color = 0.12, hexc('#0d0b08'); e1.position, e1.color = 0.9, (1, 1, 1, 1)
    L.new(ao.outputs['AO'], rp.inputs['Fac'])
    col = mix(N, L, col, rp.outputs['Color'], 1.0, 'MULTIPLY')
    # des coulures noires, étirées en hauteur
    mp2 = node(N, 'ShaderNodeMapping'); mp2.inputs['Scale'].default_value = (7.0, 7.0, 0.55); L.new(geo.outputs['Position'], mp2.inputs['Vector'])
    nz2 = node(N, 'ShaderNodeTexNoise', in_Scale=2.6, in_Detail=4.0); L.new(mp2.outputs['Vector'], nz2.inputs['Vector'])
    rp2 = N.new('ShaderNodeValToRGB'); a0, a1 = rp2.color_ramp.elements
    a0.position, a0.color = 0.50, (1, 1, 1, 1); a1.position, a1.color = 0.70, hexc('#2a241c')
    L.new(nz2.outputs['Fac'], rp2.inputs['Fac'])
    col = mix(N, L, col, rp2.outputs['Color'], 1.0, 'MULTIPLY')
    L.new(col, pb.inputs['Base Color'])
    rough = img(b['_rough_'] or b['_arm_'], size, False)
    rmul = node(N, 'ShaderNodeMath', operation='MULTIPLY_ADD'); rmul.inputs[1].default_value = 0.6; rmul.inputs[2].default_value = 0.35
    L.new(rough.outputs['Color'], rmul.inputs[0]); L.new(rmul.outputs['Value'], pb.inputs['Roughness'])
    # le relief fin de la pierre : la carte de hauteur de la texture, en bosse
    bp = node(N, 'ShaderNodeBump', in_Strength=f('bump', '0.9'), in_Distance=0.012)
    L.new(img(b['_disp_'], size, False).outputs['Color'], bp.inputs['Height'])
    bp2 = node(N, 'ShaderNodeBump', in_Strength=0.5, in_Distance=0.003)
    L.new(nz.outputs['Fac'], bp2.inputs['Height']); L.new(bp.outputs['Normal'], bp2.inputs['Normal'])
    L.new(bp2.outputs['Normal'], pb.inputs['Normal'])
    return m


stone = stone_mat('pierre', teeth=ZTIP + f('dents_os', '0.22'))
cr.data.materials.clear(); cr.data.materials.append(stone)
for p in cr.data.polygons: p.use_smooth = True
sub = cr.modifiers.new('fin', 'SUBSURF'); sub.levels = 0; sub.render_levels = 1
for k_, (sz_, st_) in enumerate(((f('erosion_taille', '0.20'), f('erosion', '0.036')), (0.045, f('erosion_fine', '0.012')))):
    er = bpy.data.textures.new(f'erosion{k_}', 'CLOUDS'); er.noise_scale = sz_; er.noise_depth = 5; er.noise_type = 'HARD_NOISE'
    dm = cr.modifiers.new(f'erosion{k_}', 'DISPLACE'); dm.texture = er; dm.texture_coords = 'GLOBAL'; dm.strength = st_; dm.mid_level = 0.5

# ---------- la roche : une paroi scannée (« Rock Wall Scan », CommonSpence, Sketchfab, CC BY 4.0) recadrée sur l'entrée, son
# relief aplati devant le mur ; la baie y est découpée et la roche rentre dans le mur au bord de la porte, en haut et sur les
# côtés : un seul massif dans lequel le crâne est taillé, pas des blocs posés les uns sur les autres ----------
WALL = os.path.join(SF, '166ad4fc797c4289ae20e665e3b6a1d0', 'model.glb')
RX, RZ, RH = f('roche_x', '3.0'), f('roche_z', '8.75'), f('roche_h', '4.85')  # la fenêtre prise dans la paroi (son centre, son pied, sa hauteur)
RS = TOPMAX / RH
RB, KYW = f('roche_fond', '0.6'), f('roche_ky', '0.5')                       # au-delà de RB derrière le plan moyen, la roche est au mur
pw = lib.load(WALL, 'paroi')
extra = [o.name for o in pw.objs if o.type != 'MESH'] + [pw.root.name]
half = (XOUT + 0.1) / RS
inside = [o for o in pw.meshes if (lambda lo_, hi_: hi_.x > RX - half and lo_.x < RX + half and hi_.z > RZ - 0.1 and lo_.z < RZ + RH + 0.1)(*lib.bbox([o]))]
for o in pw.meshes:
    if o not in inside: bpy.data.objects.remove(o)
roche = E.weld(inside, 'roche')
for n_ in extra:
    if n_ in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n_])
me = roche.data; nf = len(me.polygons)
fc = np.empty(nf * 3); me.polygons.foreach_get('center', fc); fc = fc.reshape(-1, 3)
fn = np.empty(nf * 3); me.polygons.foreach_get('normal', fn); fn = fn.reshape(-1, 3)
ar = np.empty(nf); me.polygons.foreach_get('area', ar)
fr = fn[:, 1] < -0.2
P = np.linalg.lstsq(np.c_[np.ones(fr.sum()), fc[fr, 0], fc[fr, 2]] * ar[fr, None], fc[fr, 1] * ar[fr], rcond=None)[0]   # le plan moyen de la paroi


def ss(d, w):
    t = np.clip(d / w, 0, 1); return t * t * (3 - 2 * t)


def ragged(u, k):
    """Un bord qui ondule, jamais droit : de 2 à 6 cm en retrait de la limite."""
    return 0.04 + 0.015 * np.sin(u * 7.3 + k) + 0.008 * np.sin(u * 19.1 + 2 * k)


CX0, CZ0 = f('coin_x', '0.82'), f('coin_z', '2.90')                           # les coins du haut s'arrondissent : le massif fait une arche


def env(X, Z):
    """Ce qui sépare un point du bord du massif (positif dedans) : les côtés, le haut, les coins arrondis, tous ondulés."""
    d = np.minimum(XOUT - ragged(Z, np.sign(X)) - np.abs(X), TOPMAX - ragged(X, 3.0) - Z)
    a, b = XOUT - CX0, TOPMAX - CZ0
    q = np.hypot(np.maximum(np.abs(X) - CX0, 0) / a, np.maximum(Z - CZ0, 0) / b)
    return np.minimum(d, (1 - q) * min(a, b) - 0.6 * ragged(Z + X, 1.7))


def wall_map(p):
    X = (p[:, 0] - RX) * RS; Z = (p[:, 2] - RZ) * RS
    r = p[:, 1] - (P[0] + P[1] * p[:, 0] + P[2] * p[:, 2])
    Y = -np.maximum(RB - r, 0) * RS * KYW
    dop = np.hypot(np.maximum(np.abs(X) - XIN, 0), np.maximum(Z - DH, 0))
    m = ss(dop, f('rentre_porte', '0.09')) * ss(env(X, Z), 0.06)
    return np.stack([X, -0.003 + (Y + 0.003) * m, Z], 1)


co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co)
set_co(roche, wall_map(co.reshape(-1, 3)))
# derrière le crâne, la roche recule jusqu'au mur : le crâne sort du massif au lieu d'être posé devant
GX, GZ, GS = np.arange(-1.24, 1.2401, 0.02), np.arange(1.95, 3.7001, 0.02), 0.02
fp = np.array([[1.0 if bvh_s.ray_cast(Vector((x, -3.0, z)), Vector((0, 1, 0)), 4.0)[0] is not None else 0.0 for x in GX] for z in GZ])


def blur(a, r):
    k = np.ones(2 * r + 1) / (2 * r + 1)
    a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, mode='edge'), k, mode='valid'), 0, a)
    return np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, mode='edge'), k, mode='valid'), 1, a)


fp = blur(np.clip(blur(fp, 3) * 2.0, 0, 1), 2)


def sample(grid, x, z):
    ix = np.clip((x - GX[0]) / GS, 0, len(GX) - 1.001); iz = np.clip((z - GZ[0]) / GS, 0, len(GZ) - 1.001)
    i0, j0 = iz.astype(int), ix.astype(int); ti, tj = iz - i0, ix - j0
    return (grid[i0, j0] * (1 - ti) * (1 - tj) + grid[i0 + 1, j0] * ti * (1 - tj) + grid[i0, j0 + 1] * (1 - ti) * tj + grid[i0 + 1, j0 + 1] * ti * tj)


c_ = world_co(roche)
c_[:, 1] = -0.003 + (c_[:, 1] + 0.003) * (1 - f('recul', '0.92') * sample(fp, c_[:, 0], c_[:, 2]))
set_co(roche, c_)
fc = wall_map(fc)
X_, Z_ = fc[:, 0], fc[:, 2]
ok = (env(X_, Z_) >= -0.002) & (Z_ >= -0.01) & ~((np.abs(X_) < XIN) & (Z_ < DH + 0.002))
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(~ok)[0]], context='FACES')
# la baie coupée net : aux plans x = ±XIN sous 2,10 et z = 2,10 au-dessus de la porte, rien ne déborde d'une demi-face
for co_, no_ in (((-XIN, 0, 0), (1, 0, 0)), ((XIN, 0, 0), (1, 0, 0)), ((0, 0, DH), (0, 0, 1))):
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co_, plane_no=no_)
bmesh.ops.delete(bm, geom=[fc for fc in bm.faces if (lambda c: abs(c.x) < XIN - 1e-4 and c.z < DH - 1e-4)(fc.calc_center_median())], context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bm.to_mesh(me); bm.free(); me.update()
for p_ in me.polygons: p_.use_smooth = True
print('ROCHE', len(me.polygons), 'faces', [round(v * 1000) for v in (*vbox([roche])[0], *vbox([roche])[1])])


def add_moss(m, moss=A.get('mousse', 'mossy_rock'), size=0.7):
    """La mousse et la crasse ajoutées à la texture d'un scan : sur ce qui regarde le ciel, au fond des creux."""
    N, L = m.node_tree.nodes, m.node_tree.links
    pb = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    if not pb.inputs['Base Color'].links: return
    base = pb.inputs['Base Color'].links[0].from_socket
    geo = N.new('ShaderNodeNewGeometry')
    mp = node(N, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / size,) * 3; L.new(geo.outputs['Position'], mp.inputs['Vector'])
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(maps(moss)['_diff_'], check_existing=True); t.projection = 'BOX'; t.projection_blend = 0.3
    L.new(mp.outputs['Vector'], t.inputs['Vector'])
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], sep.inputs[0])
    up = node(N, 'ShaderNodeMapRange', in_From_Min=0.35, in_From_Max=0.85); L.new(sep.outputs['Z'], up.inputs['Value'])
    nz = node(N, 'ShaderNodeTexNoise', in_Scale=3.0, in_Detail=8.0, in_Roughness=0.65); L.new(geo.outputs['Position'], nz.inputs['Vector'])
    pm = node(N, 'ShaderNodeMath', operation='MULTIPLY'); L.new(up.outputs['Result'], pm.inputs[0]); L.new(nz.outputs['Fac'], pm.inputs[1])
    gate = node(N, 'ShaderNodeMapRange', in_From_Min=f('rmmin', '0.18'), in_From_Max=f('rmmax', '0.32')); L.new(pm.outputs['Value'], gate.inputs['Value'])
    col = mix(N, L, base, mix(N, L, t.outputs['Color'], hexc(A.get('vert', '#9fbf5a')), 1.0, 'MULTIPLY'), gate.outputs['Result'])
    ao = node(N, 'ShaderNodeAmbientOcclusion', samples=8); ao.inputs['Distance'].default_value = 0.10
    rp = N.new('ShaderNodeValToRGB'); e0, e1 = rp.color_ramp.elements
    e0.position, e0.color = 0.15, hexc('#1a1611'); e1.position, e1.color = 0.9, (1, 1, 1, 1)
    L.new(ao.outputs['AO'], rp.inputs['Fac'])
    L.new(mix(N, L, col, rp.outputs['Color'], 1.0, 'MULTIPLY'), pb.inputs['Base Color'])


for m_ in roche.data.materials: add_moss(m_)
rocks = [roche]

# ---------- derrière le crâne, le mur peint en noir : tout ce qui s'ouvre entre les rochers et les os paraît sans fond ----------
black = lib.principled('noir_bouche', (0.006, 0.005, 0.005), 0.0, 0.95)
mouth_paint = [lib.box('fond_noir', (-1.05, -0.0012, DH), (1.05, -0.0002, 3.45), black),
               lib.box('tableau_g', (-DW / 2 - 0.001, -0.0002, 0.0), (-DW / 2, YF, DH), black),
               lib.box('tableau_d', (DW / 2, -0.0002, 0.0), (DW / 2 + 0.001, YF, DH), black),
               lib.box('tableau_haut', (-DW / 2, -0.0002, DH - 0.001), (DW / 2, YF, DH), black)]

# ---------- les bougies, en LED : trois au fond de chaque orbite, d'autres sur les pommettes et les rochers ; Seb : « une petite
# lumière sur une bougie » ----------
cs = lib.load(CANDLES, 'bougies')
cnames = [o.name for o in cs.objs] + [cs.root.name]
cmeshes = [o for o in cs.objs if o.type == 'MESH']
for o in cmeshes: bake(o)
wax = lib.principled('cire', hexc('#d6c9a8')[:3], 0.0, 0.42, **{'Subsurface Weight': 0.22, 'Subsurface Radius': (0.55, 0.45, 0.35)})
CSRC, CR = {}, {}
cgroups = {key: [o for o in cmeshes if o.name.startswith(key)] for key in ('Candle 01', 'Candle 02')}   # weld() retire ses sources
for key, objs_ in cgroups.items():
    w_ = E.weld(objs_, 'src_' + key[-2:])
    c_ = world_co(w_); top = c_[c_[:, 2] > c_[:, 2].max() - 0.2 * np.ptp(c_[:, 2])]
    ax = top[:, :2].mean(0); k_ = 1.0 / np.ptp(c_[:, 2])                      # base au sol, axe de la mèche en 0, hauteur 1
    c_[:, :2] = (c_[:, :2] - ax) * k_; c_[:, 2] = (c_[:, 2] - c_[:, 2].min()) * k_
    set_co(w_, c_); E.merge(w_, 0.0004)
    w_.data.materials.clear(); w_.data.materials.append(wax)
    for p in w_.data.polygons: p.use_smooth = True
    w_.hide_render = True; w_.hide_viewport = True
    CSRC[key[-2:]] = w_
    CR[key[-2:]] = float(np.hypot(c_[:, 0], c_[:, 1]).max())                   # le rayon de la bougie et de sa flaque de cire, hauteur 1
for n_ in cnames:
    if n_ in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n_])
flame_m = lib.principled('flamme', (1.0, 0.62, 0.25), 0.0, 0.5)
fpb = next(n for n in flame_m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
fpb.inputs['Emission Color'].default_value = (1.0, 0.55, 0.18, 1); fpb.inputs['Emission Strength'].default_value = f('flame', '28')
LIGHTS = []


def candle(name, base, height, kind, rot, glow=None, fat=None):
    """Une bougie fondue posée par sa base, sa flamme LED et la lueur qu'elle jette ; fat l'épaissit."""
    src = CSRC[kind]; fat = fat or f('fat', '1.5')
    o = src.copy(); o.data = src.data; lib.link(o); o.name = name; o.hide_render = False; o.hide_viewport = False
    o.matrix_world = Matrix.Translation(base) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Diagonal((height * fat, height * fat, height, 1.0))
    tip = base + Vector((0, 0, height * 0.99))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.006 + 0.03 * height, segments=16, ring_count=8, location=tip + Vector((0, 0, 0.014 + 0.05 * height)))
    fl = bpy.context.active_object; fl.name = name + '_flamme'; fl.scale = (1, 1, 2.6); fl.data.materials.append(flame_m)
    lt = bpy.data.lights.new(name + '_lueur', 'POINT'); lt.energy = glow or f('glow', '5'); lt.color = (1.0, 0.6, 0.26); lt.shadow_soft_size = 0.015
    lo_ = lib.link(bpy.data.objects.new(name + '_lueur', lt)); lo_.location = tip + Vector((0, -0.02, 0.06 + 0.1 * height))
    LIGHTS.append(lo_)
    return [o, fl]


def floor_under(x, y, z_from, zmin, zmax, bvh, nz=0.5):
    """Le point d'appui sous (x, y) : le rayon tiré d'en haut touche une face assez à plat entre zmin et zmax."""
    loc, nor = bvh.ray_cast(Vector((x, y, z_from)), Vector((0, 0, -1)), z_from - zmin + 0.02)[:2]
    if loc is not None and zmin <= loc.z <= zmax and nor.z >= nz: return loc
    return None


candles = []
for k_, side in enumerate((-1, 1)):
    oc = xform(np.array([[side * f('orb_x', '2.35'), -4.6, f('orb_z', '3.7')]]))[0]       # le milieu de l'orbite, dans le modèle
    back = bvh_s.ray_cast(Vector((oc[0], -3.0, oc[2])), Vector((0, 1, 0)), 4.0)[0]
    yb = back.y if back is not None else oc[1]
    print('ORBITE', 'gd'[k_], [round(v, 3) for v in oc], 'fond y', round(yb, 3))
    for j, (dx, dy, hh, kind) in enumerate(((0.0, -0.08, 0.26, '02'), (0.11 * side, -0.14, 0.18, '01'), (-0.10 * side, -0.17, 0.12, '02'))):
        x_, y_ = oc[0] + dx, yb + dy
        fl_ = floor_under(x_, y_, oc[2] + 0.05, oc[2] - 0.45, oc[2] + 0.02, bvh_s, nz=0.35)
        print('  BOUGIE ORBITE', j, fl_ and tuple(round(v, 3) for v in fl_))
        if fl_: candles += candle(f'bougie_orbite_{"gd"[k_]}{j}', fl_ - Vector((0, 0, 0.012)), min(hh, TOPMAX - 0.07 - fl_.z), kind, 40 * j + 15 * side, glow=f('glow_orb', '2.6'))
bvh_r = bvh_of(rocks)


def ledge(side, zt, win=0.40, x0=XIN + 0.05, x1=XOUT - 0.06, nz=0.65, bvh=None):
    """Le meilleur replat de la roche vers la hauteur zt, sur un côté : assez à plat, ouvert vers le haut, le plus en avant."""
    best = None
    for x in np.arange(x0, x1, 0.025):
        for y in np.arange(-0.46, -0.04, 0.025):
            lg = floor_under(side * x, y, zt + win / 2, zt - win / 2, zt + win / 2, bvh or bvh_r, nz=nz)
            if lg and (best is None or lg.y < best.y - 0.02): best = lg
    return best


for k_, side in enumerate((-1, 1)):
    for j, (zt, pair) in enumerate(((2.55, ((0.22, '02'), (0.15, '01'), (0.10, '02'))), (1.80, ((0.19, '02'), (0.12, '01'), (0.08, '02'))),
                                    (1.10, ((0.20, '01'), (0.13, '02'), (0.09, '01'))))):
        lg = ledge(side, zt, win=0.5, nz=0.55)
        print('REPLAT', 'gd'[k_], zt, lg and tuple(round(v, 3) for v in lg))
        if not lg: continue
        for i, (hh, kind) in enumerate(pair):
            off = Vector(((0.0, -side * 0.06, side * 0.035)[i], (0.0, 0.035, 0.06)[i], 0))
            r_ = CR[kind] * hh * f('fat', '1.5') + 0.004                         # la grappe reste dans les 40 cm, hors de la bande du battant
            cx = side * min(max(abs(lg.x + off.x), XIN + r_), XOUT - r_)
            fl_ = floor_under(cx, lg.y + off.y, lg.z + 0.15, lg.z - 0.12, lg.z + 0.12, bvh_r, nz=0.6) or Vector((cx, lg.y, lg.z))
            candles += candle(f'bougie_roche_{"gd"[k_]}{j}{i}', fl_ - Vector((0, 0, 0.008)), hh, kind, 60 * j + 35 * i - 25 * side)

for k_, side in enumerate((-1, 1)):                                           # deux bougies sur chaque pommette
    lg = ledge(side, f('pommette_z', '2.92'), win=0.5, x0=0.55, x1=0.98, nz=0.55, bvh=bvh_s)
    print('POMMETTE', 'gd'[k_], lg and tuple(round(v, 3) for v in lg))
    if lg:
        for i, (hh, kind) in enumerate(((0.16, '02'), (0.11, '01'))):
            candles += candle(f'bougie_pommette_{"gd"[k_]}{i}', lg + Vector((side * 0.06 * i, 0.03 * i, -0.008)), hh, kind, 50 * i + 20 * side)


# ---------- la végétation : des fougères dans les replats du haut (Poly Haven, CC0) ----------
def src_meshes(aid):
    p_ = lib.load(lib.ph(aid), aid); out = {}
    for o in p_.meshes:
        bake(o); E.origin_to_base(o); o.hide_render = True; o.hide_viewport = True; out[o.name] = o
    for o in p_.objs:
        if o.type != 'MESH' and o.name in bpy.data.objects: bpy.data.objects.remove(o)
    if p_.root.name in bpy.data.objects: bpy.data.objects.remove(p_.root)
    return out


def place_copy(src, name, M):
    o = src.copy(); o.data = src.data; lib.link(o); o.name = name; o.hide_render = False; o.hide_viewport = False
    o.matrix_world = M; bpy.context.view_layer.update(); return o


FERNS = src_meshes('fern_02')
plants = []
for k_, side in enumerate((-1, 1)):
    for j, (zt, key, sc) in enumerate(((3.18, 'fern_02_b', 0.38), (2.72, 'fern_02_c', 0.40), (2.30, 'fern_02_d', 0.42))):
        lg = ledge(side, zt, x0=0.72, x1=1.18, nz=0.5)
        print('FOUGÈRE', 'gd'[k_], zt, lg and tuple(round(v, 3) for v in lg))
        if not lg: continue
        o = place_copy(FERNS[key], f'fougere_{"gd"[k_]}{j}', Matrix.Translation(lg - Vector((0, 0, 0.015))) @ Matrix.Rotation(rng.uniform(0, 6.28), 4, 'Z') @ Matrix.Scale(sc, 4))
        lo_, hi_ = vbox([o])
        o.location += Vector((min(0.0, XOUT - 0.01 - hi_.x) if side > 0 else max(0.0, -XOUT + 0.01 - lo_.x), 0, min(0.0, TOPMAX - 0.005 - hi_.z)))
        plants.append(o)
for src in FERNS.values(): bpy.data.objects.remove(src)

# ---------- au pied de chaque pilier, un vrai crâne, petit, avec sa bougie : « Alas, Poor Yorik » (charles.woods, Sketchfab,
# CC BY 4.0) ; ceux qui sont entrés avant ----------
YORIK = os.path.join(SF, '552ce3b42bad406c91a0e76914946d79', 'model.glb')
yk = lib.load(YORIK, 'yorik')
yx = [o.name for o in yk.objs if o.type != 'MESH'] + [yk.root.name]
ysrc = E.weld(yk.objs, 'petit_crane_src')
for n_ in yx:
    if n_ in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n_])
E.origin_to_base(ysrc)
yc = world_co(ysrc); ysrc.data.transform(Matrix.Scale(f('petit_crane', '0.21') / np.ptp(yc[:, 2]), 4))
for m_ in ysrc.data.materials:
    pb_ = next((n for n in m_.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not pb_: continue
    N_, L_ = m_.node_tree.nodes, m_.node_tree.links
    src_ = pb_.inputs['Base Color'].links[0].from_socket if pb_.inputs['Base Color'].links else hexc('#d8ccb0')
    ao_ = node(N_, 'ShaderNodeAmbientOcclusion', samples=8); ao_.inputs['Distance'].default_value = 0.03
    rp_ = N_.new('ShaderNodeValToRGB'); e0, e1 = rp_.color_ramp.elements
    e0.position, e0.color = 0.2, hexc('#2a2016'); e1.position, e1.color = 0.95, (1, 1, 1, 1)
    L_.new(ao_.outputs['AO'], rp_.inputs['Fac'])
    L_.new(mix(N_, L_, mix(N_, L_, src_, hexc('#a89a7c'), 1.0, 'MULTIPLY'), rp_.outputs['Color'], 1.0, 'MULTIPLY'), pb_.inputs['Base Color'])
skulls = []
for k_, side in enumerate((-1, 1)):
    o = ysrc.copy(); o.data = ysrc.data; lib.link(o); o.name = f'petit_crane_{"gd"[k_]}'
    o.matrix_world = Matrix.Translation(Vector((side * f('petit_x', '1.12'), f('petit_y', '-0.42'), 0.0))) @ Matrix.Rotation(math.radians(-22 * side), 4, 'Z')
    bpy.context.view_layer.update(); skulls.append(o)
    top = bvh_of([o]).ray_cast(Vector((o.location.x, o.location.y + 0.03, 1.0)), Vector((0, 0, -1)), 2.0)[0]
    if top: candles += candle(f'bougie_petit_crane_{"gd"[k_]}', top - Vector((0, 0, 0.006)), 0.12, '02', 30 * side, fat=1.7)
bpy.data.objects.remove(ysrc)

piece = [cr] + rocks + leaves + candles + plants + skulls
lo, hi = vbox(piece)
print('EMPRISE', [round(v * 1000) for v in (hi - lo)], [round(v * 1000) for v in (*lo, *hi)])

# ---------- le sticker des battants : la gorge du crâne en trompe-l'œil, vue par un enfant à 3 m (les yeux à 1,15) ; la mâchoire
# du bas tombée au sol, ses dents au pied des battants ; les parois de la gorge filent dans le noir, des bougies posées au sol
# de plus en plus loin dedans. La paroi : « Rock wall scan in a waterfall environment » (Nicholas Spidel, Sketchfab, CC BY 4.0) ----------
GORGE = os.path.join(SF, '71193dab6ad0486d8fdc6fdeced6c568', 'model.glb')


def throat_sticker(path, px):
    shown = [o for o in bpy.data.objects if not o.hide_render]
    for o in shown: o.hide_render = True
    OX = Vector((40.0, 0.0, 0.0))                                              # la scène du sticker, loin de l'entrée
    stage = []
    jw = jaw.copy(); jw.data = jaw.data.copy(); lib.link(jw); jw.hide_render = False; jw.name = 'machoire'
    jc = world_co(jw); y0, dy = jc[:, 1].min(), np.ptp(jc[:, 1])
    keep(jw, lambda c: c.y < y0 + f('machoire_avant', '0.5') * dy)            # la moitié avant : les dents et le menton, sans les branches
    jc = world_co(jw)
    jc[:, 1] = y0 + (jc[:, 1] - y0) * f('machoire_ky', '0.45')               # l'arcade aplatie : la rangée de dents se présente de face
    jc = (jc - jc.mean(0)) * f('machoire_k', '1.30') + jc.mean(0)
    R_ = np.array(Matrix.Rotation(math.radians(-f('machoire_bascule', '18')), 3, 'X'))   # basculée vers l'enfant : on voit les dents, pas leur dessus
    jc = (jc - jc.mean(0)) @ R_.T + jc.mean(0)
    jc[:, 2] += f('dents_bas_z', '0.52') - np.percentile(jc[:, 2], 99.7)
    jc[:, 1] += f('dents_bas_y', '0.05') - jc[:, 1].min()
    set_co(jw, jc + np.array(OX))
    jw.data.materials.clear(); jw.data.materials.append(stone)
    for p_ in jw.data.polygons: p_.use_smooth = True
    for k_, (sz_, st_) in enumerate(((0.20, 0.03), (0.045, 0.01))):
        er_ = bpy.data.textures.new(f'erosion_m{k_}', 'CLOUDS'); er_.noise_scale = sz_; er_.noise_depth = 5; er_.noise_type = 'HARD_NOISE'
        dm_ = jw.modifiers.new(f'erosion{k_}', 'DISPLACE'); dm_.texture = er_; dm_.texture_coords = 'GLOBAL'; dm_.strength = st_
    stage.append(jw)
    gp = lib.load(GORGE, 'gorge')
    gx = [o.name for o in gp.objs if o.type != 'MESH'] + [gp.root.name]
    gw = E.weld(gp.objs, 'paroi_gorge')
    for n_ in gx:
        if n_ in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n_])
    g0 = world_co(gw); glo, ghi = g0.min(0), g0.max(0)
    k = f('gorge_h', '2.6') / (ghi[2] - glo[2])
    for side in (-1, 1):
        o = gw.copy(); o.data = gw.data.copy(); lib.link(o); o.name = f'gorge_{"gd"[side > 0]}'
        c_ = (g0 - np.array([(glo[0] + ghi[0]) / 2, ghi[1], glo[2]])) * k        # le pied au sol, le fond de la paroi en y = 0
        # la face regardait -Y : elle regarde maintenant l'autre paroi, sa longueur file en profondeur
        c_ = np.stack([side * (f('gorge_x', '0.95') - c_[:, 1] * 0.6), c_[:, 0] + f('gorge_y0', '0.25') + (ghi[0] - glo[0]) * k / 2, c_[:, 2] - 0.05], 1)
        c_[:, 0] -= side * np.clip(c_[:, 1] - 0.3, 0, None) * f('gorge_serre', '0.10')   # la gorge se resserre vers le fond
        set_co(o, c_ + np.array(OX)); stage.append(o)
    for m_ in gw.data.materials:
        pb_ = next((n for n in m_.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if pb_ and pb_.inputs['Base Color'].links:
            N_, L_ = m_.node_tree.nodes, m_.node_tree.links
            L_.new(mix(N_, L_, pb_.inputs['Base Color'].links[0].from_socket, hexc(A.get('gorge_teinte', '#2c2e2a')), 1.0, 'MULTIPLY'), pb_.inputs['Base Color'])
    bpy.data.objects.remove(gw)
    stage += [lib.box('gorge_sol', tuple(OX + Vector((-1.2, 0.0, -0.05))), tuple(OX + Vector((1.2, 9.0, 0.0))), stone_mat('sol_gorge', base='dark_rock_02', size=0.7, tint='#4a463f'))]
    sp = bpy.data.lights.new('gorge_dents', 'SPOT'); sp.energy = f('gorge_lum', '240'); sp.color = (1.0, 0.88, 0.74); sp.spot_size = math.radians(f('gorge_cone', '34')); sp.spot_blend = 0.5; sp.shadow_soft_size = 0.25
    so = lib.link(bpy.data.objects.new('gorge_dents', sp)); so.location = OX + Vector((0, -1.2, 1.9)); lib.look_at(so, OX + Vector((0, 0.15, 0.38)))
    # une lueur rouge au fond éclairait les parois en deux grands ovales : à la place, des bougies au sol, une fois à gauche, une
    # fois à droite, de plus en plus loin ; vues du point de vue de l'enfant, elles montent vers le fond au-dessus des dents du bas
    n0 = len(LIGHTS)
    for j_, (side, yd) in enumerate(((-1, 2.3), (1, 3.2), (-1, 4.3), (1, 5.6), (-1, 7.2))):
        xw = side * (f('gorge_x', '0.95') - f('gorge_bord', '0.12') - f('gorge_serre', '0.10') * max(yd - 0.3, 0))
        stage += candle(f'gorge_bougie{j_}', OX + Vector((xw, yd, 0.0)), f('gorge_bougie_h', '0.26'), ('01', '02')[j_ % 2], 47 * j_,
                        glow=f('gorge_glow', '3.5'))
    lts = [so] + LIGHTS[n0:]
    sc_ = bpy.context.scene; old_cam, old_res = sc_.camera, (sc_.render.resolution_x, sc_.render.resolution_y)
    camd = bpy.data.cameras.new('cam_sticker'); camd.sensor_fit = 'HORIZONTAL'; camd.sensor_width = 36.0
    d_ = f('sticker_d', '3.0'); ez = f('sticker_yeux', '1.15')
    camd.lens = d_ * 36.0 / DW; camd.shift_y = (DH / 2 - ez) / DH
    cs_ = lib.link(bpy.data.objects.new('cam_sticker', camd)); cs_.location = OX + Vector((0, -d_, ez)); cs_.rotation_euler = (math.radians(90), 0, 0)
    sc_.camera = cs_; sc_.render.resolution_x, sc_.render.resolution_y = px, int(round(px * DH / DW))
    wb = bg.inputs['Strength'].default_value; bg.inputs['Strength'].default_value = 0.0
    tr = sc_.render.film_transparent; sc_.render.film_transparent = False
    lib.render(path)
    bg.inputs['Strength'].default_value = wb; sc_.render.film_transparent = tr
    sc_.camera = old_cam; sc_.render.resolution_x, sc_.render.resolution_y = old_res
    for o in stage + lts + [cs_]: bpy.data.objects.remove(o)
    del LIGHTS[n0:]
    for o in shown: o.hide_render = False


def sticker_mat(path):
    m = bpy.data.materials.new('sticker'); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links; pb = N.get('Principled BSDF')
    geo = N.new('ShaderNodeNewGeometry'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sep.inputs[0])
    u = node(N, 'ShaderNodeMapRange', in_From_Min=-DW / 2, in_From_Max=DW / 2); L.new(sep.outputs['X'], u.inputs['Value'])
    v = node(N, 'ShaderNodeMapRange', in_From_Min=0.0, in_From_Max=DH); L.new(sep.outputs['Z'], v.inputs['Value'])
    cb = N.new('ShaderNodeCombineXYZ'); L.new(u.outputs['Result'], cb.inputs['X']); L.new(v.outputs['Result'], cb.inputs['Y'])
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path); t.extension = 'EXTEND'; L.new(cb.outputs['Vector'], t.inputs['Vector'])
    L.new(t.outputs['Color'], pb.inputs['Base Color']); pb.inputs['Roughness'].default_value = 0.88; pb.inputs['Specular IOR Level'].default_value = 0.25   # un vinyle mat imprimé
    return m


# ---------- aperçu ----------
wall_m = lib.principled('mur', (0.30, 0.295, 0.29), 0.0, 0.92)
wall = [lib.box('mur_g', (-3.2, 0.0, 0.0), (-DW / 2, 0.20, 4.2), wall_m), lib.box('mur_d', (DW / 2, 0.0, 0.0), (3.2, 0.20, 4.2), wall_m),
        lib.box('mur_haut', (-DW / 2, 0.0, DH), (DW / 2, 0.20, 4.2), wall_m)]
bg = lib.studio('studio_small_09', f('env', '0.35'), rot=40)
c = Vector((0, 0, 1.8))
studio_lights = [lib.area('key', (2.6, -5.4, 5.4), c, f('key', '1700'), 1.2, (1.0, 0.93, 0.84)),
                 lib.area('rim', (-3.0, -3.0, 4.6), c, 600, 2.0, (0.88, 0.94, 1.0)),
                 lib.area('fill', (-5.2, -3.4, 2.0), c, 350, 3.5)]
for o in LIGHTS: o.data.energy *= f('glow_studio', '0.4')
lib.shadow_catcher(40)
dev = lib.cycles(W, H, SAMPLES)
STK = os.path.join(OUT, 'sticker.png')
if not (('nuit_seule' in A or A.get('lines-only')) and os.path.exists(STK)): throat_sticker(STK, int(A.get('sticker_px', '900')))
sm = sticker_mat(STK)
for o in leaves: o.data.materials.clear(); o.data.materials.append(sm)
cam = lib.camera(f('lens', '45'))

# ---------- contrôles : tout sous 3,60, dans les 40 cm de chaque côté, rien dans la bande des battants sous 2,10 ----------
dgr = bpy.context.evaluated_depsgraph_get()


def eval_co(o):
    oe = o.evaluated_get(dgr); me_ = oe.to_mesh(); c_ = np.empty(len(me_.vertices) * 3); me_.vertices.foreach_get('co', c_); oe.to_mesh_clear()
    M = np.array(o.matrix_world); return c_.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]


decor = [o for o in [cr] + rocks + candles + plants + skulls if o.type == 'MESH']
allc = np.concatenate([eval_co(o) for o in decor])
TOP, PROF = float(allc[:, 2].max()), float(-allc[:, 1].min())
low = allc[allc[:, 2] < DH - 0.002]
bad_band, bad_out = int((np.abs(low[:, 0]) < XIN - 0.0015).sum()), int((np.abs(allc[:, 0]) > XOUT + 0.0015).sum())
skc, rkc = eval_co(cr), eval_co(roche)
print('HAUT', round(TOP * 1000), 'pour', round(TOPMAX * 1000), 'TROP HAUT' if TOP > TOPMAX + 0.0005 else 'ok')
print('BANDE DES BATTANTS', bad_band, 'sommets | HORS DES 40 cm', bad_out, 'sommets | PROFONDEUR', round(PROF * 1000),
      '| crâne', round(-skc[:, 1].min() * 1000), '| roche', round(-rkc[:, 1].min() * 1000))
for o in decor:                                                                # qui sort de l'enveloppe, pièce par pièce
    c_ = eval_co(o); lo_ = c_[c_[:, 2] < DH - 0.002]
    nb, no = int((np.abs(lo_[:, 0]) < XIN - 0.0015).sum()), int((np.abs(c_[:, 0]) > XOUT + 0.0015).sum())
    if nb or no: print('  HORS', o.name, 'bande', nb, 'dehors', no, 'x', round(float(np.abs(c_[:, 0]).max()), 3), 'z bas', round(float(c_[:, 2].min()), 3))
if 'measure' in A: sys.exit(0)

if not A.get('lines-only') and 'nuit_seule' not in A:
    for tag, az, el in (('hero', f('az', '-24'), f('el', '7')), ('face', 0, 3)):
        E.frame_tight(cam, piece, az=az, el=el, margin=0.04)
        lib.render(os.path.join(OUT, f'{tag}.png'), white=True)
night = []
if 'ambiance' in A and not A.get('lines-only'):
    # le hall éteint : la lumière vient des bougies, un peu de bleu froid tombe d'en haut
    bg.inputs['Strength'].default_value = f('env_nuit', '0.015')
    for o in studio_lights: o.data.energy *= f('nuit', '0.035')
    for o in LIGHTS: o.data.energy /= f('glow_studio', '0.4')
    night = [lib.area('lune', (-1.6, -3.2, 4.4), Vector((0, -0.3, 2.6)), f('lune', '60'), 1.5, (0.62, 0.74, 1.0)),
             lib.box('sol', (-4, -6, -0.02), (4, 0.2, 0.0), lib.principled('sol', (0.05, 0.048, 0.046), 0.0, 0.7))]
    bpy.context.scene.render.film_transparent = False
    cam.data.lens = f('lens_nuit', '32')
    cam.location = Vector((f('cx', '-1.1'), f('cy', '-4.2'), f('cz', '1.55'))); lib.look_at(cam, Vector((0, -0.2, f('tz', '2.05'))))
    cam.data.shift_x = cam.data.shift_y = 0
    sc_ = bpy.context.scene; sc_.render.resolution_x, sc_.render.resolution_y = [int(v) for v in A.get('size_nuit', '1500x2000').split('x')]
    sc_.render.dither_intensity = f('dither', '3.0'); sc_.cycles.samples = int(A.get('samples_nuit', str(SAMPLES)))   # les dégradés sombres du mur sans paliers
    lib.render(os.path.join(OUT, 'ambiance.png'))

# ---------- les vues au trait : la roche, le crâne et le garni au contour seul, allégés ----------
if not A.get('nolines'):
    def box_mm(c): return [round(v * 1000, 1) for v in (*c.min(0), *c.max(0))]
    side = {k: allc[(allc[:, 2] < DH) & (sg * allc[:, 0] > XIN - 0.002)] for k, sg in (('g', -1), ('d', 1))}
    teeth_c = skc[(skc[:, 2] < ZTIP + f('dents_os', '0.22')) & (np.abs(skc[:, 0]) < 0.75)]
    marks = lib.marks_mm(crane=[cr], roche=[roche], battants=leaves, battant_g=leaves[0], battant_d=leaves[1], petit_crane=skulls[:1],
                         fougeres=plants, baie=DW, cote=SIDE, degagement=CLR, plafond=TOPMAX, haut=TOP, profondeur=PROF,
                         prof_crane=float(-skc[:, 1].min()), prof_roche=float(-rkc[:, 1].min()))
    # le nombre de bougies est un compte : marks_mm lit tout nombre comme des mètres et l'aurait multiplié par 1000
    marks.update(crane=box_mm(skc), roche=box_mm(rkc), dents=box_mm(teeth_c), cote_g=box_mm(side['g']), cote_d=box_mm(side['d']),
                 bougies=len(candles) // 2)
    for k_, side_ in enumerate((-1, 1)):
        oc_ = xform(np.array([[side_ * f('orb_x', '2.35'), -4.6, f('orb_z', '3.7')]]))[0]
        marks[f'oeil_{"gd"[k_]}'] = [round(v * 1000, 1) for v in (oc_[0] - 0.25, oc_[1], oc_[2] - 0.2, oc_[0] + 0.25, oc_[1], oc_[2] + 0.2)]
    for o in LIGHTS + night: o.hide_render = True
    # Freestyle garde en mémoire chaque arête vue : à 24 bougies pleines et la roche à 8 %, il passait 20 Go
    E.decimated([roche], f('allege_roche', '0.04')); E.decimated([cr], 0.2); E.decimated(skulls + plants, 0.3)
    E.decimated([o for o in candles if o.type == 'MESH'], f('allege_bougies', '0.04'))
    dg2 = bpy.context.evaluated_depsgraph_get()
    print('FACES AU TRAIT', sum(len(o.evaluated_get(dg2).data.polygons) for o in piece if o.type == 'MESH'),
          [(o.name, len(o.evaluated_get(dg2).data.polygons)) for o in sorted(piece, key=lambda o_: -len(o_.evaluated_get(dg2).data.polygons))[:5]])
    lib.line_views(OUT, piece, views=tuple(A.get('views', 'front,left,top').split(',')), marks=marks, hide=wall + night,
                   outline_only=[cr, roche] + plants + skulls + candles)
    mf = os.path.join(OUT, 'meta.json')                                            # la boîte de la pièce reprise à ses sommets
    with open(mf) as fh: meta = json.load(fh)
    allp = np.concatenate([allc] + [eval_co(o) for o in leaves])
    meta['bbox_mm'] = [round(v * 1000, 1) for v in (*allp.min(0), *allp.max(0))]
    with open(mf, 'w') as fh: json.dump(meta, fh, indent=1)
print('OK', OUT)
