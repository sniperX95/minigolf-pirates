# Pièce 16, la porte d'entrée du minigolf. La charpente, ce sont les poteaux du portique du ponton Poly Haven (« Modular
# Wooden Pier », CC0) épaissis en bois de porte, la recette des portes de parc (Exotic World à Walibi) : du vrai bois tenu
# par des cordages. Tout le décor de l'entrée tient sous 2,10, la hauteur de l'entrée du minigolf (Fun Galaxy, 3,50 sous
# plafond dans la salle ; Movsar, 2026-10-27 : « hauteur max pour l'entrée, donc la porte et tout, le décor, max 2 m 10 ») :
# rien ne passe au-dessus du passage, une traverse n'y laisserait que 1,6 m. Le poteau gauche porte en potence un espar
# ligaturé, une jambe de force derrière ; dessous pend l'enseigne de trois planches encadrée d'un cordage, le nom en lettres
# sculptées dorées (police Pirata One, OFL), une lanterne au bout de l'espar ; un tricorne est resté de travers sur le haut
# du poteau. Le poteau droit porte la tête de mort (« Human skull FREE », Roxyjungle, Sketchfab, CC BY) coiffée d'un
# tricorne (« Tricorn hat lowpoly », Aartee, CC BY), deux sabres croisés derrière elle (Poly Haven, CC0) ligaturés au dos
# du poteau, une lanterne à un crochet et, devant, un filet de pêche et ses flotteurs de verre (simulé en tissu). Les pieds
# des poteaux sortent de deux socles garnis de petites choses (Movsar : « un peu d'eau qui sort, des petits bateaux, des
# petits tentacules », « plus de choses, genre chapeau pirate », les tentacules en tubes « font cheap », puis encore « plus
# de choses »). À gauche une lagune en résine transparente, deux navires miniatures (Poly Haven, CC0), des tentacules
# sculptés (« Octopus Tentacle », Daniel Gryningstjerna, CC BY, teints comme dans tentacules.py) qui sortent de l'eau, un
# gros bras qui monte en s'enroulant sur le poteau, des doublons au fond, un crabe (« King Crab », Auckland Museum, CC BY)
# sur la plage, un tricorne accroché au petit panneau « GARE AU KRAKEN ». À droite un tonneau couché qui se vide, un gros
# bras en jaillit ; le coffret ouvert plein de doublons, un collier de perles et des pierres qui en débordent, un pistolet
# à silex (inciprocal, CC BY), une bouteille de rhum (« BottleA », Botond Bencsik, CC BY) et un compas (Poly Haven). Les
# étoiles de mer sont un scan (« Cushion Sea Star », RISD Nature Lab, CC BY), posées sur le sable, plaquées sur le poteau
# gauche ou prises dans le filet. Le passage reste libre et plat entre les socles. Le code ne fait que l'enseigne, la
# potence, les cordages, le filet, le sable et l'eau. Les versions d'avant (une traverse, le panneau dessous puis devant,
# la couronne dessus) montaient à 3,62 puis à 2,99.
#   blender -b -Y --factory-startup -P tools/blender/scenes/porte.py -- [--out dir] [--size 2000x1500] [--samples 256]
#       [--nolines] [--lines-only] [--measure] [--close] [--bases] [--text "LIGNE 1|LIGNE 2|LIGNE 3"] [--noflip]
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, Quaternion, noise
import lib, lib_epaves as E, treasure as T

A = lib.args()
OUT = os.path.abspath(A.get('out', os.path.join(lib.ROOT, 'out', 'blender', 'porte')))
os.makedirs(OUT, exist_ok=True)
W, H = [int(v) for v in A.get('size', '2000x1500').split('x')]
SAMPLES = int(A.get('samples', '256'))
f = lambda k, d: float(A.get(k, d))
SF = os.path.join(lib.DL, 'sketchfab')
FONT = os.path.join(lib.DL, 'fonts', 'pirataone', 'PirataOne-Regular.ttf')                      # Pirata One, OFL
SKULL = os.path.join(SF, '7081b32caeda47b5a0ef4d039f244b6e', 'model.glb')      # Human skull FREE, Roxyjungle, CC BY 4.0
ARM = os.path.join(SF, '3227ddffbf3c4ade8825df70ccc17f2e', 'model.glb')        # Octopus Tentacle, Daniel Gryningstjerna, CC BY 4.0
HAT = os.path.join(SF, 'ac0ecde570ba49c9adecd0b6820a84c0', 'model.glb')        # Tricorn hat lowpoly, Aartee, CC BY 4.0
CRAB = os.path.join(SF, 'ba482cf822e84d11950924b79ea8ed5b', 'model.glb')       # King Crab, Auckland Museum, CC BY 4.0
STAR = os.path.join(SF, 'dbcc468ad62949529bd8031b06434765', 'model.glb')       # Cushion Sea Star, RISD Nature Lab, CC BY 4.0
PISTOL = os.path.join(SF, '80c06fd527ba43e38ffa899ab2a7d00b', 'model.glb')     # Flintlock Colonial Pistol, inciprocal, CC BY 4.0
BOTTLE = os.path.join(SF, '1878341a4ac34cb49896188da4169c95', 'model.glb')     # BottleA, Botond Bencsik, CC BY 4.0
COINS = [os.path.join(lib.DL, 'commons', 'coins', p) for p in ('Spain_1687_8_Escudo.jpg', 'Portugal_1729_8_Escudos.jpg')]   # Smithsonian, domaine public
FONT2 = A.get('font2', 'C:/Windows/Fonts/georgiab.ttf')     # la petite ligne en romain : en gothique, « MINI » n'est qu'une rangée de jambages
SW, SH, ST = f('sw', '0.86'), f('sh', '0.54'), f('st', '0.04')   # l'enseigne, pendue sous la potence du poteau gauche
LINES = A.get('text', 'LE REPAIRE|DES PIRATES|MINI-GOLF').split('|')
lib.reset()


def bake(o):
    """Transformation monde cuite dans le maillage : objet sans parent, à l'identité."""
    M = o.matrix_world.copy(); o.parent = None
    o.data.transform(M); o.matrix_world = Matrix.Identity(4)
    return o


def loose_parts(o):
    """Un objet par morceau séparé du maillage (le portique du ponton arrive en un seul maillage de 23 morceaux)."""
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='LOOSE')
    bpy.ops.object.mode_set(mode='OBJECT')
    return [x for x in bpy.context.selected_objects if x.type == 'MESH']


def size(o):
    lo, hi = lib.bbox([o]); return lo, hi, hi - lo


def scale_about(o, c, k):
    """Échelle (kx, ky, kz) d'un maillage autour du point c."""
    c = Vector(c); o.data.transform(Matrix.Translation(c) @ Matrix.Diagonal((*k, 1)) @ Matrix.Translation(-c))


def mirror_x(o):
    """Miroir gauche-droite d'un maillage, faces retournées pour garder les normales vers l'extérieur."""
    o.data.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free()


def wrap(objs, c, axis, r, mat, turns=3, name='ligature'):
    """Cordage enroulé autour d'une pièce de bois : une hélice d'axe axis passant par c, chaque point posé sur la surface
    trouvée par un rayon lancé vers l'axe. Les bois ne sont pas des cylindres parfaits : une ellipse flotterait."""
    axis = Vector(axis).normalized(); u = axis.orthogonal().normalized(); v = axis.cross(u)
    pts, n, pitch = [], 36, 2.2 * r
    for i in range(n * turns + 1):
        t = 2 * math.pi * i / n
        d = u * math.cos(t) + v * math.sin(t)
        p0 = Vector(c) + axis * (pitch * (i / n - turns / 2))
        h = E.ray_hit(objs, p0 + d * 0.6, -d)
        pts.append((h if h is not None else p0 + d * 0.15) + d * (r * 0.9))
    return lib.rope(name, pts, r, mat)


def nails(name, x, y, zs, mat, r=0.009):
    """Têtes de clous sur une ferrure ou une planche, côté face (-Y)."""
    return [lib.cyl(f'{name}_{i}', (x, y, z), (x, y - 0.005, z), r, mat, verts=16, bevel_mm=1.5) for i, z in enumerate(zs)]


def srgb(h):
    """Couleur hexadécimale sRGB vers le linéaire de Blender."""
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def mesh_obj(name, verts, faces, mat):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    o = lib.link(bpy.data.objects.new(name, me)); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    return o


def desaturate(mat, sat, val=1.0):
    """Désature la texture d'un matériau, entre la texture et le BSDF : le crâne scanné sort jaune ocre."""
    nt = mat.node_tree; p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); bc = p.inputs['Base Color']
    if not bc.is_linked: return mat
    src = bc.links[0].from_socket
    hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = sat; hs.inputs['Value'].default_value = val
    nt.links.new(src, hs.inputs['Color']); nt.links.new(hs.outputs['Color'], bc)
    return mat


def recolor(mat, dark, light, lo=0.08, hi=0.6):
    """Recolore la texture d'un scan par sa luminance, du sombre au clair : l'étoile de mer du musée est séchée, beige ;
    le relief et les taches restent, la couleur devient celle de la peinture."""
    nt = mat.node_tree; N, Lk = nt.nodes, nt.links
    p = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); bc = p.inputs['Base Color']
    bw = N.new('ShaderNodeRGBToBW'); Lk.new(bc.links[0].from_socket, bw.inputs['Color'])
    ramp = N.new('ShaderNodeValToRGB'); el = ramp.color_ramp.elements
    el[0].position, el[0].color = lo, (*dark, 1); el[1].position, el[1].color = hi, (*light, 1)
    Lk.new(bw.outputs['Val'], ramp.inputs['Fac']); Lk.new(ramp.outputs['Color'], bc)
    return mat


def curl(base, e1, e2, L, th0, k0, k1, pw=4, ds=0.006):
    """Chemin d'un bout de tentacule qui s'enroule : la courbure croît vers le bout (spirale d'Euler), dans le plan (e1, e2),
    départ à th0 degrés de e1 vers e2. Rend les points et, à chacun, le côté intérieur de l'enroulement (les ventouses)."""
    th = math.radians(th0); q = Vector(base); pts, inn = [], []
    for i in range(int(L / ds) + 1):
        s = i * ds
        pts.append(q.copy()); inn.append(-e1 * math.sin(th) + e2 * math.cos(th))
        q += (e1 * math.cos(th) + e2 * math.sin(th)) * ds
        th += (k0 + (k1 - k0) * (s / L) ** pw) * ds
    return pts, inn


ARM_SRC = {}


def arm_source():
    """Le tentacule sculpté, chargé une fois : droit selon Z, ventouses vers -Y, la peau violette de tentacules.py. Garde, par
    tranche de hauteur, le centre de la section, sa largeur et sa saillie côté ventouses : de quoi le plier et le poser."""
    if ARM_SRC: return ARM_SRC
    m = lib.load(ARM, 'tentacule_source')
    o = E.weld(m.objs, 'tentacule_source')
    if m.root.name in bpy.data.objects: bpy.data.objects.remove(m.root)
    E.unify_materials(o)
    skin = o.data.materials[0]
    E.tint_skin(skin, hue=f('hue', '0.36'), sat=f('sat', '0.62'), val=f('val', '0.52'), rough_add=0.22, sss=0.15)
    E.skin_bump(skin, scale=140.0, strength=0.3)
    next(n for n in skin.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value = 0.35
    co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    z0, z1, nb = co[:, 2].min(), co[:, 2].max(), 80
    ed = np.linspace(z0, z1, nb + 1); cx, cy, wd, sk = [], [], [], []
    for i in range(nb):
        q = co[(co[:, 2] >= ed[i]) & (co[:, 2] <= ed[i + 1])]
        cx.append((q[:, 0].min() + q[:, 0].max()) / 2); cy.append((q[:, 1].min() + q[:, 1].max()) / 2)
        wd.append(max(np.ptp(q[:, 0]), np.ptp(q[:, 1]))); sk.append(cy[-1] - q[:, 1].min())
    o.hide_render = True
    ARM_SRC.update(obj=o, co=co, z0=z0, z1=z1, zc=(ed[:-1] + ed[1:]) / 2, cx=np.array(cx), cy=np.array(cy), wd=np.array(wd), sk=np.array(sk))
    print('TENTACULE SOURCE longueur', round(z1 - z0, 3), 'largeur base', round(wd[2], 3), 'milieu', round(wd[nb // 2], 3), 'bout', round(wd[-3], 3))
    return ARM_SRC


def arm_profile(s_rel, r0, key='sk'):
    """Saillie côté ventouses (sk) ou largeur (wd) du tentacule posé pour un rayon r0 à la base, à la part s_rel de sa longueur."""
    S0 = arm_source(); ks = 2 * r0 / S0['wd'][2]
    return float(np.interp(S0['z0'] + np.clip(s_rel, 0, 1) * (S0['z1'] - S0['z0']), S0['zc'], S0[key])) * ks


def bend(name, pts, inn, r0):
    """Le tentacule sculpté plié le long d'un chemin : base au premier point, bout au dernier, ventouses du côté inn (un
    vecteur par point). La section est mise à l'échelle pour un rayon r0 à la base, la longueur suit le chemin ; l'étirement
    imprimé est la longueur rapportée à la largeur, 1 comme la source : au-delà de 1,2 les ventouses s'ovalisent."""
    S0 = arm_source(); co = S0['co']
    P = np.array([tuple(p) for p in pts])
    S = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); L = S[-1]
    Tg = np.gradient(P, axis=0); Tg /= np.linalg.norm(Tg, axis=1)[:, None]
    K = np.array([tuple(k) for k in inn]); K -= Tg * (K * Tg).sum(1)[:, None]; K /= np.linalg.norm(K, axis=1)[:, None]
    J = np.cross(Tg, K)
    ks = 2 * r0 / S0['wd'][2]
    s = (co[:, 2] - S0['z0']) / (S0['z1'] - S0['z0']) * L
    ax = co[:, 0] - np.interp(co[:, 2], S0['zc'], S0['cx']); ay = co[:, 1] - np.interp(co[:, 2], S0['zc'], S0['cy'])
    at_s = lambda V: np.stack([np.interp(s, S, V[:, k]) for k in range(3)], 1)
    Pi, Ji, Ki = at_s(P), at_s(J), at_s(K)
    Ji /= np.linalg.norm(Ji, axis=1)[:, None]; Ki /= np.linalg.norm(Ki, axis=1)[:, None]
    new = Pi + Ji * (ax * ks)[:, None] + Ki * (-ay * ks)[:, None]          # -Y de la source (les ventouses) vers inn
    me = S0['obj'].data.copy(); me.name = name; me.vertices.foreach_set('co', new.ravel()); me.update()
    o = lib.link(bpy.data.objects.new(name, me))
    print('TENTACULE', name, 'longueur', round(L * 1000), 'Ø base', round(2 * r0 * 1000), 'étirement', round((L / (S0['z1'] - S0['z0'])) / ks, 2))
    return o


def smooth_dirs(V, n):
    """Moyenne glissante de directions sur 2n + 1 points : le côté des ventouses tourne sans à-coup au raccord."""
    return [sum(V[max(0, i - n):i + n + 1], Vector()).normalized() for i in range(len(V))]


def turn_grain(mat):
    """Sur une face avant, le veinage de la texture de planches monte selon Z ; tourné d'un quart de tour, il court selon X."""
    mp = next(n for n in mat.node_tree.nodes if n.type == 'MAPPING')
    mp.inputs['Rotation'].default_value = (0, math.radians(90), 0)
    return mat


# ---------- la charpente : le portique du ponton, épaissi, sans ses cordages ----------
pier = lib.load(lib.ph('modular_wooden_pier'), 'ponton')
frame = next(o for o in pier.meshes if o.name.endswith('section_05'))
bake(frame)
for o in pier.objs:
    if o is not frame and o.name in bpy.data.objects: bpy.data.objects.remove(o)
bpy.data.objects.remove(pier.root)
posts, bar, caps = [], None, []
for o in loose_parts(frame):
    lo, hi, d = size(o)
    if d.z > 3.0: posts.append(o)
    elif d.x > 2.5: bar = o
    elif hi.z > 3.5 and d.x > 0.15 and abs(d.x - d.y) < 0.03 and d.z < 0.12: caps.append(o)    # bouchons du haut des poteaux
    else: bpy.data.objects.remove(o)                                     # cordages et ligatures du ponton : refaits plus bas
posts.sort(key=lambda o: size(o)[0].x)
KP = f('kp', '1.45')                                                     # des bois de porte : Ø 330
groups = []
for p in posts:
    lo, hi, d = size(p); c = ((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, 0)
    scale_about(p, c, (KP, KP, 1))
    mine = [q for q in caps if abs(sum(size(q)[i].x for i in (0, 1)) / 2 - c[0]) < 0.2]
    for q in mine: scale_about(q, c, (KP, KP, 1))
    groups.append([p] + mine)
# Rien au-dessus du passage : tout le décor de l'entrée tient sous 2,10 (Movsar, 2026-10-27 : « hauteur max pour l'entrée,
# donc la porte et tout, le décor, max 2 m 10 »). Une traverse y laisserait 1,6 m de passage. La traverse ne sert plus
# qu'à centrer les poteaux ; chacun est coupé à sa hauteur, le gauche porte l'enseigne en potence, le droit la tête de mort.
bl, bh, _ = size(bar); Y0 = (bl.y + bh.y) / 2
bpy.data.objects.remove(bar)
mid_x = sum((size(p)[0].x + size(p)[1].x) / 2 for p in posts) / 2
TOPS = (f('topg', '1.80'), f('topd', '1.66'))                            # le haut de chaque poteau, bouchon compris
for grp, top in zip(groups, TOPS):
    z1 = max(size(o)[1].z for o in grp)
    for o in grp: o.data.transform(Matrix.Translation(Vector((-mid_x, -Y0, top - z1))))
for p in posts: lib.cut_below(p, 0.0)
structure = posts + caps
bpy.context.view_layer.update()
MAX_H = f('max_h', '2.10')                                               # le plafond de l'entrée


def post_axis(p):
    lo, hi, d = size(p)
    return Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, 0)), max(d.x, d.y) / 2


(cL, rL), (cR, rR) = post_axis(posts[0]), post_axis(posts[1])
CLEAR_W = (cR.x - rR) - (cL.x + rL)
POST_H = [round(size(p)[1].z * 1000) for p in posts]
print('PORTIQUE poteaux Ø', round(2 * rL * 1000), round(2 * rR * 1000), 'entre poteaux', round(CLEAR_W * 1000), 'axes y', round(cL.y * 1000), round(cR.y * 1000),
      'haut des poteaux', POST_H, 'bouchons', len(caps))
for m in {s.material for o in structure for s in o.material_slots if s.material}:
    lib.tint_wood(m, (f('wr', '0.92'), f('wg', '0.88'), f('wb', '0.84')))
# le bouchon du poteau droit, aplani et foncé : la tête de mort s'y assoit. Bosselé de 24 mm et clair comme du bois de
# bout, il faisait une motte pâle autour de son menton.
for q in groups[1][1:]:
    qh = size(q)[1].z
    q.data.transform(Matrix.Translation(Vector((0, 0, qh))) @ Matrix.Diagonal((1, 1, f('capk', '0.2'), 1)) @ Matrix.Translation(Vector((0, 0, -qh))))
    for s in q.material_slots:
        s.material = s.material.copy(); lib.tint_wood(s.material, (0.50, 0.46, 0.42))

iron = lib.matte(lib.pbr('fer', 'rusty_metal_02', 0.3, tint=(0.11, 0.105, 0.10)), 0.6, 0.2)
hemp = lib.matte(lib.pbr('cordage', 'hessian_230', 0.05, tint=(0.40, 0.31, 0.20)), 0.9)

RJ = f('rj', '0.016')                                                    # cordage Ø 32 des ligatures

# ---------- la potence du poteau gauche : un espar ligaturé au poteau, tourné vers le dehors, une jambe de force derrière
# l'enseigne. L'enseigne de trois planches pend dessous à deux cordages : le nom sculpté en relief et doré, un cadre de
# cordage. Tout reste hors du passage et sous 2,10. ----------
spar = lib.matte(lib.pbr('espars', 'rough_wood', 0.9, tint=(0.44, 0.36, 0.29)), 0.8)
XO = cL.x - rL                                                                     # la face extérieure du poteau gauche
ZA, RA, LA = f('za', '1.60'), f('ra', '0.055'), f('la', '1.12')                    # l'axe de l'espar, son rayon, sa portée hors du poteau
arm = lib.cyl('espar', (cL.x, cL.y, ZA), (XO - LA, cL.y, ZA), RA, spar, verts=24, bevel_mm=8)
JX, JZ, RS = f('jx', '0.42'), f('jz', '0.42'), f('rs', '0.034')                    # la jambe de force : sa tête sur l'espar, son pied sur le poteau
YB = cL.y + f('yb', '0.045')                                                       # derrière l'enseigne
strut = lib.cyl('jambe_de_force', (XO + 0.02, YB, ZA - JZ), (XO - JX, YB, ZA - RA * 0.5), RS, spar, verts=20, bevel_mm=6)
# deux tours de cordage autour du poteau au-dessus et au-dessous de l'espar, trois autour de son pied, trois qui serrent
# la tête de la jambe contre lui
lash = [wrap([posts[0]], (cL.x, cL.y, ZA + RA + 0.055), (0, 0, 1), RJ, hemp, turns=2, name='ligature_potence_haut'),
        wrap([posts[0]], (cL.x, cL.y, ZA - RA - 0.055), (0, 0, 1), RJ, hemp, turns=2, name='ligature_potence_bas'),
        wrap([arm], (XO - 0.07, cL.y, ZA), (1, 0, 0), RJ * 0.8, hemp, turns=3, name='ligature_espar'),
        wrap([arm, strut], (XO - JX + 0.02, cL.y, ZA), (1, 0, 0), RJ * 0.8, hemp, turns=3, name='ligature_jambe')]
potence = [arm, strut] + lash
XC = XO - f('sgap', '0.04') - SW / 2                                               # le milieu de l'enseigne
ST_TOP = ZA - RA - f('drop', '0.07')                                               # son haut, pendu sous l'espar
SB = ST_TOP - SH                                                                   # son bas
YS = YB - RS - 0.012 - ST / 2                                                      # son plan, juste devant la jambe de force
YSF = YS - ST / 2                                                                  # sa face avant
boards = turn_grain(lib.matte(lib.pbr('planches_panneau', 'rough_wood', 1.1, tint=(0.52, 0.44, 0.37)), 0.8))
rnd = random.Random(7)
planks, n = [], 3
pw = SH / n
for i in range(n):
    z1 = ST_TOP - i * pw - 0.004; z0 = ST_TOP - (i + 1) * pw + 0.004
    a = XC - SW / 2 + rnd.uniform(0, 0.012); b = XC + SW / 2 - rnd.uniform(0, 0.012)
    planks.append(lib.box(f'planche_{i}', (a, YS - ST / 2, z0), (b, YS + ST / 2, z1), boards, bevel_mm=6))
XS = (XC - SW / 2 + 0.07, XC + SW / 2 - 0.07)
fittings, hangers = [], []
zu = ZA - math.sqrt(max(0.0, RA ** 2 - (YS - cL.y) ** 2))                         # le dessous de l'espar au droit de l'enseigne
for k, xb in enumerate(XS):                                                        # deux ferrures qui tiennent les planches
    fittings.append(lib.box(f'ferrure_{k}', (xb - 0.022, YSF - 0.006, SB + 0.01), (xb + 0.022, YSF, ST_TOP - 0.01), iron, bevel_mm=2))
    fittings += nails(f'clou_{k}', xb, YSF - 0.006, [ST_TOP - (i + 0.5) * pw for i in range(n)], iron)
    # au droit de chaque ferrure, une suspente sort du chant de la planche du haut et fait deux tours sur l'espar
    hangers.append(lib.rope(f'suspente_enseigne_{k}', lib.smooth_path([Vector((xb, YS, ST_TOP - 0.03)), Vector((xb, YS, zu + 0.004))], 0.008), 0.010, hemp))
    hangers.append(wrap([arm], (xb, cL.y, ZA), (1, 0, 0), 0.010, hemp, turns=2, name=f'boucle_enseigne_{k}'))
gold = lib.principled('lettres_or', (0.80, 0.56, 0.17), 0.75, 0.34)
font = bpy.data.fonts.load(FONT)
RELIEF = f('relief', '0.015')


def text_line(name, body, height, fnt, spacing=1.0, maxw=None, y=None, relief=None, mat=None):
    """Une ligne de lettres en relief sur une face avant (le plan y, la face de l'enseigne par défaut) : haute de height au
    plus, large de maxw au plus, centrée en x, relief RELIEF par défaut."""
    maxw = SW - 0.22 if maxw is None else maxw; y = YSF if y is None else y; relief = RELIEF if relief is None else relief
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.font = fnt; cu.size = 1.0; cu.space_character = spacing
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.05; cu.bevel_depth = 0.008; cu.bevel_resolution = 2
    o = lib.link(bpy.data.objects.new(name, cu)); o.rotation_euler = (math.radians(90), 0, 0)
    cu.materials.append(mat or gold)
    bpy.context.view_layer.update()
    o = bake(lib.to_mesh(o))
    lo, hi, d = size(o)
    k = min(height / d.z, maxw / d.x)
    o.data.transform(Matrix.Translation(-(lo + hi) / 2))
    o.data.transform(Matrix.Diagonal((k, relief / d.y, k, 1)))
    o.data.transform(Matrix.Translation(Vector((0, y - relief / 2 + 0.002 * relief / RELIEF, 0))))
    return o


# le nom sur trois lignes, les deux premières en grand, la dernière plus petite ; le bloc centré sur l'enseigne
font2 = bpy.data.fonts.load(FONT2) if os.path.exists(FONT2) else font
letters = []
for i, body in enumerate(LINES):
    small = len(LINES) > 1 and i == len(LINES) - 1
    letters.append(text_line(f'nom_{i + 1}', body, f('h2', '0.062') if small else f('h1', '0.13'), font2 if small else font, f('sp2', '1.3') if small else 1.0))
hs = [size(o)[2].z for o in letters]
GAP = f('gap', '0.035')
top = ST_TOP - SH / 2 + (sum(hs) + GAP * (len(hs) - 1)) / 2
for o, h in zip(letters, hs):
    o.data.transform(Matrix.Translation(Vector((XC, 0, top - h / 2)))); top -= h + GAP
bpy.context.view_layer.update()
lo_t, hi_t = lib.bbox(letters)
print('LETTRES', [round(v * 1000) for v in (lo_t.x, hi_t.x, lo_t.y, hi_t.y, lo_t.z, hi_t.z)], 'lignes', [[round(v * 1000) for v in size(o)[2].xz] for o in letters])
# le cadre : un cordage cloué tout autour de la face, coins arrondis, à 30 mm du bord
RB, MB, RC = 0.016, 0.030, 0.05
x0b, x1b, z0b, z1b = XC - SW / 2 + MB, XC + SW / 2 - MB, SB + MB, ST_TOP - MB
ring = []
for (cx_, cz_, a0) in ((x1b - RC, z1b - RC, 0), (x0b + RC, z1b - RC, 90), (x0b + RC, z0b + RC, 180), (x1b - RC, z0b + RC, 270)):
    ring += [Vector((cx_ + RC * math.cos(math.radians(a0 + 10 * j)), YSF - RB * 0.8, cz_ + RC * math.sin(math.radians(a0 + 10 * j)))) for j in range(10)]
ring = lib.smooth_path(ring + ring[:3], 0.012)
frame_rope = lib.rope('cadre_enseigne', ring, RB, hemp)
enseigne = planks + fittings + letters + [frame_rope] + hangers

# ---------- sur le poteau droit, la tête de mort coiffée d'un tricorne, deux sabres croisés derrière elle, ligaturés au dos
# du poteau ----------
SKULL_H = f('skull', '300') / 1000
TOP_R = E.ray_hit(posts[1:] + caps, Vector((cR.x, cR.y, 6.0)), Vector((0, 0, -1))).z    # le dessus du bouchon
sk = lib.load(SKULL, 'crane')
sk.rotz(f('srot', '-50')).fit('H', SKULL_H * 1000)                                 # le regard vers qui arrive, un peu vers le passage (à -28, il regardait dehors)
skull = E.weld(sk.objs, 'crane')
if sk.root.name in bpy.data.objects: bpy.data.objects.remove(sk.root)
E.merge(skull, 0.0004)
for m in skull.data.materials:
    lib.lit(m); desaturate(m, f('ssat', '0.30'), f('sval', '1.12')); lib.matte(m, 0.55)
slo, shi, sd = size(skull)                                                         # posé sur le bouchon, un peu vers le dehors et vers l'avant
skull.data.transform(Matrix.Translation(Vector((cR.x + f('sx', '0.03') - (slo.x + shi.x) / 2, cR.y + f('sy', '-0.03') - (slo.y + shi.y) / 2,
                                                TOP_R - f('ssink', '0.015') - slo.z))))
# les sabres se croisent derrière le haut du poteau, la garde en haut : poignées et gardes de part et d'autre de la tête de
# mort, sous le bord du tricorne (croisés plus haut, le tricorne les cachait), les lames descendent derrière le poteau et
# la ligature les y serre. La croisée est décalée vers le dehors : aucune poignée au-dessus du passage.
ANG, KS = f('xang', '38'), f('ks', '0.72')
XSC, ZSC = cR.x + f('xsh', '0.06'), TOP_R + f('xzc', '-0.03')
Y_SAB = cR.y + rR + f('ysab', '0.012')                                            # contre le dos du poteau
sabres = []
for k in range(2):
    sb = lib.load(lib.ph('wooden_handle_saber'), f'sabre_{k}')
    o = E.weld(sb.objs, f'sabre_{k}')
    if sb.root.name in bpy.data.objects: bpy.data.objects.remove(sb.root)
    lo, hi, d = size(o)
    o.data.transform(Matrix.Translation(-(lo + hi) / 2)); o.data.transform(Matrix.Scale(KS, 4))
    if not A.get('noflip'): o.data.transform(Matrix.Rotation(math.pi, 4, 'X'))     # la garde en haut
    o.data.transform(Matrix.Rotation(math.radians(90), 4, 'Z'))                    # le plat de la lame face à l'allée
    if k: mirror_x(o)
    o.data.transform(Matrix.Rotation(math.radians(ANG if k == 0 else -ANG), 4, 'Y'))
    lo, hi, d = size(o)
    o.data.transform(Matrix.Translation(Vector((XSC, Y_SAB + 0.026 * KS * k - lo.y, ZSC))))
    sabres.append(o)
# le tricorne : lissé (le modèle a 840 triangles), penché, enfoncé sur le crâne jusqu'à toucher, vissé au crâne
hp = lib.load(HAT, 'tricorne_source')
hat = E.weld(hp.objs, 'tricorne')
if hp.root.name in bpy.data.objects: bpy.data.objects.remove(hp.root)
E.unify_materials(hat); E.merge(hat, 0.002)
for m in hat.data.materials: lib.matte(m, 0.72)
lo, hi, d = size(hat)
hat.data.transform(Matrix.Translation(Vector((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))))
hat.data.transform(Matrix.Scale(f('hatw', '0.38') / d.x, 4))
hat.data.transform(Matrix.Rotation(math.radians(f('hatyaw', '0')), 4, 'Z'))
hat.data.transform(Matrix.Rotation(math.radians(f('hatroll', '-13')), 4, 'Y') @ Matrix.Rotation(math.radians(f('hatpitch', '9')), 4, 'X'))
sub = hat.modifiers.new('lisse', 'SUBSURF'); sub.levels = sub.render_levels = 2
bpy.context.view_layer.update()
slo, shi, sd = size(skull); lo, hi, d = size(hat)
hat.location = Vector(((slo.x + shi.x) / 2 + f('hatx', '0.0') - (lo.x + hi.x) / 2, (slo.y + shi.y) / 2 + f('haty', '0.0') - (lo.y + hi.y) / 2,
                       shi.z + 0.05 - lo.z)); bpy.context.view_layer.update()
gaps = []
for gx in np.linspace(slo.x + 0.25 * sd.x, shi.x - 0.25 * sd.x, 7):
    for gy in np.linspace(slo.y + 0.2 * sd.y, shi.y - 0.2 * sd.y, 5):
        top_s = E.ray_hit([skull], Vector((gx, gy, shi.z + 1.0)), Vector((0, 0, -1)))
        if top_s is None: continue
        up = E.ray_hit([hat], top_s, Vector((0, 0, 1)))
        if up is not None: gaps.append(up.z - top_s.z)
hat.location.z -= (min(gaps) if gaps else 0.05) + f('hatsink', '0.07'); bpy.context.view_layer.update()
# trois tours de cordage autour du haut du poteau, par-dessus les poignées : ce qui tient les sabres
lash_r = wrap([posts[1]] + sabres, (cR.x, cR.y, TOP_R - f('jzr', '0.08')), (0, 0, 1), RJ, hemp, turns=3, name='ligature_sabres')
crown = [skull] + sabres + [hat, lash_r]
print('COURONNE crâne', [round(v * 1000) for v in size(skull)[2]], 'haut', round(size(skull)[1].z * 1000), '| tricorne haut', round(size(hat)[1].z * 1000),
      '| sabres', [round(v * 1000) for v in (lib.bbox(sabres)[1] - lib.bbox(sabres)[0])], 'haut', round(lib.bbox(sabres)[1].z * 1000),
      'de x', round((lib.bbox(sabres)[0].x - cR.x) * 1000), 'à', round((lib.bbox(sabres)[1].x - cR.x) * 1000), 'autour de l\'axe, face intérieure à', round(-rR * 1000))


def tricorne(name, width):
    """Un tricorne d'Aartee de plus, lissé, à la largeur width, l'origine au milieu de son dessous."""
    hp_ = lib.load(HAT, name + '_source')
    o = E.weld(hp_.objs, name)
    if hp_.root.name in bpy.data.objects: bpy.data.objects.remove(hp_.root)
    E.unify_materials(o); E.merge(o, 0.002)
    for m in o.data.materials: lib.matte(m, 0.72)
    lo, hi, d = size(o)
    o.data.transform(Matrix.Translation(Vector((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))))
    o.data.transform(Matrix.Scale(width / d.x, 4))
    sub = o.modifiers.new('lisse', 'SUBSURF'); sub.levels = sub.render_levels = 2
    return o


def set_on(o, M, z_low):
    """Pose o par la transformation M (son orientation et sa place en plan), son point le plus bas à z_low."""
    o.matrix_world = M; bpy.context.view_layer.update()
    zmin = min((o.matrix_world @ v.co).z for v in o.data.vertices)
    o.matrix_world = Matrix.Translation((0, 0, z_low - zmin)) @ o.matrix_world; bpy.context.view_layer.update()


# un tricorne laissé de travers sur le haut du poteau gauche, décalé vers le dehors : son bord ne passe pas au-dessus du passage
hat_p = tricorne('tricorne_poteau', f('hatpw', '0.44'))
top_ = E.ray_hit(posts[:1] + caps, Vector((cL.x, cL.y, 6.0)), Vector((0, 0, -1)))
set_on(hat_p, Matrix.Translation((cL.x + f('hpx', '-0.10'), cL.y - 0.01, 0)) @ Matrix.Rotation(math.radians(f('hpyaw', '-25')), 4, 'Z')
       @ Matrix.Rotation(math.radians(f('hptilt', '6')), 4, 'X') @ Matrix.Rotation(math.radians(4), 4, 'Y'), top_.z - 0.004)
print('TRICORNE DU POTEAU haut', round(size(hat_p)[1].z * 1000), 'sur un poteau de', round(top_.z * 1000))

# ---------- deux lanternes, hors du passage : l'une au bout de l'espar, l'autre à un crochet du poteau droit ----------
lights = []


def lantern(k, x, y, z_hang):
    """Une lanterne pendue par une suspente de cordage au point (x, y, z_hang), sa flamme dedans."""
    ln = lib.load(lib.ph('wooden_lantern_01'), f'lanterne_{k}').fit('H', f('lh', '400'))
    lo, hi = ln.bbox()
    ln.root.location += Vector((x - (lo.x + hi.x) / 2, y - (lo.y + hi.y) / 2, z_hang - f('lr', '0.05') - hi.z)); bpy.context.view_layer.update()
    lo, hi = ln.bbox()
    li = bpy.data.lights.new(f'flamme_{k}', 'POINT'); li.energy = f('flame', '5'); li.color = (1.0, 0.62, 0.30); li.shadow_soft_size = 0.03
    lo2 = lib.link(bpy.data.objects.new(f'flamme_{k}', li)); lo2.location = Vector((x, y, (lo.z + hi.z) / 2 - 0.03)); lights.append(lo2)
    print('LANTERNE', k, 'x', round(lo.x * 1000), 'à', round(hi.x * 1000), 'y', round(lo.y * 1000), 'à', round(hi.y * 1000), 'z', round(lo.z * 1000), 'à', round(hi.z * 1000))
    return ln.meshes + [lib.rope(f'suspente_lanterne_{k}', lib.smooth_path([Vector((x, y, z_hang)), Vector((x, y, hi.z - 0.01))], 0.01), 0.009, hemp)]


XL = XO - f('lx', '1.03')                                                          # au bout de l'espar, au-delà de l'enseigne
lantern_g = lantern(0, XL, cL.y, zu + 0.004) + [wrap([arm], (XL, cL.y, ZA), (1, 0, 0), 0.009, hemp, turns=2, name='boucle_lanterne')]
d_ = Vector((math.cos(math.radians(f('lphi', '0'))), math.sin(math.radians(f('lphi', '0'))), 0))   # le crochet : sur le flanc extérieur du poteau droit
q0 = E.ray_hit([posts[1]], Vector((cR.x, cR.y, f('lz', '1.50'))) + d_ * 0.6, -d_)
hk = q0 + d_ * f('lo', '0.13')
lantern_d = [lib.cyl('crochet_tige', q0 - d_ * 0.03, hk, 0.008, iron, verts=12), lib.cyl('crochet_bout', hk - Vector((0, 0, 0.006)), hk + Vector((0, 0, 0.035)), 0.008, iron, verts=12)]
lantern_d += lantern(1, hk.x, hk.y, hk.z - 0.008)
lanterns = lantern_g + lantern_d

# ---------- les socles : sable au pied de chaque poteau, côté extérieur ; le passage reste plat ----------
# À gauche une lagune : le poteau sort de l'eau, deux petits navires, des bouts de tentacules qui sortent de l'eau, un
# tentacule qui monte autour du poteau, un crabe sur la plage. À droite un tonneau couché, sans couvercle, se vide dans une
# flaque et un tentacule en sort ; le coffret ouvert, ses doublons, le pistolet et le compas devant ; la bouteille de rhum
# sur le tonneau debout. Étoiles de mer, coquillage, cordage et galets dans le sable.
sable = lib.pbr('sable', 'coast_sand_02', 1.2, tint=(0.93, 0.86, 0.74))
WATER_TINT = srgb(A.get('wtint', '#b4dcec'))                                       # la teinte de la résine, à la traversée


def resin(name, tint, rough=0.025):
    """Résine coulée transparente, teintée à la traversée. Les rayons d'ombre et de rebond la traversent sans se réfracter :
    sous une surface réfractante, le sable du fond ne reçoit aucune lumière directe et sort noir."""
    m = lib.principled(name, tint, 0.0, rough, **{'Transmission Weight': 1.0, 'IOR': 1.5})
    nt = m.node_tree; N, Lk = nt.nodes, nt.links
    p = N.get('Principled BSDF'); out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (*tint, 1)
    lp = N.new('ShaderNodeLightPath'); mx = N.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'
    Lk.new(lp.outputs['Is Shadow Ray'], mx.inputs[0]); Lk.new(lp.outputs['Is Diffuse Ray'], mx.inputs[1])
    ms = N.new('ShaderNodeMixShader'); Lk.new(mx.outputs[0], ms.inputs['Fac'])
    Lk.new(p.outputs['BSDF'], ms.inputs[1]); Lk.new(tr.outputs['BSDF'], ms.inputs[2]); Lk.new(ms.outputs['Shader'], out.inputs['Surface'])
    return m


wet = resin('eau', WATER_TINT)
WZ = f('wz', '0.085')                                                               # niveau de l'eau en résine
SIZES = ((f('mlg', '1.45'), f('mwg', '1.40')), (f('mld', '1.45'), f('mwd', '1.45')))
mounds = []
for (side, c, r), (ML, MW) in zip(((-1, cL, rL), (1, cR, rR)), SIZES):
    mb = E.sand_bank(f'socle_{"gd"[side > 0]}', ML, MW, f('mh', '0.15'), sable, seed=12 + side, shoulder=f('shoulder', '0.22'), wob=0.06, bumps=0.25)
    inner = c.x - side * (r - 0.03)                                                # bord côté passage, 3 cm sous la face du poteau
    mb.location = Vector((inner + side * ML / 2, c.y, 0)); bpy.context.view_layer.update()
    mounds.append(mb)


def at(side, d, y):
    """Un point d'un socle : d vers l'extérieur depuis l'axe du poteau, y depuis son axe."""
    c = cL if side < 0 else cR
    return Vector((c.x + side * d, c.y + y, 0))


def ellipse_frame(ang):
    a = math.radians(ang); return Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))


def basin(mound, c, a, b, ang=0.0, depth=0.04, slope=0.6, ledge=0.06):
    """Creuse dans un socle un bassin elliptique (centre c, demi-axes a et b, tourné de ang) : une plage en pente douce qui
    traverse le niveau WZ de l'eau sur l'ellipse même. Une marche au bord de l'eau dessinait une berge en dents de scie.
    Là où le sable naturel est déjà plus bas que l'eau (sur le talus), une petite levée le remonte : l'eau ne déborde pas."""
    ex, ey = ellipse_frame(ang); M = mound.matrix_world; Mi = M.inverted()
    for v in mound.data.vertices:
        w = M @ v.co; dv = w - c
        e = (math.hypot(dv.dot(ex) / a, dv.dot(ey) / b) - 1.0) * min(a, b)          # distance au bord de l'eau, négative dedans
        w.z = min(w.z, max(WZ - depth, WZ + slope * e))
        if 0 <= e < ledge: w.z = max(w.z, WZ + 0.004 + slope * e * 0.5)
        v.co = Mi @ w
    mound.data.update(); bpy.context.view_layer.update()


def sea_floor(mat, deep, pools):
    """Le fond sous la résine fonce avec la profondeur, comme un fond peint sous une coulée : un attribut des socles (0 au
    bord de l'eau, 1 à 35 mm dessous) multiplie la couleur du sable. Seulement dans les bassins (pools : socle, centre,
    demi-axes, angle) : le pied du talus est aussi sous le niveau de l'eau, et sortait bleu tout autour des socles."""
    for mb, c, a, b, ang in pools:
        M = mb.matrix_world; ex, ey = ellipse_frame(ang); at_ = mb.data.attributes.new('fond', 'FLOAT', 'POINT'); vals = []
        for v in mb.data.vertices:
            w = M @ v.co; dv = w - c
            inside = math.hypot(dv.dot(ex) / a, dv.dot(ey) / b) < 1.02
            vals.append(min(1.0, max(0.0, (WZ + 0.002 - w.z) / 0.035)) if inside else 0.0)
        at_.data.foreach_set('value', vals)
    nt = mat.node_tree; N, Lk = nt.nodes, nt.links
    p = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); bc = p.inputs['Base Color']
    an = N.new('ShaderNodeAttribute'); an.attribute_name = 'fond'
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
    Lk.new(an.outputs['Fac'], mx.inputs['Factor'])
    Lk.new(bc.links[0].from_socket, lib.sock(mx.inputs, 'A', 'RGBA')); lib.sock(mx.inputs, 'B', 'RGBA').default_value = (*deep, 1)
    Lk.new(lib.sock(mx.outputs, 'Result', 'RGBA'), bc)


def water(name, c, a, b, ang=0.0, z=None, srcs=(), step=0.006, seed=0, mat=None):
    """Eau en résine : une nappe elliptique un peu plus grande que le bassin (son bord se perd sous le sable), un grain fin,
    et des rides concentriques autour de ce qui sort de l'eau (srcs : centre et rayon de chaque sortie), qui s'éteignent
    en s'éloignant. Les anneaux d'écume blancs faisaient des cerceaux posés sur l'eau."""
    z = WZ if z is None else z
    ex, ey = ellipse_frame(ang); off = Vector((seed * 7.3, seed * 3.1, 0))
    rings, segs = max(8, int(max(a, b) / step)), max(48, int(2 * math.pi * max(a, b) / step))

    def h(p):
        q = Vector((p.x, p.y, 0)); dz = 0.0004 * noise.noise(q * 40 + off)
        for sc_, sr in srcs:
            dd = max(0.0, (q - sc_).length - sr)
            dz += 0.0011 * math.exp(-dd / 0.07) * math.cos(2 * math.pi * dd / 0.03) + 0.0016 * math.exp(-dd / 0.008)
        return z + dz
    V, F = [Vector((c.x, c.y, h(c)))], []
    for i in range(1, rings + 1):
        s = i / rings
        for j in range(segs):
            t = 2 * math.pi * j / segs
            p = c + ex * (a * s * math.cos(t)) + ey * (b * s * math.sin(t))
            V.append(Vector((p.x, p.y, h(p))))
    for j in range(segs): F.append((0, 1 + j, 1 + (j + 1) % segs))
    for i in range(rings - 1):
        r0, r1 = 1 + i * segs, 1 + (i + 1) * segs
        for j in range(segs): F.append((r0 + j, r1 + j, r1 + (j + 1) % segs, r0 + (j + 1) % segs))
    return mesh_obj(name, V, F, mat or wet)


def crossing(o, z=None):
    """Où un objet traverse la surface de l'eau : centre et rayon de sa section au niveau z (la source des rides)."""
    z = WZ if z is None else z
    co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    M = np.array(o.matrix_world); co = co @ M[:3, :3].T + M[:3, 3]
    q = co[np.abs(co[:, 2] - z) < 0.006]
    if not len(q): return None
    c = q[:, :2].mean(0)
    return Vector((c[0], c[1], 0)), float(np.linalg.norm(q[:, :2] - c, axis=1).max())


def ground_z(x, y, r):
    """Le point le plus bas du sable sous une pièce posée de rayon r : rien ne flotte du côté de la pente. Un rayon qui
    tombe hors du socle ne compte pas : il rendait 0 et enterrait la pièce dans le talus (le crabe a disparu ainsi)."""
    pts = [(x + r * math.cos(a), y + r * math.sin(a)) for a in [j * math.pi / 4 for j in range(8)]] if r else []
    zs = [z for z in (E.surface_z(mounds, px, py, None) for px, py in pts + [(x, y)]) if z is not None]
    return min(zs) if zs else 0.0


placed = [('poteau_g', cL.xy, rL), ('poteau_d', cR.xy, rR)]                       # empreintes au sol, pour vérifier que rien ne se chevauche


def bed(c, a, b, ang, z, soft=0.05):
    """Le sable aplani à z sous une pièce plate (ellipse de centre c, demi-axes a et b, tournée de ang), raccordé en douceur
    autour : sur les bosses du sable, le pistolet couché, posé au point le plus bas, s'enterrait tout entier."""
    ex, ey = ellipse_frame(ang)
    for mb in mounds:
        M = mb.matrix_world; Mi = M.inverted()
        for v in mb.data.vertices:
            w = M @ v.co; dv = w - c
            e = (math.hypot(dv.dot(ex) / a, dv.dot(ey) / b) - 1.0) * min(a, b)
            if e < soft and w.z > z:
                t = max(0.0, e) / soft; w.z = z + (w.z - z) * t * t * (3 - 2 * t); v.co = Mi @ w
        mb.data.update()
    bpy.context.view_layer.update()


def put(asset, name, axis, mm, side, d, y, yaw, sink, keep=None, path=None, tilt=(0, 0), flat=None):
    """Pose un modèle sur le socle d'un côté (repère at) ; sink : part enfoncée de sa hauteur ; keep : ne garder que ce
    morceau du modèle (un tonneau d'un lot) ; path : un modèle Sketchfab au lieu de Poly Haven ; tilt : rotations en X
    et en Y d'abord, en degrés (le pistolet arrive debout sur la tranche) ; flat : demi-axes du lit de sable aplani dessous."""
    c = at(side, d, y)
    p = lib.load(path or lib.ph(asset), name)
    if keep:
        gone = [o for o in p.meshes if not o.name.startswith(keep)]
        p.objs = [o for o in p.objs if o not in gone]
        for o in gone: bpy.data.objects.remove(o)
    p.root.rotation_euler.x, p.root.rotation_euler.y = math.radians(tilt[0]), math.radians(tilt[1])
    p.rotz(yaw).fit(axis, mm)
    lo, hi = p.bbox(); rr = 0.5 * min(hi.x - lo.x, hi.y - lo.y)
    if flat: bed(c, *flat, yaw, ground_z(c.x, c.y, rr * 0.9))
    p.root.location += Vector((c.x - (lo.x + hi.x) / 2, c.y - (lo.y + hi.y) / 2, ground_z(c.x, c.y, rr * 0.9) - lo.z - sink * (hi.z - lo.z) - 0.01))
    bpy.context.view_layer.update()
    placed.append((name, c.xy, rr))
    return p.meshes


def open_barrel(name, H, c, yaw):
    """Le tonneau couché, couvercle ôté, qui se vide : rend le tonneau, le centre de son ouverture, son axe et son rayon."""
    p = lib.load(lib.ph('wooden_barrels_01'), name)
    keep = next(o for o in p.meshes if o.name.startswith('wooden_barrels_01_barrel02'))
    bake(keep)
    for o in p.objs:
        if o is not keep and o.name in bpy.data.objects: bpy.data.objects.remove(o)
    bpy.data.objects.remove(p.root)
    bm = bmesh.new(); bm.from_mesh(keep.data); bm.verts.ensure_lookup_table()
    top = max(v.co.z for v in bm.verts); seen, gone = set(), []
    for v in bm.verts:                                                             # le couvercle : planches, barres et clous du haut
        if v.index in seen: continue
        st, comp = [v], []
        while st:
            x = st.pop()
            if x.index in seen: continue
            seen.add(x.index); comp.append(x)
            st += [e.other_vert(x) for e in x.link_edges if e.other_vert(x).index not in seen]
        if min(q.co.z for q in comp) > top - 0.07: gone += comp
    bmesh.ops.delete(bm, geom=gone, context='VERTS'); bm.to_mesh(keep.data); bm.free()
    lo, hi, d = size(keep)
    keep.data.transform(Matrix.Translation(-(lo + hi) / 2)); keep.data.transform(Matrix.Scale(H / d.z, 4))
    keep.data.transform(Matrix.Rotation(math.radians(90), 4, 'X'))              # couché, l'ouverture vers l'avant (-Y)
    keep.data.transform(Matrix.Rotation(math.radians(yaw), 4, 'Z'))
    axis = (Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Vector((0, -1, 0))).normalized()
    lo, hi, d = size(keep); R = d.z / 2
    zb = max(min(E.surface_z(mounds, *(c + axis * t).xy) for t in (-0.25, -0.12, 0.0, 0.12)) - f('bsink', '0.035'), WZ + 0.025)   # sous sa génératrice basse, au-dessus de l'eau
    keep.data.transform(Matrix.Translation(Vector((c.x, c.y, zb - lo.z))))
    bpy.context.view_layer.update()
    placed.append((name, c.xy, R))
    return keep, Vector((c.x, c.y, zb + R)) + axis * (H / 2), axis, R


def tongue(name, pts, w0, w1, h, mat, across, n=12):
    """Langue d'eau qui déborde : section en ellipse aplatie, étroite au bord (w0) et qui s'étale en descendant (w1)."""
    T_, _, _ = lib.frames(pts); V, F = [], []
    for i, p in enumerate(pts):
        t = i / (len(pts) - 1); w = w0 + (w1 - w0) * t * t
        a_ = (across - T_[i] * across.dot(T_[i])).normalized(); b_ = T_[i].cross(a_)
        for j in range(n):
            u = 2 * math.pi * j / n
            V.append(p + a_ * (w / 2) * math.cos(u) + b_ * (h / 2) * math.sin(u))
    for i in range(len(pts) - 1):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n
            F.append((a, a + n, b + n, b))
    return mesh_obj(name, V, F, mat)


def mini_ship(asset, name, drop, hull, L, c, yaw, draft=0.30):
    """Un petit navire posé sur l'eau, coque enfoncée de draft ; drop : les morceaux ôtés (l'intérieur, qu'on ne voit pas)."""
    p = lib.load(lib.ph(asset), name)
    gone = [o for o in p.meshes if any(k in o.name for k in drop)]
    p.objs = [o for o in p.objs if o not in gone]
    for o in gone: bpy.data.objects.remove(o)
    lo, hi = p.bbox(); p.scale(L / max(hi.x - lo.x, hi.y - lo.y)); p.rotz(yaw)
    lo, hi = p.bbox(); hl, hh = lib.bbox([p.part(hull)])
    p.root.location += Vector((c.x - (lo.x + hi.x) / 2, c.y - (lo.y + hi.y) / 2, WZ - (hl.z + draft * (hh.z - hl.z))))
    bpy.context.view_layer.update()
    placed.append((name, c.xy, L / 3))
    return p.meshes


STAR_SRC = {}


def star_source():
    """L'étoile de mer scannée, chargée une fois : allégée (un million de faces pour 16 cm), couchée à plat face bombée en
    haut, centrée, ramenée à 1 m de diamètre, recolorée en orange corail."""
    if STAR_SRC: return STAR_SRC['obj']
    m = lib.load(STAR, 'etoile_source')
    o = E.weld(m.objs, 'etoile_source')
    if m.root.name in bpy.data.objects: bpy.data.objects.remove(m.root)
    E.unify_materials(o)
    dm = o.modifiers.new('allege', 'DECIMATE'); dm.ratio = f('starkeep', '0.08')
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear(); old = o.data; o.data = me; bpy.data.meshes.remove(old)
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    c = co.mean(0); w_, v_ = np.linalg.eigh(np.cov((co - c).T)); nrm = v_[:, 0]  # l'axe de moindre étendue : la normale du disque
    hgt = (co - c) @ nrm
    if np.median(hgt) - hgt.min() > hgt.max() - np.median(hgt): nrm = -nrm      # le dessous est plat, le dessus bombé
    R = Vector(tuple(nrm)).rotation_difference(Vector((0, 0, 1))).to_matrix().to_4x4()
    me.transform(R @ Matrix.Translation(-Vector(tuple(c))))
    lo, hi, d = size(o)
    me.transform(Matrix.Scale(1.0 / max(d.x, d.y), 4) @ Matrix.Translation(-Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))))
    for mt in me.materials: recolor(mt, srgb('#7c2a0e'), srgb('#f08a3e'), f('starlo', '0.08'), f('starhi', '0.55')); lib.matte(mt, 0.62)
    for p in me.polygons: p.use_smooth = True
    o.hide_render = True
    STAR_SRC['obj'] = o
    return o


def sand_star(name, c, D, rot):
    """Étoile de mer posée sur le sable, inclinée comme lui, le bord enfoncé de quelques millimètres."""
    src = star_source(); me = src.data.copy(); me.name = name
    zc = E.surface_z(mounds, c.x, c.y)
    gx = (E.surface_z(mounds, c.x + 0.05, c.y) - E.surface_z(mounds, c.x - 0.05, c.y)) / 0.1
    gy = (E.surface_z(mounds, c.x, c.y + 0.05) - E.surface_z(mounds, c.x, c.y - 0.05)) / 0.1
    tilt = Vector((0, 0, 1)).rotation_difference(Vector((-gx, -gy, 1)).normalized()).to_matrix().to_4x4()
    me.transform(Matrix.Translation(Vector((c.x, c.y, zc - 0.004))) @ tilt @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Scale(D, 4))
    placed.append((name, c.xy, D / 2))
    return lib.link(bpy.data.objects.new(name, me))


# --- à droite : le tonneau couché d'abord, la flaque se creuse devant son ouverture ---
BYAW = f('byaw', '30')
barrel_o, MOUTH, AXIS, BR = open_barrel('tonneau_couche', f('bl', '0.62'), at(1, f('bd', '0.42'), f('by', '0.10')), BYAW)
across = Vector((-AXIS.y, AXIS.x, 0))                                              # en travers de l'ouverture
POOL_C = MOUTH + AXIS * f('pool_off', '0.10'); POOL_C.z = 0
POOL_A, POOL_B = f('poola', '0.30'), f('poolb', '0.16')
basin(mounds[1], POOL_C, POOL_A, POOL_B, ang=BYAW)
LAG_C = at(-1, f('lagd', '0.46'), f('lagy', '-0.04')); LAG_A, LAG_B = f('laga', '0.50'), f('lagb', '0.40')
basin(mounds[0], LAG_C, LAG_A, LAG_B)
sea_floor(sable, srgb(A.get('wdeep', '#2b6496')), [(mounds[0], LAG_C, LAG_A, LAG_B, 0.0), (mounds[1], POOL_C, POOL_A, POOL_B, BYAW)])
zl = MOUTH.z - BR                                                                  # génératrice basse, à l'ouverture
print('TONNEAU COUCHÉ bas', round(zl * 1000), 'eau', round(WZ * 1000))
lift = lambda p, z: Vector((p.x, p.y, z))
props = [barrel_o]

# --- à gauche : deux petits navires dans la lagune, mâts et voiles gardés ---
ships = mini_ship('dutch_ship_medium', 'navire_hollandais', (), 'dutch_ship_medium_hull', f('s1', '0.40'), at(-1, 0.58, 0.10), f('s1yaw', '-20'))
ships += mini_ship('ship_pinnace', 'pinasse', ('interior',), 'ship_pinnace_hull', f('s2', '0.26'), at(-1, 0.42, -0.27), f('s2yaw', '112'))

# --- les tentacules sculptés : trois bouts sortent de la lagune, un s'enroule sur le poteau, un sort du tonneau ---
# Chaque bout part du fond de sable, sous l'eau transparente ; sa crosse est vue de profil depuis l'allée (azimuts -22 et
# 158 : le plan de la crosse face à qui entre).
tents = []
Z_UP = Vector((0, 0, 1))
for k, (d, y, L, az, r0, k1) in enumerate(((0.82, -0.20, 0.55, -22, 0.048, 40), (0.74, 0.30, 0.45, 158, 0.040, 44), (0.54, -0.36, 0.37, 158, 0.034, 46))):
    b = at(-1, d, y); b.z = WZ - 0.06
    pts, inn = curl(b, Vector((math.cos(math.radians(az)), math.sin(math.radians(az)), 0)), Z_UP, L, 80, 0.8, k1)
    tents.append(bend(f'tentacule_{k}', pts, inn, r0))
    placed.append((f'tentacule_{k}', b.xy, r0))
# Sur le poteau : il sort de l'eau derrière le poteau, côté extérieur, passe devant en montant, ventouses contre le bois, et
# lève son bout devant le poteau en crosse vers l'allée. Il ne passe jamais du côté du passage (le secteur à moins de 58° de
# l'axe des poteaux). Le chemin suit la surface réelle du bois (rayons vers l'axe), à la saillie des ventouses près.
# Il monte jusqu'à mi-hauteur du poteau, gros comme un bras de kraken : entre le garni des socles et la traverse, le
# poteau était nu (Movsar, 2026-10-27 : « entre les poteaux et les trucs de sable, il y a trop de vide »).
PH0, PH1 = math.radians(f('wphi0', '150')), math.radians(f('wphi1', '300'))
WZ0, WZ1, WR0, WTIP = 0.02, f('wtop', '1.05'), f('wr0', '0.12'), f('wtip', '0.30')


def on_post(post, c, ang, z, out=0.0):
    """Le point de la surface d'un poteau dans la direction ang à la hauteur z (rayon lancé vers l'axe), poussé de out."""
    d = Vector((math.cos(ang), math.sin(ang), 0))
    h = E.ray_hit([post], Vector((c.x, c.y, z)) + d * 0.6, -d)
    return (h if h is not None else Vector((c.x, c.y, z)) + d * 0.17) + d * out, d


def post_wrap(name, post, c, phi_of, z_of, r0, tip_dir, tip_len, tip_k):
    """Un tentacule qui monte en s'enroulant sur un poteau, ventouses contre le bois : à l'angle phi_of(t) et à la hauteur
    z_of(t), t de 0 (dans le sable) à 1, puis le bout levé en crosse vers tip_dir."""
    L_ = None
    for it in range(2):                                                            # deux passes : la saillie dépend de l'abscisse
        helix, hin, s_acc = [], [], 0.0
        for i in range(161):
            t = i / 160; sr = (s_acc / L_) if L_ else 0.6 * t
            q, dv = on_post(post, c, phi_of(t), z_of(t), arm_profile(sr, r0) - 0.008)
            if helix: s_acc += (q - helix[-1]).length
            helix.append(q); hin.append(-dv)
        tip, tin = curl(helix[-1], Z_UP, Vector(tip_dir).normalized(), tip_len, 0, 1.0, tip_k)
        L_ = s_acc + tip_len
    pts = helix + tip[1:]
    return bend(name, pts, smooth_dirs(hin + tin[1:], 22), r0), pts


tw, pts_w = post_wrap('tentacule_poteau', posts[0], cL, lambda t: PH0 + (PH1 - PH0) * math.sin(t * math.pi / 2), lambda t: WZ0 + (WZ1 - WZ0) * t,
                      WR0, (f('tipx', '-0.55'), f('tipy', '-0.83'), 0), WTIP, f('tipk', '26'))
tents.append(tw)
WRAP_IN = max((tw.matrix_world @ q.co).x for q in tw.data.vertices) - (cL.x + rL)
print('TENTACULE DU POTEAU dépasse côté passage de', round(WRAP_IN * 1000), 'mm')
# du tonneau couché : la base au fond du tonneau, il sort à plat par l'ouverture, se dresse d'un coup au-dessus de la flaque,
# monte en se penchant vers le poteau et s'enroule à hauteur d'enfant : il remplit le vide au-dessus du socle droit
TBL = f('tbl', '1.45')


def k_barrel(s):
    """Courbure du bras du tonneau le long de son abscisse : droit dans le tonneau, coude au sortir, presque droit en
    montant, crosse au bout."""
    if s < 0.16: return 0.0
    return 4.2 * math.exp(-((s - 0.30) / 0.12) ** 2) + 0.55 + 15.0 * max(0.0, (s - 1.05) / (TBL - 1.05)) ** 2


b = lift(MOUTH - AXIS * 0.18, MOUTH.z - 0.03); th = 0.0; q = Vector(b); pts, inn = [], []
for i in range(int(TBL / 0.006) + 1):
    pts.append(q.copy()); inn.append(-AXIS * math.sin(th) + Z_UP * math.cos(th))
    q += (AXIS * math.cos(th) + Z_UP * math.sin(th)) * 0.006; th += k_barrel(i * 0.006) * 0.006
t_barrel = bend('tentacule_tonneau', pts, inn, f('tbr', '0.105'))
tents.append(t_barrel)
bpy.data.objects.remove(arm_source()['obj'])

# --- l'eau : la lagune, la flaque, l'eau dans le tonneau et le débord ; des rides autour de ce qui sort de l'eau ---
lag_src = [x for x in (crossing(o) for o in tents[:4]) if x] + [(Vector((cL.x, cL.y, 0)), rL)]
SPILL_END = lift(MOUTH + AXIS * 0.15, 0)
waters = [water('lagune', LAG_C, LAG_A * 1.03, LAG_B * 1.03, srcs=lag_src, seed=1),
          water('flaque', POOL_C, POOL_A * 1.03, POOL_B * 1.03, ang=BYAW, srcs=[(SPILL_END, 0.05)], seed=2)]
in_barrel = crossing(t_barrel, zl + 0.045)
waters.append(water('eau_tonneau', lift(MOUTH - AXIS * 0.17, 0), 0.10, 0.14, ang=BYAW, z=zl + 0.045, srcs=[in_barrel] if in_barrel else (), step=0.008, seed=3))
spill = [lift(MOUTH - AXIS * 0.08, zl + 0.043), lift(MOUTH + AXIS * 0.005, zl + 0.034), lift(MOUTH + AXIS * 0.05, zl + 0.012),
         lift(MOUTH + AXIS * 0.10, WZ + 0.006), lift(MOUTH + AXIS * 0.16, WZ - 0.012)]
waters.append(tongue('debord', lib.smooth_path(spill, 0.006), 0.06, 0.12, 0.030, wet, across))

# --- galets, tonneau debout et sa bouteille, seau, coffret ouvert, pistolet, compas, crabe, coquillage, étoiles ---
rocks = []
for k, (asset, mm, side, d, y, yaw) in enumerate((('namaqualand_boulder_05', 260, -1, 1.10, 0.30, 120), ('namaqualand_boulder_06', 220, -1, 0.20, 0.50, 30),
                                                   ('namaqualand_boulder_06', 200, 1, 0.10, 0.48, 200), ('namaqualand_boulder_05', 160, 1, 1.20, -0.16, 300))):
    rocks += put(asset, f'galet_{k}', 'L', mm, side, d, y, yaw, 0.40)
barrel_d = put('wooden_barrels_01', 'tonneau_d', 'H', f('b1', '720'), 1, f('b1d', '1.00'), f('b1y', '0.26'), 10, 0.0, keep='wooden_barrels_01_barrel01')
props += barrel_d
props += put('wooden_bucket_01', 'seau', 'H', 380, 1, 1.08, -0.38, 40, 0.0)
props += put('lambis_shell', 'coquillage', 'L', 220, -1, 0.85, 0.52, 70, 0.15)
pistol_m = put(None, 'pistolet', 'L', f('pistol', '360'), 1, f('pid', '0.52'), f('piy', '-0.56'), f('piyaw', '-10'), 0.12, path=PISTOL, tilt=(90, 0), flat=(0.21, 0.09))
crab_m = put(None, 'crabe', 'L', f('crab', '360'), -1, f('crd', '0.62'), f('cry', '-0.52'), f('cryaw', '90'), 0.0, path=CRAB)   # sur la plage, devant l'eau


def bottle_on(objs, x, y, mm, yaw):
    """La bouteille de rhum debout sur le couvercle du tonneau : un rayon vertical trouve le dessus du couvercle."""
    p = lib.load(BOTTLE, 'bouteille').rotz(yaw).fit('H', mm)
    # l'étiquette d'origine porte le nom d'un vrai épicier (« S.S. Pierce Co. ») : texture dérivée, seul « RUM » reste
    clean = bpy.data.images.load(os.path.join(lib.ROOT, 'assets', 'derived', 'bottleA_diff_sans_marque.png'))
    for m in {s.material for o in p.meshes for s in o.material_slots if s.material}:
        for n_ in m.node_tree.nodes:
            if n_.type == 'TEX_IMAGE' and any(l.to_socket.name == 'Base Color' for l in n_.outputs['Color'].links): n_.image = clean
    zt = E.ray_hit(objs, Vector((x, y, 5.0)), Vector((0, 0, -1)))
    lo, hi = p.bbox()
    p.root.location += Vector((x - (lo.x + hi.x) / 2, y - (lo.y + hi.y) / 2, (zt.z if zt else 0.72) - lo.z - 0.002))
    bpy.context.view_layer.update()
    return p.meshes


bt = at(1, f('btd', '0.94'), f('bty', '0.20'))
bottle_m = bottle_on(barrel_d, bt.x, bt.y, f('bottle', '280'), f('btyaw', '-30'))


def open_chest(name, mm, side, d, y, yaw, open_deg, sink=0.03):
    """Le coffret ouvert sur sa charnière, plein de doublons (le tas de la pièce 01 en petit), un peu enfoncé dans le sable."""
    c = at(side, d, y)
    p = lib.load(lib.ph('treasure_chest'), name)
    body, lid = p.part('treasure_chest_bottom'), p.part('treasure_chest_lid')
    p.fit('L', mm)
    blo, bhi = lib.bbox([body]); llo, lhi = lib.bbox([lid])
    lib.rotate_about(lid, Vector((0, lhi.y, llo.z + 0.0015)), 'X', -open_deg)
    ax, by, rim = (bhi.x - blo.x) / 2 - 0.012, (bhi.y - blo.y) / 2 - 0.011, bhi.z
    cx, cy = (blo.x + bhi.x) / 2, (blo.y + bhi.y) / 2
    rnd_h = random.Random(5); lumps = [(rnd_h.uniform(-ax, ax), rnd_h.uniform(-by, by), rnd_h.uniform(-0.004, 0.007)) for _ in range(9)]

    def hz(x, y):
        u, v = (x - cx) / ax, (y - cy) / by
        h = 0.034 * max(0.0, 1 - 0.75 * u * u - 0.9 * v * v) ** 0.8 + sum(a * math.exp(-((x - lx - cx) ** 2 + (y - ly - cy) ** 2) / 0.0006) for lx, ly, a in lumps)
        return rim + 0.002 + max(0.0, h)
    heap = T.heightfield(f'{name}_tas', cx - ax, cx + ax, cy - by, cy + by, 0.008, hz, mat=lib.principled('masse_or', (0.30, 0.19, 0.06), 1.0, 0.55))
    T.scatter(heap, COIN_SET, 0.019, layers=((-0.004, 0, 0.55), (0.0, 1, 0.32)), seed=2)
    heap.parent = p.root; heap.matrix_parent_inverse = p.root.matrix_world.inverted()   # suit le coffret sans prendre son échelle
    p.objs.append(heap)
    p.rotz(yaw)
    blo, bhi = lib.bbox([body]); rr = 0.5 * min(bhi.x - blo.x, bhi.y - blo.y)
    p.root.location += Vector((c.x - (blo.x + bhi.x) / 2, c.y - (blo.y + bhi.y) / 2, ground_z(c.x, c.y, rr * 0.9) - blo.z - sink))
    bpy.context.view_layer.update()
    placed.append((name, c.xy, rr))
    return p.meshes, heap, c, Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Vector((0, -1, 0)), rr, lib.bbox([body])[1].z, by + 0.011


COIN_SET = T.coin_set([(COINS[0], 38.0), (COINS[1], 35.0)])
for o in COIN_SET.objects: o.location.z = -200                                      # la source des instances, hors de toutes les vues
chest_m, heap, CH_C, CH_F, CH_R, CH_RIM, CH_HD = open_chest('coffret', f('chest', '320'), 1, f('chd', '0.14'), f('chy', '-0.30'), f('chyaw', '-30'), f('chopen', '100'))
props += chest_m
# un collier de perles qui déborde du coffret : sur l'or, par-dessus le bord, le long de la face, puis sur le sable
side_ = Vector((-CH_F.y, CH_F.x, 0))
on_heap = lambda q: (E.ray_hit([heap], Vector((q.x, q.y, 5.0)), Vector((0, 0, -1))) or Vector((0, 0, CH_RIM))).z
pp = [CH_C + CH_F * 0.01 + side_ * 0.03, CH_C + CH_F * (CH_HD + 0.004) + side_ * 0.05, CH_C + CH_F * (CH_HD + 0.013) + side_ * 0.06,
      CH_C + CH_F * (CH_HD + 0.045) + side_ * 0.09, CH_C + CH_F * (CH_HD + 0.07) + side_ * 0.16]       # vers le dehors : côté passage, le sable s'arrondit
pz = [on_heap(pp[0]) + 0.004, CH_RIM + 0.009, CH_RIM - 0.075, E.surface_z(mounds, pp[3].x, pp[3].y) + 0.005, E.surface_z(mounds, pp[4].x, pp[4].y) + 0.005]
pearls = T.pearls('perles_coffret', lib.smooth_path([Vector((q.x, q.y, z_)) for q, z_ in zip(pp, pz)], 0.006), d_mm=11)
props.append(pearls)
# le compas qui a mené au trésor, posé ouvert sur les doublons
cmp = lib.load(lib.ph('seadogs_compass'), 'compas')
cmp.root.rotation_euler = (math.radians(10), math.radians(-8), math.radians(f('coyaw', '-60')))
cmp.fit('W', f('compass', '120'))
q = CH_C + CH_F * 0.02 + Vector((-CH_F.y, CH_F.x, 0)) * f('coside', '0.06')
zt = E.ray_hit([heap], Vector((q.x, q.y, 5.0)), Vector((0, 0, -1)))
lo, hi = cmp.bbox()
cmp.root.location += Vector((q.x - (lo.x + hi.x) / 2, q.y - (lo.y + hi.y) / 2, (zt.z if zt else 0.3) - lo.z - 0.01)); bpy.context.view_layer.update()
scans = crab_m + pistol_m + bottle_m + cmp.meshes                                # les scans et modèles Sketchfab : au trait, contour seul
props += scans
for o in rocks + props: lib.cut_below(o, 0.0)                                      # rien sous le sol


def doubloons(name, c, n, spread, seed):
    """Doublons tombés sur le sable (les photos Smithsonian du coffre, pièce 01) : de travers, à moitié enfoncés ; ceux qui
    tombent dans l'eau se voient au fond, sous la résine. Aucun hors du socle."""
    rnd_c = random.Random(seed); out = []
    for i in range(n):
        a = rnd_c.uniform(0, 2 * math.pi); rr = spread * math.sqrt(rnd_c.random())
        x, y = c.x + rr * math.cos(a), c.y + rr * math.sin(a)
        if E.surface_z(mounds, x, y, None) is None: continue
        o = lib.link(T.coin(f'{name}_{i}', COINS[i % 2], rnd_c.uniform(38, 44), 3.2))
        nrm = Vector((rnd_c.uniform(-0.3, 0.3), rnd_c.uniform(-0.3, 0.3), 1)).normalized()
        o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(nrm) @ Quaternion((0, 0, 1), rnd_c.uniform(0, 2 * math.pi))
        o.location = (x, y, E.surface_z(mounds, x, y) + 0.0008)
        out.append(o)
    placed.append((name, c.xy, spread))
    return out


smalls = [sand_star('etoile_g', at(-1, 0.18, -0.54), f('star1', '0.17'), 10), sand_star('etoile_d', at(1, f('s2d', '0.85'), f('s2y', '-0.52')), f('star2', '0.15'), 40)]
smalls += doubloons('pieces', CH_C + Vector((-CH_F.y, CH_F.x, 0)) * (CH_R + 0.07), 12, 0.07, 5)    # glissés vers la flaque, quelques-uns sous l'eau
smalls.append(hat_p)
smalls += doubloons('pieces_lagune', at(-1, 0.30, -0.10), 9, 0.08, 11)          # le trésor du pirate au fond de la lagune, sous la résine
smalls += doubloons('pieces_allee', at(1, 0.12, -0.58), 7, 0.06, 13)             # et des pièces qui ont roulé vers l'allée
for k, (d, y, col, ior, r_) in enumerate(((0.24, -0.46, (0.85, 0.02, 0.04), 1.76, 18), (0.34, -0.42, (0.03, 0.55, 0.16), 1.58, 15),
                                           (0.28, -0.60, (0.03, 0.10, 0.75), 1.77, 16), (0.20, -0.55, (0.45, 0.10, 0.65), 1.54, 14))):
    q = at(1, d, y); zs_ = E.surface_z(mounds, q.x, q.y, None)
    if zs_ is None or zs_ < 0.03: print('PIERRE HORS DU SABLE', k); continue       # rien au bord du socle ni sur la dalle
    gm = T.gem(f'gemme_{k}', r_, col, ior)                                         # des pierres tombées avec le collier
    gm.location = (q.x, q.y, zs_ + 0.004); gm.rotation_euler = (0.3 * k, -0.2, k)
    smalls.append(gm)
cc = at(-1, f('coild', '1.05'), f('coily', '-0.44'))                               # un rouleau de cordage au coin avant
placed.append(('rouleau', cc.xy, 0.18))
on_sand = lambda x, y, h: Vector((x, y, E.surface_z(mounds, x, y) + h))          # le cordage suit le sable, il ne flotte pas
for t in range(4):
    rr = 0.17 - 0.027 * t
    smalls.append(lib.rope(f'rouleau_{t}', [on_sand(cc.x + math.cos(a) * rr, cc.y + math.sin(a) * rr * 0.9, 0.010 + 0.006 * t)
                                            for a in [j * 2 * math.pi / 40 for j in range(41)]], 0.012, hemp))
smalls.append(lib.rope('rouleau_bout', lib.smooth_path([on_sand(cc.x + 0.17, cc.y, 0.010), on_sand(cc.x + 0.25, cc.y + 0.10, 0.010), on_sand(cc.x + 0.20, cc.y + 0.22, 0.010)], 0.01), 0.012, hemp))
# « GARE AU KRAKEN » : une planchette sur un piquet planté au bord de la lagune, tournée vers les joueurs
KS_C = at(-1, f('ksd', '1.12'), f('ksy', '0.14')); KS_Z = E.surface_z(mounds, KS_C.x, KS_C.y)
Mk = (Matrix.Translation(KS_C + Vector((0, 0, KS_Z + f('ksh', '0.50')))) @ Matrix.Rotation(math.radians(f('ksyaw', '-22')), 4, 'Z')
      @ Matrix.Rotation(math.radians(6), 4, 'Y'))
board_k = lib.box('planchette', (-0.20, -0.012, -0.07), (0.20, 0.012, 0.07), boards, bevel_mm=4)
cream = lib.principled('lettres_peintes', srgb('#efe8d8'), 0.0, 0.5)
word = text_line('gare_au_kraken', A.get('ktext', 'GARE AU KRAKEN'), 0.05, font, maxw=0.34, y=-0.012, relief=0.003, mat=cream)
for o in (board_k, word): o.data.transform(Mk)
stake_p = Mk @ Vector((0, 0.036, 0))
smalls += [board_k, word, lib.cyl('piquet', (stake_p.x, stake_p.y, KS_Z - 0.05), (stake_p.x, stake_p.y, KS_Z + f('ksh', '0.50') + 0.06), 0.022, boards, verts=12, bevel_mm=3)]
placed.append(('panneau_kraken', KS_C.xy, 0.03))
# sur la planchette, un tricorne resté accroché : celui d'un pirate qui n'a pas lu l'avertissement. Il flottait d'abord
# dans la lagune : noir sur l'eau sombre, on n'y lisait qu'une tache.
hat_l = tricorne('tricorne_panneau', f('hatlw', '0.26'))
kt = Mk @ Vector((f('hkx', '0.06'), 0, 0.07))
set_on(hat_l, Matrix.Translation((kt.x, kt.y, 0)) @ Matrix.Rotation(math.radians(f('ksyaw', '-22') + f('hkyaw', '15')), 4, 'Z')
       @ Matrix.Rotation(math.radians(f('hktilt', '-14')), 4, 'Y'), kt.z - 0.03)
smalls.append(hat_l)
# --- la mer monte sur les poteaux : étoiles de mer plaquées sur le bois, balanes au pied du poteau gauche ---
shellc = lib.principled('balanes', srgb('#a39886'), 0.0, 0.75)


def post_star(name, post, c, phi, z, D, rot):
    """L'étoile de mer scannée plaquée sur un poteau : chaque sommet suit la surface réelle du bois (une grille de rayons
    vers l'axe), les bras épousent la courbure, le dessous enfoncé de 3 mm."""
    src = star_source(); me = src.data.copy(); me.name = name
    me.transform(Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Scale(D, 4))
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    q0, _ = on_post(post, c, phi, z); rc = (q0 - Vector((c.x, c.y, z))).length
    ga = np.linspace(phi - 0.7 * D / rc, phi + 0.7 * D / rc, 13); gz = np.linspace(z - 0.7 * D, z + 0.7 * D, 13)
    tab = np.array([[(on_post(post, c, a_, z_)[0] - Vector((c.x, c.y, z_))).length for a_ in ga] for z_ in gz])
    ang = phi + co[:, 0] / rc; zz = z + co[:, 1]
    ia = np.clip((ang - ga[0]) / (ga[-1] - ga[0]) * 12, 0, 11.999); iz = np.clip((zz - gz[0]) / (gz[-1] - gz[0]) * 12, 0, 11.999)
    i0, j0 = ia.astype(int), iz.astype(int); fa, fz = ia - i0, iz - j0
    rs = (tab[j0, i0] * (1 - fa) * (1 - fz) + tab[j0, i0 + 1] * fa * (1 - fz) + tab[j0 + 1, i0] * (1 - fa) * fz + tab[j0 + 1, i0 + 1] * fa * fz)
    rad = rs + co[:, 2] - 0.003
    new = np.stack([c.x + rad * np.cos(ang), c.y + rad * np.sin(ang), zz], 1)
    me.vertices.foreach_set('co', new.ravel()); me.update()
    return lib.link(bpy.data.objects.new(name, me))


sea = []
for k, (pi_, phi, z, D, rot) in enumerate(((0, -105, 1.33, 0.15, 15), (0, -130, 1.02, 0.14, 70))):       # sous les ligatures de la potence
    sea.append(post_star(f'etoile_poteau_{k}', posts[pi_], cL if pi_ == 0 else cR, math.radians(phi), z, D, rot))
rnd_b = random.Random(21)
wrapped = [(p, arm_profile(i / (len(pts_w) - 1), WR0, 'wd') / 2) for i, p in enumerate(pts_w)]
for k in range(34):                                                                  # balanes en grappe juste au-dessus de l'eau, hors du tentacule
    ang = math.radians(rnd_b.uniform(-200, -40)); z = WZ + 0.015 + 0.22 * rnd_b.random() ** 1.6; r_ = rnd_b.uniform(0.006, 0.012)
    q, d = on_post(posts[0], cL, ang, z, -0.004)
    if min((q - p).length - w for p, w in wrapped) < 0.02: continue
    bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=r_, radius2=r_ * 0.45, depth=r_ * 1.1, location=q + d * (r_ * 0.55))
    o = bpy.context.active_object; o.name = f'balane_{k}'; o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d); o.data.materials.append(shellc); sea.append(o)
smalls += sea

# ---------- un filet de pêche pendu à trois clous devant le poteau droit, trois flotteurs de verre, une étoile prise dedans ----------
# Mailles en losanges, simulé (tissu) contre le poteau : il retombe en festons entre les clous et épouse le bois ; chaque
# arête devient une ficelle. Il reste devant le poteau, jamais du côté du passage, à côté de la lanterne, sous la ligature
# des sabres et au-dessus du coffret.
NET_W, NET_H = f('netw', '0.34'), f('neth', '0.70')
NS = NET_W / 8                                                                      # les trois clous tombent sur des nœuds de la maille
NET_TOP, NET_PHI = f('nettop', '1.46'), math.radians(f('netphi', '-75'))
RN = rR + 0.014
NAILS = (NS, NET_W / 2, NET_W - NS)                                               # un nœud des coins n'a pas de maille sous lui


def sag(u):
    """Le bord haut retombe en festons entre les clous, et tout le filet en dessous avec lui : une grille tendue à plat
    faisait un treillage de jardin."""
    for a_, b_ in zip(NAILS[:-1], NAILS[1:]):
        if a_ <= u <= b_: return f('netsag', '0.08') * max(0.0, math.sin(math.pi * (u - a_) / (b_ - a_))) ** 1.4   # un sinus à -1e-17 rendait un complexe
    return 0.0


rnd_n = random.Random(31)
bm = bmesh.new(); vid, uvv = {}, {}
na = int((NET_W + NET_H) / NS) + 2
for a in range(-na, na + 1):
    for b in range(-na, na + 1):
        u, v = (a + b) * NS / 2, (a - b) * NS / 2
        if -1e-6 <= u <= NET_W + 1e-6 and -1e-6 <= v <= NET_H + 1e-6:
            uj, vj = (u, v) if v < 1e-3 else (u + rnd_n.uniform(-0.005, 0.005), v + rnd_n.uniform(-0.004, 0.006))   # mailles nouées à la main
            ph = NET_PHI + (uj - NET_W / 2) / RN
            vid[a, b] = bm.verts.new((cR.x + RN * math.cos(ph), cR.y + RN * math.sin(ph), NET_TOP - vj - sag(uj))); uvv[a, b] = (u, v)
tears = [(0.24, 0.38, 0.06), (0.08, 0.54, 0.05)]                                   # deux accrocs
for (a, b) in vid:
    q = [vid.get(k) for k in ((a, b), (a + 1, b), (a + 1, b + 1), (a, b + 1))]
    if not all(q): continue
    uc, vc = (a + b + 1) * NS / 2, (a - b) * NS / 2
    if any(math.hypot(uc - tu, vc - tv) < tr for tu, tv, tr in tears): continue
    if vc > NET_H - 0.16 and rnd_n.random() < 0.4: continue                          # le bas effiloché
    bm.faces.new(q)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
uv_of = {v: uvv[k] for k, v in vid.items() if v.is_valid}
bm.verts.index_update()
UV0 = [None] * len(bm.verts)
for v, uv in uv_of.items(): UV0[v.index] = uv
me = bpy.data.meshes.new('filet'); bm.to_mesh(me); bm.free()
net = lib.link(bpy.data.objects.new('filet', me))
PINS = [i for i, (u, v) in enumerate(UV0) if v < 1e-3 and min(abs(u - n_) for n_ in NAILS) < NS * 0.3]
assert len(PINS) == 3, f'filet : {len(PINS)} clous au lieu de 3, il tomberait'
net.vertex_groups.new(name='pin').add(PINS, 1.0, 'REPLACE')
cmod = posts[1].modifiers.new('collision', 'COLLISION'); posts[1].collision.thickness_outer = 0.006; posts[1].collision.cloth_friction = 5.0
cm = net.modifiers.new('filet_tissu', 'CLOTH'); cs = cm.settings
cs.quality = 6; cs.mass = 0.05; cs.air_damping = 1.0
cs.tension_stiffness = cs.compression_stiffness = 12.0; cs.shear_stiffness = 0.5; cs.bending_stiffness = 0.02
cs.vertex_group_mass = 'pin'; cm.collision_settings.distance_min = 0.006
sc = bpy.context.scene; NF = int(A.get('net_frames', '60'))
sc.frame_start, sc.frame_end = 1, NF; cm.point_cache.frame_start, cm.point_cache.frame_end = 1, NF
for fr_ in range(1, NF + 1): sc.frame_set(fr_)
me2 = bpy.data.meshes.new_from_object(net.evaluated_get(bpy.context.evaluated_depsgraph_get()))
net.modifiers.remove(cm); old = net.data; net.data = me2; bpy.data.meshes.remove(old)
posts[1].modifiers.remove(cmod)
sc.frame_set(1); bpy.context.view_layer.update()
P_NET = [v.co.copy() for v in net.data.vertices]
print('FILET', len(P_NET), 'noeuds, de', round(min(p.z for p in P_NET) * 1000), 'à', round(max(p.z for p in P_NET) * 1000),
      ', avance vers le passage', round(((cR.x - rR) - min(p.x for p in P_NET)) * 1000), 'mm')
twine = lib.principled('ficelle', srgb('#7a6040'), 0.0, 0.9)
net.data.materials.append(twine)
wf = net.modifiers.new('ficelle', 'WIREFRAME'); wf.thickness = f('twine', '0.005'); wf.use_even_offset = True; wf.use_relative_offset = False
E.apply_modifiers(net)
for pl in net.data.polygons: pl.use_smooth = True
net_nails = []
for k, n_ in enumerate(NAILS):                                                     # les trois clous, têtes dehors
    i = min(range(len(UV0)), key=lambda i: (UV0[i][0] - n_) ** 2 + UV0[i][1] ** 2)
    p = P_NET[i]; o_ = Vector((p.x - cR.x, p.y - cR.y, 0)).normalized()
    net_nails.append(lib.cyl(f'clou_filet_{k}', p - o_ * 0.012, p + o_ * 0.010, 0.008, iron, verts=16, bevel_mm=1.5))


def net_at(u, v):
    """Le nœud du filet simulé le plus proche de (u, v), en mètres depuis son coin haut gauche, et la direction qui sort du poteau."""
    i = min(range(len(UV0)), key=lambda i: (UV0[i][0] - u) ** 2 + (UV0[i][1] - v) ** 2)
    p = P_NET[i]
    return p, Vector((p.x - cR.x, p.y - cR.y, 0)).normalized()


floats = []
for k, (u, v, rf, hx) in enumerate(((0.07, 0.41, 0.062, '#2f7a42'), (0.22, 0.46, 0.056, '#9a6a1e'), (0.15, 0.24, 0.050, '#2b6a7c'),
                                    (0.20, 0.60, 0.046, '#8f3a2a'))):                  # loin de la lanterne, sur la gauche du filet
    p, out_ = net_at(u, v)
    c_ = p + out_ * (rf + 0.008) - Vector((0, 0, rf * 0.3))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=rf, location=c_)
    s_ = bpy.context.active_object; s_.name = f'flotteur_{k}'
    s_.data.materials.append(lib.principled(f'verre_flotteur_{k}', srgb(hx), 0.0, 0.08, **{'Transmission Weight': 0.7, 'IOR': 1.5}))
    for pl in s_.data.polygons: pl.use_smooth = True
    e2 = Vector((0, 0, 1)); e3 = out_.cross(e2); rr_ = rf + 0.0035
    circle = lambda ea, eb: [c_ + (ea * math.cos(a_) + eb * math.sin(a_)) * rr_ for a_ in [j * 2 * math.pi / 48 for j in range(49)]]
    floats += [s_, lib.tube(f'resille_{k}_0', circle(out_, e3), 0.0035, twine, res=2), lib.tube(f'resille_{k}_1', circle(out_, e2), 0.0035, twine, res=2),
               lib.tube(f'resille_{k}_2', circle(e3, e2), 0.0035, twine, res=2), lib.tube(f'attache_{k}', [c_ + e2 * rr_, p + Vector((0, 0, 0.004))], 0.004, twine, res=2)]
p, out_ = net_at(0.20, 0.22)
me_s = star_source().data.copy(); me_s.name = 'etoile_filet'
me_s.transform(Matrix.Translation(p + out_ * 0.006) @ Vector((0, 0, 1)).rotation_difference(out_).to_matrix().to_4x4()
               @ Matrix.Rotation(math.radians(30), 4, 'Z') @ Matrix.Scale(f('starnet', '0.13'), 4))
smalls += [net, lib.link(bpy.data.objects.new('etoile_filet', me_s))] + floats + net_nails
bpy.data.objects.remove(star_source())

bpy.context.view_layer.update()                                                     # les rotations des clous, pièces et balanes posées avant la coupe
for o in smalls + tents: lib.cut_below(o, 0.0)
for i in range(len(placed)):
    for j in range(i + 1, len(placed)):
        (na, ca, ra), (nb, cb, rb) = placed[i], placed[j]
        if (Vector(ca) - Vector(cb)).length < ra + rb - 0.005: print('CHEVAUCHE', na, nb, round(((Vector(ca) - Vector(cb)).length - ra - rb) * 1000))

# ---------- mesure : rien au-dessus de 2,10, rien dans le passage ----------
garni = waters + tents + ships + smalls
piece = structure + potence + enseigne + crown + lanterns + mounds + rocks + props + garni
bpy.context.view_layer.update()
lo, hi = lib.bbox(piece)
TOP = hi.z
lv = [v for v in lib.verts_world([mounds[0]]) if v.z > 0.003]; rv = [v for v in lib.verts_world([mounds[1]]) if v.z > 0.003]
FLOOR_W = min(v.x for v in rv) - max(v.x for v in lv)


def world_co(o):
    co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    M = np.array(o.matrix_world); return co @ M[:3, :3].T + M[:3, 3]


# Ce que chaque pièce avance dans le passage au-dessus du sol, au-delà de la face intérieure du poteau de son côté. Les
# ligatures font le tour des poteaux : elles comptent avec eux.
X_IN = (cL.x + rL, cR.x - rR)
reach = []
for o in piece:
    if o in posts or o in caps or o in mounds or o.name.startswith('ligature'): continue
    co = world_co(o); co = co[co[:, 2] > 0.05]
    if not len(co): continue
    left = co[:, 0].mean() < 0
    r_ = co[:, 0].max() - X_IN[0] if left else X_IN[1] - co[:, 0].min()
    if r_ > -0.03: reach.append((round(r_ * 1000), o.name, 'g' if left else 'd'))
reach.sort(reverse=True)
IN_G = max([r_ for r_, n_, s_ in reach if s_ == 'g'] + [0]) / 1000
IN_D = max([r_ for r_, n_, s_ in reach if s_ == 'd'] + [0]) / 1000
PASS_MIN = CLEAR_W - IN_G - IN_D
highest = sorted(((round(lib.bbox([o])[1].z * 1000), o.name) for o in piece if lib.bbox([o])[1].z > MAX_H - 0.15), reverse=True)
print('EMPRISE', [round(v * 1000) for v in (hi - lo)], [round(v * 1000) for v in (*lo, *hi)])
for o in piece:
    l, h = lib.bbox([o])
    if l.z < -0.003: print('SOUS LE SOL', o.name, [round(v * 1000) for v in (*l, *h)])
print('HAUT', round(TOP * 1000), 'pour', round(MAX_H * 1000), 'TROP HAUT' if TOP > MAX_H else 'ok', '| les plus hauts', highest[:6])
print('PASSAGE entre poteaux', round(CLEAR_W * 1000), 'au plus serré', round(PASS_MIN * 1000), 'entre socles au sol', round(FLOOR_W * 1000),
      '| DANS LE PASSAGE', [x for x in reach if x[0] > 0][:6], '| au ras', [x for x in reach if x[0] <= 0][:6])
el_, eh_ = lib.bbox(enseigne); pl_, ph_ = lib.bbox(potence)
print('ENSEIGNE', [round(v * 1000) for v in (*el_, *eh_)], '| potence', [round(v * 1000) for v in (*pl_, *ph_)], '| socle gauche jusqu\'à x', round(lib.bbox([mounds[0]])[0].x * 1000),
      '| tentacule du poteau haut', round(size(tents[3])[1].z * 1000), '| bras du tonneau haut', round(size(t_barrel)[1].z * 1000))
if A.get('measure'): sys.exit(0)

# ---------- studio et rendu ----------
lib.studio('studio_small_09', f('env', '0.22'), rot=40)
c = Vector((0, 0, 1.6))
lib.area('key', (2.6, -5.4, 4.6), c, 1900, 1.2, (1.0, 0.93, 0.84))
lib.area('rim', (-3.8, 4.2, 4.0), c, 1200, 1.8, (0.88, 0.94, 1.0))
lib.area('fill', (-5.2, -3.4, 1.8), c, 280, 3.5)
lib.shadow_catcher(40)
dev = lib.cycles(W, H, SAMPLES, exposure=f('exposure', '0'))
print('DEVICE', dev)
cam = lib.camera(f('lens', '55'))
E.frame_tight(cam, piece, az=f('az', '-22'), el=f('el', '11'), margin=0.04)
if not A.get('lines-only'):
    lib.render(os.path.join(OUT, 'hero.png'), white=True)
    if A.get('close'):                                                             # l'enseigne et sa potence, puis la tête de mort
        E.frame_tight(cam, enseigne + potence + lantern_g + [hat_p], az=f('caz', '-14'), el=f('cel', '4'), margin=0.06)
        lib.render(os.path.join(OUT, 'gros-plan.png'), white=True)
        E.frame_tight(cam, crown, az=f('kaz', '-8'), el=f('kel', '8'), margin=0.08)          # de face : les deux poignées de sabre
        lib.render(os.path.join(OUT, 'gros-plan-crane.png'), white=True)
    if A.get('bases'):                                                             # contrôle des petites choses, un socle à la fois
        for k, mb in enumerate(mounds):
            near = [o for o in garni + props + rocks if (lib.bbox([o])[0].x < 0) == (k == 0) and lib.bbox([o])[0].z < 1.2]
            E.frame_tight(cam, [mb] + near, az=f('baz', '-22'), el=f('bel', '24'), margin=0.04)
            lib.render(os.path.join(OUT, f'socle-{"gd"[k]}.png'), white=True)

# ---------- les vues au trait : scans et sculptures au contour seul, allégés ----------
if not A.get('nolines'):
    for o in lights: o.hide_render = True
    for o in rocks:
        E.merge(o, 0.0004 / max(o.matrix_world.to_scale()))
    E.decimated(rocks, 0.25)
    E.decimated([skull], 0.30)
    E.decimated(tents, 0.03); E.decimated(crab_m, 0.05)
    E.decimated(ships, 0.08)                                                       # 240 000 faces de gréement sur 400 px : 7 min de Freestyle
    E.decimated([o for o in smalls if o.name.startswith('etoile')], 0.15)
    heap.modifiers['semis'].show_render = False                                    # le tas sans ses doublons semés : du bruit au plan
    for o in waters[:3]:                                                           # l'eau au trait : un seul polygone plat. Ses 46 000
        zm = sum(v.co.z for v in o.data.vertices) / len(o.data.vertices)          # facettes vues par la tranche faisaient chacune un
        for v in o.data.vertices: v.co.z = zm                                      # contour (12 Go, la vue de face jamais finie)
        o.data.update()
        dm = o.modifiers.new('plan', 'DECIMATE'); dm.decimate_type = 'DISSOLVE'; dm.angle_limit = math.radians(5)
    marks = lib.marks_mm(charpente=structure, poteaux=posts, poteau_gauche=groups[0], poteau_droit=groups[1], potence=potence, espar=[arm],
                         enseigne=enseigne, panneau=planks, lettres=letters, couronne=crown, crane=skull, tricorne=hat, sabres=sabres,
                         lanternes=lanterns, lanterne_g=lantern_g, lanterne_d=lantern_d, socles=mounds, galets=rocks, accessoires=props,
                         eau=waters, tentacules=tents, tentacule_poteau=[o for o in tents if o.name.startswith('tentacule_poteau')], navires=ships,
                         filet=[net] + floats, tricorne_poteau=[hat_p], tricorne_panneau=[hat_l], bras_tonneau=[t_barrel],
                         passage_l=CLEAR_W, passage_min=PASS_MIN, passage_sol=FLOOR_W, haut=TOP, plafond=MAX_H, poteau_d=rL + rR)
    lib.line_views(OUT, piece, views=tuple(A.get('views', 'front,left,top').split(',')), marks=marks,
                   outline_only=rocks + [skull, hat, heap, hat_l, hat_p, net] + ships + tents + scans + [o for o in smalls if o.name.startswith('etoile')]
                   + [o for o in props if o.name.startswith('lambis')])
print('OK', OUT)
