# Pièce 16, l'entrée du minigolf : la bouche grande ouverte d'un crâne géant, la porte double dedans. Seb (2026-10-28) veut
# « un crâne de squelette avec des dents », « un peu glauque », « une petite lumière sur une bougie », « pas assez sale », et
# que les gens disent « waouh, j'ai envie de rentrer dedans ». Movsar : « les dents un sticker sur la porte et tu fais la
# mâchoire tout autour » ; sur le crâne de roche (archivé dans scenes-retirees/entree-roche.py) : « on dirait pas du tout une
# bouche ouverte », « les côtés sont horribles ».
# Le crâne de Ruslan Gadzhiev (« Human Male Skull », Sketchfab, CC BY 4.0) garde son visage droit, sa mâchoire tombe grande
# ouverte : le visage et les dents du haut tiennent dans les 1,50 m libres au-dessus des portes, les branches de la mâchoire
# descendent de chaque côté dans les 40 cm, et le bas de la mâchoire avec ses dents, qui passerait devant les battants, est
# imprimé sur leur sticker, vu de face. Rien ne descend dans la baie sous 2,10, 7 cm restent libres contre chaque battant.
# Bougies : « Melted Candles and Book Sculpt » (POLYCOSM, Sketchfab, CC BY 4.0), en LED. Petits crânes : « Alas, Poor Yorik »
# (charles.woods, Sketchfab, CC BY 4.0). Clinches : « Human femur bone » (Tom O'Graphyx, Sketchfab, CC BY 4.0). Sur le sticker,
# les toiles du « Cobwebs Asset Pack » (Em Marshall, Sketchfab, CC BY 4.0) et l'araignée « Spider » (iamlookingforthebathroom,
# Sketchfab, CC BY 4.0). Textures : Poly Haven (CC0).
# Movsar (2026-10-29) : « mieux encore, fais beaucoup mieux partout », « les portes sont trop vides, plus de détails, plus de
# petites choses, des clinches perso », « y a trop de bougies ».
#   blender -b -Y --factory-startup -P tools/blender/scenes/entree.py -- [--out dir] [--size 2000x1500] [--samples 256]
#       [--matiere os|pierre] [--ambiance] [--nuit_seule] [--size_nuit 1500x2000] [--samples_nuit 256] [--sticker_px 3000]
#       [--samples_sticker 96] [--measure] [--nolines] [--lines-only] [--sticker_seul [--dpi 80] [--garder_visuel] [--samples_neon 32]]
#   le kit d'impression des portes (le visuel entier, son masque d'encre néon et ses cinq pièces, dans <out>/impression) se refait
#   seul, et aucun autre rendu n'y touche :
#   blender -b -Y --factory-startup -P tools/blender/scenes/entree.py -- --sticker_seul --samples_sticker 96
#   --garder_visuel garde le visuel déjà rendu (remis à la résolution du kit s'il le faut) : seuls le masque néon et la découpe
#   sont refaits
import sys, os, math, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import lib, lib_epaves as E, treasure as T

A = lib.args()
OUT = os.path.abspath(A.get('out', os.path.join(lib.ROOT, 'out', 'blender', 'entree')))
os.makedirs(OUT, exist_ok=True)
W, H = [int(v) for v in A.get('size', '2000x1500').split('x')]
SAMPLES = int(A.get('samples', '256'))
f = lambda k, d: float(A.get(k, d))
SF = os.path.join(lib.DL, 'sketchfab')
RUSLAN = os.path.join(SF, 'f1eaaef50e5845c796d6834fd1b702e5', 'model.glb')   # Human Male Skull, Ruslan Gadzhiev, CC BY 4.0
CANDLES = os.path.join(SF, '3036de18fb6840c587c0f00c26bd88b5', 'model.glb')  # Melted Candles and Book Sculpt, POLYCOSM, CC BY 4.0
YORIK = os.path.join(SF, '552ce3b42bad406c91a0e76914946d79', 'model.glb')    # Alas, Poor Yorik, charles.woods, CC BY 4.0
FEMUR = os.path.join(SF, '0647ff9a00924f40a06e08361cea176c', 'model.glb')    # Human femur bone, Tom O'Graphyx, CC BY 4.0
WEBS = os.path.join(SF, '2dd4798676d84bc7af5d2a8f5834563a', 'model.glb')     # Cobwebs Asset Pack, Em Marshall, CC BY 4.0
SPIDER = os.path.join(SF, '7dd188c614044bcab9a64c25a0f186b3', 'model.glb')   # Spider, iamlookingforthebathroom, CC BY 4.0
COINS = os.path.join(SF, '57696781b083431685ff74889156d371', 'model.glb')    # Pile Of Coins, SebastianSosnowski, CC BY 4.0
DW, DH, SIDE = f('baie', '1.80'), f('baie_h', '2.10'), f('cote', '0.40')   # la baie (deux battants de 0,90), sa hauteur, la place de chaque côté
TOPMAX = f('plafond', '3.60')                                                # 1,50 m libres au-dessus des portes (Movsar, 2026-10-28)
CLR = f('clr', '0.07')                                                       # contre chaque battant, 7 cm sans décor : un battant ouvert à 90° vers le hall y passe
YF, LT = f('yf', '0.02'), f('lt', '0.05')                                    # la face avant des battants, 2 cm en retrait du nu du mur, et leur épaisseur
XIN, XOUT = DW / 2 + CLR, DW / 2 + SIDE                                      # sous 2,10, le décor des côtés tient entre ces deux abscisses
TOPB = f('bande_haut', '0.55')                                               # au-dessus de la baie, le sticker monte derrière les dents jusque sous le crâne
SKX, SKZ = XIN, DH + TOPB                                                    # le sticker : les battants et autour d'eux, 7 cm de chaque côté, au-dessus jusque sous le crâne
BLEED = f('fond_perdu', '0.05')                                              # rendu 5 cm plus grand tout autour : le fond perdu des pièces à imprimer
MAT = A.get('matiere', 'os')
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


def cut(o, planes):
    """Coupe exacte du maillage par des plans (point, normale) : les arêtes tombent sur le plan, rien ne déborde d'une demi-face."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    for co_, no_ in planes:
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co_, plane_no=no_)
    bm.to_mesh(o.data); bm.free(); o.data.update()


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

# ---------- le crâne de Ruslan : le crâne et ses dents du haut d'un côté, la mâchoire et ses dents du bas de l'autre ----------
rs = lib.load(RUSLAN, 'ruslan')
extra = [o.name for o in rs.objs if o.type != 'MESH'] + [rs.root.name]
cr = E.weld(rs.objs, 'crane')
for n_ in extra:
    if n_ in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n_])
E.merge(cr, 0.0005)
co0 = world_co(cr)
bm = bmesh.new(); bm.from_mesh(cr.data)
isl = sorted(E.islands(bm), key=len, reverse=True)                           # le crâne, la mâchoire, puis les 32 dents
idx = [np.array([v.index for v in c]) for c in isl]
tz = np.array([co0[t, 2].mean() for t in idx[2:]])
srt = np.sort(tz); zsplit = srt[np.argmax(np.diff(srt))] + np.diff(srt).max() / 2   # les dents du haut et du bas, de part et d'autre du plus grand écart
low_i = np.concatenate([idx[1]] + [t for t, z in zip(idx[2:], tz) if z <= zsplit])
TEETH = set(np.concatenate(idx[2:]).tolist())
jw = cr.copy(); jw.data = cr.data.copy(); lib.link(jw); jw.name = 'machoire'
js = set(low_i.tolist())
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index in js], context='VERTS'); bm.to_mesh(cr.data); bm.free()
bj = bmesh.new(); bj.from_mesh(jw.data)
bmesh.ops.delete(bj, geom=[v for v in bj.verts if v.index not in js], context='VERTS'); bj.to_mesh(jw.data); bj.free()


def mark_teeth(o):
    """Les faces des dents (tout îlot autre que l'os) prennent la matière 1 ; à faire avant toute découpe, qui couperait l'os en îlots."""
    bm_ = bmesh.new(); bm_.from_mesh(o.data)
    big = {v.index for v in max(E.islands(bm_), key=len)}
    mi = [0 if all(v.index in big for v in fc.verts) else 1 for fc in bm_.faces]
    bm_.free(); o.data.polygons.foreach_set('material_index', mi); o.data.update()


for o in (cr, jw): mark_teeth(o)

# ---------- la pose : le visage droit, tassé juste assez pour tenir sous les 3,60 ; la mâchoire tombe autour de la porte ----------
# Les maquettes grises du 2026-10-29 : tête renversée, le visage se lit d'en dessous et la bouche est petite ; mâchoire
# allongée presque fermée, ses branches font deux bâtons ; visage droit et mâchoire pendante en U, la bouche se lit tout de
# suite. Mesures du modèle : axe des condyles (y 0,58, z 2,40), pointe des incisives du haut z -3,26, arcade z 6,3.
HY, HZ, ZT_U, ZB, ZG = 0.58, 2.40, -3.26, f('zbrow_raw', '6.3'), -2.0
S = f('echelle', '0.168')                                                    # mètres par unité du modèle
TH, PS = f('bascule', '5'), f('ouverture', '55')                             # le crâne penché en arrière, la mâchoire ouverte (degrés)
KZJ, KXJ, KXJB = f('kzj', '1.65'), f('kxj', '1.33'), f('kxjb', '1.90')       # la mâchoire allongée, élargie aux condyles et au menton
KMX, KF, KD, KY, KDX, KXC = f('kmx', '1.30'), f('kf', '0.77'), f('kd', '0.40'), f('ky', '0.30'), f('kdx', '0.52'), f('kxc', '1.12')


def rot(p, ang):
    """Rotation autour de l'axe des condyles (avant = -y) ; ang > 0 lève l'avant."""
    a = math.radians(ang); fw, z = -(p[:, 1] - HY), p[:, 2] - HZ
    f2, z2 = fw * math.cos(a) - z * math.sin(a), fw * math.sin(a) + z * math.cos(a)
    return np.stack([p[:, 0], HY - f2, HZ + z2], 1)


def pose_up(p):
    p = p.copy(); z = p[:, 2].copy()
    p[:, 2] = np.where(z < ZG, z, np.where(z < ZB, ZG + (z - ZG) * KF, ZG + (ZB - ZG) * KF + (z - ZB) * KD))
    p[:, 0] *= 1 + (KMX - 1) * np.clip((1.5 - (z - ZT_U)) / 3.0, 0, 1)      # la bouche s'élargit sous le nez, pas les orbites
    p[:, 0] *= 1 + (KDX - 1) * np.clip((z - ZB) / (12.6 - ZB), 0, 1) ** 0.8   # le dôme tassé se resserre vers le haut : un arc, pas un couvercle
    p[:, 0] *= KXC                                                            # le crâne élargi : les branches de la mâchoire rentrent sous les pommettes
    return rot(p, TH)


LOW_ORDER = np.sort(low_i)                                                   # l'indice de chaque sommet de la mâchoire dans l'objet
LOW_T = [np.searchsorted(LOW_ORDER, t) for t, z in zip(idx[2:], tz) if z <= zsplit]
TILT_T = f('dents_bas', '32')                                                # mâchoire ouverte, les dents du bas montreraient leur dessus


def pose_low(p):
    p = p.copy()
    for ti in LOW_T:                                                         # chaque dent du bas redressée sur sa racine : on voit sa face
        q = p[ti]; base = q[q[:, 2] < q[:, 2].min() + 0.25 * np.ptp(q[:, 2])].mean(0)
        a = math.radians(TILT_T); fw, z = -(q[:, 1] - base[1]), q[:, 2] - base[2]
        p[ti, 1] = base[1] - (fw * math.cos(a) - z * math.sin(a)); p[ti, 2] = base[2] + (fw * math.sin(a) + z * math.cos(a))
    tj = np.clip((2.7 - p[:, 2]) / 9.6, 0, 1)                                # 0 aux condyles, 1 au menton
    p[:, 0] *= KXJ + (KXJB - KXJ) * tj
    p[:, 1:] = np.array([HY, HZ]) + (p[:, 1:] - np.array([HY, HZ])) * KZJ
    return rot(p, -PS)


up_p, lo_p = pose_up(world_co(cr)), pose_low(world_co(jw))
TIPZ = up_p[np.abs(up_p[:, 0]) < 0.4][:, 2].min()
YMAX = max(up_p[:, 1].max(), lo_p[:, 1].max())


def to_world(p):
    return np.stack([p[:, 0] * S, -0.012 - (YMAX - p[:, 1]) * S * KY, DH + f('ztip', '0.022') + (p[:, 2] - TIPZ) * S], 1)


def squeeze(c, lim, start, axis=0, absval=True, soft=False):
    """Ramène dans la limite ce qui la dépasse, en tassant à partir de start (le reste ne bouge pas). soft : le tassement
    commence en douceur (pente 1 à start, puis de plus en plus fort), sans pli : le dôme s'arrondit au lieu de faire un couvercle."""
    v = np.abs(c[:, axis]) if absval else c[:, axis]
    m = v.max()
    if m <= lim: return c
    if soft:
        r, lo_, hi_ = (m - start) / (lim - start), 1e-6, 60.0                  # cc / (1 - e^-cc) = r : la pente vaut 1 à start
        for _ in range(80):
            mid_ = (lo_ + hi_) / 2
            lo_, hi_ = (mid_, hi_) if mid_ / (1 - math.exp(-mid_)) < r else (lo_, mid_)
        cc = (lo_ + hi_) / 2; t = np.clip((v - start) / (m - start), 0, None)
        v2 = np.where(v > start, start + (lim - start) * (1 - np.exp(-cc * t)) / (1 - math.exp(-cc)), v)
    else:
        k = (lim - start) / (m - start); v2 = np.where(v > start, start + (v - start) * k, v)
    c[:, axis] = np.sign(c[:, axis]) * v2 if absval else v2
    return c


cw, jwc = to_world(up_p), to_world(lo_p)
for c_ in (cw, jwc): squeeze(c_, XOUT - f('marge_x', '0.012'), 1.08)
jw_full = jwc.copy()                                                         # le relief entier, pour le morceau imprimé (son ombrage)
squeeze(cw, TOPMAX - f('marge_h', '0.010'), f('tasse_dome', '3.22'), axis=2, absval=False, soft=f('dome_doux', '1') > 0)
over = np.abs(cw[:, 0]) < XIN
cw[:, 2] = np.where(over, np.maximum(cw[:, 2], DH + 0.008), cw[:, 2])         # rien du crâne ne descend dans la baie
# au bord de la porte la mâchoire rentre dans le mur : son morceau imprimé sur le battant et son morceau en relief se raccordent
# vus de face comme de biais
tj_ = np.clip((np.abs(jwc[:, 0]) - XIN) / f('raccord', '0.20'), 0, 1); tj_ = tj_ * tj_ * (3 - 2 * tj_)
below = np.clip((DH + 0.25 - jwc[:, 2]) / 0.25, 0, 1)
jwc[:, 1] = -0.012 + (jwc[:, 1] + 0.012) * (1 - below * (1 - (f('raccord_min', '0.10') + 0.9 * tj_)))
set_co(cr, cw); set_co(jw, jwc)
print('POSE crâne', [round(v * 1000) for v in (*cw.min(0), *cw.max(0))], '| mâchoire', [round(v * 1000) for v in (*jwc.min(0), *jwc.max(0))])


def raw_up(p):                                                               # un repère du modèle, posé comme le crâne
    c_ = to_world(pose_up(np.asarray(p, dtype=float)))
    return c_


# la mâchoire : ce qui passe devant les battants part sur le sticker, le reste est en relief ; sous le sol, rien
jp = jw.copy(); jp.data = jw.data.copy(); lib.link(jp); jp.name = 'machoire_imprimee'
set_co(jp, jw_full)


def pull_tooth(o, x_target, zmin, zmax):
    """Arrache la dent la plus proche de x_target entre zmin et zmax : un vieux crâne a ses trous."""
    bm_ = bmesh.new(); bm_.from_mesh(o.data)
    co_ = world_co(o)
    isls = sorted(E.islands(bm_), key=len, reverse=True)[1:]                     # l'os d'abord, puis les dents
    best = None
    for ids in ([v.index for v in c] for c in isls):
        c_ = co_[ids].mean(0)
        if zmin < c_[2] < zmax and (best is None or abs(c_[0] - x_target) < best[0]): best = (abs(c_[0] - x_target), set(ids), c_)
    if best:
        bmesh.ops.delete(bm_, geom=[v for v in bm_.verts if v.index in best[1]], context='VERTS'); bm_.to_mesh(o.data)
        print('DENT ARRACHÉE', o.name, [round(float(v), 3) for v in best[2]])
    bm_.free(); o.data.update()
    if best:
        tc_ = co_[sorted(best[1])]
        return Vector(best[2]), Vector(tc_.min(0)), Vector(tc_.max(0))


GAP_LOW = None                                                               # le trou de la dent tombée en bas
if f('dents_arrachees', '1') > 0:                                            # une prémolaire en haut à gauche, une en bas à droite
    pull_tooth(cr, f('trou_haut', '-0.36'), DH, DH + 0.40)
    GAP_LOW = pull_tooth(jp, f('trou_bas', '0.40'), 0.0, DH)


def gild_tooth(o, x_target, zmin, zmax):
    """La dent la plus proche de x_target passe en or (matière 2) : la dent d'un pirate."""
    bm_ = bmesh.new(); bm_.from_mesh(o.data); co_ = world_co(o)
    isls = sorted(E.islands(bm_), key=len, reverse=True)[1:]
    best = None
    for ids in ([v.index for v in c] for c in isls):
        c_ = co_[ids].mean(0)
        if zmin < c_[2] < zmax and (best is None or abs(c_[0] - x_target) < best[0]): best = (abs(c_[0] - x_target), set(ids), c_)
    bm_.free()
    if best:
        mi = np.empty(len(o.data.polygons), dtype=np.int32); o.data.polygons.foreach_get('material_index', mi)
        for p in o.data.polygons:
            if p.vertices[0] in best[1]: mi[p.index] = 2
        o.data.polygons.foreach_set('material_index', mi); o.data.update()
        print('DENT EN OR', o.name, [round(float(v), 3) for v in best[2]])


if f('dent_or', '1') > 0: gild_tooth(cr, f('dent_or_x', '-0.17'), DH, DH + 0.40)   # Movsar (2026-10-29) : « un peu de thème pirate »
XC = XIN + f('marge_coupe', '0.026')                                         # l'érosion pousse les sommets : la coupe garde sa marge
ZC = DH + f('marge_coupe', '0.026')
cut(jw, [((XC, 0, 0), (1, 0, 0)), ((-XC, 0, 0), (1, 0, 0)), ((0, 0, ZC), (0, 0, 1)), ((0, 0, 0.003), (0, 0, 1))])
keep(jw, lambda c: not (abs(c.x) < XC and c.z < ZC) and c.z > 0.003)
keep(jp, lambda c: abs(c.x) < XIN + 0.02 and c.z < DH + 0.05)
jp.hide_render = True
for o in (cr, jw, jp):
    for p in o.data.polygons: p.use_smooth = True

# ---------- la matière : un vieil os jauni, crasseux au fond des creux, coulé de noir sous les orbites, verdi par endroits ;
# Seb : « pas assez sale » ; ou une pierre grise (--matiere pierre) ----------
PH = os.path.join(lib.DL, 'polyhaven')


def maps(asset):
    d = os.path.join(PH, asset)
    return {k: next((os.path.join(d, x) for x in sorted(os.listdir(d)) if k in x), None) for k in ('_diff_', '_disp_', '_arm_', '_rough_', '_nor_gl_')}


HOLES = []                                                                   # (centre, rayon en x, rayon en z) des orbites et du nez, posés


def surface_mat(name, base, tint, size, moss='mossy_rock', lichen='lichen_rock', sat=1.0, dirt='#0d0b08', streak='#2a241c',
                 moss_gate=(0.16, 0.30), lichen_gate=(0.52, 0.62), aod=0.14, rough=(0.6, 0.35), bump=0.9, holes=False,
                 streak_scale=(7.0, 7.0, 0.55), streak_ramp=(0.50, 0.70), moss_tint='#9fbf5a', grime=None, per_island=None, fade=None):
    """La recette de la pierre du crâne de roche : la texture multipliée par la teinte, la mousse sur ce qui regarde le ciel,
    du lichen par plaques, la crasse au fond des creux, des coulures étirées en hauteur, le relief fin en bosse. grime : des
    plaques brunes larges ; per_island : chaque îlot (chaque dent) jauni à sa façon ; fade (y0, y1) : noirci en profondeur."""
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
    b = maps(base)
    tex = img(b['_diff_'], size).outputs['Color']
    if sat < 1.0:
        hs = node(N, 'ShaderNodeHueSaturation', in_Saturation=sat); L.new(tex, hs.inputs['Color']); tex = hs.outputs['Color']
    col = mix(N, L, tex, hexc(tint), 1.0, 'MULTIPLY')
    if per_island:
        ri = N.new('ShaderNodeValToRGB'); r0, r1 = ri.color_ramp.elements
        r0.position, r0.color = 0.15, (1, 1, 1, 1); r1.position, r1.color = 1.0, hexc(per_island)
        L.new(geo.outputs['Random Per Island'], ri.inputs['Fac'])
        col = mix(N, L, col, ri.outputs['Color'], 1.0, 'MULTIPLY')
    if grime:
        gn = node(N, 'ShaderNodeTexNoise', in_Scale=1.6, in_Detail=6.0, in_Roughness=0.62); L.new(geo.outputs['Position'], gn.inputs['Vector'])
        gr = N.new('ShaderNodeValToRGB'); g0, g1 = gr.color_ramp.elements
        g0.position, g0.color = 0.46, (1, 1, 1, 1); g1.position, g1.color = 0.70, hexc(grime)
        L.new(gn.outputs['Fac'], gr.inputs['Fac'])
        col = mix(N, L, col, gr.outputs['Color'], 1.0, 'MULTIPLY')
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], sep.inputs[0])
    nz = node(N, 'ShaderNodeTexNoise', in_Scale=2.2, in_Detail=8.0, in_Roughness=0.65); L.new(geo.outputs['Position'], nz.inputs['Vector'])
    if moss:
        mo = maps(moss)
        up = node(N, 'ShaderNodeMapRange', in_From_Min=0.25, in_From_Max=0.8); L.new(sep.outputs['Z'], up.inputs['Value'])
        pm = node(N, 'ShaderNodeMath', operation='MULTIPLY'); L.new(up.outputs['Result'], pm.inputs[0]); L.new(nz.outputs['Fac'], pm.inputs[1])
        gate = node(N, 'ShaderNodeMapRange', in_From_Min=moss_gate[0], in_From_Max=moss_gate[1]); L.new(pm.outputs['Value'], gate.inputs['Value'])
        col = mix(N, L, col, mix(N, L, img(mo['_diff_'], size * 0.8).outputs['Color'], hexc(moss_tint), 1.0, 'MULTIPLY'), gate.outputs['Result'])
    if lichen:
        li = maps(lichen)
        nzl = node(N, 'ShaderNodeTexNoise', in_Scale=1.3, in_Detail=6.0, in_Roughness=0.6); L.new(geo.outputs['Position'], nzl.inputs['Vector'])
        gl = node(N, 'ShaderNodeMapRange', in_From_Min=lichen_gate[0], in_From_Max=lichen_gate[1]); L.new(nzl.outputs['Fac'], gl.inputs['Value'])
        col = mix(N, L, col, img(li['_diff_'], size * 0.9).outputs['Color'], gl.outputs['Result'])
    ao = node(N, 'ShaderNodeAmbientOcclusion', samples=12); ao.inputs['Distance'].default_value = aod
    rp = N.new('ShaderNodeValToRGB'); e0, e1 = rp.color_ramp.elements
    e0.position, e0.color = 0.12, hexc(dirt); e1.position, e1.color = 0.9, (1, 1, 1, 1)
    L.new(ao.outputs['AO'], rp.inputs['Fac'])
    col = mix(N, L, col, rp.outputs['Color'], 1.0, 'MULTIPLY')
    mp2 = node(N, 'ShaderNodeMapping'); mp2.inputs['Scale'].default_value = streak_scale; L.new(geo.outputs['Position'], mp2.inputs['Vector'])
    nz2 = node(N, 'ShaderNodeTexNoise', in_Scale=2.6, in_Detail=4.0); L.new(mp2.outputs['Vector'], nz2.inputs['Vector'])
    rp2 = N.new('ShaderNodeValToRGB'); a0, a1 = rp2.color_ramp.elements
    a0.position, a0.color = streak_ramp[0], (1, 1, 1, 1); a1.position, a1.color = streak_ramp[1], hexc(streak)
    L.new(nz2.outputs['Fac'], rp2.inputs['Fac'])
    col = mix(N, L, col, rp2.outputs['Color'], 1.0, 'MULTIPLY')
    if holes:                                                                # le fond des orbites et du nez peint au noir brun
        sepp = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sepp.inputs[0])
        dmin = None
        for (cx, cz, rx, rz) in HOLES:
            dx = node(N, 'ShaderNodeMath', operation='SUBTRACT'); L.new(sepp.outputs['X'], dx.inputs[0]); dx.inputs[1].default_value = cx
            dz = node(N, 'ShaderNodeMath', operation='SUBTRACT'); L.new(sepp.outputs['Z'], dz.inputs[0]); dz.inputs[1].default_value = cz
            ex = node(N, 'ShaderNodeMath', operation='DIVIDE'); L.new(dx.outputs[0], ex.inputs[0]); ex.inputs[1].default_value = rx
            ez = node(N, 'ShaderNodeMath', operation='DIVIDE'); L.new(dz.outputs[0], ez.inputs[0]); ez.inputs[1].default_value = rz
            cb_ = N.new('ShaderNodeCombineXYZ'); L.new(ex.outputs[0], cb_.inputs['X']); L.new(ez.outputs[0], cb_.inputs['Y'])
            ln = node(N, 'ShaderNodeVectorMath', operation='LENGTH'); L.new(cb_.outputs[0], ln.inputs[0])
            if dmin is None: dmin = ln.outputs['Value']
            else:
                mn = node(N, 'ShaderNodeMath', operation='MINIMUM'); L.new(dmin, mn.inputs[0]); L.new(ln.outputs['Value'], mn.inputs[1]); dmin = mn.outputs[0]
        hm = node(N, 'ShaderNodeMapRange', in_From_Min=f('trou_in', '0.80'), in_From_Max=f('trou_out', '1.01'), in_To_Min=1.0, in_To_Max=0.0)
        L.new(dmin, hm.inputs['Value'])
        col = mix(N, L, col, hexc('#0c0907'), hm.outputs['Result'])
    if fade:
        spf = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], spf.inputs[0])
        fd = node(N, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP', in_From_Min=fade[0], in_From_Max=fade[1], in_To_Min=1.0, in_To_Max=0.0)
        L.new(spf.outputs['Y'], fd.inputs['Value'])
        col = mix(N, L, hexc('#000000'), col, fd.outputs['Result'])
    L.new(col, pb.inputs['Base Color'])
    rg = img(b['_rough_'] or b['_arm_'], size, False)
    rmul = node(N, 'ShaderNodeMath', operation='MULTIPLY_ADD'); rmul.inputs[1].default_value = rough[0]; rmul.inputs[2].default_value = rough[1]
    L.new(rg.outputs['Color'], rmul.inputs[0]); L.new(rmul.outputs['Value'], pb.inputs['Roughness'])
    bp = node(N, 'ShaderNodeBump', in_Strength=bump, in_Distance=0.012)
    L.new(img(b['_disp_'], size, False).outputs['Color'], bp.inputs['Height'])
    bp2 = node(N, 'ShaderNodeBump', in_Strength=0.5, in_Distance=0.003)
    L.new(nz.outputs['Fac'], bp2.inputs['Height']); L.new(bp.outputs['Normal'], bp2.inputs['Normal'])
    L.new(bp2.outputs['Normal'], pb.inputs['Normal'])
    return m


for sg in (-1, 1):                                                         # les orbites (centre et demi-axes relevés sur le modèle)
    oc_ = raw_up([[sg * f('orb_x', '2.35'), -4.6, f('orb_z', '3.7')]])[0]
    HOLES.append((oc_[0], oc_[2], f('orb_rx', '1.75') * S, f('orb_rz', '1.55') * S * KF))
nc_ = raw_up([[0.0, -6.6, f('nez_z', '1.3')]])[0]                             # le nez
HOLES.append((nc_[0], nc_[2], f('nez_rx', '0.85') * S * KMX ** 0.3, f('nez_rz', '1.35') * S * KF))
if MAT == 'pierre':
    bone = surface_mat('pierre', A.get('pierre', 'rock_boulder_dry'), A.get('teinte', '#8c877c'), f('grain', '0.85'), holes=True)
    tooth = surface_mat('dents', A.get('pierre', 'rock_boulder_dry'), A.get('dent_teinte', '#e0d3b3'), 0.6, moss=None, lichen=None, sat=0.3, dirt='#2a2016')
else:
    # un vieil os : la texture désaturée, teintée ivoire sale ; peu de mousse, pas de lichen ; crasse brune au fond des creux
    # « mieux partout » (2026-10-29) : des plaques de crasse brune, des coulures plus franches, une mousse plus sourde
    bone = surface_mat('os', A.get('os_tex', 'rock_surface'), A.get('os_teinte', '#e9dcbc'), f('os_grain', '0.7'), lichen=None, sat=f('os_sat', '0.25'),
                       dirt='#1c130a', streak='#4a3822', moss_gate=(0.36, 0.48), aod=f('aod', '0.24'), rough=(0.45, 0.45), bump=0.6, holes=True,
                       streak_scale=(3.2, 3.2, 0.75), streak_ramp=(0.50, 0.78), moss_tint=A.get('mousse', '#5c7033'), grime=A.get('crasse', '#a58c66'))
    # chaque dent jaunie à sa façon, la crasse entre elles
    tooth = surface_mat('dents', 'rock_surface', A.get('dent_teinte', '#efe2bd'), 0.3, moss=None, lichen=None, sat=0.2, dirt='#2a1c0e',
                        streak='#5a4428', aod=0.12, rough=(0.3, 0.35), bump=0.35, per_island=A.get('dent_vieille', '#cdb68a'))
# la mâchoire imprimée, sans mousse : vue de face, la mousse sur le dessus de l'os passait en fil vert entre les dents
bone_jp = surface_mat('os_imprime', A.get('os_tex', 'rock_surface'), A.get('os_teinte', '#e9dcbc'), f('os_grain', '0.7'), moss=None, lichen=None,
                      sat=f('os_sat', '0.25'), dirt='#1c130a', streak='#4a3822', aod=f('aod', '0.24'), rough=(0.45, 0.45), bump=0.6,
                      streak_scale=(3.2, 3.2, 0.75), streak_ramp=(0.50, 0.78), grime=A.get('crasse', '#a58c66')) if MAT != 'pierre' else bone


gold_t = lib.principled('or_dent', hexc(A.get('or_dent', '#c4933c'))[:3], 1.0, 0.36)   # un or usé, pas un jaune de jouet
for o, bm_ in ((cr, bone), (jw, bone), (jp, bone_jp)):
    mi_ = np.empty(len(o.data.polygons), dtype=np.int32); o.data.polygons.foreach_get('material_index', mi_)
    o.data.materials.clear(); o.data.materials.append(bm_); o.data.materials.append(tooth)
    if o is cr: o.data.materials.append(gold_t)
    o.data.polygons.foreach_set('material_index', mi_); o.data.update()
    sub = o.modifiers.new('fin', 'SUBSURF'); sub.levels = 0; sub.render_levels = 1
    for k_, (sz_, st_) in enumerate(((f('erosion_taille', '0.22'), f('erosion', '0.026')), (0.05, f('erosion_fine', '0.008')))):
        er = bpy.data.textures.new(f'erosion{o.name}{k_}', 'CLOUDS'); er.noise_scale = sz_; er.noise_depth = 5; er.noise_type = 'HARD_NOISE'
        dm = o.modifiers.new(f'erosion{k_}', 'DISPLACE'); dm.texture = er; dm.texture_coords = 'GLOBAL'; dm.strength = st_; dm.mid_level = 0.5
bvh_s = bvh_of([cr])

# ---------- derrière la bouche et contre les battants, le mur peint en noir : la bouche paraît sans fond ----------
black = lib.principled('noir_bouche', (0.006, 0.005, 0.005), 0.0, 0.95)
mouth_paint = [lib.box('tableau_g', (-XIN, -0.0004, 0.0), (-DW / 2, YF, SKZ), black),
               lib.box('tableau_d', (DW / 2, -0.0004, 0.0), (XIN, YF, SKZ), black),
               lib.box('tableau_haut', (-XIN, -0.0004, DH - 0.001), (XIN, YF, SKZ), black)]   # l'embrasure ; sa face au mur reçoit le sticker du cadre

# ---------- les bougies, en LED : une au fond de chaque orbite, rien d'autre ; Seb : « une petite lumière sur une bougie »,
# Movsar (2026-10-29) : « y a trop de bougies » ----------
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


def candle(name, base, height, kind, rot_, glow=None, fat=None):
    """Une bougie fondue posée par sa base, sa flamme LED et la lueur qu'elle jette ; fat l'épaissit."""
    src = CSRC[kind]; fat = fat or f('fat', '1.5')
    o = src.copy(); o.data = src.data; lib.link(o); o.name = name; o.hide_render = False; o.hide_viewport = False
    o.matrix_world = Matrix.Translation(base) @ Matrix.Rotation(math.radians(rot_), 4, 'Z') @ Matrix.Diagonal((height * fat, height * fat, height, 1.0))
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
ORB = []
PATCH = int(f('cache_oeil', '0'))                                            # un cache-œil : 1 à droite, -1 à gauche ; Movsar n'en veut pas (0)
for k_, side in enumerate((-1, 1)):
    oc = raw_up([[side * f('orb_x', '2.35'), -4.6, f('orb_z', '3.7')]])[0]   # le milieu de l'orbite, dans le modèle, posé
    back = bvh_s.ray_cast(Vector((oc[0], -2.0, oc[2])), Vector((0, 1, 0)), 3.0)[0]
    yb = back.y if back is not None else oc[1]
    ORB.append((oc, yb))
    print('ORBITE', 'gd'[k_], [round(v, 3) for v in oc], 'fond y', round(yb, 3))
    if side == PATCH: continue                                               # l'œil caché n'a pas de bougie : un seul œil brûle
    for j, (dx, dy, hh, kind) in enumerate(((0.02 * side, -0.07, f('bougie_h', '0.24'), '02'),) if f('bougies_orbite', '0') > 0 else ()):
        x_, y_ = oc[0] + dx, yb + dy
        fl_ = floor_under(x_, y_, oc[2] + 0.05, oc[2] - 0.40, oc[2] + 0.02, bvh_s, nz=0.3)
        print('  BOUGIE ORBITE', j, fl_ and tuple(round(v, 3) for v in fl_))
        if fl_: candles += candle(f'bougie_orbite_{"gd"[k_]}{j}', fl_ - Vector((0, 0, 0.012)), min(hh, TOPMAX - 0.07 - fl_.z), kind, 40 * j + 15 * side, glow=f('glow_orb', '2.6'))

# ---------- les yeux : une grosse pierre bleue taillée au fond de chaque orbite, une LED derrière, comme les yeux du rocher-crâne
# Playmobil que Seb a montré ; Movsar (2026-10-29) : « des yeux plus stylés ». La pointe de la pierre touche le fond de l'orbite,
# sa table regarde le hall ----------
eyes = []
if f('yeux', '1') > 0:
    GR = f('oeil_r', '145') / 1000
    for k_, (oc_, yb_) in enumerate(ORB):
        g_ = T.gem(f'oeil_{"gd"[k_]}', GR * 1000, hexc(A.get('oeil_teinte', '#1f56d6'))[:3], ior=1.6, facets=int(f('oeil_facettes', '10')), seed=k_)
        gm_ = g_.data.materials[0]; gpb = gm_.node_tree.nodes.get('Principled BSDF')
        gpb.inputs['Emission Color'].default_value = hexc(A.get('oeil_lueur_teinte', '#2f6bff'))
        gpb.inputs['Emission Strength'].default_value = f('oeil_lueur', '0.9')
        gc_ = Vector((oc_[0], yb_ - 0.78 * GR - f('oeil_recul', '0.012'), oc_[2] + f('oeil_dz', '-0.02')))
        g_.matrix_world = Matrix.Translation(gc_) @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Rotation(math.radians(9 * k_), 4, 'Z')
        lt_ = bpy.data.lights.new(f'oeil_{"gd"[k_]}_led', 'POINT'); lt_.energy = f('oeil_led', '4'); lt_.color = (0.35, 0.6, 1.0); lt_.shadow_soft_size = 0.05
        lo_ = lib.link(bpy.data.objects.new(f'oeil_{"gd"[k_]}_led', lt_)); lo_.location = gc_ + Vector((0, -0.75 * GR, 0)); LIGHTS.append(lo_)
        eyes.append(g_)
        print('OEIL', 'gd'[k_], 'centre', [round(v, 3) for v in gc_], 'table à y', round(gc_.y - 0.62 * GR, 3))

# ---------- un crâne de pirate : une vieille enseigne clouée en travers du front, « ENTRÉE » peint dessus ; un cache-œil de cuir
# noir sur l'orbite droite. Movsar (2026-10-29) : « rajoute un peu de thème pirate, un truc qui dit l'entrée » ----------
bvh_e = BVHTree.FromObject(cr, bpy.context.evaluated_depsgraph_get())          # l'os érodé, tel qu'il est rendu


def front_y(x, z):
    hit = bvh_e.ray_cast(Vector((x, -3.0, z)), Vector((0, 1, 0)), 5.0)[0]
    return hit.y if hit is not None else None


def tex_mat(name, asset, scale, rot=0.0, tint=None, rough=None):
    """Une texture Poly Haven en projection boîte, tournée de rot degrés (le fil du bois couché), teintée si besoin."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; pb = N.get('Principled BSDF')
    mp_ = maps(asset); geo = N.new('ShaderNodeNewGeometry')
    mp = node(N, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / scale,) * 3; mp.inputs['Rotation'].default_value = (0, math.radians(rot), 0)
    L.new(geo.outputs['Position'], mp.inputs['Vector'])

    def img(p, color=True):
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p, check_existing=True); t.projection = 'BOX'; t.projection_blend = 0.2
        if not color: t.image.colorspace_settings.name = 'Non-Color'
        L.new(mp.outputs['Vector'], t.inputs['Vector']); return t
    col = img(mp_['_diff_']).outputs['Color']
    if tint: col = mix(N, L, col, hexc(tint), 1.0, 'MULTIPLY')
    L.new(col, pb.inputs['Base Color'])
    if rough is None and (mp_['_rough_'] or mp_['_arm_']): L.new(img(mp_['_rough_'] or mp_['_arm_'], False).outputs['Color'], pb.inputs['Roughness'])
    else: pb.inputs['Roughness'].default_value = rough or 0.7
    bp = node(N, 'ShaderNodeBump', in_Strength=0.9, in_Distance=0.004); L.new(img(mp_['_disp_'], False).outputs['Color'], bp.inputs['Height'])
    L.new(bp.outputs['Normal'], pb.inputs['Normal'])
    return m


def chipped_paint(name, color):
    """Une peinture écaillée : par endroits elle est partie et le bois paraît dessous."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; pb = N.get('Principled BSDF')
    geo = N.new('ShaderNodeNewGeometry')
    nz = node(N, 'ShaderNodeTexNoise', in_Scale=f('ecaille', '22'), in_Detail=8.0, in_Roughness=0.7); L.new(geo.outputs['Position'], nz.inputs['Vector'])
    gr = node(N, 'ShaderNodeTexNoise', in_Scale=4.0, in_Detail=4.0); L.new(geo.outputs['Position'], gr.inputs['Vector'])
    dr = N.new('ShaderNodeValToRGB'); d0, d1 = dr.color_ramp.elements; d0.position, d0.color = 0.35, hexc('#7d6a4e'); d1.position, d1.color = 0.7, (1, 1, 1, 1)
    L.new(gr.outputs['Fac'], dr.inputs['Fac'])
    L.new(mix(N, L, hexc(color), dr.outputs['Color'], 1.0, 'MULTIPLY'), pb.inputs['Base Color']); pb.inputs['Roughness'].default_value = 0.78
    rp = N.new('ShaderNodeValToRGB'); r0, r1 = rp.color_ramp.elements; r0.position, r0.color = 0.64, (0, 0, 0, 1); r1.position, r1.color = 0.67, (1, 1, 1, 1)
    L.new(nz.outputs['Fac'], rp.inputs['Fac'])
    tr = N.new('ShaderNodeBsdfTransparent'); ms = N.new('ShaderNodeMixShader'); out = N.get('Material Output')
    L.new(rp.outputs['Color'], ms.inputs['Fac']); L.new(pb.outputs['BSDF'], ms.inputs[1]); L.new(tr.outputs['BSDF'], ms.inputs[2]); L.new(ms.outputs['Shader'], out.inputs['Surface'])
    return m


sign, patch = [], []
if f('enseigne', '1') > 0:
    SW, SH, ST, SZ = f('enseigne_l', '1.60'), f('enseigne_h', '0.30'), f('enseigne_ep', '0.045'), f('enseigne_z', '3.44')
    rows = []
    for zz in np.linspace(SZ - SH / 2, SZ + SH / 2, 5):                   # le front, rangée par rangée : son point le plus en avant
        ys = [v for v in (front_y(xx, zz) for xx in np.linspace(-SW / 2, SW / 2, 13)) if v is not None]
        if ys: rows.append((zz, min(ys)))
    zr, yr = np.array(rows).T
    k_s = float(np.polyfit(zr, yr, 1)[0]); b_s = float(min(yr - k_s * zr)) - 0.003   # la planche couchée comme le front, devant lui partout
    wood_s = tex_mat('enseigne_bois', A.get('enseigne_bois', 'weathered_planks'), 0.9, rot=90, tint=A.get('enseigne_teinte', '#9a8a72'))
    pl = lib.box('enseigne', (-SW / 2, -ST, -SH / 2), (SW / 2, 0.0, SH / 2), wood_s, bevel_mm=7)
    R_s = Matrix.Rotation(-math.atan(k_s), 4, 'X') @ Matrix.Rotation(math.radians(f('enseigne_penche', '-2.5')), 4, 'Y')
    pl.matrix_world = Matrix.Translation(Vector((0, k_s * SZ + b_s, SZ))) @ R_s; bpy.context.view_layer.update()
    SZ += (TOPMAX - 0.012) - float(world_co(pl)[:, 2].max())                 # son coin le plus haut à 12 sous les 3,60
    M_s = Matrix.Translation(Vector((0, k_s * SZ + b_s, SZ))) @ R_s
    pl.matrix_world = M_s
    cu = bpy.data.curves.new('enseigne_texte', 'FONT'); cu.body = A.get('enseigne_mot', 'ENTRÉE')
    cu.font = bpy.data.fonts.load(A.get('police', 'C:/Windows/Fonts/ALGER.TTF'), check_existing=True)
    cu.size = f('lettres', '0.24'); cu.extrude = 0.0015; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    to = lib.link(bpy.data.objects.new('enseigne_texte_c', cu))
    to.matrix_world = M_s @ Matrix.Translation(Vector((0, -ST - 0.0016, -0.006))) @ Matrix.Rotation(math.radians(90), 4, 'X')
    bpy.context.view_layer.update()
    me_t = bpy.data.meshes.new_from_object(to.evaluated_get(bpy.context.evaluated_depsgraph_get()))   # en maillage : contrôles et vues au trait
    tx = lib.link(bpy.data.objects.new('enseigne_lettres', me_t)); tx.matrix_world = to.matrix_world.copy()
    bpy.data.objects.remove(to)
    paint_m = chipped_paint('lettres_peintes', A.get('lettres_teinte', '#e9dcb6'))
    tx.data.materials.clear(); tx.data.materials.append(paint_m)
    rust = lib.principled('clou_rouille', hexc('#5a3a24')[:3], 0.4, 0.75)
    sign = [pl, tx]
    for sx_ in ((-1, 1) if f('enseigne_cranes', '1') > 0 else ()):          # une tête de mort de chaque côté du mot, au pochoir
        cs_ = bpy.data.curves.new(f'enseigne_crane_{sx_}', 'FONT'); cs_.body = '☠'
        cs_.font = bpy.data.fonts.load(A.get('police_crane', 'C:/Windows/Fonts/seguisym.ttf'), check_existing=True)
        cs_.size = f('crane_enseigne', '0.30'); cs_.extrude = 0.0015; cs_.align_x = 'CENTER'; cs_.align_y = 'CENTER'
        tc = lib.link(bpy.data.objects.new(f'enseigne_crane_c{sx_}', cs_))
        tc.matrix_world = M_s @ Matrix.Translation(Vector((sx_ * f('crane_x', '0.60'), -ST - 0.0016, -0.004))) @ Matrix.Rotation(math.radians(90), 4, 'X')
        bpy.context.view_layer.update()
        me_c = bpy.data.meshes.new_from_object(tc.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        tco = lib.link(bpy.data.objects.new(f'enseigne_crane_{sx_}', me_c)); tco.matrix_world = tc.matrix_world.copy(); bpy.data.objects.remove(tc)
        tco.data.materials.append(paint_m); sign.append(tco)
    for sx_ in (-1, 1):
        for sz_ in (-1, 1):                                                  # quatre clous forgés aux coins
            bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=0.008, vertices=12)
            nl = bpy.context.active_object; nl.name = f'enseigne_clou_{sx_}{sz_}'; nl.data.materials.append(rust)
            nl.matrix_world = M_s @ Matrix.Translation(Vector((sx_ * (SW / 2 - 0.06), -ST - 0.003, sz_ * (SH / 2 - 0.055)))) @ Matrix.Rotation(math.radians(90), 4, 'X')
            sign.append(nl)
    # droite, la planche touchait le front au milieu et laissait 10 à 22 cm de jour à ses bouts : cintrée sur lui, elle s'y pose
    # d'un bout à l'autre, ses lettres, ses têtes de mort et ses clous avec elle
    bm_ = bmesh.new(); bm_.from_mesh(pl.data)
    for xc_ in np.linspace(-SW / 2, SW / 2, 41)[1:-1]:
        bmesh.ops.bisect_plane(bm_, geom=bm_.verts[:] + bm_.edges[:] + bm_.faces[:], plane_co=(xc_, 0, 0), plane_no=(1, 0, 0))
    bm_.to_mesh(pl.data); bm_.free(); pl.data.update()
    Rm = M_s.to_3x3(); nrm = (Rm @ Vector((0, 1, 0))).normalized(); xax = np.array(Rm @ Vector((1, 0, 0)))

    def sign_gap(xx, back=0.0):
        """Le jour entre le dos de la planche et l'os, en x le long de la planche : le plus petit sur sa hauteur."""
        ds = []
        for zz in (-SH / 2 + 0.04, 0.0, SH / 2 - 0.04):
            p0 = M_s @ Vector((xx, back, zz)); h = bvh_e.ray_cast(p0, nrm, 0.6)[0]
            if h is not None: ds.append((h - p0).length)
        return min(ds) if ds else 0.0
    xs_ = np.linspace(-SW / 2 + 0.01, SW / 2 - 0.01, 33)
    g0 = np.array([sign_gap(xx) for xx in xs_])
    dd = np.maximum(0.0, g0 - f('enseigne_jour', '0.004'))
    dd = np.minimum(dd, np.convolve(np.pad(dd, 2, mode='edge'), np.ones(5) / 5, mode='valid'))   # lissé, sans jamais entrer dans l'os
    for o in sign:
        Mo = o.matrix_world.copy()
        cl_ = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', cl_); cl_ = cl_.reshape(-1, 3)
        cw_ = cl_ @ np.array(Mo.to_3x3()).T + np.array(Mo.translation)
        xl_ = (cw_ - np.array(M_s.translation)) @ xax
        set_co(o, cl_ + np.interp(xl_, xs_, dd)[:, None] * np.array(Mo.inverted().to_3x3() @ nrm))
    print('ENSEIGNE', A.get('enseigne_mot', 'ENTRÉE'), 'pente du front', round(k_s, 3), 'planche à y', round(k_s * SZ + b_s, 3), 'z', SZ,
          'cintrée de', round(float(dd.max()), 3))
    for xx in (-0.78, -0.55, 0.0, 0.55, 0.78):                                 # le jour qui reste derrière la planche, d'un bout à l'autre
        print('  ENSEIGNE jour derrière x', xx, 'avant', round(float(np.interp(xx, xs_, g0)), 3), 'après', round(sign_gap(xx, float(np.interp(xx, xs_, dd))), 3))

def lathe(name, prof, mat, seg=48):
    """Un profil (rayon, hauteur) tourné autour de l'axe z."""
    bm_ = bmesh.new()
    vs_ = [bm_.verts.new((r, 0, z)) for r, z in prof]
    es_ = [bm_.edges.new((vs_[i], vs_[i + 1])) for i in range(len(vs_) - 1)]
    bmesh.ops.spin(bm_, geom=vs_ + es_, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=seg, use_merge=True)
    bmesh.ops.remove_doubles(bm_, verts=bm_.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces)
    for fc_ in bm_.faces: fc_.smooth = True
    me_ = bpy.data.meshes.new(name); bm_.to_mesh(me_); bm_.free(); me_.materials.append(mat)
    return lib.link(bpy.data.objects.new(name, me_))


# ---------- deux braseros de fer posés sur les pommettes, de chaque côté des yeux, leurs flammes LED sur un lit de braises : les
# feux du rocher-crâne Playmobil ; la pommette est un rebord à plat, le pied du brasero y est boulonné ----------
fires, FIRE_AT = [], []
if f('braseros', '1') > 0:
    fer_b = lib.principled('fer_brasero', (0.05, 0.044, 0.038), 0.8, 0.55)
    ember = lib.principled('braises', (0.05, 0.03, 0.02), 0.0, 0.9)
    epb = next(n for n in ember.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); EN, EL = ember.node_tree.nodes, ember.node_tree.links
    egeo = EN.new('ShaderNodeNewGeometry'); enz = node(EN, 'ShaderNodeTexNoise', in_Scale=60.0, in_Detail=4.0); EL.new(egeo.outputs['Position'], enz.inputs['Vector'])
    erp = EN.new('ShaderNodeValToRGB'); r0, r1 = erp.color_ramp.elements; r0.position, r0.color = 0.45, (0, 0, 0, 1); r1.position, r1.color = 0.62, (1.0, 0.36, 0.08, 1)
    EL.new(enz.outputs['Fac'], erp.inputs['Fac']); EL.new(erp.outputs['Color'], epb.inputs['Emission Color']); epb.inputs['Emission Strength'].default_value = 6.0
    fire_m = bpy.data.materials.new('flamme_feu'); fire_m.use_nodes = True; FN, FL = fire_m.node_tree.nodes, fire_m.node_tree.links
    FN.remove(FN.get('Principled BSDF'))
    ftc = FN.new('ShaderNodeTexCoord'); fsp = FN.new('ShaderNodeSeparateXYZ'); FL.new(ftc.outputs['Generated'], fsp.inputs[0])
    frp = FN.new('ShaderNodeValToRGB'); fe = frp.color_ramp.elements
    fe[0].position, fe[0].color = 0.0, (1.0, 0.72, 0.22, 1); fe[1].position, fe[1].color = 1.0, (0.72, 0.07, 0.0, 1)
    fmid = fe.new(0.42); fmid.color = (1.0, 0.33, 0.02, 1)
    FL.new(fsp.outputs['Z'], frp.inputs['Fac'])
    fem = FN.new('ShaderNodeEmission'); fem.inputs['Strength'].default_value = f('feu_force', '3'); FL.new(frp.outputs['Color'], fem.inputs['Color'])
    FL.new(fem.outputs[0], FN.get('Material Output').inputs['Surface'])
    KB = f('brasero_k', '1.25')                                             # la taille du brasero, coupe et flammes
    TONGUE = [(0.0, 0.0), (0.55, 0.04), (0.90, 0.16), (1.0, 0.30), (0.85, 0.48), (0.55, 0.68), (0.25, 0.86), (0.0, 1.0)]
    BR_ = [(0.0, 0.0), (0.046, 0.0), (0.047, 0.012), (0.030, 0.022), (0.024, 0.050), (0.050, 0.062), (0.098, 0.098), (0.115, 0.124),
           (0.109, 0.128), (0.094, 0.106), (0.046, 0.074), (0.0, 0.074)]
    for k_, side in enumerate((-1, 1)):
        best = None                                                           # la pommette la plus profonde : le pied y tient tout entier
        for xx in np.linspace(f('brasero_x0', '0.96'), f('brasero_x1', '1.16'), 6):
            hits = [h for h in (floor_under(side * xx, yy, 3.4, 2.50, 3.05, bvh_e, nz=0.80) for yy in np.linspace(-0.92, -0.40, 27)) if h is not None]
            if len(hits) < 3: continue
            depth = hits[-1].y - hits[0].y
            if best is None or depth > best[0]: best = (depth, hits)
        if best is None:
            print('BRASERO', 'gd'[k_], 'pas de pommette à plat'); continue
        depth, hits = best
        pick = min(hits, key=lambda h: abs(h.y - (hits[0].y + depth / 2)))       # le pied au milieu du rebord, pas sur son bord
        print('BRASERO', 'gd'[k_], 'pommette', [round(v, 3) for v in pick], 'profondeur du rebord', round(depth, 3))
        base = Vector((pick.x, pick.y, pick.z - 0.004))                       # le pied enfoncé de 4 dans l'os
        bw = lathe(f'brasero_{"gd"[k_]}', [(r * KB, z * KB) for r, z in BR_], fer_b); bw.location = base
        bd = lib.cyl(f'braises_{"gd"[k_]}', base + Vector((0, 0, 0.078 * KB)), base + Vector((0, 0, 0.096 * KB)), 0.068 * KB, ember, verts=32)   # dans la coupe, sans la percer
        part = [bw, bd]
        for j, (dx, dy, r_, h_, lean) in enumerate(((0.0, 0.0, 0.050, 0.26, 0), (0.042, 0.016, 0.034, 0.18, 12), (-0.038, 0.020, 0.032, 0.17, -14),
                                                    (0.020, -0.034, 0.030, 0.15, 9), (-0.028, -0.030, 0.028, 0.13, -10))):
            fl_ = lathe(f'brasero_{"gd"[k_]}_flamme{j}', [(r_ * KB * a, h_ * KB * b) for a, b in TONGUE], fire_m, seg=24)
            fl_.matrix_world = (Matrix.Translation(base + Vector((dx, dy, 0.086)) * KB) @ Matrix.Rotation(math.radians(lean), 4, 'Y')
                                @ Matrix.Rotation(math.radians(lean * 0.6), 4, 'X'))
            part.append(fl_)
        lt_ = bpy.data.lights.new(f'brasero_{"gd"[k_]}_lueur', 'POINT'); lt_.energy = f('feu', '12'); lt_.color = (1.0, 0.55, 0.22); lt_.shadow_soft_size = 0.06
        lo_ = lib.link(bpy.data.objects.new(f'brasero_{"gd"[k_]}_lueur', lt_)); lo_.location = base + Vector((0, -0.03, 0.24)) * KB; LIGHTS.append(lo_)
        fires += part; FIRE_AT.append(base)

if PATCH:
    leather = lib.principled('cuir_noir', hexc(A.get('cuir', '#1d1814'))[:3], 0.0, 0.64, **{'Specular IOR Level': 0.3})
    lpb = next(n for n in leather.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); LN, LL = leather.node_tree.nodes, leather.node_tree.links
    lg = node(LN, 'ShaderNodeTexNoise', in_Scale=180.0, in_Detail=6.0); lgeo = LN.new('ShaderNodeNewGeometry'); LL.new(lgeo.outputs['Position'], lg.inputs['Vector'])
    lw = node(LN, 'ShaderNodeTexNoise', in_Scale=7.0, in_Detail=3.0); LL.new(lgeo.outputs['Position'], lw.inputs['Vector'])
    lbp = node(LN, 'ShaderNodeBump', in_Strength=0.6, in_Distance=0.0015); LL.new(lg.outputs['Fac'], lbp.inputs['Height'])
    lbw = node(LN, 'ShaderNodeBump', in_Strength=0.35, in_Distance=0.012); LL.new(lw.outputs['Fac'], lbw.inputs['Height']); LL.new(lbp.outputs['Normal'], lbw.inputs['Normal'])
    LL.new(lbw.outputs['Normal'], lpb.inputs['Normal'])
    oc_p = raw_up([[PATCH * f('orb_x', '2.35'), -4.6, f('orb_z', '3.7')]])[0]
    PRX, PRZ, nt, nr = f('cache_rx', '0.29'), f('cache_rz', '0.25'), 64, 14
    y_edge = []
    for j in range(nt):                                                      # le bord du cache-œil se pose sur le bord de l'orbite
        th = 2 * math.pi * j / nt
        ys = [v for v in (front_y(oc_p[0] + s_ * PRX * math.cos(th), oc_p[2] + s_ * PRZ * math.sin(th)) for s_ in (1.0, 1.08, 1.16)) if v is not None]
        y_edge.append(min(ys) - 0.004 if ys else None)
    ok_ = [v for v in y_edge if v is not None]; y_edge = [v if v is not None else max(ok_) for v in y_edge]
    y_c = float(np.mean(y_edge)) - f('cache_bombe', '0.022')
    # une grille carrée posée sur le disque (u, v) -> (u√(1-v²/2), v√(1-u²/2)) : que des quadrangles, ni pôle ni rayons dans le reflet
    G, angs, yv_ = 32, [2 * math.pi * j / nt for j in range(nt)] + [2 * math.pi], y_edge + [y_edge[0]]
    vs, fs = [], []
    for a_i in range(G + 1):
        for b_i in range(G + 1):
            u, v = -1 + 2 * a_i / G, -1 + 2 * b_i / G
            dx, dz = u * math.sqrt(1 - v * v / 2), v * math.sqrt(1 - u * u / 2)
            r = min(1.0, math.hypot(dx, dz)); th = math.atan2(dz, dx) % (2 * math.pi)
            ye = float(np.interp(th, angs, yv_)); hem = -0.005 if 0.86 < r < 0.94 else 0.0     # le bord cousu, relevé
            vs.append((oc_p[0] + dx * PRX, (1 - r * r) * y_c + r * r * ye + hem, oc_p[2] + dz * PRZ))
    for a_i in range(G):
        for b_i in range(G):
            i0 = a_i * (G + 1) + b_i
            fs.append((i0, i0 + G + 1, i0 + G + 2, i0 + 1))
    me_p = bpy.data.meshes.new('cache_oeil'); me_p.from_pydata(vs, [], fs); me_p.update()
    po = lib.link(bpy.data.objects.new('cache_oeil', me_p)); me_p.materials.append(leather)
    for p in me_p.polygons: p.use_smooth = True
    ct = bpy.data.textures.new('plis_cuir', 'CLOUDS'); ct.noise_scale = 0.07; ct.noise_depth = 3        # un cuir qui a vécu : il gondole
    dmp = po.modifiers.new('plis', 'DISPLACE'); dmp.texture = ct; dmp.texture_coords = 'GLOBAL'; dmp.strength = f('cache_plis', '0.009'); dmp.mid_level = 0.5
    so = po.modifiers.new('epaisseur', 'SOLIDIFY'); so.thickness = 0.008; so.offset = 0.0
    patch = [po]

    def strap(name, p0, p1, w=0.05, n=28):
        """Une lanière de cuir posée sur l'os, de p0 à p1 (x, z vus de face), jusqu'où l'os se voit encore."""
        d = np.array(p1) - np.array(p0); d = d / np.linalg.norm(d); nrm = np.array([-d[1], d[0]])
        rows_ = []
        for t in np.linspace(0, 1, n):
            c = np.array(p0) + t * (np.array(p1) - np.array(p0)); pts = []
            for e in (-0.5, 0.5):
                q = c + e * w * nrm; yv = front_y(q[0], q[1])
                if yv is None: break
                pts.append((q[0], yv - 0.004, q[1]))
            if len(pts) < 2: break
            rows_.append(pts)
        vs_ = [v for r_ in rows_ for v in r_]
        fs_ = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(rows_) - 1)]
        me_ = bpy.data.meshes.new(name); me_.from_pydata(vs_, [], fs_); me_.update()
        o_ = lib.link(bpy.data.objects.new(name, me_)); me_.materials.append(leather)
        s_ = o_.modifiers.new('epaisseur', 'SOLIDIFY'); s_.thickness = 0.006; s_.offset = 0.0
        return o_
    # une lanière monte en travers du front vers l'autre tempe, sous l'enseigne ; l'autre file vers la tempe de son côté
    th_in, th_out = math.radians(140 if PATCH > 0 else 40), math.radians(8 if PATCH > 0 else 172)
    pi_ = (oc_p[0] + 0.97 * PRX * math.cos(th_in), oc_p[2] + 0.97 * PRZ * math.sin(th_in))
    po_ = (oc_p[0] + 0.97 * PRX * math.cos(th_out), oc_p[2] + 0.97 * PRZ * math.sin(th_out))
    patch.append(strap('cache_lanière_front', pi_, (-PATCH * f('laniere_x', '0.62'), f('laniere_z', '3.585'))))
    patch.append(strap('cache_lanière_tempe', po_, (PATCH * (XOUT - 0.03), oc_p[2] + 0.06)))
    print('CACHE-ŒIL', 'droite' if PATCH > 0 else 'gauche', 'centre', [round(float(v), 3) for v in oc_p], 'bord y', round(float(np.mean(y_edge)), 3))

# ---------- le fémur de Tom O'Graphyx, mis droit : le fût sur l'axe, la tête en haut vers +x, longueur 1 ; il fait les clinches
# et le lit des tas de crânes ----------
fm = lib.load(FEMUR, 'femur')
fmx = [o.name for o in fm.objs if o.type != 'MESH'] + [fm.root.name]
fmo = max((o for o in fm.objs if o.type == 'MESH'), key=lambda o: len(o.data.polygons))
for o in [o for o in fm.objs if o.type == 'MESH' and o is not fmo]: bpy.data.objects.remove(o)
bake(fmo)
for n_ in fmx:
    if n_ in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n_])
fc = world_co(fmo); zl, zh = fc[:, 2].min(), fc[:, 2].max()
shaft = fc[np.abs(fc[:, 2] - (zl + zh) / 2) < 0.1 * (zh - zl)]
fc[:, :2] -= shaft[:, :2].mean(0); fc[:, 2] -= zl; fc /= (zh - zl)
top_ = fc[fc[:, 2] > 0.85]; far = top_[np.argmax(np.hypot(top_[:, 0], top_[:, 1]))]
a_ = -math.atan2(far[1], far[0]); ca, sa = math.cos(a_), math.sin(a_)
fc[:, 0], fc[:, 1] = fc[:, 0] * ca - fc[:, 1] * sa, fc[:, 0] * sa + fc[:, 1] * ca
set_co(fmo, fc)
dm_ = fmo.modifiers.new('allege', 'DECIMATE'); dm_.ratio = f('allege_femur', '0.2')     # 111 000 faces pour un os : allégé une fois pour toutes
me_ = bpy.data.meshes.new_from_object(fmo.evaluated_get(bpy.context.evaluated_depsgraph_get())); fmo.modifiers.clear(); fmo.data = me_
# un os poli par les mains : ni mousse ni coulures, la crasse reste au fond des creux
grip = surface_mat('clinche_os', 'rock_surface', A.get('clinche_teinte', '#e4d3ad'), 0.25, moss=None, lichen=None, sat=0.25, dirt='#2a1c0e',
                   streak='#6a5236', aod=0.03, rough=(0.22, 0.22), bump=0.25, grime='#b49c74')
fmo.data.materials.clear(); fmo.data.materials.append(grip)
for p in fmo.data.polygons: p.use_smooth = True

# ---------- sous le bout de chaque branche de la mâchoire, un tas de vrais petits crânes : ceux qui sont entrés avant ; la
# mâchoire s'y pose au lieu de pendre dans le vide (« il flotte, y a rien pour le tenir ») ; le même os sale ; le tas sur un lit
# de trois fémurs couchés, les bouts vers le hall, comme aux catacombes ----------
yk = lib.load(YORIK, 'yorik')
yx = [o.name for o in yk.objs if o.type != 'MESH'] + [yk.root.name]
ysrc = E.weld(yk.objs, 'petit_crane_src')
for n_ in yx:
    if n_ in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n_])
E.origin_to_base(ysrc)
PC = f('petit_crane', '0.27')
yc = world_co(ysrc); ysrc.data.transform(Matrix.Scale(PC / np.ptp(yc[:, 2]), 4))
ysrc.data.materials.clear(); ysrc.data.materials.append(bone)
SKULL_ME = ysrc.data; SKULL_ME.use_fake_user = True                          # les crânes du fond de la grotte, sur le sticker
bpy.data.objects.remove(ysrc)


def shift_in(pc, side):
    """La pièce importée ramenée dans les 40 cm de son côté, hors de la bande du battant : décalée, jamais rétrécie."""
    lo_, hi_ = vbox(pc.meshes)
    blo, bhi = (XIN + 0.006, XOUT - 0.006) if side > 0 else (-XOUT + 0.006, -XIN - 0.006)
    dx = min(0.0, bhi - hi_.x); dx = (blo - lo_.x) if lo_.x + dx < blo else dx
    pc.root.location.x += dx; bpy.context.view_layer.update()


def facing(pc, part, deg):
    """Tourne la pièce sur elle-même jusqu'à ce que part regarde l'azimut deg (0 vers +X, -90 vers le hall)."""
    lo_, hi_ = vbox(pc.meshes); c0_ = (lo_ + hi_) / 2; plo, phi = vbox([part]); pp_ = (plo + phi) / 2
    lib.rotate_about(pc.root, c0_, 'Z', deg - math.degrees(math.atan2(pp_.y - c0_.y, pp_.x - c0_.x)))


def top_at(objs, x, y, z0=3.0):
    """Le dessus des objets à la verticale de (x, y), en descendant depuis z0."""
    hit = bvh_of(objs).ray_cast(Vector((x, y, z0)), Vector((0, 0, -1)), z0 + 1.0)[0]
    return hit.z if hit else None


def vfit(pc, axis, size):
    """La pièce mise à l'échelle sur ses sommets : la boîte d'un objet tourné est gonflée, le tonneau en sortait à 24 au lieu de 31."""
    lo_, hi_ = vbox(pc.meshes); i = 'xyz'.index(axis)
    pc.root.scale = pc.root.scale * (size / (hi_[i] - lo_[i])); bpy.context.view_layer.update()


def vground(pc, x, y, z):
    """La pièce centrée en plan sur (x, y), son point bas à z, d'après ses sommets."""
    lo_, hi_ = vbox(pc.meshes)
    pc.root.location += Vector((x - (lo_.x + hi_.x) / 2, y - (lo_.y + hi_.y) / 2, z - lo_.z)); bpy.context.view_layer.update()


# ---------- au pied de chaque branche, à la place des tas de crânes, deux tas différents qui montent sous la mâchoire et couvrent le
# vide du mur. À gauche, deux tonneaux l'un sur l'autre contre le mur et devant eux le petit coffre fermé ; à droite, une caisse
# couchée en long, un tonneau debout dessus et sa lanterne de bord, cinq boulets en pyramide devant lui. Le tonneau et la lanterne
# du 01, le coffre du 02, les boulets du 03, en petit, à la largeur des 40 cm. Movsar (2026-10-29) : « à la place des crânes posés
# à côté des portes, un petit coffre trésor, mais abuse pas sur le contenu, même fermé c'est bon, des trucs qui font penser pirates,
# en prenant bien en compte l'espace dispo », puis « pas les mêmes déco au sol à gauche et à droite, et plus long, genre que ça
# couvre un peu le vide » ; « Treasure Chest », « Wine Barrel 01 », « Wooden Crate 02 », « Wooden Lantern 01 », « Cannon 01 »,
# Poly Haven (CC0) ----------
stash, chests, barrels, lanterns, crates, balls = [], [], [], [], [], []
CH_DIM = BR_DIM = BR2_DIM = CR_DIM = None                                     # leurs cotes à elles, prises avant de les tourner
BAND = XOUT - XIN - 0.012                                                     # la largeur libre d'un côté, ses marges comprises
JAW_BV = bvh_of([jw])
BALL_D = f('boulet', '0.12')
jv_ = world_co(jw)
for sd_ in (-1, 1):
    m_ = (jv_[:, 0] * sd_ > XIN) & (jv_[:, 0] * sd_ < XOUT)
    print('MACHOIRE', sd_, 'bas dans la bande', round(float(jv_[m_, 2].min()), 3) if m_.any() else None)


def jaw_gap(objs):
    """Le jour entre le haut des objets et la branche de la mâchoire au-dessus d'eux, ou None si elle n'est pas au-dessus."""
    c_ = np.concatenate([world_co(o) for o in objs]); top = c_[c_[:, 2] > c_[:, 2].max() - 0.01]
    gs = [h.z - q[2] for q in top[::max(1, len(top) // 40)] for h in [JAW_BV.ray_cast(Vector(q) + Vector((0, 0, 0.001)), Vector((0, 0, 1)), 2.0)[0]] if h is not None]
    return round(min(gs), 3) if gs else None


def tint_all(pc, tint):
    for m in {sl.material for o in pc.meshes for sl in o.material_slots if sl.material}: lib.tint_wood(m, tint)


def barrel(name, side, xm, y_back, z0, turn, width=None):
    """Le tonneau du 01 debout, son ventre à la largeur du côté (ou à width), son dos à y_back, son pied à z0, sa bonde tournée de turn
    vers la porte ; br_.dim garde ses cotes."""
    br_ = lib.load(lib.ph('wine_barrel_01'), name)
    b0_ = vbox(br_.meshes); d_ = b0_[1] - b0_[0]
    facing(br_, br_.part('wine_barrel_01_bung'), -90 - turn * side)
    vfit(br_, 'x', width or BAND - 0.004); vground(br_, xm, 0.0, z0); br_.dim = d_ * br_.root.scale.x
    lo_, hi_ = vbox(br_.meshes); br_.root.location += Vector((0, y_back - hi_.y, 0)); bpy.context.view_layer.update()
    shift_in(br_, side); tint_all(br_, (0.78, 0.66, 0.56))                    # le chêne du 01
    barrels.append(br_.meshes); stash.extend(br_.meshes)
    return br_


def head_top(br_):
    """Le fond du dessus d'un tonneau, entre ses douelles : son centre, son rayon, sa hauteur."""
    heads = sorted((br_.part('wine_barrel_01_Lid'), br_.part('wine_barrel_01_base')), key=lambda o: vbox([o])[1].z)
    hd_ = world_co(heads[-1]); hc_ = hd_.mean(0); hr_ = float(np.hypot(hd_[:, 0] - hc_[0], hd_[:, 1] - hc_[1]).max())
    return hc_, hr_, (top_at([heads[-1]], float(hc_[0]), float(hc_[1])) or float(hd_[:, 2].max()))


def chest(name, side, xm, y_back, z0):
    """Le coffre du 02, fermé, sa serrure vers le hall, tourné de quelques degrés vers la porte."""
    global CH_DIM
    ch_ = lib.load(lib.ph('treasure_chest'), name)
    c0b_ = vbox(ch_.meshes); d_ = c0b_[1] - c0b_[0]
    facing(ch_, ch_.part('treasure_chest_lock'), -90 - f('coffre_rot', '7') * side)
    vfit(ch_, 'x', BAND - 0.004); vground(ch_, xm, 0.0, z0); CH_DIM = d_ * ch_.root.scale.x
    lo_, hi_ = vbox(ch_.meshes); ch_.root.location += Vector((0, y_back - hi_.y, 0)); bpy.context.view_layer.update()
    shift_in(ch_, side)
    tint_all(ch_, (0.52, 0.38, 0.26))                                          # le chêne huilé du 02, un ton plus foncé : sous le studio blanc, il se fondait au tonneau
    chests.append(ch_.meshes); stash.extend(ch_.meshes)
    return ch_


def crate(name, side, xm, y_back, depth):
    """Une caisse couchée en long contre le mur, à la largeur du côté, sa longueur tenue dans depth."""
    global CR_DIM
    cr_ = lib.load(lib.ph('wooden_crate_02'), name)
    c0_ = vbox(cr_.meshes); d_ = c0_[1] - c0_[0]
    k = min((BAND - 0.004) / d_.x, depth / d_.y)
    cr_.root.scale = cr_.root.scale * k; bpy.context.view_layer.update(); vground(cr_, xm, 0.0, 0.0); CR_DIM = d_ * k
    lo_, hi_ = vbox(cr_.meshes); cr_.root.location += Vector((0, y_back - hi_.y, 0)); bpy.context.view_layer.update()
    shift_in(cr_, side); tint_all(cr_, (0.66, 0.55, 0.45))                    # un chêne entre le tonneau et le coffre
    crates.append(cr_.meshes); stash.extend(cr_.meshes)
    return cr_


def ball_pyramid(name, cx, cy, z0, d):
    """Cinq boulets du canon Poly Haven en pyramide carrée, comme au 03 : quatre au lit, un dessus, collés."""
    can = lib.load(lib.ph('cannon_01'), name + '_canon')
    srcs = [can.part(f'cannon_01_ball_0{i}') for i in (1, 2, 3)]
    out_, r = [], d / 2
    for i, (dx, dy, lv) in enumerate(((-r, -r, 0), (r, -r, 0), (-r, r, 0), (r, r, 0), (0, 0, 1))):
        sm = srcs[i % 3].data
        cl_ = np.empty(len(sm.vertices) * 3); sm.vertices.foreach_get('co', cl_); cl_ = cl_.reshape(-1, 3)
        k = d / float(np.ptp(cl_, axis=0).max()); cm = Vector(((cl_.min(0) + cl_.max(0)) / 2).tolist())
        o = lib.link(bpy.data.objects.new(f'{name}_{i}', sm))
        o.matrix_world = (Matrix.Translation(Vector((cx + dx, cy + dy, z0 + r + lv * math.sqrt(2) * r)))
                          @ Matrix.Rotation(0.9 * i + 0.4, 4, 'Z') @ Matrix.Rotation(0.7 * i, 4, 'X') @ Matrix.Scale(k, 4) @ Matrix.Translation(-cm))
        out_.append(o)
    for o in can.objs + [can.root]:
        if o.name in bpy.data.objects: bpy.data.objects.remove(o)
    bpy.context.view_layer.update()
    dz_ = z0 - vbox(out_[:4])[0].z                                            # le plus bas des quatre touche le couvercle
    for o in out_: o.location.z += dz_
    bpy.context.view_layer.update()
    balls.extend(out_); stash.extend(out_)
    return out_


def lantern_on(br_, side):
    """La lanterne du 01 posée sur le fond du tonneau, sa porte vers le hall ; elle a sa bougie dans un bougeoir et un toit troué
    pour la fumée : la flamme se pose sur la mèche, et ses vitres sales, qui sortaient presque noires, laissent voir la bougie."""
    hc_, hr_, zt = head_top(br_)
    ln_ = lib.load(lib.ph('wooden_lantern_01'), 'lanterne')
    facing(ln_, ln_.part('wooden_lantern_01_door'), -90 - 30 * side)
    hj = JAW_BV.ray_cast(Vector((float(hc_[0]), float(hc_[1]), zt + 0.002)), Vector((0, 0, 1)), 2.0)[0]
    LHm = f('lanterne_h', '0.26') if hj is None else min(f('lanterne_h', '0.26'), hj.z - zt - f('jour_machoire', '0.025'))   # sous la mâchoire
    vfit(ln_, 'z', LHm)
    lv_ = np.concatenate([world_co(o) for o in ln_.meshes]); ft_ = lv_[lv_[:, 2] < lv_[:, 2].min() + 0.02]
    fp_ = float(np.hypot(ft_[:, 0] - ft_[:, 0].mean(), ft_[:, 1] - ft_[:, 1].mean()).max())
    if fp_ > hr_ - 0.008: ln_.scale((hr_ - 0.008) / fp_)                      # son pied tient sur le fond
    vground(ln_, float(hc_[0]), float(hc_[1]), zt)
    llo, lhi = vbox(ln_.meshes); lc = (llo + lhi) / 2; LH = lhi.z - llo.z
    zf = top_at(ln_.meshes, lc.x, lc.y, z0=lc.z) or llo.z + 0.02             # le haut de sa bougie
    for m in {sl.material for o in ln_.meshes for sl in o.material_slots if sl.material}:
        if 'glass' in m.name:
            pg_ = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
            for lk in list(pg_.inputs['Alpha'].links): m.node_tree.links.remove(lk)
            pg_.inputs['Alpha'].default_value = f('vitre', '0.3')
    FR_ = 0.022 * LH
    bpy.ops.mesh.primitive_uv_sphere_add(radius=FR_, segments=16, ring_count=8, location=(lc.x, lc.y, zf + 2.4 * FR_ + 0.002))
    lf_ = bpy.context.active_object; lf_.name = 'lanterne_flamme'; lf_.scale = (1, 1, 2.4); lf_.data.materials.append(flame_m)
    lt_ = bpy.data.lights.new('lanterne_lueur', 'POINT'); lt_.energy = f('lanterne_lueur', '2.5'); lt_.color = (1.0, 0.62, 0.28)
    lt_.shadow_soft_size = 0.01
    lo_l = lib.link(bpy.data.objects.new('lanterne_lueur', lt_)); lo_l.location = (lc.x, lc.y, zf + 2.4 * FR_ + 0.002); LIGHTS.append(lo_l)
    lanterns.extend(ln_.meshes + [lf_]); stash.extend(ln_.meshes + [lf_])
    print('LANTERNE', [round(v, 3) for v in llo], [round(v, 3) for v in lhi], 'H', round(LH, 3), '| sa bougie', round(zf, 3), '| jour sous la mâchoire', jaw_gap(ln_.meshes))
    return ln_


if f('coffres', '1') > 0:
    YW = -f('tonneau_mur', '0.012')                                           # le dos des tas, au ras du mur
    # à gauche : deux tonneaux l'un sur l'autre, leurs bondes tournées chacune à sa façon, et le coffre devant eux, au sol
    xg = -(XIN + XOUT) / 2
    b1 = barrel('tonneau_g1', -1, xg, YW, 0.0, 25)
    b2 = barrel('tonneau_g2', -1, xg, YW, vbox(b1.meshes)[1].z, -40)
    ch_ = chest('coffre_g', -1, xg, vbox(b1.meshes)[0].y - f('coffre_jeu', '0.008'), 0.0)
    print('TAS g', 'tonneaux', [round(v, 3) for v in vbox(b1.meshes + b2.meshes)[0]], [round(v, 3) for v in vbox(b1.meshes + b2.meshes)[1]],
          '| coffre', [round(v, 3) for v in vbox(ch_.meshes)[0]], [round(v, 3) for v in vbox(ch_.meshes)[1]], '| jour sous la mâchoire', jaw_gap(b2.meshes))
    # à droite : la caisse couchée en long sur ses patins, contre le mur ; son couvercle, plat, est plus étroit et plus court que ses
    # patins : le tonneau se pose sur l'arrière du couvercle, à sa largeur, la lanterne sur le tonneau, les boulets sur l'avant
    xd = (XIN + XOUT) / 2
    cr_ = crate('caisse_d', 1, xd, YW, f('caisse_long', '0.70'))
    clo, chi = vbox(cr_.meshes)
    llo_, lhi_ = vbox([cr_.part('wooden_crate_02_lid')]); xl_ = (llo_.x + lhi_.x) / 2
    b3 = barrel('tonneau_d', 1, xl_, lhi_.y - f('caisse_jeu', '0.010'), lhi_.z, 25, width=lhi_.x - llo_.x - 0.006)
    if f('lanterne', '1') > 0: lantern_on(b3, 1)
    yb_ = (vbox(b3.meshes)[0].y + llo_.y) / 2                                 # entre le devant du tonneau et le bord du couvercle
    ball_pyramid('boulet_d', xl_, yb_, lhi_.z, BALL_D)
    BR_DIM, BR2_DIM = b1.dim, b3.dim
    print('TAS d', 'caisse', [round(v, 3) for v in clo], [round(v, 3) for v in chi], '| couvercle', [round(v, 3) for v in llo_], [round(v, 3) for v in lhi_],
          '| tonneau', [round(v, 3) for v in vbox(b3.meshes)[0]], [round(v, 3) for v in vbox(b3.meshes)[1]],
          '| boulets', [round(v, 3) for v in vbox(balls)[0]], [round(v, 3) for v in vbox(balls)[1]])

# ---------- les clinches : un fémur par battant, au bord du battement, tenu par deux pieds de fer ; on le tire, les battants
# s'ouvrent vers le hall ; le fémur en vieil os, poli là où les mains le prennent ----------
iron = lib.principled('fer_noir', (0.035, 0.032, 0.03), 0.85, 0.5)
FL, FZ, FX = f('clinche_l', '0.36'), f('clinche_z', '0.81'), f('clinche_x', '0.075')   # longueur du fémur, son bas, son axe depuis le battement
clinches, CL_OUT, CL_OPEN = [], 0.0, 9.0
for k_, side in enumerate((-1, 1)):
    o = fmo.copy(); o.data = fmo.data; lib.link(o); o.name = f'clinche_{"gd"[k_]}'
    # la tête vers la paumelle (le fémur de gauche en miroir), l'arrière des condyles côté battant, aplati de 15 % d'avant en arrière ;
    # le fût à 35 du battant au moins pour les doigts, rien à moins de 12
    R_ = Matrix.Diagonal((side, f('clinche_ep', '0.85'), 1.0, 1.0))
    loc_ = fc @ np.array(R_.to_3x3()).T * FL
    mid = loc_[np.abs(loc_[:, 2] - FL / 2) < 0.2 * FL]
    dy = min(YF - 0.012 - loc_[:, 1].max(), YF - 0.035 - mid[:, 1].max())
    o.matrix_world = Matrix.Translation(Vector((side * FX, dy, FZ))) @ R_ @ Matrix.Scale(FL, 4)
    clinches.append(o)
    yax = dy + float(mid[:, 1].mean())
    for zf in (0.27, 0.73):                                                     # deux pieds de fer, du battant au fût
        zz = FZ + zf * FL; yb_ = YF + 0.004
        bpy.ops.mesh.primitive_cylinder_add(radius=0.011, depth=yb_ - yax, vertices=24, location=(side * FX, (yb_ + yax) / 2, zz), rotation=(math.radians(90), 0, 0))
        pd = bpy.context.active_object; pd.name = f'clinche_{"gd"[k_]}_pied{int(zf * 100)}'; pd.data.materials.append(iron)
        clinches.append(pd)
    CL_OUT = max(CL_OUT, YF - (dy + float(loc_[:, 1].min())))
    # le battant ouvert à 90° vers le hall, tourné sur sa paumelle : où passe sa clinche
    bpy.context.view_layer.update()
    pts = np.concatenate([world_co(q) for q in clinches[-3:]])
    th_ = math.radians(90 * side); hx, hy = side * DW / 2, YF
    yo = hy + np.sin(th_) * (pts[:, 0] - hx) + np.cos(th_) * (pts[:, 1] - hy)
    CL_OPEN = min(CL_OPEN, float(-yo.max()))
    print('CLINCHE', 'gd'[k_], 'dépasse du battant de', round((YF - (dy + loc_[:, 1].min())) * 1000), 'mm ; fût à', round((YF - (dy + mid[:, 1].max())) * 1000), 'mm du battant')
bpy.data.objects.remove(fmo)


# ---------- deux sabres d'abordage croisés sur chaque branche de la mâchoire, pendus comme des trophées, gardes en bas ; Movsar
# (2026-10-29) : « faut plus de thème pirate » ; « Wooden Handle Saber », Poly Haven (CC0) ----------
def darken(m, tint, rough_add):
    """La couleur de base multipliée par une teinte, le poli terni : un acier vieilli, un bois patiné."""
    N, L = m.node_tree.nodes, m.node_tree.links; pb_ = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None)
    if pb_ is None: return
    lc = pb_.inputs['Base Color'].links
    src_ = lc[0].from_socket if lc else tuple(pb_.inputs['Base Color'].default_value)
    L.new(mix(N, L, src_, hexc(tint), 1.0, 'MULTIPLY'), pb_.inputs['Base Color'])
    lr = pb_.inputs['Roughness'].links
    if lr:
        ad = node(N, 'ShaderNodeMath', operation='ADD', use_clamp=True); L.new(lr[0].from_socket, ad.inputs[0]); ad.inputs[1].default_value = rough_add
        L.new(ad.outputs[0], pb_.inputs['Roughness'])
    else: pb_.inputs['Roughness'].default_value = min(1.0, pb_.inputs['Roughness'].default_value + rough_add)


sabres = []
if f('sabres', '1') > 0:
    bvh_j = BVHTree.FromObject(jw, bpy.context.evaluated_depsgraph_get())

    def jaw_front(x, z):
        hit = bvh_j.ray_cast(Vector((x, -3.0, z)), Vector((0, 1, 0)), 5.0)[0]
        return hit.y if hit is not None else None
    Z0, Z1, MG = f('sabre_z0', '0.95'), f('sabre_z1', '1.97'), f('sabre_marge', '0.075')
    # des sabres de géant, à la mesure du crâne : 12 % plus longs, la lame 70 % plus large ; l'acier vieilli et le bois foncés,
    # qu'ils se détachent sur l'os clair au lieu de s'y perdre
    SL, SWD, STK = f('sabre_long', '1.12'), f('sabre_large', '1.7'), f('sabre_ep', '1.3')
    aged, CROSS = set(), []
    HT, SLOPES = f('sabre_demi_ep', '0.0125'), np.linspace(-0.3, 0.3, 61)    # la demi-épaisseur d'une lame à cette taille ; ses pentes

    def lim_at(zs, bone, zr, b):
        """Le plus loin derrière qu'une lame de pente b puisse passer en zr, sa face à 4 de l'os partout."""
        return float(np.min(bone - (HT + 0.004) - b * (zs - zr)))

    def crossing(blades):
        """Où les deux lames, courbes, se croisent vues de face, et ce qu'elles font de large et d'épais là : l'amarrage les serre."""
        cs = [np.concatenate([world_co(o) for o in ms]) for ms in blades]
        cs = [c_[c_[:, 2] > Z0 + 0.16] for c_ in cs]                           # les lames, au-dessus des gardes

        def mid(c_, z):
            s_ = c_[np.abs(c_[:, 2] - z) < 0.012]
            return (s_[:, 0].min() + s_[:, 0].max()) / 2 if len(s_) else np.nan
        cz = np.linspace(Z0 + 0.25, Z1 - 0.15, 160)
        c0s, c1s = np.array([mid(cs[0], z) for z in cz]), np.array([mid(cs[1], z) for z in cz]); ok_ = ~(np.isnan(c0s) | np.isnan(c1s))
        cz, c0s, c1s = cz[ok_], c0s[ok_], c1s[ok_]; dz_ = c0s - c1s; i_ = np.where(np.diff(np.sign(dz_)) != 0)[0]
        if len(i_):                                                           # elles se recouvrent sur un long losange : leurs axes s'y coupent
            j = i_[len(i_) // 2]; t_ = dz_[j] / (dz_[j] - dz_[j + 1])
            zc = float(cz[j] + t_ * (cz[j + 1] - cz[j])); xc = float((c0s[j] + c1s[j]) / 2 * (1 - t_) + (c0s[j + 1] + c1s[j + 1]) / 2 * t_)
        else:
            j = int(np.argmin(np.abs(dz_))); zc = float(cz[j]); xc = float(c0s[j] + c1s[j]) / 2
        near = np.concatenate([c_[np.abs(c_[:, 2] - zc) < f('amarre_h', '0.09') / 2 + 0.01] for c_ in cs])
        yc = float(near[:, 1].min() + near[:, 1].max()) / 2
        return xc, zc, yc, float(np.abs(near[:, 0] - xc).max()), float(np.abs(near[:, 1] - yc).max())
    for k_, side in enumerate((-1, 1)):
        pair, blades, paths, sbs = [], [], [], []
        for m_, (xa, xb) in enumerate(((XIN + MG, XOUT - MG), (XOUT - MG, XIN + MG))):
            a_ = Vector((side * xa, 0, Z0)); d_ = (Vector((side * xb, 0, Z1)) - a_).normalized()
            guard = a_ + d_ * 0.096 * SL                                      # le pommeau en bas, 96 sous la garde ; la pointe 839 au-dessus
            sm = [(q.z, jaw_front(q.x, q.z)) for q in (guard + d_ * t for t in np.linspace(0.0, 0.84 * SL, 15))]
            sm = np.array([q for q in sm if q[1] is not None] or [(guard.z, -0.30)])   # l'os devant lequel la lame passe
            paths.append((d_, guard, sm[:, 0], sm[:, 1]))
            sb_ = lib.load(lib.ph('wooden_handle_saber'), f'sabre_{"gd"[k_]}{m_}'); sbs.append(sb_)
            for o in sb_.meshes:
                for sl in o.material_slots:
                    if sl.material and sl.material.name not in aged:
                        aged.add(sl.material.name); darken(sl.material, A.get('sabre_teinte', '#9a958c'), f('sabre_terne', '0.10'))
            pair += sb_.meshes; blades.append(sb_.meshes)

        def pose(zr):
            """Les deux sabres à la même pente, l'un contre l'autre sur tout le losange où leurs lames se recouvrent, le second devant
            le premier ; la pente qui les garde au plus près de l'os sans y entrer. Droits et parallèles au mur, celui de devant
            flottait à 8 cm de l'autre et l'amarrage ne pouvait pas les serrer."""
            SEP = 2 * HT + 0.002
            best = None
            for b in SLOPES:
                Y1 = min(lim_at(paths[1][2], paths[1][3], zr, b), lim_at(paths[0][2], paths[0][3], zr, b) - SEP)
                gap = sum(float(np.mean(bn - (HT + 0.004) - (Y + b * (zs - zr)))) for (_, _, zs, bn), Y in zip(paths, (Y1 + SEP, Y1)))
                if best is None or gap < best[0]: best = (gap, b, Y1)
            _, b_, Y1 = best
            for m_, ((d_, guard, zs, bn), Y, sb_) in enumerate(zip(paths, (Y1 + SEP, Y1), sbs)):
                Zw = Vector((d_.x, b_ * d_.z, d_.z)).normalized(); Xw = (Vector((0, 1, 0)) - Zw * Zw.y).normalized(); Yw = Zw.cross(Xw)
                sb_.root.rotation_mode = 'QUATERNION'; sb_.root.rotation_quaternion = Matrix((Xw, Yw, Zw)).transposed().to_quaternion()
                sb_.root.scale = (STK, SWD, SL)                                  # épaisseur, largeur, longueur
                sb_.root.location = Vector((guard.x, Y + b_ * (guard.z - zr), guard.z))
                gp_ = bn - (HT + 0.004) - (Y + b_ * (zs - zr))
                print('SABRE', 'gd'[k_], m_, 'pente', round(b_, 3), 'jour à l\'os moyen', round(float(gp_.mean()), 3), 'au plus', round(float(gp_.max()), 3))
            bpy.context.view_layer.update()
        pose((Z0 + Z1) / 2)
        lo_, hi_ = vbox(pair)                                                 # la paire tenue dans les 40 cm de son côté
        blo, bhi = (XIN + 0.005, XOUT - 0.005) if side > 0 else (-XOUT + 0.005, -XIN - 0.005)
        dx = min(0.0, bhi - hi_.x); dx = (blo - lo_.x) if lo_.x + dx < blo else dx
        for q in {o.parent for o in pair if o.parent} or set(pair): q.location.x += dx
        bpy.context.view_layer.update()
        sabres += pair; CROSS.append((side,) + crossing(blades))
        print('CROISEMENT', 'gd'[k_], [round(v, 3) for v in CROSS[-1][1:]])
        print('SABRES', 'gd'[k_], 'x', round(vbox(pair)[0].x, 3), round(vbox(pair)[1].x, 3), 'y', round(vbox(pair)[0].y, 3), 'z', round(vbox(pair)[0].z, 3), round(vbox(pair)[1].z, 3))


def clean_import(m):
    """Une matière importée débranchée de ses pièges : ni émission, ni IOR de miroir."""
    for pb_ in (n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'):
        for lk in list(pb_.inputs['Emission Color'].links): m.node_tree.links.remove(lk)
        pb_.inputs['Emission Strength'].default_value = 0.0
        if pb_.inputs['IOR'].default_value > 3.0: pb_.inputs['IOR'].default_value = 1.5


def place(pc, target, R, size):
    """Pose une pièce importée : le centre de sa boîte en target, tournée par R, sa longueur d'origine (en X) à size."""
    lo_, hi_ = pc.bbox(); c0 = (lo_ + hi_) / 2
    pc.root.matrix_world = Matrix.Translation(target) @ R @ Matrix.Scale(size / (hi_.x - lo_.x), 4) @ Matrix.Translation(-c0)
    bpy.context.view_layer.update()


# ---------- la panoplie : un amarrage de chanvre serre chaque paire de sabres à leur croisement ; à droite ses deux bouts pendent, à
# gauche un pistolet à silex y pend par un bout noué à sa crosse, le canon vers le bas, appuyé contre les lames, au-dessus des gardes. Movsar (2026-10-29) :
# « pas assez de petits détails du thème pirate bien faits, nos 15 illustrations c'est pas que des têtes de mort » ; « Flintlock
# Colonial Pistol », inciprocal (Sketchfab), CC BY 4.0 ----------
lashings, pistols = [], []
PISTOL = os.path.join(lib.DL, 'sketchfab', '80c06fd527ba43e38ffa899ab2a7d00b', 'model.glb')
if f('amarrages', '1') > 0 and sabres:
    hemp = lib.matte(lib.pbr('chanvre_sabres', 'hessian_230', 0.05, tint=(0.40, 0.31, 0.20)), 0.9)
    H0, NT, RR = f('amarre_h', '0.09'), 5, 0.0085
    for side, xc, zc, yc, rx, ry in CROSS:
        g_ = 'gd'[(side + 1) // 2]; RX, RY = rx + RR + 0.002, ry + RR + 0.002; zb = zc - H0 / 2   # au ras des lames
        pts = [Vector((xc + RX * math.cos(2 * math.pi * NT * t), yc + RY * math.sin(2 * math.pi * NT * t), zb + H0 * t)) for t in np.linspace(0, 1, 240)]
        lashings.append(lib.rope(f'amarrage_{g_}', pts, RR, hemp, lay=3.0))
        if side > 0:
            for j, dxx in enumerate((-0.016, 0.018)):                         # ses deux bouts qui pendent devant les lames
                p0 = Vector((xc + dxx, yc - RY - 0.006, zb + 0.008))
                tail = [p0 + Vector((0.006 * math.sin(3.0 * t) * (2 * j - 1), -0.004 * t, -f('amarre_bout', '0.14') * (0.9 + 0.2 * j) * t)) for t in np.linspace(0, 1, 30)]
                lashings.append(lib.rope(f'amarrage_{g_}_bout{j}', tail, 0.008, hemp, lay=3.0, seed=j + 1))
        elif f('pistolet', '1') > 0 and os.path.exists(PISTOL):
            ps_ = lib.load(PISTOL, 'pistolet')
            for m in {sl.material for o in ps_.meshes for sl in o.material_slots if sl.material}:
                clean_import(m)                                                # sa photo de bois est orange vif : désaturée, foncée, un vieux noyer
                N, L = m.node_tree.nodes, m.node_tree.links; pb_ = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); lc = pb_.inputs['Base Color'].links
                if lc:
                    hs = node(N, 'ShaderNodeHueSaturation', in_Saturation=0.3, in_Value=0.75); L.new(lc[0].from_socket, hs.inputs['Color'])
                    L.new(mix(N, L, hs.outputs['Color'], hexc(A.get('pistolet_teinte', '#a07a5c')), 1.0, 'MULTIPLY'), pb_.inputs['Base Color'])
                else: pb_.inputs['Base Color'].default_value = hexc('#5a3e2b')
            pv = np.concatenate([world_co(o) for o in ps_.meshes]); zr = pv[:, 2].min() + 0.25 * np.ptp(pv[:, 2])
            muzzle_px = float(pv[pv[:, 2] < zr][:, 0].mean()) < float(pv[:, 0].mean())   # la crosse descend du côté -X : la bouche est en +X
            PL = f('pistolet_l', '0.28'); th_ = np.ptp(pv[:, 1]) * PL / np.ptp(pv[:, 0])
            yfront = yc - ry                                                  # devant la lame de devant
            place(ps_, Vector((xc, yfront - th_ / 2 - 0.004, zb - f('pistolet_corde', '0.02') - PL / 2)),
                  Matrix.Rotation(math.radians(90 if muzzle_px else -90), 4, 'Y'), PL)
            pc_ = np.concatenate([world_co(o) for o in ps_.meshes]); bt_ = pc_[pc_[:, 2] > pc_[:, 2].max() - 0.012].mean(0)   # le bout de la crosse
            cord = lib.rope('pistolet_corde', [Vector((xc, yc - 0.6 * RY, zb + 0.012)), Vector((bt_[0], (yc - 0.6 * RY + bt_[1]) / 2, (zb + bt_[2]) / 2)),
                                               Vector((bt_[0], bt_[1], bt_[2] - 0.008))], 0.006, hemp, lay=3.0, seed=5)
            pistols += ps_.meshes + [cord]
            plo, phi = vbox(ps_.meshes)
            print('PISTOLET', [round(v, 3) for v in plo], [round(v, 3) for v in phi], 'crosse', [round(float(v), 3) for v in bt_])

# ---------- deux étoiles de mer accrochées, sorties de la mer avec le reste : une sur la joue droite, sous l'œil, l'autre sur le
# tonneau de gauche ; « Starfish », Ian Christopher (Sketchfab), CC BY 4.0, teintée orange ----------
stars = []
STAR = os.path.join(lib.DL, 'sketchfab', '645b4a2217ef452581428e0510d7e607', 'model.glb')
if f('etoiles', '1') > 0 and os.path.exists(STAR):
    sp_ = lib.load(STAR, 'etoile_src')
    sx_ = [o.name for o in sp_.objs if o.type != 'MESH'] + [sp_.root.name]
    ssrc = E.weld(sp_.objs, 'etoile_mer')
    for n_ in sx_:
        if n_ in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n_])
    dmo = ssrc.modifiers.new('allege', 'DECIMATE'); dmo.ratio = f('allege_etoile', '0.05')
    me_s = bpy.data.meshes.new_from_object(ssrc.evaluated_get(bpy.context.evaluated_depsgraph_get())); ssrc.modifiers.clear(); ssrc.data = me_s
    cs0 = world_co(ssrc); d0 = np.ptp(cs0, axis=0); ax_ = int(np.argmin(d0))   # son épaisseur : l'axe le plus court
    if ax_ != 2: cs0 = cs0[:, [i for i in range(3) if i != ax_] + [ax_]]      # posée à plat, l'épaisseur en Z
    cs0 = cs0 - (cs0.min(0) + cs0.max(0)) / 2; cs0 = cs0 / max(np.ptp(cs0[:, 0]), np.ptp(cs0[:, 1])); cs0[:, 2] -= cs0[:, 2].min()
    set_co(ssrc, cs0)                                                         # 1 de large, son dessous en z = 0
    for m in ssrc.data.materials:
        if not m: continue
        clean_import(m)
        N, L = m.node_tree.nodes, m.node_tree.links; pb_ = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
        lc = pb_.inputs['Base Color'].links                                   # le relief de la photo gardé, son rouge sombre remplacé
        if lc:
            hs = node(N, 'ShaderNodeHueSaturation', in_Saturation=0.0, in_Value=1.6); L.new(lc[0].from_socket, hs.inputs['Color'])
            L.new(mix(N, L, hs.outputs['Color'], hexc(A.get('etoile_teinte', '#f08a4b')), 1.0, 'MULTIPLY'), pb_.inputs['Base Color'])
        else: pb_.inputs['Base Color'].default_value = hexc(A.get('etoile_teinte', '#f08a4b'))
    for pl_ in ssrc.data.polygons: pl_.use_smooth = True
    ssrc.hide_render = True; ssrc.hide_viewport = True
    print('ETOILE source', [round(float(v), 3) for v in d0], 'épaisseur sur', 'xyz'[ax_], 'faces', len(ssrc.data.polygons))

    def star_on(name, objs, x, z, size, spin):
        """Une étoile posée vue de face en (x, z), puis plaquée sommet par sommet sur la surface : ses bras épousent la joue ou
        le ventre du tonneau, un peu enfoncés, au lieu de décoller du bout comme une étoile plate."""
        bv_ = bvh_of(objs)
        hit, nor = bv_.ray_cast(Vector((x, -3.0, z)), Vector((0, 1, 0)), 5.0)[:2]
        if hit is None: print('ETOILE', name, 'rien à', x, z); return None
        nor = (nor if nor.y < 0 else -nor).normalized()
        o = ssrc.copy(); o.data = ssrc.data.copy(); lib.link(o); o.name = name; o.hide_render = False; o.hide_viewport = False
        o.matrix_world = Matrix.Translation(hit) @ Vector((0, 0, 1)).rotation_difference(nor).to_matrix().to_4x4() @ Matrix.Rotation(spin, 4, 'Z') @ Matrix.Scale(size, 4)
        bake(o); co_ = world_co(o); n_ = np.array(nor); h_ = (co_ - np.array(hit)) @ n_; moved = 0
        for i, (v, hv) in enumerate(zip(co_, h_)):
            foot = Vector(v - hv * n_)
            sh = bv_.ray_cast(foot + nor * 0.06, -nor, 0.2)[0]
            if sh is not None: co_[i] = np.array(sh) + n_ * (hv - 0.004); moved += 1
        set_co(o, co_)
        print('ETOILE', name, [round(v, 3) for v in hit], 'normale', [round(v, 2) for v in nor], 'plaquée', moved, '/', len(co_)); return o

    def flat_spot(objs, xs, zs, r):
        """Sur la zone, le point vu de face où la surface est la plus plate sur le rayon r et la plus tournée vers le hall."""
        bv_, best = bvh_of(objs), None
        for x in xs:
            for z in zs:
                h0, n0 = bv_.ray_cast(Vector((x, -3.0, z)), Vector((0, 1, 0)), 5.0)[:2]
                if h0 is None: continue
                n0 = (n0 if n0.y < 0 else -n0).normalized()
                dev = [abs((h - h0).dot(n0)) if h is not None else 1.0 for h in (bv_.ray_cast(Vector((x + dx, -3.0, z + dz)), Vector((0, 1, 0)), 5.0)[0]
                                                                         for dx, dz in ((r, 0), (-r, 0), (0, r), (0, -r)))]
                score = max(dev) + 0.05 * (1 + n0.y)
                if best is None or score < best[0]: best = (score, x, z)
        return (best[1], best[2]) if best else (xs[len(xs) // 2], zs[len(zs) // 2])
    sx1, sz1 = flat_spot([cr], np.linspace(0.62, 0.80, 7), np.linspace(2.46, 2.70, 7), 0.45 * f('etoile1', '0.22'))
    o = star_on('etoile_joue', [cr], sx1, sz1, f('etoile1', '0.22'), 0.4)
    if o: stars.append(o)
    if barrels:
        blo, bhi = vbox(barrels[0])
        o = star_on('etoile_tonneau', barrels[0], (blo.x + bhi.x) / 2 - 0.05, f('etoile2_z', '0.27'), f('etoile2', '0.11'), 1.1)
        if o: stars.append(o)


# ---------- sur le sticker seulement, derrière la mâchoire imprimée : la gorge qui s'enfonce dans le noir, une toile d'araignée
# dans chaque coin de la bouche, une araignée pendue à son fil sous le palais ----------
def throat():
    """Un entonnoir de vieil os qui se resserre vers le fond : vu de face, ses parois s'éteignent vers le centre."""
    n, m, p_ = 16, 72, f('gorge_carre', '3.2')
    vs, fs = [], []
    for k in range(n + 1):
        t = k / n; e = 1 - (1 - t) ** 2.2
        y = 0.03 + f('gorge_prof', '1.4') * t
        a, zc, b = 0.84 + (0.20 - 0.84) * e, 1.30 + (1.18 - 1.30) * e, 0.86 + (0.22 - 0.86) * e
        for j in range(m):
            th = 2 * math.pi * j / m; c_, s_ = math.cos(th), math.sin(th)
            r = (abs(c_) ** p_ + abs(s_) ** p_) ** (-1 / p_)
            vs.append((a * r * c_, y, zc + b * r * s_))
    for k in range(n):
        for j in range(m):
            i0, i1 = k * m + j, k * m + (j + 1) % m
            fs.append((i0, i1, i1 + m, i0 + m))
    me = bpy.data.meshes.new('gorge'); me.from_pydata(vs, [], fs); me.update()
    o = lib.link(bpy.data.objects.new('gorge', me))
    for p in me.polygons: p.use_smooth = True
    sub = o.modifiers.new('fin', 'SUBSURF'); sub.levels = sub.render_levels = 2
    er = bpy.data.textures.new('erosion_gorge', 'CLOUDS'); er.noise_scale = 0.18; er.noise_depth = 4; er.noise_type = 'HARD_NOISE'
    dm = o.modifiers.new('erosion', 'DISPLACE'); dm.texture = er; dm.texture_coords = 'GLOBAL'; dm.strength = 0.05; dm.mid_level = 0.5
    o.data.materials.append(surface_mat('gorge', 'rock_surface', A.get('gorge_teinte', '#b4a283'), 0.6, moss=None, lichen=None, sat=0.25,
                                        dirt='#120c07', streak='#3a2c1d', aod=0.25, rough=(0.5, 0.5), bump=0.6, grime='#8a7457',
                                        fade=(f('gorge_f0', '0.06'), f('gorge_f1', '0.80'))))
    add_zfade(o.data.materials[0], f('gorge_z0', '1.90'), DH + 0.07)
    return [o]


def corner_webs():
    """La toile d'angle du pack (la plus à gauche du rang du haut), son angle dans chaque coin haut de la bouche."""
    wb = lib.load(WEBS, 'toiles')
    wx = [o.name for o in wb.objs if o.type != 'MESH'] + [wb.root.name]
    ms_ = [bake(o) for o in wb.objs if o.type == 'MESH']
    for n_ in wx:
        if n_ in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n_])
    best = None
    for o in ms_:
        bm_ = bmesh.new(); bm_.from_mesh(o.data); co_ = world_co(o)
        for c in E.islands(bm_):
            ids = [v.index for v in c]; cc = co_[ids].mean(0)
            if cc[2] > 30 and (best is None or cc[0] < best[0]): best = (cc[0], o, set(ids))
        bm_.free()
    _, src_o, keep_ids = best
    for m in src_o.data.materials:                                          # une toile grise et poussiéreuse, à moitié transparente
        N, L = m.node_tree.nodes, m.node_tree.links; pb_ = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
        lc, la = pb_.inputs['Base Color'].links, pb_.inputs['Alpha'].links
        if lc: L.new(mix(N, L, lc[0].from_socket, hexc(A.get('toile_teinte', '#8e8a82')), 1.0, 'MULTIPLY'), pb_.inputs['Base Color'])
        if la:
            ma = node(N, 'ShaderNodeMath', operation='MULTIPLY'); L.new(la[0].from_socket, ma.inputs[0]); ma.inputs[1].default_value = f('toile_alpha', '0.6')
            L.new(ma.outputs[0], pb_.inputs['Alpha'])
        pb_.inputs['Emission Strength'].default_value = 0.0; pb_.inputs['Roughness'].default_value = 0.85
    bm_ = bmesh.new(); bm_.from_mesh(src_o.data)
    bmesh.ops.delete(bm_, geom=[v for v in bm_.verts if v.index not in keep_ids], context='VERTS'); bm_.to_mesh(src_o.data); bm_.free()
    for o in ms_:
        if o is not src_o: bpy.data.objects.remove(o)
    co_ = world_co(src_o); lo_, hi_ = co_.min(0), co_.max(0)
    co_ = (co_ - np.array([lo_[0], (lo_[1] + hi_[1]) / 2, hi_[2]])) * (f('toile', '0.50') / (hi_[0] - lo_[0]))   # l'angle à l'origine
    co_[:, 1] *= 0.15
    set_co(src_o, co_)
    webs = []
    for k_, side in enumerate((-1, 1)):
        o = src_o.copy(); o.data = src_o.data; lib.link(o); o.name = f'toile_{"gd"[k_]}'
        o.matrix_world = Matrix.Translation(Vector((side * (SKX + 0.004), f('toile_y', '-0.03'), f('toile_z', '2.38')))) @ Matrix.Diagonal((-side, 1, 1, 1))   # dans le coin de la bouche, sous la pommette
        webs.append(o)
    bpy.data.objects.remove(src_o)
    return webs


def hanging_spider():
    """L'araignée du modèle, vue de dos, pendue à son fil sous le palais, à côté du battement."""
    sp = lib.load(SPIDER, 'araignee')
    sx = [o.name for o in sp.objs if o.type != 'MESH'] + [sp.root.name]
    body = next(o for o in sp.objs if o.type == 'MESH' and o.name.startswith('Spider'))
    for o in [o for o in sp.objs if o.type == 'MESH' and o is not body]: bpy.data.objects.remove(o)
    bake(body)
    for n_ in sx:
        if n_ in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n_])
    co_ = world_co(body); c0 = (co_.min(0) + co_.max(0)) / 2
    co_ = (co_ - c0) * (f('araignee', '0.13') / max(np.ptp(co_[:, 0]), np.ptp(co_[:, 1])))
    co_ = co_ @ np.array(Matrix.Rotation(math.radians(90), 3, 'X')).T @ np.array(Matrix.Rotation(math.radians(f('araignee_rot', '0')), 3, 'Y')).T
    set_co(body, co_)
    for p in body.data.polygons: p.use_smooth = True
    for m in body.data.materials:                                           # une araignée de cave, brun sombre, ni jouet rose ni scarabée
        N, L = m.node_tree.nodes, m.node_tree.links; pb_ = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
        for nm in ('Base Color', 'Metallic', 'Roughness', 'Emission Color', 'Specular Tint'):   # sa texture d'émission la faisait luire
            for lk in list(pb_.inputs[nm].links): L.remove(lk)
        pb_.inputs['Emission Strength'].default_value = 0.0; pb_.inputs['Specular Tint'].default_value = (1, 1, 1, 1)
        pb_.inputs['IOR'].default_value = 1.5                                 # l'import la met à 1 000 : un miroir blanc
        pb_.inputs['Base Color'].default_value = hexc(A.get('araignee_teinte', '#2b2018'))
        pb_.inputs['Metallic'].default_value = 0.0; pb_.inputs['Roughness'].default_value = 0.38
    x0, y0, z0 = f('araignee_x', '0.44'), f('araignee_y', '-0.05'), f('araignee_z', '1.58')
    body.location = Vector((x0, y0, z0)); top = z0 + float(co_[:, 2].max())
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0008, depth=SKZ + 0.02 - top, vertices=8, location=(x0, y0, (SKZ + 0.02 + top) / 2))
    th = bpy.context.active_object; th.name = 'fil_araignee'; th.data.materials.append(lib.principled('fil', (0.75, 0.74, 0.72), 0.0, 0.45))
    return [body, th]


def add_fade(m, y0, y1):
    """La matière s'éteint vers le fond de la gorge, comme ses parois : rien n'y brille sans lumière."""
    N, L = m.node_tree.nodes, m.node_tree.links; pb_ = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    geo = N.new('ShaderNodeNewGeometry'); sp_ = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sp_.inputs[0])
    fd = node(N, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP', in_From_Min=y0, in_From_Max=y1, in_To_Min=1.0, in_To_Max=0.0)
    L.new(sp_.outputs['Y'], fd.inputs['Value'])
    lc = pb_.inputs['Base Color'].links
    src_ = lc[0].from_socket if lc else tuple(pb_.inputs['Base Color'].default_value)
    L.new(mix(N, L, hexc('#000000'), src_, fd.outputs['Result']), pb_.inputs['Base Color'])


def add_zfade(m, z0, z1, floor=0.05):
    """Le haut de la gorge s'éteint sous le palais : éclairé, son bord faisait une ligne droite sous les dents du haut."""
    N, L = m.node_tree.nodes, m.node_tree.links; pb_ = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    geo = N.new('ShaderNodeNewGeometry'); sp_ = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sp_.inputs[0])
    fd = node(N, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP', in_From_Min=z0, in_From_Max=z1, in_To_Min=1.0, in_To_Max=floor)
    L.new(sp_.outputs['Z'], fd.inputs['Value'])
    lc = pb_.inputs['Base Color'].links
    src_ = lc[0].from_socket if lc else tuple(pb_.inputs['Base Color'].default_value)
    L.new(mix(N, L, hexc('#000000'), src_, fd.outputs['Result']), pb_.inputs['Base Color'])


def gap_coin(gap):
    """L'easter egg : un doublon d'or coincé debout dans le trou de la dent tombée, sa face vers le hall. Movsar (2026-10-29), sur
    les pièces semées dans la gorge : « pas nécessaires, ou alors un petit easter egg »."""
    c_, lo_, hi_ = gap
    D = min(0.11, max(0.06, f('piece_dent', '0.6') * (hi_.x - lo_.x)))        # à la mesure du trou, entre ses deux voisines
    pk = lib.load(COINS, 'piece_dent')
    px = [o.name for o in pk.objs if o.type != 'MESH'] + [pk.root.name]
    ms_ = [o for o in pk.objs if o.type == 'MESH']; src = ms_[0]
    for o in ms_[1:]: bpy.data.objects.remove(o)
    bake(src)
    for n_ in px:
        if n_ in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n_])
    co_ = world_co(src); co_ = (co_ - co_.mean(0)) * (D / np.ptp(co_[:, 0])); set_co(src, co_)
    for m in src.data.materials:                                            # un vieil or chaud, pas un jaune de bouton
        N, L = m.node_tree.nodes, m.node_tree.links; pb_ = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
        lc = pb_.inputs['Base Color'].links
        if lc:
            hs = node(N, 'ShaderNodeHueSaturation', in_Saturation=0.55); L.new(lc[0].from_socket, hs.inputs['Color'])
            L.new(mix(N, L, hs.outputs['Color'], hexc(A.get('or_teinte', '#e8b25e')), 1.0, 'MULTIPLY'), pb_.inputs['Base Color'])
    src.name = 'piece_easter_egg'
    src.matrix_world = (Matrix.Translation(Vector((c_.x, c_.y, lo_.z + f('piece_dent_z', '0.5') * (hi_.z - lo_.z))))
                        @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Rotation(math.radians(f('piece_dent_rot', '16')), 4, 'Y'))
    print('EASTER EGG', 'trou', [round(v, 3) for v in lo_], [round(v, 3) for v in hi_], 'pièce', round(D, 3))
    return [src]


def corner_lair():
    """Les coins bas du sticker, sous le menton (« un noir moche sur les côtés », puis « l'or pour remplacer le noir c moche ») :
    le fond de la grotte. Une paroi de roche, la terre qui monte contre elle, deux crânes et deux fémurs du même os sale que le
    crâne ; tout s'éteint vers le fond, comme la gorge. La paroi reste sous
    la gorge : elle ne la traverse nulle part."""
    F0, F1 = f('gorge_f0', '0.06'), f('gorge_f1', '0.80')
    # la matière de la gorge, la grotte continue sous le menton ; sans ses coulures : sur une paroi plate, elles faisaient des planches
    rock = surface_mat('paroi_repaire', 'rock_surface', A.get('gorge_teinte', '#b4a283'), 0.6, moss=None, lichen=None, sat=0.25, dirt='#120c07',
                       streak='#ffffff', aod=0.25, rough=(0.5, 0.5), bump=0.6, grime='#8a7457', fade=(F0, F1))
    bone_s = bone_jp.copy(); bone_s.name = 'os_repaire'; add_fade(bone_s, F0, F1)   # sans mousse : sur un petit crâne elle faisait une calotte verte
    YW, HW, ZW, XH = f('paroi_y', '0.42'), f('terre_h', '0.26'), f('paroi_h', '0.66'), f('paroi_x_haut', '0.62')

    def ground(x, y):                                                         # la terre monte contre la paroi : vue de face, on la voit
        return 0.010 + HW * max(0.0, y / YW) ** 1.6 + 0.010 * math.sin(9 * x + 2 * y) * math.cos(7 * y)
    fh = float(fc[:, 1].max()) * f('femur_tas', '0.40')                       # la demi-épaisseur d'un fémur couché, à l'échelle du lit
    out_ = []
    for side in (-1, 1):
        g_ = 'gd'[(side + 1) // 2]; xa, xb = sorted((side * 0.42, side * 1.05))
        # sous la gorge elle s'arrête à ZW ; au-delà de XH, où la gorge ne passe plus, elle monte derrière les branches
        wall = T.heightfield(f'paroi_{g_}', xa, xb, -0.10, 1.60, 0.02,
                             lambda x, y: 0.05 * math.sin(6.3 * x + 1.7 * y) * math.cos(4.1 * y - 2.0 * x) + 0.03 * math.sin(13 * y + 5 * x),
                             keep=lambda x, y: abs(x) >= XH or y <= ZW, mat=rock)
        # debout, ses bosses vers la porte ; la pose écrite dans le maillage : la projection boîte de la texture lit la normale
        # de l'objet, un objet tourné l'étirait en traits verticaux
        wall.data.transform(Matrix.Translation(Vector((0, YW, 0))) @ Matrix.Rotation(math.radians(90), 4, 'X'))
        er_ = wall.modifiers.new('erosion', 'DISPLACE'); er_.texture = bpy.data.textures['erosion_gorge']; er_.texture_coords = 'GLOBAL'
        er_.strength = 0.05; er_.mid_level = 0.5                              # le même relief rongé que la gorge
        soil = T.heightfield(f'terre_{g_}', xa, xb, -0.05, YW + 0.04, 0.02, ground, mat=rock)
        out_ += [wall, soil]
        # un crâne devant, tourné vers le milieu ; un plus petit derrière, plus haut sur la terre, coupé par le bord du battant
        for k, (ax, ay, sz_, th) in enumerate(((0.74, 0.14, 0.95, -0.35), (0.91, 0.33, 0.80, -0.80))):
            sk = lib.link(bpy.data.objects.new(f'crane_repaire_{g_}{k}', SKULL_ME))
            sk.material_slots[0].link = 'OBJECT'; sk.material_slots[0].material = bone_s
            sk.matrix_world = Matrix.Translation(Vector((side * ax, ay, ground(side * ax, ay) - 0.012))) @ Matrix.Rotation(th * side, 4, 'Z') @ Matrix.Scale(sz_, 4)
            out_.append(sk)
        # deux fémurs couchés en travers : un devant le crâne, un derrière lui, dont on voit les bouts
        for k, (ax, ay, yaw) in enumerate(((0.62, 0.03, 0.20), (0.62, 0.31, -0.25))):
            fb = lib.link(bpy.data.objects.new(f'femur_repaire_{g_}{k}', clinches[0].data))
            fb.material_slots[0].link = 'OBJECT'; fb.material_slots[0].material = bone_s
            fb.matrix_world = (Matrix.Translation(Vector((side * ax, ay, ground(side * ax, ay) + fh - 0.006)))
                               @ Matrix.Rotation(side * (math.pi / 2 + yaw), 4, 'Z') @ Matrix.Rotation(math.radians(-90), 4, 'X')
                               @ Matrix.Scale(f('femur_tas', '0.40'), 4) @ Matrix.Translation(Vector((0, 0, -0.5))))
            out_.append(fb)
    return out_


tube = throat()
sticker_only = (tube + corner_webs() + hanging_spider() + (gap_coin(GAP_LOW) if GAP_LOW and f('easter_egg', '1') > 0 else [])
                + (corner_lair() if f('repaire', '1') > 0 else []))
for o in sticker_only: o.hide_render = True

piece = [cr, jw] + leaves + candles + stash + clinches + sign + patch + sabres + eyes + fires + lashings + pistols + stars
lo, hi = vbox(piece)
print('EMPRISE', [round(v * 1000) for v in (hi - lo)], [round(v * 1000) for v in (*lo, *hi)])


# ---------- le sticker des battants et de leur cadre : ce qui passe devant eux, vu de face (une caméra orthographique cadrée sur
# la baie et son cadre) : le bas de la mâchoire et ses dents, la gorge qui s'enfonce derrière, ses toiles et son araignée ; même
# lumière que le crâne. neon : le masque de son encre néon, au même cadrage ----------
def mouth_sticker(path, px, neon=False):
    shown = [o for o in bpy.data.objects if not o.hide_render]
    for o in shown:
        if o.type != 'LIGHT' or o in LIGHTS or neon: o.hide_render = True
    jp.hide_render = False
    for o in sticker_only: o.hide_render = False
    sc_ = bpy.context.scene; old_cam, old_res = sc_.camera, (sc_.render.resolution_x, sc_.render.resolution_y)
    camd = bpy.data.cameras.new('cam_sticker'); camd.type = 'ORTHO'; camd.sensor_fit = 'VERTICAL'; camd.ortho_scale = SKZ + 2 * BLEED
    cs_ = lib.link(bpy.data.objects.new('cam_sticker', camd)); cs_.location = Vector((0, -6.0, SKZ / 2)); cs_.rotation_euler = (math.radians(90), 0, 0)
    sc_.camera = cs_; sc_.render.resolution_x, sc_.render.resolution_y = int(round(px * 2 * (SKX + BLEED) / (SKZ + 2 * BLEED))), px
    wb = bg.inputs['Strength'].default_value; bg.inputs['Strength'].default_value = 0.0
    tr = sc_.render.film_transparent; sc_.render.film_transparent = False
    ns = sc_.cycles.samples; sc_.cycles.samples = int(A.get('samples_neon', '32') if neon else A.get('samples_sticker', str(ns)))   # le fichier d'impression : grand, débruité
    undo_ = neon_swap() if neon else None
    tmp_ = path[:-4] + '.part.png'; lib.render(tmp_); os.replace(tmp_, path)   # écrit à côté puis renommé : un rendu arrêté ne laisse pas de fichier coupé
    if undo_: undo_()
    sc_.cycles.samples = ns
    bg.inputs['Strength'].default_value = wb; sc_.render.film_transparent = tr
    sc_.camera = old_cam; sc_.render.resolution_x, sc_.render.resolution_y = old_res
    bpy.data.objects.remove(cs_); jp.hide_render = True
    for o in sticker_only: o.hide_render = True
    for o in shown: o.hide_render = False


# ---------- le masque de l'encre néon. Sous la lumière noire, un blanc ou un jaune imprimés restent éteints : seule une encre néon
# s'allume, posée en ton direct là où le masque le dit. Les dents du bas, les toiles et le fil de l'araignée en blanc, le reste en
# noir : chaque surface remplacée par une émission pure, sans aucune lumière ni courbe de film ----------
NEON_OBJ = ('toile_g', 'toile_d', 'fil_araignee')


def neon_swap():
    def emit(name, v):
        m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
        e_ = N.new('ShaderNodeEmission'); e_.inputs['Color'].default_value = (v, v, v, 1)
        L.new(e_.outputs['Emission'], N.new('ShaderNodeOutputMaterial').inputs['Surface']); return m
    off_, on_ = emit('neon_non', 0.0), emit('neon_oui', 1.0)

    def web(m):                                    # la toile garde sa transparence : ses fils s'allument, pas les vides entre eux
        w = m.copy(); pb_ = w.node_tree.nodes.get('Principled BSDF')
        for nm in ('Base Color', 'Emission Color'):
            for lk in list(pb_.inputs[nm].links): w.node_tree.links.remove(lk)
        pb_.inputs['Base Color'].default_value = (0, 0, 0, 1); pb_.inputs['Emission Color'].default_value = (1, 1, 1, 1)
        pb_.inputs['Emission Strength'].default_value = 1.0
        for lk in pb_.inputs['Alpha'].links:
            if lk.from_node.type == 'MATH': lk.from_node.inputs[1].default_value = 1.0   # le fil plein, pas à moitié transparent
        return w
    saved_, seen_ = [], set()
    for o in [jp] + sticker_only:                  # les deux toiles partagent leur maillage : chaque liste de matières une seule fois
        if not hasattr(o.data, 'materials') or o.data.as_pointer() in seen_: continue
        seen_.add(o.data.as_pointer()); ms_ = o.data.materials; saved_.append((ms_, list(ms_)))
        for i_, m_ in enumerate(list(ms_)):
            if o == jp: ms_[i_] = on_ if m_ == tooth else off_
            elif o.name.startswith('toile'): ms_[i_] = web(m_) if m_ else off_
            elif o.name in NEON_OBJ: ms_[i_] = on_
            else: ms_[i_] = off_
    sc_ = bpy.context.scene; vs_ = sc_.view_settings
    keep_ = (vs_.view_transform, vs_.look, vs_.exposure, vs_.gamma, sc_.render.dither_intensity, sc_.cycles.use_denoising)
    vs_.view_transform = 'Standard'; vs_.look = 'None'; vs_.exposure = 0.0; vs_.gamma = 1.0   # blanc = 1, noir = 0
    sc_.render.dither_intensity = 0.0; sc_.cycles.use_denoising = False                     # ni grain ajouté ni fils lissés

    def undo():
        for ms_, old_ in saved_:
            for i_, m_ in enumerate(old_): ms_[i_] = m_
        vs_.view_transform, vs_.look, vs_.exposure, vs_.gamma, sc_.render.dither_intensity, sc_.cycles.use_denoising = keep_
    return undo


def sticker_mat(path):
    m = bpy.data.materials.new('sticker'); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links; pb = N.get('Principled BSDF')
    geo = N.new('ShaderNodeNewGeometry'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sep.inputs[0])
    u = node(N, 'ShaderNodeMapRange', in_From_Min=-SKX - BLEED, in_From_Max=SKX + BLEED); L.new(sep.outputs['X'], u.inputs['Value'])
    v = node(N, 'ShaderNodeMapRange', in_From_Min=-BLEED, in_From_Max=SKZ + BLEED); L.new(sep.outputs['Z'], v.inputs['Value'])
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
# une pièce murale en relief : la lumière principale vient de haut et de côté, elle rase le relief au lieu de l'aplatir
studio_lights = [lib.area('key', (f('key_x', '3.2'), f('key_y', '-3.6'), f('key_z', '5.6')), c, f('key', '1700'), 1.2, (1.0, 0.93, 0.84)),
                 lib.area('rim', (-3.0, -3.0, 4.6), c, 600, 2.0, (0.88, 0.94, 1.0)),
                 lib.area('fill', (-5.2, -3.4, 2.0), c, 350, 3.5)]
for o in LIGHTS: o.data.energy *= f('glow_studio', '0.4')
lib.shadow_catcher(40)
dev = lib.cycles(W, H, SAMPLES)
STK = os.path.join(OUT, 'sticker.png')    # l'aperçu, refait à chaque rendu (900 px) : les vues le posent sur les battants
# le kit d'impression, dans son dossier : seul --sticker_seul l'écrit. Il vivait sur l'aperçu, et n'importe quel rendu le refaisait à
# 900 px, le visuel d'impression comme ses pièces, sans rien dire
KD = os.path.join(OUT, 'impression')
MST, NEO = os.path.join(KD, 'visuel.png'), os.path.join(KD, 'visuel-neon.png')
import subprocess


def px_h(p):                                                                     # la hauteur d'une image, en pixels
    return int(subprocess.run(['magick', 'identify', '-format', '%h', p], capture_output=True, text=True, check=True).stdout)


def crop_(ppm, x0, x1, z0, z1):                                                  # une boîte en mètres (repère de la baie) en géométrie ImageMagick
    return f'{round((x1 - x0) * ppm)}x{round((z1 - z0) * ppm)}+{round((x0 + SKX + BLEED) * ppm)}+{round((SKZ + BLEED - z1) * ppm)}'


fresh_ = False
if 'sticker_seul' in A:
    os.makedirs(KD, exist_ok=True)
    # un dpi entier : le JPEG n'en écrit pas d'autre, et un fichier qui dit 79 pour 78,51 sort 0,6 % trop petit à 100 %
    dpi_ = int(A.get('dpi', '80')); h_ = round(dpi_ / 0.0254 * (SKZ + 2 * BLEED)); w_ = round(h_ * 2 * (SKX + BLEED) / (SKZ + 2 * BLEED))
    if 'garder_visuel' not in A or not os.path.exists(MST): mouth_sticker(MST, h_)
    elif px_h(MST) != h_:
        print('VISUEL REMIS A', w_, 'x', h_, 'px pour', dpi_, 'dpi')
        subprocess.run(['magick', MST, '-filter', 'Lanczos', '-resize', f'{w_}x{h_}!', MST[:-4] + '.part.png'], check=True); os.replace(MST[:-4] + '.part.png', MST)
    mouth_sticker(NEO, h_, neon=True); fresh_ = True
    ppm_ = h_ / (SKZ + 2 * BLEED)                                               # pixels par mètre du visuel d'impression
    # une pièce par surface, chacune avec son fond perdu, à l'échelle 1 (sa résolution écrite dans le fichier), et son masque néon au
    # même cadrage ; pieces.json dit pour chacune ce qui se voit et ce qui se coupe ou se cache, la page d'impression le lit
    UND_ = f('sous_relief', '0.04')
    KIT = [('battant-gauche', (-DW / 2, 0.0, 0.0, DH), (-DW / 2 - 0.03, 0.03, -0.03, DH + 0.03), 'battant'),
           ('battant-droit', (0.0, DW / 2, 0.0, DH), (-0.03, DW / 2 + 0.03, -0.03, DH + 0.03), 'battant'),
           ('cadre-gauche', (-XIN, -DW / 2, 0.0, DH), (-XIN - UND_, -DW / 2 + 0.02, 0.0, DH + 0.01), 'cadre'),
           ('cadre-droit', (DW / 2, XIN, 0.0, DH), (DW / 2 - 0.02, XIN + UND_, 0.0, DH + 0.01), 'cadre'),
           ('haut', (-XIN, XIN, DH, SKZ), (-XIN - UND_, XIN + UND_, DH - 0.01, SKZ + 0.03), 'haut')]
    dens_ = ['-density', str(dpi_), '-units', 'PixelsPerInch']
    # le masque en couche de ton direct : noir = encre néon à 100 %, blanc = rien ; le bord adouci du rendu gardé, le voile sous 6 % retiré
    gray_ = ['-colorspace', 'Gray', '-level', '6%,70%', '-negate', '-depth', '8', '-compress', 'LZW']

    def cut_(box, stem_):                                                        # la pièce en couleur et son masque néon, au même cadrage
        g_ = ['-crop', crop_(ppm_, *box), '+repage'] if box else []
        subprocess.run(['magick', MST, *g_, '-alpha', 'off', '-quality', '95', *dens_, os.path.join(KD, stem_ + '.jpg')], check=True)
        subprocess.run(['magick', NEO, *g_, '-alpha', 'off', *gray_, *dens_, os.path.join(KD, stem_ + '_neon.tif')], check=True)
        return stem_ + '.jpg', stem_ + '_neon.tif'
    vm_ = [round(v * 1000) for v in (-SKX - BLEED, SKX + BLEED, -BLEED, SKZ + BLEED)]
    mj_, mn_ = cut_(None, f'16-entree_visuel-entier_{vm_[1] - vm_[0]}x{vm_[3] - vm_[2]}mm')
    man_ = []
    for name_, vis_, img_, kind_ in KIT:
        mm_ = [round(v * 1000) for v in img_]
        fj_, fn_ = cut_(img_, f'16-entree_{name_}_{mm_[1] - mm_[0]}x{mm_[3] - mm_[2]}mm')
        man_.append({'nom': name_, 'type': kind_, 'fichier': fj_, 'neon': fn_, 'visible_mm': [round(v * 1000) for v in vis_], 'image_mm': mm_})
    json.dump({'dpi': dpi_, 'visuel_mm': [round(-SKX * 1000), 0, round(SKX * 1000), round(SKZ * 1000)], 'fond_perdu_mm': round(BLEED * 1000),
               'sous_relief_mm': round(UND_ * 1000), 'maitre': mj_, 'maitre_neon': mn_, 'pieces': man_},
              open(os.path.join(KD, 'pieces.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('KIT', dpi_, 'dpi', [(m_['nom'], m_['image_mm']) for m_ in man_])
elif not (('nuit_seule' in A or A.get('lines-only') or 'measure' in A) and os.path.exists(STK)):
    mouth_sticker(STK, int(A.get('sticker_px', '900'))); fresh_ = True
if os.path.exists(MST) and os.path.getmtime(os.path.join(lib.ROOT, 'tools', 'blender', 'scenes', 'entree.py')) > os.path.getmtime(MST):
    print("KIT D'IMPRESSION PLUS VIEUX QUE LA SCENE : le refaire (--sticker_seul) si le décor de la bouche a changé")
if fresh_:
    # pour la vue de face du plan : le sticker jusqu'au haut de la baie, éclairci pour que les traits restent lisibles par-dessus ; tiré
    # du visuel d'impression quand il existe : c'est lui qui part chez l'imprimeur
    src_ = MST if os.path.exists(MST) else STK
    subprocess.run(['magick', src_, '-crop', crop_(px_h(src_) / (SKZ + 2 * BLEED), -SKX, SKX, 0.0, DH), '+repage', '-resize', 'x1100',
                    '-fill', 'white', '-colorize', '22%', '-quality', '86', '-strip', os.path.join(OUT, 'sticker-plan.jpg')], check=True)
sm = sticker_mat(STK if os.path.exists(STK) else MST)
for o in leaves: o.data.materials.clear(); o.data.materials.append(sm)
# le cadre : le même sticker continue à plat sur le mur et le dormant de la porte, 7 cm de chaque côté, 6 au-dessus, et sur la
# traverse du dormant au-dessus des battants ; un battant ouvert passe dessus, rien n'y est en relief. Peint en noir, il faisait
# un cadre de porte autour de la bouche et coupait la mâchoire en deux : imprimée, elle traverse la bande et rejoint son relief.
# Movsar (2026-10-29) : « pourquoi les contours des portes sont aussi moches, ça casse le truc »
cadre = [lib.box('sticker_cadre_g', (-SKX, -0.0009, 0.0), (-DW / 2, -0.0006, SKZ), sm),
         lib.box('sticker_cadre_d', (DW / 2, -0.0009, 0.0), (SKX, -0.0006, SKZ), sm),
         lib.box('sticker_cadre_haut', (-DW / 2, -0.0009, DH - 0.0115), (DW / 2, -0.0006, SKZ), sm)]
mouth_paint += cadre
for o in mouth_paint[:3]: o.data.materials.clear(); o.data.materials.append(sm)   # l'embrasure : le sticker s'y retourne
# sous le bord de la mâchoire en relief, le sticker continue de 4 cm, sa limite basse sous celle du relief : vu de biais, le relief
# se décale sur le mur et laissait voir un filet de mur blanc entre lui et le sticker
UNDER = f('sous_relief', '0.04')
oe_ = jw.evaluated_get(bpy.context.evaluated_depsgraph_get()); me_ = oe_.to_mesh()
jc_ = np.empty(len(me_.vertices) * 3); me_.vertices.foreach_get('co', jc_); oe_.to_mesh_clear()
jc_ = jc_.reshape(-1, 3) @ np.array(jw.matrix_world)[:3, :3].T + np.array(jw.matrix_world)[:3, 3]
for side in (-1, 1):
    xs_ = np.linspace(XIN, XIN + UNDER, 9)
    near_ = [(side * jc_[:, 0] > x_ - 0.004) & (side * jc_[:, 0] < x_ + 0.03) for x_ in xs_]   # le relief à cette abscisse ou juste au-delà
    zb_ = [float(jc_[m_, 2].min()) + 0.01 if m_.any() else SKZ for m_ in near_]
    vs_ = [(side * x_, -0.0008, min(z_, SKZ)) for x_, z_ in zip(xs_, zb_)] + [(side * x_, -0.0008, SKZ) for x_ in xs_]
    me2 = bpy.data.meshes.new(f'sticker_sous_relief_{"gd"[(side + 1) // 2]}')
    me2.from_pydata(vs_, [], [(i, i + 1, len(xs_) + i + 1, len(xs_) + i) for i in range(len(xs_) - 1)]); me2.update()
    o2 = lib.link(bpy.data.objects.new(me2.name, me2)); o2.data.materials.append(sm); mouth_paint.append(o2)
    print('SOUS LE RELIEF', 'gd'[(side + 1) // 2], 'bas du relief de', [round(z_, 3) for z_ in zb_[::4]])
cam = lib.camera(f('lens', '45'))

# ---------- contrôles : tout sous 3,60, dans les 40 cm de chaque côté, rien dans la bande des battants sous 2,10 ----------
dgr = bpy.context.evaluated_depsgraph_get()


def eval_co(o):
    oe = o.evaluated_get(dgr); me_ = oe.to_mesh(); c_ = np.empty(len(me_.vertices) * 3); me_.vertices.foreach_get('co', c_); oe.to_mesh_clear()
    M = np.array(o.matrix_world); return c_.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]


decor = [o for o in [cr, jw] + candles + stash + sign + patch + sabres + eyes + fires + lashings + pistols + stars if o.type == 'MESH']
allc = np.concatenate([eval_co(o) for o in decor])
TOP, PROF = float(allc[:, 2].max()), float(-allc[:, 1].min())
low = allc[allc[:, 2] < DH - 0.002]
bad_band, bad_out = int((np.abs(low[:, 0]) < XIN - 0.0015).sum()), int((np.abs(allc[:, 0]) > XOUT + 0.0015).sum())
skc, jwe = eval_co(cr), eval_co(jw)
print('HAUT', round(TOP * 1000), 'pour', round(TOPMAX * 1000), 'TROP HAUT' if TOP > TOPMAX + 0.0005 else 'ok')
print('BANDE DES BATTANTS', bad_band, 'sommets | HORS DES 40 cm', bad_out, 'sommets | PROFONDEUR', round(PROF * 1000),
      '| crâne', round(-skc[:, 1].min() * 1000), '| mâchoire', round(-jwe[:, 1].min() * 1000), '| sol', round(float(allc[:, 2].min()) * 1000))
for o in decor:                                                                # qui sort de l'enveloppe, pièce par pièce
    c_ = eval_co(o); lo_ = c_[c_[:, 2] < DH - 0.002]
    nb, no = int((np.abs(lo_[:, 0]) < XIN - 0.0015).sum()), int((np.abs(c_[:, 0]) > XOUT + 0.0015).sum())
    if nb or no: print('  HORS', o.name, 'bande', nb, 'dehors', no, 'x', round(float(np.abs(c_[:, 0]).max()), 3), 'z bas', round(float(c_[:, 2].min()), 3))
if 'measure' in A or 'sticker_seul' in A: sys.exit(0)

if not A.get('lines-only') and 'nuit_seule' not in A:
    # vus à hauteur d'yeux d'un visiteur (1,55 m environ) : le crâne le domine, comme dans le hall
    for tag, az, el in (('hero', f('az', '-24'), f('el', '-2')), ('face', 0, f('el_face', '0'))):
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
    sc_ = bpy.context.scene
    sc_.render.film_transparent = False
    sc_.render.resolution_x, sc_.render.resolution_y = [int(v) for v in A.get('size_nuit', '1500x2000').split('x')]
    sc_.render.dither_intensity = f('dither', '3.0'); sc_.cycles.samples = int(A.get('samples_nuit', str(SAMPLES)))   # les dégradés sombres du mur sans paliers
    cam.data.lens = f('lens_nuit', '32')
    cam.location = Vector((f('cx', '-1.1'), f('cy', '-4.2'), f('cz', '1.55'))); lib.look_at(cam, Vector((0, -0.2, f('tz', '1.85'))))   # 1.85 : à 2.05 le coffre de gauche sortait par le bas
    cam.data.shift_x = cam.data.shift_y = 0
    lib.render(os.path.join(OUT, 'ambiance.png'))

# ---------- les vues au trait : le crâne, la mâchoire et le garni au contour seul, allégés ----------
if not A.get('nolines'):
    def box_mm(c): return [round(v * 1000, 1) for v in (*c.min(0), *c.max(0))]
    side = {k: allc[(allc[:, 2] < DH) & (sg * allc[:, 0] > XIN - 0.002)] for k, sg in (('g', -1), ('d', 1))}
    teeth_c = skc[(skc[:, 2] < DH + f('dents_h', '0.30')) & (np.abs(skc[:, 0]) < 0.95)]
    marks = lib.marks_mm(crane=[cr], machoire=[jw], battants=leaves, battant_g=leaves[0], battant_d=leaves[1], coffre=chests[-1] if chests else leaves[:1], tonneau=barrels[-1] if barrels else leaves[:1], lanterne=lanterns or leaves[:1],
                         pistolet=pistols or leaves[:1], etoile=stars[:1] or leaves[:1], pistolet_l=f('pistolet_l', '0.28'), lanterne_h=f('lanterne_h', '0.26'),
                         **({'coffre_l': CH_DIM.x, 'coffre_p': CH_DIM.y, 'coffre_h': CH_DIM.z, 'tonneau_diam': min(BR_DIM.x, BR_DIM.y), 'tonneau_h': BR_DIM.z} if chests else {}),
                         **({'tonneau2_diam': min(BR2_DIM.x, BR2_DIM.y), 'tonneau2_h': BR2_DIM.z, 'caisse_long': CR_DIM.y, 'caisse_larg': CR_DIM.x,
                             'caisse_h': CR_DIM.z, 'boulet_diam': BALL_D} if crates else {}),
                         clinche_g=clinches[:3], clinche_d=clinches[3:], enseigne=sign[:1] or leaves[:1], cache_oeil=patch or leaves[:1], sabres_d=sabres[len(sabres) // 2:] or leaves[:1], brasero_d=fires[len(fires) // 2:] or leaves[:1], lettres=float(np.ptp(world_co(sign[1])[:, 2])) if sign else 0.0, clinche_saillie=CL_OUT, clinche_long=FL, clinche_bas=FZ, clinche_ouverte=CL_OPEN,
                         prof_cote=float(-np.concatenate([side['g'], side['d']])[:, 1].min()),
                         enseigne_l=f('enseigne_l', '1.60'), enseigne_h=f('enseigne_h', '0.30'), enseigne_ep=f('enseigne_ep', '0.045'),
                         sabre_l=0.935 * f('sabre_long', '1.12'),                # le sabre du modèle fait 935 de long
                         oeil_diam=2 * f('oeil_r', '145') / 1000, brasero_diam=2 * 0.115 * f('brasero_k', '1.25'),
                         baie=DW, cote=SIDE, degagement=CLR, bande_haut=TOPB, plafond=TOPMAX, haut=TOP, profondeur=PROF,
                         prof_crane=float(-skc[:, 1].min()), prof_machoire=float(-jwe[:, 1].min()))
    # le nombre de bougies est un compte : marks_mm lit tout nombre comme des mètres et l'aurait multiplié par 1000
    marks.update(crane=box_mm(skc), machoire=box_mm(jwe), dents=box_mm(teeth_c), cote_g=box_mm(side['g']), cote_d=box_mm(side['d']),
                 bougies=len(candles) // 2, braseros=len(FIRE_AT), yeux=len(eyes), coffres=len(chests), tonneaux=len(barrels), caisses=len(crates), boulets=len(balls))
    for k_, (oc_, yb_) in enumerate(ORB):
        marks[f'oeil_{"gd"[k_]}'] = [round(v * 1000, 1) for v in (oc_[0] - 0.25, oc_[1], oc_[2] - 0.2, oc_[0] + 0.25, oc_[1], oc_[2] + 0.2)]
    for o in LIGHTS + night: o.hide_render = True
    # Freestyle garde en mémoire chaque arête vue : le crâne et le garni allégés
    E.decimated([cr, jw], f('allege_crane', '0.25')); E.decimated([o for o in stash + pistols + stars if o.type == 'MESH'], 0.3)
    E.decimated([o for o in candles if o.type == 'MESH'], f('allege_bougies', '0.04')); E.decimated(clinches[0:1] + clinches[3:4], 0.4)
    lib.line_views(OUT, piece, views=tuple(A.get('views', 'front,left,top').split(',')), marks=marks, hide=wall + night + mouth_paint + sticker_only,
                   outline_only=[cr, jw] + stash + candles + clinches + patch + sabres + eyes + fires + lashings + pistols + stars)
    mf = os.path.join(OUT, 'meta.json')                                            # la boîte de la pièce reprise à ses sommets
    with open(mf) as fh: meta = json.load(fh)
    allp = np.concatenate([allc] + [eval_co(o) for o in leaves])
    meta['bbox_mm'] = [round(v * 1000, 1) for v in (*allp.min(0), *allp.max(0))]
    with open(mf, 'w') as fh: json.dump(meta, fh, indent=1)
print('OK', OUT)
