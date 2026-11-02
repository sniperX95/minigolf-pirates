# Pièce 16, l'entrée du minigolf : sa porte double et ses abords. Fun Galaxy, par Movsar le 2026-10-27 : « les portes font
# 1 m 80, donc 90 cm par porte, comme celles du laser game à Libramont ; il faut que tu fasses les portes aussi, et les
# alentours : tu as 40 cm des deux côtés pour la déco », le tout sous 2,10 (« hauteur max pour l'entrée, donc la porte et
# tout »). Les deux battants sont de planches debout, pentures de fer en fer de lance, clous de fer, un hublot cerclé de
# laiton chacun ; le nom sculpté et doré (police Pirata One, OFL) sur deux demi-enseignes encadrées de cordage qui se
# rejoignent porte fermée (une tête de mort sur tibias entre les hublots, essayée, était « nulle » et « super moche ») ;
# une poignée en anneau sous une petite tête de mort de fer (« Human skull FREE », Roxyjungle, Sketchfab, CC BY). La mer
# monte du bas des portes, trois rangs de vagues sculptées et leur écume de bulles ; deux tentacules du kraken (« Octopus Tentacle », Daniel
# Gryningstjerna, CC BY) en sortent et montent en bas-relief, son œil regarde par le hublot droit (Movsar : « décor plus les
# portes », « plus de grosse chose sur la porte, pas des petits trucs », « garde les tentacules mais autre chose de
# stylé »). Tout ce qui est monté sur un battant tient dans 45 mm devant ses
# planches. De chaque côté, dans 40 cm dont les 7 premiers restent libres
# (un battant ouvert à 90° vers le hall y passe avec son relief) : un pieu du ponton Poly Haven (« Modular Wooden Pier », CC0) ligaturé au cordage, au pied un petit socle
# de sable garni. À gauche le pieu porte un tricorne de cuir usé (« Tricorn », Benjamin Huguenin, CC BY), une lanterne, le
# petit panneau « GARE AU KRAKEN » tourné vers le tentacule, des étoiles de mer (« Cushion Sea Star », RISD Nature Lab, CC BY) ;
# un crabe (« King Crab », Auckland Museum, CC BY) au pied. À droite la tête de mort coiffée du même tricorne teint en noir sur deux sabres
# croisés (Poly Haven, CC0), un filet de pêche et ses flotteurs (simulé en tissu), au pied le coffret ouvert plein de
# doublons. Le mur et la baie ne sont là que pour le rendu. Les versions d'avant (portique de 5 m à 3,62 puis 2,99, puis
# poteaux et potence à 2,01) sont dans out/blender-retirees/.
#   blender -b -Y --factory-startup -P tools/blender/scenes/porte.py -- [--out dir] [--size 2000x1500] [--samples 256]
#       [--nolines] [--lines-only] [--measure] [--close] [--textg "LIGNE 1|LIGNE 2"] [--textd "LIGNE 1|LIGNE 2"] [--noflip]
import sys, os, math, random, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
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
HAT = os.path.join(SF, '05360cf92138434d87fddbf5d504d8a1', 'model.glb')        # Tricorn, Benjamin Huguenin, CC BY 4.0 : cuir usé, cousu
CRAB = os.path.join(SF, 'ba482cf822e84d11950924b79ea8ed5b', 'model.glb')       # King Crab, Auckland Museum, CC BY 4.0
STAR = os.path.join(SF, 'dbcc468ad62949529bd8031b06434765', 'model.glb')       # Cushion Sea Star, RISD Nature Lab, CC BY 4.0
COINS = [os.path.join(lib.DL, 'commons', 'coins', p) for p in ('Spain_1687_8_Escudo.jpg', 'Portugal_1729_8_Escudos.jpg')]   # Smithsonian, domaine public
FONT2 = A.get('font2', 'C:/Windows/Fonts/georgiab.ttf')     # la petite ligne en romain : en gothique, « MINI » n'est qu'une rangée de jambages
DW, DH, SIDE = f('baie', '1.80'), f('plafond', '2.10'), f('cote', '0.40')   # la baie (deux battants de 0,90), sa hauteur qui plafonne tout le décor, la place de chaque côté
CLR, RELMAX = f('clr', '0.07'), f('relmax', '0.045')   # contre chaque battant, 7 cm sans décor ; ce qui est monté sur un battant, 45 mm au plus devant lui
YF, LT = f('yf', '0.02'), f('lt', '0.05')                                    # la face avant des battants, 2 cm en retrait du nu du mur, et leur épaisseur
LINES_G = A.get('textg', 'LE REPAIRE|MINI-').split('|')
LINES_D = A.get('textd', 'DES PIRATES|GOLF').split('|')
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
    """Têtes de clous en colonne sur une ferrure ou une planche, côté face (-Y)."""
    return [lib.cyl(f'{name}_{i}', (x, y, z), (x, y - 0.005, z), r, mat, verts=16, bevel_mm=1.5) for i, z in enumerate(zs)]


def nails_x(name, xs, y, z, mat, r=0.010):
    """Têtes de clous en ligne sur une penture, côté face (-Y)."""
    return [lib.cyl(f'{name}_{i}', (x, y, z), (x, y - 0.006, z), r, mat, verts=16, bevel_mm=1.5) for i, x in enumerate(xs)]


def srgb(h):
    """Couleur hexadécimale sRGB vers le linéaire de Blender."""
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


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


def turn_grain(mat):
    """Sur une face avant, le veinage de la texture de planches monte selon Z ; tourné d'un quart de tour, il court selon X."""
    mp = next(n for n in mat.node_tree.nodes if n.type == 'MAPPING')
    mp.inputs['Rotation'].default_value = (0, math.radians(90), 0)
    return mat


def text_line(name, body, height, fnt, spacing, maxw, y, relief, mat):
    """Une ligne de lettres en relief sur une face avant (le plan y) : haute de height au plus, large de maxw au plus,
    centrée sur l'origine en x et en z."""
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.font = fnt; cu.size = 1.0; cu.space_character = spacing
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.05; cu.bevel_depth = 0.008; cu.bevel_resolution = 2
    o = lib.link(bpy.data.objects.new(name, cu)); o.rotation_euler = (math.radians(90), 0, 0)
    cu.materials.append(mat)
    bpy.context.view_layer.update()
    o = bake(lib.to_mesh(o))
    lo, hi, d = size(o)
    k = min(height / d.z, maxw / d.x)
    o.data.transform(Matrix.Translation(-(lo + hi) / 2))
    o.data.transform(Matrix.Diagonal((k, relief / d.y, k, 1)))
    o.data.transform(Matrix.Translation(Vector((0, y - relief / 2 + 0.002, 0))))
    return o


def world_co(o):
    co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    M = np.array(o.matrix_world); return co @ M[:3, :3].T + M[:3, 3]


def vbox(objs):
    """La boîte monde d'objets prise à leurs sommets. Celle de lib.bbox, faite des coins de chaque boîte locale, gonfle dès
    qu'un objet est tourné : le tricorne de travers du pieu gauche y sortait des 40 cm de 14 mm."""
    co = np.concatenate([world_co(o) for o in objs if o.type == 'MESH' and len(o.data.vertices)])
    return Vector(co.min(0)), Vector(co.max(0))


def marks_v(**named):
    """Comme lib.marks_mm, les boîtes prises aux sommets (vbox)."""
    out = {}
    for k, v in named.items():
        if isinstance(v, (int, float)): out[k] = round(v * 1000, 1); continue
        lo_, hi_ = vbox(v if isinstance(v, (list, tuple)) else [v])
        out[k] = [round(c * 1000, 1) for c in (*lo_, *hi_)]
    return out


def relief(o, y0, depth):
    """Ramène un modèle en bas-relief contre une face avant (le plan y0) : sa saillie devant elle, depth au plus. Ouvert à
    90°, un battant porte ce relief contre le côté (vers le hall) ou dans la baie (vers la salle)."""
    front = y0 - world_co(o)[:, 1].min()
    if front > depth:
        o.data.transform(Matrix.Translation(Vector((0, y0, 0))) @ Matrix.Diagonal((1, depth / front, 1, 1)) @ Matrix.Translation(Vector((0, -y0, 0))))
    return o


def torus(name, c, R, r, mat, axis='Y'):
    """Un anneau (hublot, poignée) de grand rayon R et de section r, son axe selon Y : à plat contre un battant."""
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=72, minor_segments=16, location=tuple(c),
                                     rotation=(math.radians(90), 0, 0) if axis == 'Y' else (0, 0, 0))
    o = bpy.context.active_object; o.name = name; o.data.materials.append(mat)
    for pl in o.data.polygons: pl.use_smooth = True
    return o


def slab(name, pts, y_back, thick, bev, mat):
    """Une plaque découpée dans le plan de la porte, son contour en points (x, z) : son dos au plan y_back, épaisse de thick
    vers l'allée, ses arêtes arrondies de bev (l'arrondi déborde le contour de bev)."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, (x, z) in enumerate(pts): sp.points[i].co = (x, z, 0, 1)
    sp.use_cyclic_u = True
    cu.extrude = max(0.0, thick / 2 - bev); cu.bevel_depth = bev; cu.bevel_resolution = 3
    o = lib.link(bpy.data.objects.new(name, cu)); o.rotation_euler = (math.radians(90), 0, 0)
    cu.materials.append(mat)
    bpy.context.view_layer.update()
    o = bake(lib.to_mesh(o))
    o.data.transform(Matrix.Translation(Vector((0, y_back - size(o)[1].y, 0))))
    for pl in o.data.polygons: pl.use_smooth = True
    return o


def split_x(o, gap=0.002):
    """Coupe au battement ce qui passe d'un battant à l'autre : la moitié gauche (x < -gap), la droite (x > gap), chaque coupe
    refermée (porte ouverte, on en voit le chant). Porte fermée, la pièce se lit d'un tenant."""
    bake(o); out = []
    for sgn, nm in ((-1, '_g'), (1, '_d')):
        me = o.data.copy(); me.name = o.name + nm
        bm = bmesh.new(); bm.from_mesh(me)
        res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(sgn * gap, 0, 0), plane_no=(1, 0, 0),
                                     clear_inner=sgn > 0, clear_outer=sgn < 0)
        cut = [e for e in res['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
        if cut:
            new = bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=cut)['geom']
            caps = [g for g in new if isinstance(g, bmesh.types.BMFace)]
            for fc in caps: fc.normal_update(); fc.smooth = False
            bmesh.ops.reverse_faces(bm, faces=[fc for fc in caps if fc.normal.x * sgn > 0])   # la coupe regarde le battement
        bm.to_mesh(me); bm.free()
        out.append(lib.link(bpy.data.objects.new(o.name + nm, me)) if len(me.vertices) else None)   # None : rien de ce côté
    bpy.data.objects.remove(o)
    return out


def eye_material(name, RI, sw, sh):
    """L'œil du kraken peint par ses coordonnées : un iris d'or qui fonce vers son bord (rayon RI), une pupille noire en
    fente horizontale (demi-axes sw, sh), comme celle d'une pieuvre, vernis brillant. Pour une sphère centrée sur son origine
    qui regarde vers -Y."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links; pb = N.get('Principled BSDF')
    pb.inputs['Roughness'].default_value = 0.12; pb.inputs['Coat Weight'].default_value = 0.8
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(N.new('ShaderNodeTexCoord').outputs['Object'], sep.inputs[0])
    x, y, z = sep.outputs['X'], sep.outputs['Y'], sep.outputs['Z']

    def op(kind, a, b=None):
        n = N.new('ShaderNodeMath'); n.operation = kind
        for i, s in enumerate((a, b)):
            if s is None: continue
            if isinstance(s, (int, float)): n.inputs[i].default_value = s
            else: L.new(s, n.inputs[i])
        return n.outputs[0]

    def mix(fac, a, b):
        n = N.new('ShaderNodeMix'); n.data_type = 'RGBA'; ins = {s.identifier: s for s in n.inputs}
        L.new(fac, ins['Factor_Float'])
        for key, v in (('A_Color', a), ('B_Color', b)):
            if isinstance(v, tuple): ins[key].default_value = (*v, 1)
            else: L.new(v, ins[key])
        return next(s for s in n.outputs if s.identifier == 'Result_Color')

    front = op('LESS_THAN', y, 0.0)
    rr = op('SQRT', op('ADD', op('MULTIPLY', x, x), op('MULTIPLY', z, z)))
    ramp = N.new('ShaderNodeValToRGB'); L.new(op('DIVIDE', rr, RI), ramp.inputs['Fac'])
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = 0.0, (*srgb('#ffd54a'), 1); el[1].position, el[1].color = 1.0, (*srgb('#b8551a'), 1)
    iris = op('MULTIPLY', op('LESS_THAN', rr, RI), front)
    ex_, ez_ = op('DIVIDE', x, sw), op('DIVIDE', z, sh)
    pupil = op('MULTIPLY', op('LESS_THAN', op('ADD', op('MULTIPLY', ex_, ex_), op('MULTIPLY', ez_, ez_)), 1.0), front)
    L.new(mix(pupil, mix(iris, srgb('#3b2a78'), ramp.outputs['Color']), srgb('#07060a')), pb.inputs['Base Color'])
    return m


# ---------- les pieux : deux poteaux du portique du ponton, ramenés à Ø 260 pour tenir dans la part décorable des 40 cm ----------
pier = lib.load(lib.ph('modular_wooden_pier'), 'ponton')
frame = next(o for o in pier.meshes if o.name.endswith('section_05'))
bake(frame)
for o in pier.objs:
    if o is not frame and o.name in bpy.data.objects: bpy.data.objects.remove(o)
bpy.data.objects.remove(pier.root)
posts, caps = [], []
for o in loose_parts(frame):
    lo, hi, d = size(o)
    if d.z > 3.0: posts.append(o)
    elif hi.z > 3.5 and d.x > 0.15 and abs(d.x - d.y) < 0.03 and d.z < 0.12: caps.append(o)    # bouchons du haut des poteaux
    else: bpy.data.objects.remove(o)                                     # traverse, cordages et ligatures du ponton
posts.sort(key=lambda o: size(o)[0].x)
DP = f('dp', '0.26')                                                     # Ø des pieux
XP, YP = DW / 2 + CLR + (SIDE - CLR) / 2, -f('py', '0.22')               # au milieu de la part décorable de chaque côté, devant le mur
TOPS = (f('topg', '1.86'), f('topd', '1.66'))                            # le haut de chaque pieu, bouchon compris
groups = []
for p, side, top in zip(posts, (-1, 1), TOPS):
    lo, hi, d = size(p); c = ((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, 0)
    kp = DP / max(d.x, d.y); print('PIEU du ponton Ø', round(max(d.x, d.y) * 1000), 'ramené à', round(DP * 1000))
    scale_about(p, c, (kp, kp, 1))
    mine = [q for q in caps if abs(sum(size(q)[i].x for i in (0, 1)) / 2 - c[0]) < 0.2]
    for q in mine: scale_about(q, c, (kp, kp, 1))
    grp = [p] + mine
    z1 = max(size(o)[1].z for o in grp)
    for o in grp: o.data.transform(Matrix.Translation(Vector((side * XP - c[0], YP - c[1], top - z1))))
    groups.append(grp)
for p in posts: lib.cut_below(p, 0.0)
structure = posts + caps
bpy.context.view_layer.update()


def post_axis(p):
    lo, hi, d = size(p)
    return Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, 0)), max(d.x, d.y) / 2


(cL, rL), (cR, rR) = post_axis(posts[0]), post_axis(posts[1])
print('PIEUX Ø', round(2 * rL * 1000), round(2 * rR * 1000), 'axes x', round(cL.x * 1000), round(cR.x * 1000), 'y', round(cL.y * 1000),
      'haut', [round(size(p)[1].z * 1000) for p in posts], 'bouchons', len(caps))
for m in {s.material for o in structure for s in o.material_slots if s.material}:
    lib.tint_wood(m, (f('wr', '0.92'), f('wg', '0.88'), f('wb', '0.84')))
# les bouchons du haut des pieux : bosselés, ils faisaient une motte pâle sous la tête de mort, puis, aplanis et foncés, un bord
# noir déchiqueté sous elle et sous le tricorne, qui y semblait perché. Un disque de bois de bout net coiffe chaque pieu.
for g_, q in [(g_, q) for g_ in groups for q in g_ if q in caps]:
    caps.remove(q); structure.remove(q); g_.remove(q); bpy.data.objects.remove(q)
endgrain = lib.matte(lib.pbr('bois_de_bout', 'rough_wood', 0.6, tint=(0.36, 0.30, 0.25)), 0.85)
for k, (c_, r_, top) in enumerate(((cL, rL, TOPS[0]), (cR, rR, TOPS[1]))):
    disc_ = lib.cyl(f'bouchon_pieu_{"gd"[k]}', (c_.x, c_.y, top - 0.03), (c_.x, c_.y, top - 0.004), r_ - 0.004, endgrain, verts=48, bevel_mm=5)
    caps.append(disc_); structure.append(disc_); groups[k].append(disc_)

iron = lib.matte(lib.pbr('fer', 'rusty_metal_02', 0.3, tint=(0.11, 0.105, 0.10)), 0.6, 0.2)
hemp = lib.matte(lib.pbr('cordage', 'hessian_230', 0.05, tint=(0.40, 0.31, 0.20)), 0.9)
gold = lib.principled('lettres_or', (0.80, 0.56, 0.17), 0.75, 0.34)
cream = lib.principled('lettres_peintes', srgb('#efe8d8'), 0.0, 0.5)
brass = lib.principled('laiton', (0.70, 0.50, 0.22), 0.9, 0.38)
glass = lib.principled('verre_hublot', srgb('#0b1418'), 0.0, 0.05)
board_wood = turn_grain(lib.matte(lib.pbr('planches_enseigne', 'rough_wood', 1.1, tint=(0.52, 0.44, 0.37)), 0.8))
door_wood = lib.matte(lib.pbr('planches_porte', 'rough_wood', 1.0, tint=(0.40, 0.32, 0.25)), 0.82)     # planches debout, veinage debout
font = bpy.data.fonts.load(FONT)
font2 = bpy.data.fonts.load(FONT2) if os.path.exists(FONT2) else font
RJ = f('rj', '0.014')                                                    # cordage Ø 28 des ligatures

# ---------- les deux battants : planches debout, pentures, hublot, demi-enseigne, heurtoir ----------
LX = ((-DW / 2 + 0.003, -0.002), (0.002, DW / 2 - 0.003))              # en x : 3 mm au dormant, 4 mm au battement
Z0, Z1 = 0.010, DH - 0.012                                               # 10 mm sous le battant, 12 mm au-dessus
leaves = [[], []]                                                        # ce qui est monté sur chaque battant
rnd_d = random.Random(17)
NPL = int(f('npl', '5'))
for k, (x0, x1) in enumerate(LX):
    pw_ = (x1 - x0) / NPL
    for i in range(NPL):
        a = x0 + i * pw_ + 0.002; dy = rnd_d.uniform(-0.002, 0.002)
        leaves[k].append(lib.box(f'planche_porte_{k}_{i}', (a, YF + dy, Z0), (a + pw_ - 0.004, YF + LT, Z1), door_wood, bevel_mm=5))
# trois pentures de fer par battant, du côté des gonds vers le battement, clouées tous les 120, chacune finie en fer de lance ;
# la plus basse au-dessus de la mer et de son écume
ZS = (f('zs0', '0.64'), f('zs1', '1.06'), f('zs2', '2.01'))


def spear(name, xb, zs, sgn, hh, Ls, mat):
    """Le bout d'une penture en fer de lance, vers le battement (sgn) : un col et sa bague, puis une feuille aux flancs creusés
    jusqu'à la pointe. Un peu plus épais que la bande et un peu moins haut là où il s'y prend : à fleur, leurs faces se
    battaient au rendu."""
    us = [-0.012, 0.004, 0.014, 0.019, 0.025, 0.032] + list(np.linspace(0.034, Ls, 24))
    vs = [0.9, 0.62, 0.62, 0.95, 0.62, 0.70]
    for u in us[6:]:
        s = (u - 0.034) / (Ls - 0.034)
        vs.append(0.70 + 0.85 * math.sin(math.pi / 2 * s / 0.3) if s <= 0.3 else 1.55 * (1 - (s - 0.3) / 0.7) ** 1.35)
    top = [(xb + sgn * u, zs + v * hh) for u, v in zip(us, vs)]
    bot = [(xb + sgn * u, zs - v * hh) for u, v in zip(us[:-1], vs[:-1])][::-1]
    return slab(name, top + bot, YF - 0.0005, 0.010, 0.0015, mat)


for k, (x0, x1) in enumerate(LX):
    hinge, sgn = (x0, 1) if k == 0 else (x1, -1)
    L_ = 0.80 * (x1 - x0)
    for j, zs in enumerate(ZS):
        hh = 0.032 if j < 2 else 0.025
        xa, xb = hinge + sgn * 0.015, hinge + sgn * (0.015 + L_)
        Ls = 0.095 if j < 2 else 0.075
        leaves[k].append(lib.box(f'penture_{k}_{j}', (min(xa, xb), YF - 0.009, zs - hh), (max(xa, xb), YF - 0.001, zs + hh), iron, bevel_mm=2))
        leaves[k].append(spear(f'penture_lance_{k}_{j}', xb, zs, sgn, hh * (1 if j < 2 else 0.85), Ls, iron))
        leaves[k] += nails_x(f'clou_penture_{k}_{j}', [xa + sgn * t for t in np.arange(0.05, L_, 0.12)], YF - 0.009, zs, iron)
        leaves[k] += nails_x(f'clou_lance_{k}_{j}', [xb + sgn * (0.034 + 0.3 * (Ls - 0.034))], YF - 0.0105, zs, iron)
# un hublot par battant, à hauteur d'adulte : vitre sombre, cercle de laiton, huit boulons
ZH, RH = f('zh', '1.38'), f('rh', '0.15')
portholes = []
for k, (x0, x1) in enumerate(LX):
    xc = (x0 + x1) / 2
    ring = torus(f'hublot_{k}', (xc, YF - 0.014, ZH), RH + 0.014, 0.024, brass)
    vit = lib.cyl(f'vitre_{k}', (xc, YF - 0.006, ZH), (xc, YF - 0.002, ZH), RH + 0.004, glass, verts=64)
    bolts = [lib.cyl(f'boulon_hublot_{k}_{i}', (xc + (RH + 0.014) * math.cos(a_), YF - 0.036, ZH + (RH + 0.014) * math.sin(a_)),
                     (xc + (RH + 0.014) * math.cos(a_), YF - 0.043, ZH + (RH + 0.014) * math.sin(a_)), 0.010, brass, verts=12, bevel_mm=1.5)
             for i, a_ in enumerate(np.linspace(0, 2 * math.pi, 8, endpoint=False) + math.pi / 8)]
    leaves[k] += [ring, vit] + bolts; portholes.append(ring)
# le nom sur deux demi-enseignes, une par battant, jusqu'au battement ; chaque moitié s'y serre et chaque ligne a la même
# hauteur des deux côtés : porte fermée, le nom se lit d'un tenant, et le cadre de cordage (un U par battant, ouvert côté
# battement, cloué à ses deux bouts) en fait le tour
ZB0, ZB1, TB = f('zb0', '1.62'), f('zb1', '1.97'), 0.022
YB0 = YF + 0.003; YBF = YB0 - TB                                         # le dos des demi-enseignes, 3 mm dans les planches, et leur face
RB, MB, RC, XIN = 0.012, 0.022, 0.035, f('xin', '0.03')
BX = ((-DW / 2 + 0.05, -0.006), (0.006, DW / 2 - 0.05))
signs, letters, boards, rows = [], [], [], []
for k, (bx0, bx1) in enumerate(BX):
    boards.append(lib.box(f'demi_enseigne_{k}', (bx0, YBF, ZB0), (bx1, YB0, ZB1), board_wood, bevel_mm=5))
    rows.append([text_line(f'nom_{k}_{i}', body, f('h1', '0.12') if i == 0 else f('h2', '0.05'), font if i == 0 else font2,
                           1.0 if i == 0 else f('sp2', '1.3'), f('maxw', '0.72'), YBF, f('relief', '0.012'), gold)
                 for i, body in enumerate(LINES_G if k == 0 else LINES_D)])
for i in range(max(len(r) for r in rows)):
    row = [r[i] for r in rows if i < len(r)]
    hmin = min(size(o)[2].z for o in row)
    for o in row:
        lo, hi, d = size(o); scale_about(o, (lo + hi) / 2, (hmin / d.z, 1, hmin / d.z))
seg = lambda p, q, n: [p.lerp(q, j / n) for j in range(n)]
for k, (bx0, bx1) in enumerate(BX):
    sgn = 1 if k == 0 else -1                                            # vers le battement
    hh_ = [size(o)[2].z for o in rows[k]]; gap_ = f('gap', '0.03')
    top_ = (ZB0 + ZB1) / 2 + (sum(hh_) + gap_ * (len(hh_) - 1)) / 2
    xin = -sgn * XIN                                                     # le bord du nom côté battement
    for o, h_ in zip(rows[k], hh_):
        lo, hi, d = size(o)
        o.data.transform(Matrix.Translation(Vector((xin - sgn * d.x / 2 - (lo.x + hi.x) / 2, 0, top_ - h_ / 2 - (lo.z + hi.z) / 2)))); top_ -= h_ + gap_
    letters += rows[k]
    xo, xi = (bx0 + MB, bx1 - 0.004) if k == 0 else (bx1 - MB, bx0 + 0.004)     # le côté extérieur du cadre, et son bout au battement
    z0b, z1b, cx_, yr = ZB0 + MB, ZB1 - MB, xo + sgn * RC, YBF - RB * 0.8
    arc = lambda cz, a0, a1: [Vector((cx_ + RC * math.cos(math.radians(a0 + (a1 - a0) * j / 9)), yr, cz + RC * math.sin(math.radians(a0 + (a1 - a0) * j / 9)))) for j in range(10)]
    top_arc, bot_arc = arc(z1b - RC, 90, 90 + sgn * 90), arc(z0b + RC, 90 + sgn * 90, 90 + sgn * 180)
    path = (seg(Vector((xi, yr, z1b)), top_arc[0], 6) + top_arc + seg(top_arc[-1], bot_arc[0], 4)[1:] + bot_arc
            + seg(bot_arc[-1], Vector((xi, yr, z0b)), 6)[1:] + [Vector((xi, yr, z0b))])
    frame_ = [lib.rope(f'cadre_enseigne_{k}', lib.smooth_path(path, 0.012), RB, hemp)]
    frame_ += [lib.cyl(f'clou_cadre_{k}_{j}', (xi - sgn * 0.012, yr + 0.004, z), (xi - sgn * 0.012, yr - RB - 0.004, z), 0.009, iron, verts=16, bevel_mm=1.5)
               for j, z in enumerate((z0b, z1b))]
    signs += [boards[k]] + frame_
    leaves[k] += [boards[k]] + frame_ + rows[k]
lo_t, hi_t = lib.bbox(letters)
print('LETTRES', [round(v * 1000) for v in (lo_t.x, hi_t.x, lo_t.z, hi_t.z)], 'lignes', [[round(v * 1000) for v in size(o)[2].xz] for o in letters])
# la poignée : un anneau de fer pendu sous une petite tête de mort de fer, près du battement, à hauteur d'enfant
knockers = []
for k, (x0, x1) in enumerate(LX):
    xk, zk = (x1 - 0.13 if k == 0 else x0 + 0.13), f('zk', '0.92')
    sk_ = lib.load(SKULL, f'heurtoir_{k}'); sk_.rotz(f('krot', '-40')).fit('H', f('kh', '100'))   # de face (le scan regarde à -50°)
    hk_ = E.weld(sk_.objs, f'heurtoir_{k}')
    if sk_.root.name in bpy.data.objects: bpy.data.objects.remove(sk_.root)
    E.merge(hk_, 0.0002)
    hk_.data.materials.clear(); hk_.data.materials.append(iron)
    for pl in hk_.data.polygons: pl.material_index = 0
    lo, hi, d = size(hk_)
    hk_.data.transform(Matrix.Translation(Vector((xk - (lo.x + hi.x) / 2, YF + 0.006 - hi.y, zk - (lo.z + hi.z) / 2))))
    relief(hk_, YF, RELMAX - 0.004)
    rg = torus(f'anneau_{k}', (xk, YF - 0.012, zk - d.z / 2 - 0.045), 0.055, 0.010, iron)
    leaves[k] += [hk_, rg]; knockers += [hk_, rg]
# le kraken attaque la porte : deux gros tentacules sortent de la mer qui passe dessous, un par battant, côté gonds, et
# montent en S vers le battement, le bout roulé en spirale ; le gauche s'arrête sous son hublot, le droit à mi-hauteur.
# Movsar : « plus de grosse chose sur la porte, pas des petits trucs » (la carte, les balanes et l'étoile de mer des battants
# sont retirées). Ventouses tournées de 55° vers qui arrive ; coupés sous le bord du rang de devant, ils sortent de derrière
# lui, devant les deux autres ; aplatis en bas-relief, ils s'ouvrent avec le battant. Les chemins tiennent les poignées à 15 cm et plus, les bords
# des battants à 6 cm.
TV = math.radians(f('tvent', '55'))
ZT0, ZT1, DT0 = f('zt0', '0.30'), f('zt1', '0.55'), f('dt0', '0.031')      # sous ZT0 le tentacule ne saille que de DT0 : le rang de devant le couvre


def door_tentacle(name, x0, sgn, L, r0, th0, k0, k1, pw):
    """Un tentacule plié le long de curl(), du pied d'un battant (x0) vers son battement (sgn : +1 battant gauche, -1 droit)."""
    pts_, inn_ = curl(Vector((x0, 0, -0.04)), Vector((sgn, 0, 0)), Vector((0, 0, 1)), L, th0, k0, k1, pw=pw)
    inn_ = [(k_ * math.cos(TV) + Vector((0, -1, 0)) * math.sin(TV)).normalized() for k_ in inn_]
    S_ = np.concatenate([[0.0], np.cumsum([(pts_[i + 1] - pts_[i]).length for i in range(len(pts_) - 1)])])
    for i, p_ in enumerate(pts_): p_.y = YF - arm_profile(S_[i] / S_[-1], r0, 'wd') / 2 + 0.006   # posé contre les planches
    o = bend(name, pts_, inn_, r0)
    lib.cut_below(o, f('tcut', '0.05')); relief(o, YF, RELMAX)               # sous le creux le plus bas du rang de devant : coupé à 0,17, le pied ouvert se voyait
    co = world_co(o); k_ = np.clip((co[:, 2] - ZT0) / (ZT1 - ZT0), 0, 1); k_ = k_ * k_ * (3 - 2 * k_)
    co[:, 1] = YF - (YF - co[:, 1]) * (DT0 + (RELMAX - DT0) * k_) / RELMAX
    o.data.vertices.foreach_set('co', co.ravel()); o.data.update()
    return o


TRG, TRD = f('trg', '0.11'), f('trd', '0.092')                            # Ø 220 et 184 au pied : r0 ≥ L / 13,75 (piège 49)
t_g = door_tentacle('tentacule_g', LX[0][0] + f('txg', '0.167'), 1, f('tlg', '1.45'), TRG, f('thg', '92'), f('k0g', '-0.9'), f('k1g', '21'), 5)
t_d = door_tentacle('tentacule_d', LX[1][1] - f('txd', '0.157'), -1, f('tld', '1.2'), TRD, f('thd', '92'), f('k0d', '-1.2'), f('k1d', '22'), 5)
leaves[0].append(t_g); leaves[1].append(t_d)
bpy.data.objects.remove(arm_source()['obj'])
# la mer au pied des portes, du sol à mi-jambe : trois rangs de vagues sculptées l'un devant l'autre, chacun bombé, strié
# dans le sens de l'eau sous sa crête, bleu nuit au sol jusqu'au turquoise presque blanc au bord de la crête ; l'écume
# blanche en bulles entassées sur chaque crête, qui déborde du front et coule en dentelle sur la face. Movsar : « un peu
# d'eau qui sort » (2026-10-27), puis « l'eau devrait être vraiment au bas des portes, et beaucoup plus quali : là, l'eau fait
# trop IA ». Des crêtes nettes et des traits d'écume en spirale faisaient un dessin vectoriel ; les vagues de mousse sculptée
# des parcs (stries peintes, écume de mousse expansée) se lisent comme de l'eau. Les tentacules sortent entre le rang du
# milieu et celui de devant. Coupée au battement, chaque battant porte sa part.
def sea_mat(name, stops, coat=0.12):
    """La peinture d'un rang : la couleur suit 'flow' (0 au bord d'une crête, 1 au sol), barrée de bandes claires et sombres
    parallèles aux crêtes ('band' : la distance sous le bord) et d'un bruit étiré dans leur sens, sous un vernis."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links; pb = N.get('Principled BSDF')
    pb.inputs['Roughness'].default_value = 0.45; pb.inputs['Coat Weight'].default_value = coat; pb.inputs['Coat Roughness'].default_value = 0.3   # léger : plus fort et lisse, il renvoyait le studio, le bleu nuit sortait lavande

    def op(kind, a, b=None):
        n = N.new('ShaderNodeMath'); n.operation = kind
        for i, s_ in enumerate((a, b)):
            if s_ is None: continue
            if isinstance(s_, (int, float)): n.inputs[i].default_value = s_
            else: L.new(s_, n.inputs[i])
        return n.outputs[0]

    fl = N.new('ShaderNodeAttribute'); fl.attribute_name = 'flow'
    bd = N.new('ShaderNodeAttribute'); bd.attribute_name = 'band'
    rp = N.new('ShaderNodeValToRGB'); el = rp.color_ramp.elements
    for i, (pos, hx) in enumerate(stops):
        e = el[i] if i < 2 else el.new(pos)
        e.position, e.color = pos, (*srgb(hx), 1)
    L.new(fl.outputs['Fac'], rp.inputs['Fac'])
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(N.new('ShaderNodeTexCoord').outputs['Object'], sep.inputs[0])
    cmb = N.new('ShaderNodeCombineXYZ'); L.new(op('MULTIPLY', sep.outputs['X'], 2.5), cmb.inputs['X']); L.new(op('MULTIPLY', bd.outputs['Fac'], 40.0), cmb.inputs['Y'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = 5.0
    L.new(cmb.outputs[0], nz.inputs['Vector'])
    wav = op('SINE', op('ADD', op('MULTIPLY', bd.outputs['Fac'], 2 * math.pi / 0.028), op('MULTIPLY', nz.outputs['Fac'], 4.0)))
    k = op('ADD', 0.97, op('ADD', op('MULTIPLY', wav, 0.11), op('MULTIPLY', op('SUBTRACT', nz.outputs['Fac'], 0.5), 0.35)))
    mul = N.new('ShaderNodeVectorMath'); mul.operation = 'SCALE'
    L.new(rp.outputs['Color'], mul.inputs[0]); L.new(k, mul.inputs['Scale'])
    L.new(mul.outputs[0], pb.inputs['Base Color'])
    return m


ZW0, BW = Z0 + 0.002, 0.004
XW0, XW1 = -DW / 2 + 0.006, DW / 2 - 0.006                                   # à 6 des chants des battants
FRONT = f('wfront', '0.5')                                                   # le front d'une vague fait la moitié de son dos


def crest(t):
    """Profil d'une vague, de 0 au creux à 1 sur la crête (t = 0) : un long dos en pente douce de t = -1 à 0, puis une épaule
    pleine et un front court ; le haut est rond, une crête pointue faisait une montagne."""
    if t <= -1 or t >= 1: return 0.0
    return math.sin(math.pi / 2 * (t + 1)) if t < 0 else math.cos(math.pi / 2 * t) ** 0.55


def top_of(crests, base, seed):
    """Le bord haut d'un rang : la plus haute de ses crêtes (c, h, w : centre, hauteur au-dessus du sol, demi-largeur du dos),
    jamais plus bas que base, et un léger clapot pour que rien ne soit net comme un tracé."""
    rnd = random.Random(seed); ph = [rnd.uniform(0, 2 * math.pi) for _ in range(3)]
    def top(x):
        chop = 0.005 * math.sin(x * 31 + ph[0]) + 0.003 * math.sin(x * 77 + ph[1]) + 0.002 * math.sin(x * 149 + ph[2])
        return ZW0 + max(base, max(h * crest((x - c) / (w if x < c else FRONT * w)) for c, h, w in crests)) + chop
    return top


RR, LIP = f('wrim', '0.035'), f('wlip', '0.005')                             # l'arrondi du bord d'une vague, ce que saille sa lèvre


def sea_layer(name, top, crests, d1, mat, seed, fix=None):
    """Un rang de vagues en grille : chaque colonne du sol à son bord haut ; la saillie monte de 0 au bord à d1 en 35 mm
    (arrondi), la face bombe à mi-hauteur et porte des stries parallèles au bord. Sur le front de chaque crête, la vague se
    brise : une lèvre saille juste sous le bord et un creux se fait dessous, dans l'ombre de la lèvre ; sans eux, des bosses
    rondes coiffées d'écume faisaient des collines. Le pourtour est ramené au plan des planches. 'flow' (0 au bord, 1 au sol)
    et 'band' (la distance sous le bord) pour la peinture. fix(x, z, s, saillie) range le rang devant ou derrière les tentacules."""
    rnd = random.Random(seed); ph = [rnd.uniform(0, 2 * math.pi) for _ in range(4)]
    xs = np.arange(XW0, XW1 + 1e-9, 0.004); nv = 72
    us = np.linspace(0, 1, nv); vs = 1 - (1 - us) ** 1.5                    # des rangées serrées vers le bord haut
    bm = bmesh.new(); fl = bm.verts.layers.float.new('flow'); bd = bm.verts.layers.float.new('band'); grid = []
    sm = lambda a, b, t: min(1.0, max(0.0, (t - a) / (b - a))) ** 2 * (3 - 2 * min(1.0, max(0.0, (t - a) / (b - a))))
    for x in xs:
        zt = top(x); H = zt - ZW0; col = []
        c, h, w = max(crests, key=lambda q: q[1] * crest((x - q[0]) / (q[2] if x < q[0] else FRONT * q[2])))
        tt = (x - c) / w; brk = sm(-0.45, -0.1, tt) * (1 - sm(0.6 * FRONT, FRONT, tt)) * min(1.0, h / 0.2)   # où la vague se brise
        for v in vs:
            z = ZW0 + v * H; s = zt - z
            m = 1 - (1 - min(s / RR, 1.0)) ** 2.5
            bul = 0.003 * math.exp(-((s - 0.45 * H) / (0.35 * H + 1e-6)) ** 2)
            st = 0.0022 * math.sin(2 * math.pi * s / 0.028 + 1.8 * math.sin(x * 7 + ph[0]) + ph[1]) * min(1.0, s / 0.02) * max(0.0, 1 - s / 0.40)
            lip = LIP * math.exp(-((s - 0.032) / 0.02) ** 2) - 0.45 * d1 * math.exp(-((s - 0.095) / 0.035) ** 2)
            d = max(0.0, m * (d1 + bul + st + brk * lip))
            if fix: d = fix(x, z, s, d)
            vt = bm.verts.new((x, YF + 0.002 - d, z))
            vt[fl] = min(1.0, max(0.0, 0.6 * s / 0.22 + 0.4 * (1 - (z - ZW0) / 0.45))); vt[bd] = s
            col.append(vt)
        grid.append(col)
    for i in range(len(xs) - 1):
        for j in range(nv - 1):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    edges = [e for e in bm.edges if e.is_boundary]                          # le pourtour ramené aux planches
    ext = bmesh.ops.extrude_edge_only(bm, edges=edges)
    for g in ext['geom']:
        if isinstance(g, bmesh.types.BMVert): g.co.y = YF + 0.002
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = lib.link(bpy.data.objects.new(name, me)); me.materials.append(mat)
    for pl in me.polygons: pl.use_smooth = True
    return o


foam = lib.principled('ecume', srgb('#f3f7f6'), 0.0, 0.55, **{'Subsurface Weight': 0.25})
fn = foam.node_tree.nodes; fpb = next(n for n in fn if n.type == 'BSDF_PRINCIPLED')
ao = fn.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.012; ao.inputs['Color'].default_value = (*srgb('#f3f7f6'), 1)
mixf = fn.new('ShaderNodeMix'); mixf.data_type = 'RGBA'; ins_f = {s.identifier: s for s in mixf.inputs}
ins_f['A_Color'].default_value = (*srgb('#8fa9b4'), 1)                       # le creux entre les bulles, gris bleu
foam.node_tree.links.new(ao.outputs['AO'], ins_f['Factor_Float']); foam.node_tree.links.new(ao.outputs['Color'], ins_f['B_Color'])
foam.node_tree.links.new(next(s for s in mixf.outputs if s.identifier == 'Result_Color'), fpb.inputs['Base Color'])


def foam_mass(name, blobs, y_c, dmax, fix=None):
    """L'écume d'une crête : des bulles (x, z, r) fondues entre elles (métaballes), écrasées en bas-relief à dmax ;
    fix(x, z, saillie) la range derrière les tentacules."""
    mb = bpy.data.metaballs.new(name); mb.resolution = mb.render_resolution = f('foamres', '0.0035'); mb.threshold = 0.6
    o = lib.link(bpy.data.objects.new(name, mb))
    for x, z, r in blobs:
        x = min(max(x, XW0 + 1.3 * r), XW1 - 1.3 * r); z = max(z, ZW0 + 1.3 * r)  # pas une bulle hors du battant
        e = mb.elements.new(type='BALL'); e.co = (x, y_c, z); e.radius = r * 1.5    # rayon visible : les deux tiers du rayon donné
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o); bpy.data.metaballs.remove(mb)
    out = lib.link(bpy.data.objects.new(name, me)); out.data.materials.append(foam)
    for pl in out.data.polygons: pl.use_smooth = True
    out.data.transform(Matrix.Translation(Vector((0, YF + 0.002 - size(out)[1].y, 0)))); relief(out, YF, dmax)
    if fix:
        co = world_co(out)
        for v in co: v[1] = YF + 0.002 - fix(v[0], v[2], YF + 0.002 - v[1])
        out.data.vertices.foreach_set('co', co.ravel()); out.data.update()
    return out


def crest_foam(top, crests, seed, scale=1.0):
    """Les bulles d'écume d'un rang, là où la vague se brise : sur le haut de la crête et son épaule, en bourrelet qui grossit
    vers le front ; la lèvre qui passe devant le front et retombe ; la dentelle qui coule sur la face ; le dos reste bleu (un
    liseré blanc tout autour des crêtes faisait de la neige)."""
    rnd = random.Random(seed); out = []
    for c, h, w in crests:
        xa, xb = c - 0.1 * w, c + 0.55 * FRONT * w
        for x in np.arange(xa, xb, 0.005):
            u = (x - xa) / (xb - xa)                                         # 0 sur le dos, 1 à l'épaule
            for _ in range(2 + int(2 * u)):
                r = scale * rnd.uniform(0.006, 0.010 + 0.014 * u ** 1.3)
                out.append((x + rnd.uniform(-0.004, 0.004), top(x) - rnd.uniform(0.1, 1.2) * r, r))
        zc = top(c)
        for _ in range(int(26 * scale)):                                     # la lèvre : elle passe le front et retombe devant lui
            a = rnd.uniform(0, 1); x = c + FRONT * w * (0.35 + 0.55 * a); z = zc - 0.012 - 0.09 * a ** 1.6 * h / 0.3
            out.append((x + rnd.uniform(-0.01, 0.01), z + rnd.uniform(-0.012, 0.012), scale * rnd.uniform(0.008, 0.019) * (1 - 0.4 * a)))
        for _ in range(rnd.randint(3, 6)):                                   # la dentelle qui coule sur la face
            x0 = c + FRONT * w * rnd.uniform(0.2, 0.75); z = top(x0) - 0.03; n = rnd.randint(5, 14)
            for k in range(n):
                if rnd.random() < 0.18: z -= 0.012; continue                 # un trou dans la coulure
                out.append((x0 + rnd.uniform(-0.007, 0.007) - 0.003 * k, z, scale * rnd.uniform(0.004, 0.007))); z -= 0.0075
        for _ in range(rnd.randint(3, 6)):                                   # des éclats qui tiennent au bourrelet
            x0 = rnd.uniform(c - 0.1 * w, c + 0.4 * FRONT * w)
            out.append((x0, top(x0) + rnd.uniform(0.002, 0.007) * scale, scale * rnd.uniform(0.007, 0.012)))   # collés : une goutte seule serait fragile
    return out


SB = [(-0.66, 0.42, 0.34), (-0.04, 0.45, 0.36), (0.60, 0.40, 0.32)]                                              # le fond
SM = [(-0.80, 0.30, 0.24), (-0.32, 0.33, 0.30), (0.21, 0.29, 0.28), (0.73, 0.32, 0.26)]                          # le milieu
SF_ = [(-0.62, 0.21, 0.26), (-0.10, 0.19, 0.24), (0.38, 0.22, 0.27), (0.86, 0.19, 0.20)]                         # devant
top_b, top_m, top_f = top_of(SB, 0.26, 3), top_of(SM, 0.15, 4), top_of(SF_, 0.06, 5)
DB, DM, DF = f('wdb', '0.014'), f('wdm', '0.024'), f('wdf', '0.034')       # la saillie de chaque rang, bombé non compris
mat_b = sea_mat('mer_fond', [(0.0, '#5cc6c8'), (1.0, '#02121e'), (0.07, '#1f7f98'), (0.28, '#0d4a66'), (0.6, '#062a40')])     # bleu de mer vert : le cobalt tirait au violet des tentacules
mat_m = sea_mat('mer_milieu', [(0.0, '#86e0dc'), (1.0, '#031827'), (0.06, '#2aa5b5'), (0.26, '#13647f'), (0.58, '#083650')])
mat_f = sea_mat('mer_devant', [(0.0, '#c4f2ee'), (1.0, '#031a2b'), (0.05, '#4fd0cf'), (0.18, '#1a95a8'), (0.4, '#0e5f7d'), (0.7, '#073652')])
# Vu du hall, chaque tentacule sort de derrière le rang de devant et passe devant les deux autres. Sans cet ordre gardé
# sommet par sommet, leur bombé, leurs stries et leur lèvre faisaient passer les vagues du milieu à travers les tentacules,
# et les tentacules à travers le creux du rang de devant (Movsar : « juste à ces deux endroits, les vagues sont buggées
# avec les tentacules »).
def depth_probe(objs, pad=0.05):
    """La saillie des tentacules vue de face en (x, z) : (saillie de leur face avant, 0) sous un rayon tiré du hall vers les
    planches ; hors de leur silhouette, (saillie du sommet le plus proche, sa distance) ; None loin d'eux."""
    parts = []
    for o in objs:
        co = world_co(o); kd = KDTree(len(co))
        for i, v in enumerate(co): kd.insert((v[0], 0.0, v[2]), i)
        kd.balance()
        parts.append((BVHTree.FromPolygons([tuple(v) for v in co], [tuple(p.vertices) for p in o.data.polygons]), kd, YF + 0.002 - co[:, 1],
                      co[:, 0].min() - pad, co[:, 0].max() + pad, co[:, 2].min() - pad, co[:, 2].max() + pad))

    def probe(x, z):
        best = None
        for bvh, kd, dep, x0, x1, z0, z1 in parts:
            if not (x0 < x < x1 and z0 < z < z1): continue
            loc = bvh.ray_cast(Vector((x, YF - 0.3, z)), Vector((0, 1, 0)), 0.5)[0]
            if loc is not None: return YF + 0.002 - loc.y, 0.0
            _, i, dist = kd.find((x, 0.0, z))
            if best is None or dist < best[1]: best = (float(dep[i]), dist)
        return best
    return probe


probe = depth_probe([t_g, t_d])
WG, WS = f('wgap', '0.003'), f('wslope', '1.5')                             # l'écart gardé entre l'eau et un tentacule ; la pente de la gorge


def behind(x, z, d):
    """Un rang du fond ou du milieu : derrière la face des tentacules, et creusé en gorge le long de leur silhouette, comme le
    fond d'un bas-relief autour de sa figure."""
    p = probe(x, z)
    return d if p is None else min(d, max(0.0, p[0] + WS * p[1] - WG))


def in_front(x, z, s, d):
    """Le rang de devant : devant la face des tentacules qu'il couvre, son creux comblé au-dessus d'eux ; son bord arrondi
    les rencontre sous le col d'écume."""
    p = probe(x, z)
    if p is None or p[1] > 0: return d
    return max(d, (p[0] + WG) * (1 - (1 - min(s / RR, 1.0)) ** 2.5))


sea_objs = [sea_layer('mer_fond', top_b, SB, DB, mat_b, 11, lambda x, z, s, d: behind(x, z, d)),
            sea_layer('mer_milieu', top_m, SM, DM, mat_m, 12, lambda x, z, s, d: behind(x, z, d)),
            sea_layer('mer_devant', top_f, SF_, DF, mat_f, 13, in_front)]
sea_objs += [foam_mass('ecume_fond', crest_foam(top_b, SB, 21, 1.0), YF - DB - 0.004, DB + 0.010, behind),     # elle passe derrière : ôtée autour d'eux, ses éclats flottaient seuls
             foam_mass('ecume_milieu', crest_foam(top_m, SM, 22, 1.1), YF - DM - 0.004, DM + 0.010, behind),
             foam_mass('ecume_devant', crest_foam(top_f, SF_, 23, 1.15), YF - DF - 0.004, RELMAX)]
# là où chaque tentacule sort de l'eau, un col d'écume sur toute sa largeur, au bord du rang de devant : il cache la
# rencontre de l'eau et de la peau ; sur ses côtés, l'eau gicle
rnd_s = random.Random(31); collar = []
for t_ in (t_g, t_d):
    co_t = world_co(t_); xs_t = co_t[np.abs(co_t[:, 2] - np.array([top_f(x) for x in co_t[:, 0]])) < 0.015][:, 0]
    if not len(xs_t): continue
    xa, xb = xs_t.min() - 0.015, xs_t.max() + 0.015
    for x in np.arange(xa, xb, 0.005):
        for _ in range(2):
            r = rnd_s.uniform(0.010, 0.020); collar.append((x + rnd_s.uniform(-0.003, 0.003), top_f(x) - rnd_s.uniform(0.2, 1.3) * r, r))
        r = rnd_s.uniform(0.006, 0.011); collar.append((x + rnd_s.uniform(-0.003, 0.003), top_f(x) + rnd_s.uniform(0.0, 0.6) * r, r))
    for x0 in (xa, xb):
        for k in range(10):
            x = x0 + rnd_s.uniform(-0.025, 0.025); collar.append((x, top_f(x) + rnd_s.uniform(0.0, 0.025), rnd_s.uniform(0.008, 0.015)))
if collar: sea_objs.append(foam_mass('ecume_tentacules', collar, YF - DF - 0.006, RELMAX))
waves = []
for o in sea_objs:
    for k, h_ in enumerate(split_x(o)):
        if h_: leaves[k].append(h_); waves.append(h_)
# le kraken est derrière la porte : son œil regarde par le hublot droit, pupille en fente comme celle d'une pieuvre, sa peau
# violette dans tout le hublot. Une peau lisse et marbrée : celle du tentacule, plaquée sur un disque, y mettait ses ventouses.
skin_k = lib.principled('peau_kraken', srgb('#3b2a78'), 0.0, 0.45)
N_, L_ = skin_k.node_tree.nodes, skin_k.node_tree.links; pk_ = next(n for n in N_ if n.type == 'BSDF_PRINCIPLED')
nz_ = N_.new('ShaderNodeTexNoise'); nz_.inputs['Scale'].default_value = 22.0; nz_.inputs['Detail'].default_value = 6.0
rp_ = N_.new('ShaderNodeValToRGB'); el_ = rp_.color_ramp.elements
el_[0].position, el_[0].color = 0.35, (*srgb('#1f1644'), 1); el_[1].position, el_[1].color = 0.7, (*srgb('#3a2a76'), 1)
L_.new(nz_.outputs['Fac'], rp_.inputs['Fac']); L_.new(rp_.outputs['Color'], pk_.inputs['Base Color'])
bp_ = N_.new('ShaderNodeBump'); bp_.inputs['Strength'].default_value = 0.4
L_.new(nz_.outputs['Fac'], bp_.inputs['Height']); L_.new(bp_.outputs['Normal'], pk_.inputs['Normal'])
vit_r = next(o for o in leaves[1] if o.name.startswith('vitre_'))
vit_r.data.materials.clear(); vit_r.data.materials.append(skin_k)
RE, EOUT = f('re', '0.09'), f('eyeout', '0.028')                         # le rayon de l'œil, et ce qu'il sort de la peau
xe, ze = (LX[1][0] + LX[1][1]) / 2 + f('ex', '0.012'), ZH - f('ez', '0.012')
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=RE, location=(xe, YF - 0.006 - EOUT + RE, ze))
eye = bpy.context.active_object; eye.name = 'oeil_kraken'
bm = bmesh.new(); bm.from_mesh(eye.data)                                 # sa calotte seule : la sphère entière sortait de 9 cm derrière le battant
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, YF - 0.002 - eye.location.y, 0), plane_no=(0, 1, 0), clear_outer=True)
bm.to_mesh(eye.data); bm.free()
for pl in eye.data.polygons: pl.use_smooth = True
eye.data.materials.append(eye_material('oeil_kraken', f('iris', '0.8') * RE, f('slitw', '0.040'), f('slith', '0.010')))
eyes = [eye, torus('paupiere_kraken', (xe, YF - 0.010, ze), math.sqrt(RE ** 2 - (RE - EOUT) ** 2) + 0.004, 0.016, skin_k)]
leaves[1] += eyes
print('MER', [round(v * 1000) for v in (*vbox(waves)[0], *vbox(waves)[1])])


def on_post(post, c, ang, z, out=0.0):
    """Le point de la surface d'un poteau dans la direction ang à la hauteur z (rayon lancé vers l'axe), poussé de out."""
    d = Vector((math.cos(ang), math.sin(ang), 0))
    h = E.ray_hit([post], Vector((c.x, c.y, z)) + d * 0.6, -d)
    return (h if h is not None else Vector((c.x, c.y, z)) + d * 0.15) + d * out, d


# ---------- le pieu gauche : deux ligatures, un tricorne de cuir de travers sur son haut, une lanterne, « GARE AU KRAKEN » ----------
# Movsar : « le chapeau sur le poteau gauche est nul », puis « mets un vrai chapeau de pirate, super quali » : le tricorne
# de cuir usé de Benjamin Huguenin, cousu, patiné, remplace le tricorne en carton d'Aartee ; un goéland essayé à sa place
# était hors sujet. Sa corne de devant vers qui arrive, un peu vers la porte.
lash_g = [wrap([posts[0]], (cL.x, cL.y, f('lz1', '1.74')), (0, 0, 1), RJ, hemp, turns=2, name='ligature_pieu_g_haut'),
          wrap([posts[0]], (cL.x, cL.y, f('lz2', '0.98')), (0, 0, 1), RJ, hemp, turns=2, name='ligature_pieu_g_bas')]


def leather_hat(name, width, sat=1.0, val=1.0):
    """Le tricorne de cuir, à la largeur width, l'origine au milieu de son dessous, la corne de devant vers -Y ; sat et val
    teintent le cuir (le noir de la tête de mort)."""
    hp_ = lib.load(HAT, name + '_source')
    o = E.weld(hp_.objs, name)
    if hp_.root.name in bpy.data.objects: bpy.data.objects.remove(hp_.root)
    E.unify_materials(o); E.merge(o, 0.0005)
    for m in o.data.materials:
        lib.matte(m, 0.62)
        if sat != 1.0 or val != 1.0: desaturate(m, sat, val)
    lo, hi, d = size(o)
    o.data.transform(Matrix.Translation(Vector((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))))
    o.data.transform(Matrix.Scale(width / d.x, 4))
    sub = o.modifiers.new('lisse', 'SUBSURF'); sub.levels = sub.render_levels = 1
    return o


hat_p = leather_hat('tricorne_pieu', f('hatpw', '0.30'), f('hpsat', '1.0'), f('hpval', '0.9'))
top_ = E.ray_hit(posts[:1] + caps, Vector((cL.x, cL.y, 6.0)), Vector((0, 0, -1)))
hat_p.matrix_world = (Matrix.Translation((cL.x + f('hpx', '0.005'), cL.y + f('hpy', '-0.01'), 0)) @ Matrix.Rotation(math.radians(f('hpyaw', '12')), 4, 'Z')
                      @ Matrix.Rotation(math.radians(f('hptilt', '3')), 4, 'X') @ Matrix.Rotation(math.radians(f('hproll', '-3')), 4, 'Y'))
bpy.context.view_layer.update()
co_h = world_co(hat_p); inside = np.hypot(co_h[:, 0] - cL.x, co_h[:, 1] - cL.y) < 0.8 * rL
# sa calotte posée sur le haut du pieu : posé par son point le plus bas, une corne de travers, il flottait de 2 cm
hat_p.matrix_world = Matrix.Translation((0, 0, top_.z - f('hpsink', '0.012') - co_h[inside, 2].min())) @ hat_p.matrix_world
bpy.context.view_layer.update()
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


q0, _ = on_post(posts[0], cL, math.radians(-90), f('lzh', '1.56'))            # un crochet de fer sur le devant du pieu
hk = q0 + Vector((0, -f('lo', '0.11'), 0))
lantern_g = [lib.cyl('crochet_tige', q0 + Vector((0, 0.03, 0)), hk, 0.008, iron, verts=12), lib.cyl('crochet_bout', hk - Vector((0, 0, 0.006)), hk + Vector((0, 0, 0.035)), 0.008, iron, verts=12)]
lantern_g += lantern(0, hk.x, hk.y, hk.z - 0.008)
# « GARE AU KRAKEN » : une planchette clouée sur le devant du pieu, tournée vers le tentacule du battant
ZKR = f('zkr', '0.80')
qk, _ = on_post(posts[0], cL, math.radians(-90), ZKR)
Mk = Matrix.Translation(Vector((cL.x, qk.y - 0.013, ZKR))) @ Matrix.Rotation(math.radians(f('kyaw', '12')), 4, 'Z') @ Matrix.Rotation(math.radians(-4), 4, 'Y')
board_k = lib.box('planchette', (-0.15, -0.012, -0.05), (0.15, 0.012, 0.05), board_wood, bevel_mm=4)
word = text_line('gare_au_kraken', A.get('ktext', 'GARE AU KRAKEN'), 0.04, font, 1.0, 0.26, -0.012, 0.003, cream)
kn = [lib.cyl(f'clou_planchette_{i}', (x_, -0.012, 0), (x_, -0.018, 0), 0.007, iron, verts=12) for i, x_ in enumerate((-0.125, 0.125))]
for o in [board_k, word]: o.data.transform(Mk)
for o in kn: o.matrix_world = Mk @ o.matrix_world
side_g = lash_g + [hat_p] + lantern_g + [board_k, word] + kn

# ---------- le pieu droit : la tête de mort coiffée d'un tricorne, deux sabres croisés derrière elle, ligaturés au dos ----------
SKULL_H = f('skull', '260') / 1000
TOP_R = E.ray_hit(posts[1:] + caps, Vector((cR.x, cR.y, 6.0)), Vector((0, 0, -1))).z    # le dessus du bouchon
sk = lib.load(SKULL, 'crane')
sk.rotz(f('srot', '-50')).fit('H', SKULL_H * 1000)                                 # le regard vers qui arrive, un peu vers la porte
skull = E.weld(sk.objs, 'crane')
if sk.root.name in bpy.data.objects: bpy.data.objects.remove(sk.root)
E.merge(skull, 0.0004)
for m in skull.data.materials:
    lib.lit(m); desaturate(m, f('ssat', '0.45'), f('sval', '0.95')); lib.matte(m, 0.55)                  # os vieilli, pas blanc de craie
slo, shi, sd = size(skull)
skull.data.transform(Matrix.Translation(Vector((cR.x + f('sx', '0.0') - (slo.x + shi.x) / 2, cR.y + f('sy', '-0.02') - (slo.y + shi.y) / 2,
                                                TOP_R - f('ssink', '0.015') - slo.z))))
# les sabres se croisent devant le pieu sous la tête de mort, comme sous le crâne d'un pavillon : lames vers le haut, leurs
# pointes de part et d'autre de la mâchoire, gardes en bas ; la ligature les serre au pieu à leur croisement. Derrière le
# pieu, dans 33 cm, on n'en voyait qu'une poignée.
ANG, KS = f('xang', '38'), f('ks', '0.50')
XSC, ZSC = cR.x + f('xsh', '0.0'), TOP_R + f('xzc', '-0.215')
Y_SAB = cR.y - rR - f('ysab', '0.004')                                  # le dos des lames, juste devant le pieu
sabres = []
for k in range(2):
    sb = lib.load(lib.ph('wooden_handle_saber'), f'sabre_{k}')
    o = E.weld(sb.objs, f'sabre_{k}')
    if sb.root.name in bpy.data.objects: bpy.data.objects.remove(sb.root)
    lo, hi, d = size(o)
    o.data.transform(Matrix.Translation(-(lo + hi) / 2)); o.data.transform(Matrix.Scale(KS, 4))
    if A.get('guardup'): o.data.transform(Matrix.Rotation(math.pi, 4, 'X'))       # la garde en haut
    o.data.transform(Matrix.Rotation(math.radians(90), 4, 'Z'))                    # le plat de la lame face à l'allée
    if k: mirror_x(o)
    o.data.transform(Matrix.Rotation(math.radians(ANG if k == 0 else -ANG), 4, 'Y'))
    lo, hi, d = size(o)
    o.data.transform(Matrix.Translation(Vector((XSC, Y_SAB - 0.024 * k - hi.y, ZSC))))
    sabres.append(o)
hat = leather_hat('tricorne', f('hatw', '0.30'), f('hatsat', '0.6'), f('hatval', '0.3'))     # le même cuir, teint en noir
hat.data.transform(Matrix.Rotation(math.radians(f('hatyaw', '-10')), 4, 'Z'))                   # la corne de devant où regarde le crâne
hat.data.transform(Matrix.Rotation(math.radians(f('hatroll', '-13')), 4, 'Y') @ Matrix.Rotation(math.radians(f('hatpitch', '9')), 4, 'X'))
bpy.context.view_layer.update()
slo, shi, sd = size(skull); lo, hi, d = size(hat)
hat.location = Vector(((slo.x + shi.x) / 2 - (lo.x + hi.x) / 2, (slo.y + shi.y) / 2 - (lo.y + hi.y) / 2, shi.z + 0.05 - lo.z)); bpy.context.view_layer.update()
gaps = []
for gx in np.linspace(slo.x + 0.25 * sd.x, shi.x - 0.25 * sd.x, 7):
    for gy in np.linspace(slo.y + 0.2 * sd.y, shi.y - 0.2 * sd.y, 5):
        top_s = E.ray_hit([skull], Vector((gx, gy, shi.z + 1.0)), Vector((0, 0, -1)))
        if top_s is None: continue
        up = E.ray_hit([hat], top_s, Vector((0, 0, 1)))
        if up is not None: gaps.append(up.z - top_s.z)
hat.location.z -= (min(gaps) if gaps else 0.05) + f('hatsink', '0.06'); bpy.context.view_layer.update()
lash_r = wrap([posts[1]] + sabres, (cR.x, cR.y, ZSC), (0, 0, 1), RJ, hemp, turns=2, name='ligature_sabres')
crown = [skull] + sabres + [hat, lash_r]
print('COURONNE crâne', [round(v * 1000) for v in size(skull)[2]], '| tricorne haut', round(size(hat)[1].z * 1000),
      '| sabres', [round(v * 1000) for v in (lib.bbox(sabres)[1] - lib.bbox(sabres)[0])], 'haut', round(lib.bbox(sabres)[1].z * 1000))

# ---------- les socles : un peu de sable au pied de chaque pieu, dans ses 40 cm, contre le mur ----------
sable = lib.pbr('sable', 'coast_sand_02', 1.2, tint=(0.93, 0.86, 0.74))
MDX, MDY = SIDE - CLR - f('mmarg', '0.03'), f('md', '0.70')
mounds = []
for side, c in ((-1, cL), (1, cR)):
    mb = E.sand_bank(f'socle_{"gd"[side > 0]}', MDX, MDY, f('mh', '0.12'), sable, seed=12 + side, shoulder=f('shoulder', '0.07'), wob=0.02, bumps=0.15)
    mb.location = Vector((side * XP, -MDY / 2 - 0.01, 0)); bpy.context.view_layer.update()
    mounds.append(mb)
placed = [('pieu_g', cL.xy, rL), ('pieu_d', cR.xy, rR)]                           # empreintes au sol, pour vérifier que rien ne se chevauche


def at(side, d, y):
    """Un point d'un socle : d vers l'extérieur depuis l'axe du pieu, y depuis son axe."""
    c = cL if side < 0 else cR
    return Vector((c.x + side * d, c.y + y, 0))


def ground_z(x, y, r):
    """Le point le plus bas du sable sous une pièce posée de rayon r : rien ne flotte du côté de la pente."""
    pts_ = [(x + r * math.cos(a), y + r * math.sin(a)) for a in [j * math.pi / 4 for j in range(8)]] if r else []
    zs = [z for z in (E.surface_z(mounds, px, py, None) for px, py in pts_ + [(x, y)]) if z is not None]
    return min(zs) if zs else 0.0


def put(asset, name, axis, mm, side, d, y, yaw, sink, path=None, tilt=(0, 0)):
    """Pose un modèle sur le socle d'un côté (repère at) ; sink : part enfoncée de sa hauteur ; path : un modèle Sketchfab au
    lieu de Poly Haven ; tilt : rotations en X et en Y d'abord, en degrés."""
    c = at(side, d, y)
    p = lib.load(path or lib.ph(asset), name)
    p.root.rotation_euler.x, p.root.rotation_euler.y = math.radians(tilt[0]), math.radians(tilt[1])
    p.rotz(yaw).fit(axis, mm)
    lo, hi = p.bbox(); rr = 0.5 * min(hi.x - lo.x, hi.y - lo.y)
    p.root.location += Vector((c.x - (lo.x + hi.x) / 2, c.y - (lo.y + hi.y) / 2, ground_z(c.x, c.y, rr * 0.9) - lo.z - sink * (hi.z - lo.z) - 0.01))
    bpy.context.view_layer.update()
    placed.append((name, c.xy, rr))
    return p.meshes


STAR_SRC = {}


def star_source():
    """L'étoile de mer scannée, chargée une fois : allégée, couchée à plat face bombée en haut, centrée, ramenée à 1 m de
    diamètre, recolorée en orange corail."""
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
    gx = (E.surface_z(mounds, c.x + 0.04, c.y) - E.surface_z(mounds, c.x - 0.04, c.y)) / 0.08
    gy = (E.surface_z(mounds, c.x, c.y + 0.04) - E.surface_z(mounds, c.x, c.y - 0.04)) / 0.08
    tilt = Vector((0, 0, 1)).rotation_difference(Vector((-gx, -gy, 1)).normalized()).to_matrix().to_4x4()
    me.transform(Matrix.Translation(Vector((c.x, c.y, zc - 0.004))) @ tilt @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Scale(D, 4))
    placed.append((name, c.xy, D / 2))
    return lib.link(bpy.data.objects.new(name, me))


def post_star(name, post, c, phi, z, D, rot):
    """L'étoile de mer scannée plaquée sur un pieu : chaque sommet suit la surface réelle du bois (une grille de rayons vers
    l'axe), les bras épousent la courbure, le dessous enfoncé de 3 mm."""
    src = star_source(); me = src.data.copy(); me.name = name
    me.transform(Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Scale(D, 4))
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    q0_, _ = on_post(post, c, phi, z); rc = (q0_ - Vector((c.x, c.y, z))).length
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


def doubloons(name, c, n, spread, seed):
    """Doublons tombés sur le sable (les photos Smithsonian du coffre, pièce 01), de travers, à moitié enfoncés ; aucun hors
    du socle."""
    rnd_c = random.Random(seed); out = []
    for i in range(n):
        a = rnd_c.uniform(0, 2 * math.pi); rr = spread * math.sqrt(rnd_c.random())
        x, y = c.x + rr * math.cos(a), c.y + rr * math.sin(a)
        if E.surface_z(mounds, x, y, None) is None: continue
        o = lib.link(T.coin(f'{name}_{i}', COINS[i % 2], rnd_c.uniform(36, 42), 3.2))
        nrm = Vector((rnd_c.uniform(-0.3, 0.3), rnd_c.uniform(-0.3, 0.3), 1)).normalized()
        o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(nrm) @ Quaternion((0, 0, 1), rnd_c.uniform(0, 2 * math.pi))
        o.location = (x, y, E.surface_z(mounds, x, y) + 0.0008)
        out.append(o)
    placed.append((name, c.xy, spread))
    return out


COIN_SET = T.coin_set([(COINS[0], 38.0), (COINS[1], 35.0)])
for o in COIN_SET.objects: o.location.z = -200                                      # la source des instances, hors de toutes les vues


def open_chest(name, mm, side, d, y, yaw, open_deg, sink=0.02):
    """Le coffret ouvert sur sa charnière, plein de doublons (le tas de la pièce 01 en petit), un peu enfoncé dans le sable."""
    c = at(side, d, y)
    p = lib.load(lib.ph('treasure_chest'), name)
    body, lid = p.part('treasure_chest_bottom'), p.part('treasure_chest_lid')
    p.fit('L', mm)
    blo, bhi = lib.bbox([body]); llo, lhi = lib.bbox([lid])
    lib.rotate_about(lid, Vector((0, lhi.y, llo.z + 0.0015)), 'X', -open_deg)
    ax, by, rim = (bhi.x - blo.x) / 2 - 0.010, (bhi.y - blo.y) / 2 - 0.009, bhi.z
    cx, cy = (blo.x + bhi.x) / 2, (blo.y + bhi.y) / 2
    rnd_h = random.Random(5); lumps = [(rnd_h.uniform(-ax, ax), rnd_h.uniform(-by, by), rnd_h.uniform(-0.003, 0.005)) for _ in range(7)]

    def hz(x, y):
        u, v = (x - cx) / ax, (y - cy) / by
        h = 0.026 * max(0.0, 1 - 0.75 * u * u - 0.9 * v * v) ** 0.8 + sum(a * math.exp(-((x - lx - cx) ** 2 + (y - ly - cy) ** 2) / 0.0004) for lx, ly, a in lumps)
        return rim + 0.002 + max(0.0, h)
    heap = T.heightfield(f'{name}_tas', cx - ax, cx + ax, cy - by, cy + by, 0.007, hz, mat=lib.principled('masse_or', (0.30, 0.19, 0.06), 1.0, 0.55))
    T.scatter(heap, COIN_SET, 0.017, layers=((-0.004, 0, 0.55), (0.0, 1, 0.32)), seed=2)
    heap.parent = p.root; heap.matrix_parent_inverse = p.root.matrix_world.inverted()   # suit le coffret sans prendre son échelle
    p.objs.append(heap)
    p.rotz(yaw)
    blo, bhi = lib.bbox([body]); rr = 0.5 * min(bhi.x - blo.x, bhi.y - blo.y)
    p.root.location += Vector((c.x - (blo.x + bhi.x) / 2, c.y - (blo.y + bhi.y) / 2, ground_z(c.x, c.y, rr * 0.9) - blo.z - sink))
    bpy.context.view_layer.update()
    placed.append((name, c.xy, rr))
    return p.meshes, heap, c, Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Vector((0, -1, 0)), rr, lib.bbox([body])[1].z, by + 0.009


# --- au pied du pieu gauche : un crabe, une étoile de mer, quelques doublons ; deux étoiles et des balanes sur le pieu ---
crab_m = put(None, 'crabe', 'L', f('crab', '170'), -1, f('crd', '0.005'), f('cry', '-0.34'), f('cryaw', '20'), 0.0, path=CRAB)
smalls = [sand_star('etoile_g', at(-1, f('s1d', '-0.085'), f('s1y', '-0.19')), f('star1', '0.09'), 10)]
smalls += doubloons('pieces_g', at(-1, 0.065, -0.19), 5, 0.035, 11)
sea = [post_star('etoile_pieu_0', posts[0], cL, math.radians(-55), 0.56, 0.11, 15), post_star('etoile_pieu_1', posts[0], cL, math.radians(-125), 0.36, 0.10, 70)]
shellc = lib.principled('balanes', srgb('#6b6358'), 0.0, 0.8)            # plus clair, au rendu, elles faisaient des perles blanches
rnd_b = random.Random(21)
for k in range(14):                                                                  # balanes en grappe au pied du pieu gauche, juste au-dessus du sable
    ang = math.radians(rnd_b.uniform(-170, -60)); z = 0.11 + 0.12 * rnd_b.random() ** 1.6; r_ = rnd_b.uniform(0.007, 0.012)
    q, d = on_post(posts[0], cL, ang, z, -0.003)
    bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=r_, radius2=r_ * 0.45, depth=r_ * 1.1, location=q + d * (r_ * 0.55))
    o = bpy.context.active_object; o.name = f'balane_{k}'; o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d); o.data.materials.append(shellc); sea.append(o)
smalls += sea

# --- au pied du pieu droit : le coffret ouvert plein de doublons, son collier de perles, deux pierres ---
chest_m, heap, CH_C, CH_F, CH_R, CH_RIM, CH_HD = open_chest('coffret', f('chest', '190'), 1, f('chd', '0.0'), f('chy', '-0.25'), f('chyaw', '-8'), f('chopen', '100'))
side_ = Vector((-CH_F.y, CH_F.x, 0))
on_heap = lambda q: (E.ray_hit([heap], Vector((q.x, q.y, 5.0)), Vector((0, 0, -1))) or Vector((0, 0, CH_RIM))).z
pp = [CH_C + CH_F * 0.01 + side_ * 0.02, CH_C + CH_F * (CH_HD + 0.004) + side_ * 0.035, CH_C + CH_F * (CH_HD + 0.012) + side_ * 0.045,
      CH_C + CH_F * (CH_HD + 0.035) + side_ * 0.055, CH_C + CH_F * (CH_HD + 0.05) + side_ * 0.07]
pz = [on_heap(pp[0]) + 0.004, CH_RIM + 0.008, CH_RIM - 0.055, E.surface_z(mounds, pp[3].x, pp[3].y) + 0.005, E.surface_z(mounds, pp[4].x, pp[4].y) + 0.005]
pearls = T.pearls('perles_coffret', lib.smooth_path([Vector((q.x, q.y, z_)) for q, z_ in zip(pp, pz)], 0.005), d_mm=9)
props = chest_m + [pearls]
smalls += doubloons('pieces_d', CH_C + CH_F * (CH_HD + 0.06) - side_ * 0.05, 5, 0.03, 5)
for k, (d, y, col, ior, r_) in enumerate(((0.065, -0.41, (0.85, 0.02, 0.04), 1.76, 14), (-0.035, -0.44, (0.03, 0.10, 0.75), 1.77, 12))):
    q = at(1, d, y); zs_ = E.surface_z(mounds, q.x, q.y, None)
    if zs_ is None or zs_ < 0.03: print('PIERRE HORS DU SABLE', k); continue
    gm = T.gem(f'gemme_{k}', r_, col, ior)
    gm.location = (q.x, q.y, zs_ + 0.004); gm.rotation_euler = (0.3 * k, -0.2, k)
    smalls.append(gm)

# ---------- un filet de pêche pendu à trois clous devant le pieu droit, trois flotteurs de verre, une étoile prise dedans ----------
# Mailles en losanges, simulé (tissu) contre le pieu : il retombe en festons entre les clous et épouse le bois ; chaque arête
# devient une ficelle. Il reste devant le pieu, dans ses 40 cm, sous la ligature des sabres et au-dessus du coffret.
NET_W, NET_H = f('netw', '0.28'), f('neth', '0.55')
NS = NET_W / 8                                                                      # les trois clous tombent sur des nœuds de la maille
NET_TOP, NET_PHI = f('nettop', '1.22'), math.radians(f('netphi', '-90'))
RN = rR + 0.014
NAILS = (NS, NET_W / 2, NET_W - NS)                                               # un nœud des coins n'a pas de maille sous lui


def sag(u):
    """Le bord haut retombe en festons entre les clous, et tout le filet en dessous avec lui."""
    for a_, b_ in zip(NAILS[:-1], NAILS[1:]):
        if a_ <= u <= b_: return f('netsag', '0.06') * max(0.0, math.sin(math.pi * (u - a_) / (b_ - a_))) ** 1.4   # un sinus à -1e-17 rendait un complexe
    return 0.0


rnd_n = random.Random(31)
bm = bmesh.new(); vid, uvv = {}, {}
na = int((NET_W + NET_H) / NS) + 2
for a in range(-na, na + 1):
    for b in range(-na, na + 1):
        u, v = (a + b) * NS / 2, (a - b) * NS / 2
        if -1e-6 <= u <= NET_W + 1e-6 and -1e-6 <= v <= NET_H + 1e-6:
            uj, vj = (u, v) if v < 1e-3 else (u + rnd_n.uniform(-0.004, 0.004), v + rnd_n.uniform(-0.003, 0.005))   # mailles nouées à la main
            ph = NET_PHI + (uj - NET_W / 2) / RN
            vid[a, b] = bm.verts.new((cR.x + RN * math.cos(ph), cR.y + RN * math.sin(ph), NET_TOP - vj - sag(uj))); uvv[a, b] = (u, v)
tears = [(0.19, 0.33, 0.05), (0.07, 0.48, 0.04)]                                   # deux accrocs
for (a, b) in vid:
    q = [vid.get(k) for k in ((a, b), (a + 1, b), (a + 1, b + 1), (a, b + 1))]
    if not all(q): continue
    uc, vc = (a + b + 1) * NS / 2, (a - b) * NS / 2
    if any(math.hypot(uc - tu, vc - tv) < tr for tu, tv, tr in tears): continue
    if vc > NET_H - 0.12 and rnd_n.random() < 0.4: continue                          # le bas effiloché
    bm.faces.new(q)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
# les îlots que les accrocs et le bas effiloché détachent tombaient sous le sol (à -1,9 m) : on ne garde que ce qui tient au
# bord haut, donc aux clous
keep = {v for k, v in vid.items() if v.is_valid and uvv[k][1] < 1e-3}; stack = list(keep)
while stack:
    v_ = stack.pop()
    for e in v_.link_edges:
        w = e.other_vert(v_)
        if w not in keep: keep.add(w); stack.append(w)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in keep], context='VERTS')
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
print('FILET', len(P_NET), 'noeuds, de', round(min(p.z for p in P_NET) * 1000), 'à', round(max(p.z for p in P_NET) * 1000))
twine = lib.principled('ficelle', srgb('#7a6040'), 0.0, 0.9)
net.data.materials.append(twine)
wf = net.modifiers.new('ficelle', 'WIREFRAME'); wf.thickness = f('twine', '0.0045'); wf.use_even_offset = True; wf.use_relative_offset = False
E.apply_modifiers(net)
for pl in net.data.polygons: pl.use_smooth = True
net_nails = []
for k, n_ in enumerate(NAILS):                                                     # les trois clous, têtes dehors
    i = min(range(len(UV0)), key=lambda i: (UV0[i][0] - n_) ** 2 + UV0[i][1] ** 2)
    p = P_NET[i]; o_ = Vector((p.x - cR.x, p.y - cR.y, 0)).normalized()
    net_nails.append(lib.cyl(f'clou_filet_{k}', p - o_ * 0.012, p + o_ * 0.010, 0.007, iron, verts=16, bevel_mm=1.5))


def net_at(u, v):
    """Le nœud du filet simulé le plus proche de (u, v), en mètres depuis son coin haut gauche, et la direction qui sort du pieu."""
    i = min(range(len(UV0)), key=lambda i: (UV0[i][0] - u) ** 2 + (UV0[i][1] - v) ** 2)
    p = P_NET[i]
    return p, Vector((p.x - cR.x, p.y - cR.y, 0)).normalized()


floats = []
for k, (u, v, rf, hx) in enumerate(((0.08, 0.33, 0.048, '#2f7a42'), (0.21, 0.40, 0.046, '#9a6a1e'), (0.14, 0.19, 0.042, '#2b6a7c'))):
    p, out_ = net_at(u, v)
    c_ = p + out_ * (rf + 0.007) - Vector((0, 0, rf * 0.3))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=rf, location=c_)
    s_ = bpy.context.active_object; s_.name = f'flotteur_{k}'
    s_.data.materials.append(lib.principled(f'verre_flotteur_{k}', srgb(hx), 0.0, 0.08, **{'Transmission Weight': 0.7, 'IOR': 1.5}))
    for pl in s_.data.polygons: pl.use_smooth = True
    e2 = Vector((0, 0, 1)); e3 = out_.cross(e2); rr_ = rf + 0.003
    circle = lambda ea, eb: [c_ + (ea * math.cos(a_) + eb * math.sin(a_)) * rr_ for a_ in [j * 2 * math.pi / 48 for j in range(49)]]
    floats += [s_, lib.tube(f'resille_{k}_0', circle(out_, e3), 0.003, twine, res=2), lib.tube(f'resille_{k}_1', circle(out_, e2), 0.003, twine, res=2),
               lib.tube(f'resille_{k}_2', circle(e3, e2), 0.003, twine, res=2), lib.tube(f'attache_{k}', [c_ + e2 * rr_, p + Vector((0, 0, 0.004))], 0.0035, twine, res=2)]
p, out_ = net_at(0.20, 0.16)
me_s = star_source().data.copy(); me_s.name = 'etoile_filet'
me_s.transform(Matrix.Translation(p + out_ * 0.006) @ Vector((0, 0, 1)).rotation_difference(out_).to_matrix().to_4x4()
               @ Matrix.Rotation(math.radians(30), 4, 'Z') @ Matrix.Scale(f('starnet', '0.10'), 4))
smalls += [net, lib.link(bpy.data.objects.new('etoile_filet', me_s))] + floats + net_nails
bpy.data.objects.remove(star_source())

bpy.context.view_layer.update()                                                     # les rotations des clous, pièces et balanes posées avant la coupe
for o in props + crab_m: lib.cut_below(o, 0.0)
for o in smalls: lib.cut_below(o, 0.0)
for i in range(len(placed)):
    for j in range(i + 1, len(placed)):
        (na_, ca, ra), (nb_, cb, rb) = placed[i], placed[j]
        if (Vector(ca) - Vector(cb)).length < ra + rb - 0.005: print('CHEVAUCHE', na_, nb_, round(((Vector(ca) - Vector(cb)).length - ra - rb) * 1000))

# ---------- mesure : rien au-dessus de 2,10, chaque côté dans ses 40 cm et hors du débattement, chaque battant à lui seul ----------
leaf_objs = leaves[0] + leaves[1]
side_objs = structure + side_g + crown + mounds + props + crab_m + smalls
piece = leaf_objs + side_objs
bpy.context.view_layer.update()
lo, hi = vbox(piece)
TOP = hi.z
highest = sorted(((round(vbox([o])[1].z * 1000), o.name) for o in piece if len(o.data.vertices) and vbox([o])[1].z > DH - 0.12), reverse=True)
outside, leaf_bad = [], []
for o in side_objs:
    co = world_co(o); co = co[co[:, 2] > 0.003]
    if not len(co): continue
    ax_ = np.abs(co[:, 0])
    if ax_.max() > DW / 2 + SIDE + 0.001 or ax_.min() < DW / 2 + CLR: outside.append((o.name, round(ax_.min() * 1000), round(ax_.max() * 1000)))
for k, objs_ in enumerate(leaves):
    for o in objs_:
        xs = world_co(o)[:, 0] * (1 if k == 0 else -1)                   # ramené au battant gauche : de -0,90 au battement
        if xs.min() < -DW / 2 or xs.max() > -0.001: leaf_bad.append((o.name, round(xs.min() * 1000), round(xs.max() * 1000)))
RELIEF_D = YF - min(world_co(o)[:, 1].min() for o in leaf_objs)                   # ce que le décor des battants avance devant leurs planches
DEPTH = -min(world_co(o)[:, 1].min() for o in side_objs)                         # la profondeur des côtés, depuis le nu du mur
print('EMPRISE', [round(v * 1000) for v in (hi - lo)], [round(v * 1000) for v in (*lo, *hi)])
for o in piece:
    l_, h_ = lib.bbox([o])
    if l_.z < -0.003: print('SOUS LE SOL', o.name, [round(v * 1000) for v in (*l_, *h_)])
print('HAUT', round(TOP * 1000), 'pour', round(DH * 1000), 'TROP HAUT' if TOP > DH else 'ok', '| les plus hauts', highest[:5])
print('CÔTÉS hors de leurs 40 cm ou dans le débattement', outside if outside else 'aucun', '| profondeur des côtés', round(DEPTH * 1000))
print('BATTANTS', leaf_bad if leaf_bad else 'chacun à lui seul', '| relief devant les planches', round(RELIEF_D * 1000), 'pour', round(RELMAX * 1000),
      'TROP' if RELIEF_D > RELMAX + 0.0005 else 'ok')
if A.get('measure'): sys.exit(0)

# ---------- studio et rendu : un mur et sa baie pour situer la porte, hors des vues et des cotes ----------
wall_m = lib.principled('mur', srgb(A.get('mur', '#3c3b3f')), 0.0, 0.92)
wall = [lib.box('mur_g', (-2.6, 0.0, 0.0), (-DW / 2, 0.20, 2.9), wall_m), lib.box('mur_d', (DW / 2, 0.0, 0.0), (2.6, 0.20, 2.9), wall_m),
        lib.box('mur_haut', (-DW / 2, 0.0, DH), (DW / 2, 0.20, 2.9), wall_m)]
lib.studio('studio_small_09', f('env', '0.22'), rot=40)
c = Vector((0, 0, 1.2))
lib.area('key', (2.6, -5.4, 4.6), c, 1900, 1.2, (1.0, 0.93, 0.84))
lib.area('rim', (-3.0, -3.0, 3.8), c, 650, 2.0, (0.88, 0.94, 1.0))
lib.area('fill', (-5.2, -3.4, 1.8), c, 280, 3.5)
lib.shadow_catcher(40)
dev = lib.cycles(W, H, SAMPLES, exposure=f('exposure', '0'))
print('DEVICE', dev)
cam = lib.camera(f('lens', '55'))
E.frame_tight(cam, piece, az=f('az', '-22'), el=f('el', '11'), margin=0.04)
if A.get('zoomt'):                                                                 # contrôle : la mer autour de chaque tentacule, de face et de biais
    for k_, t_ in enumerate((t_g, t_d)):
        co_ = world_co(t_); co_ = co_[co_[:, 2] < 0.5]
        cadre = lib.box(f'cadre_{k_}', (co_[:, 0].min() - 0.08, YF - RELMAX, ZW0), (co_[:, 0].max() + 0.08, YF, 0.52)); cadre.hide_render = True
        for tag_, az_, el_ in (('face', -8, 6), ('biais', -22, 11)):
            E.frame_tight(cam, [cadre], az=az_, el=el_, margin=0.02)
            lib.render(os.path.join(OUT, f'zoom-{"gd"[k_]}-{tag_}.png'))
    sys.exit(0)
if not A.get('lines-only'):
    lib.render(os.path.join(OUT, 'hero.png'), white=True)
    if A.get('close'):                                                             # le nom, les hublots et les heurtoirs, puis la tête de mort
        E.frame_tight(cam, signs + letters + portholes + knockers, az=f('caz', '-10'), el=f('cel', '4'), margin=0.06)
        lib.render(os.path.join(OUT, 'gros-plan.png'), white=True)
        E.frame_tight(cam, crown, az=f('kaz', '-8'), el=f('kel', '8'), margin=0.08)
        lib.render(os.path.join(OUT, 'gros-plan-crane.png'), white=True)
        E.frame_tight(cam, [t_g, t_d] + waves, az=f('baz', '-8'), el=f('bel', '6'), margin=0.05)   # le bas des battants : la mer, les deux tentacules
        lib.render(os.path.join(OUT, 'gros-plan-bas.png'), white=True)

# ---------- les vues au trait : scans et sculptures au contour seul, allégés ----------
if not A.get('nolines'):
    for o in lights: o.hide_render = True
    E.decimated([skull] + [o for o in knockers if o.name.startswith('heurtoir')], 0.30)
    E.decimated([t_g, t_d], 0.03); E.decimated(crab_m, 0.05)
    E.decimated([o for o in smalls if o.name.startswith('etoile')], 0.15)
    heap.modifiers['semis'].show_render = False                                    # le tas sans ses doublons semés : du bruit au plan
    marks = marks_v(charpente=structure, poteau_gauche=groups[0], poteau_droit=groups[1], battants=leaf_objs, battant_g=leaves[0],
                         battant_d=leaves[1], hublot=portholes[:1], enseigne=signs + letters, lettres=letters, heurtoir=knockers[:2],
                         demi_enseigne=boards[:1], ligne1=rows[0][:1], ligne2=rows[0][1:2], socle_g=mounds[:1], socle_d=mounds[1:],
                         oeil=eyes, tentacule_g=[t_g], tentacule_d=[t_d], couronne=crown, crane=skull, tricorne=hat, sabres=sabres, tricorne_poteau=[hat_p],
                         mer=waves, lance=[o for o in leaves[0] if o.name.startswith('penture_lance_0_1')],
                         lanterne=lantern_g, gare=[board_k, word], filet=[net] + floats, socles=mounds, coffret=chest_m, crabe=crab_m,
                         cote_g=structure[:1] + side_g + [mounds[0]], cote_d=structure[1:2] + crown + [mounds[1]],
                         baie=DW, cote=SIDE, degagement=CLR, relief_max=RELMAX, plafond=DH, haut=TOP, relief=RELIEF_D, profondeur=DEPTH,
                         diam_pieu=rL + rR, diam_tent_g=2 * TRG, diam_tent_d=2 * TRD)
    lib.line_views(OUT, piece, views=tuple(A.get('views', 'front,left,top').split(',')), marks=marks, hide=wall,
                   outline_only=[skull, hat, heap, hat_p, net, t_g, t_d] + [o for o in waves if o.name.startswith('ecume')] + crab_m + [o for o in knockers if o.name.startswith('heurtoir')]
                   + [o for o in smalls if o.name.startswith('etoile')])
    mf = os.path.join(OUT, 'meta.json')                                            # la boîte de la pièce reprise à ses sommets (vbox)
    with open(mf) as fh: meta = json.load(fh)
    meta['bbox_mm'] = [round(v * 1000, 1) for v in (*lo, *hi)]
    with open(mf, 'w') as fh: json.dump(meta, fh, indent=1)
print('OK', OUT)
