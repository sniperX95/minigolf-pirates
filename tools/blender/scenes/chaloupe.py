# Pièce 13, la chaloupe échouée. Le canot « Old Rowboat » (TooManyDemons, Sketchfab, CC BY 4.0) mis à 3,1 m,
# cassé en deux par une coupe déchiquetée, deux bordages arrachés ; l'avant couché sur le flanc, l'intérieur
# vers la piste, l'arrière de travers, tous deux enfoncés dans une plage de sable (texture Poly Haven, CC0).
#   blender -b -Y --factory-startup -P tools/blender/scenes/chaloupe.py -- [--size 2000x1500] [--samples 256] [--nolines] [--lines-only]
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy, bmesh, math
from mathutils import Vector, Matrix
import lib, lib_epaves as E

A = lib.args()
OUT = os.path.abspath(A.get('out', os.path.join(lib.ROOT, 'out', 'blender', 'chaloupe')))
os.makedirs(OUT, exist_ok=True)
W, H = [int(v) for v in A.get('size', '2000x1500').split('x')]
SAMPLES = int(A.get('samples', '256'))
SRC = os.path.join(lib.DL, 'sketchfab', '9922d5678af84adeb1c9b479856446ca', 'model.glb')
LB = float(A.get('length', '3100')) / 1000         # longueur du canot entier, avant la casse
lib.reset()

# ---------- le canot entier, long selon X ----------
m = lib.load(SRC, 'chaloupe')
m.rotz(90).fit('L', LB * 1000).ground()
oar = next(o for o in m.meshes if o.name.startswith('Cylinder'))
hull = max(m.meshes, key=lambda o: len(o.data.vertices))
# l'avant est le bout le plus fin au niveau du plat-bord : on le met vers +X
lo, hi = lib.bbox([hull])
def width_at(xf):
    vs = [hull.matrix_world @ v.co for v in hull.data.vertices]
    band = [v.y for v in vs if abs(v.x - (lo.x + (hi.x - lo.x) * xf)) < 0.08 and v.z > lo.z + 0.6 * (hi.z - lo.z)]
    return (max(band) - min(band)) if band else 0
if width_at(0.95) > width_at(0.05):
    m.rotz(180); m.ground()
parts = [o for o in m.meshes if o is not oar]
for o in m.objs: lib.detach(o) if o.type == 'MESH' else None
lib.detach(oar)
bpy.context.view_layer.update()
lo, hi = lib.bbox(parts)
XC = lo.x + (hi.x - lo.x) * 0.52                   # la casse, un peu en arrière du milieu

# ---------- la casse : une coupe déchiquetée, et deux bordages arrachés à l'avant ----------
casse = lib.pbr('bois_casse', 'wood_peeling_paint_weathered', 0.5, tint=(0.80, 0.76, 0.70))   # bois de la cassure, délavé comme le reste
cut = E.jagged_cutter('casse', XC, 1.4, 0.16, seed=7); cut.data.materials.append(casse)
slots = []
for (x0, x1, z0, z1) in ((XC + 0.12, XC + 0.95, lo.z + 0.20, lo.z + 0.29), (XC + 0.30, XC + 0.80, lo.z + 0.34, lo.z + 0.42)):
    s = lib.box('bordage_%d' % len(slots), (x0, 0.05, z0), (x1, hi.y + 0.2, z1), casse); s.hide_render = True; slots.append(s)
avant, arriere = [], []
for o in parts:
    a = o.copy(); a.data = o.data.copy(); bpy.context.scene.collection.objects.link(a)
    E.boolean(a, cut, 'INTERSECT'); [E.boolean(a, s) for s in slots]
    E.boolean(o, cut, 'DIFFERENCE')
    avant.append(a); arriere.append(o)
for o in avant + arriere: E.apply_modifiers(o)
for s in slots + [cut]: bpy.data.objects.remove(s)
avant = [o for o in avant if len(o.data.polygons)]; arriere = [o for o in arriere if len(o.data.polygons)]

def place(objs, pivot, heel, pitch, yaw, move):
    """Couche un morceau : gîte autour de l'axe du canot, assiette, cap, puis déplacement."""
    R = Matrix.Translation(Vector(move)) @ Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') \
        @ Matrix.Rotation(math.radians(pitch), 4, 'Y') @ Matrix.Rotation(math.radians(heel), 4, 'X') @ Matrix.Translation(-pivot)
    for o in objs: o.matrix_world = R @ o.matrix_world
    bpy.context.view_layer.update()

# l'avant gîte vers la piste (-Y) : on voit dedans ; la cassure plonge dans le sable
place(avant, Vector((XC, 0, 0)), heel=float(A.get('heel', '30')), pitch=-21, yaw=-8, move=(0.22, 0.0, -0.22))
place(arriere, Vector((XC, 0, 0)), heel=-34, pitch=8, yaw=float(A.get('yaw2', '14')), move=(-0.12, 0.22, -0.30))
bpy.data.objects.remove(oar)                       # l'aviron du modèle reste dans le bateau d'origine : pas au plan
avant = E.above_floor(avant); arriere = E.above_floor(arriere)     # la partie enfouie n'existe pas : coque coupée au sol
_lo, _hi = lib.bbox(avant + arriere); print('EMPRISE', [round(v * 1000) for v in (_hi - _lo)])

# ---------- la plage ----------
sable = lib.pbr('sable', 'coast_sand_02', 1.2, tint=(0.93, 0.86, 0.74))
blo, bhi = lib.bbox(avant + arriere)
beach = E.sand_patch('plage', min(3.4, (bhi.x - blo.x) + 0.45), min(2.6, (bhi.y - blo.y) + 0.95), 0.16, sable, seed=11, res=0.015, smooth_edge=8)   # bord bruité : jusqu'à +12 % ; de la place devant pour le garni
beach.location = (((blo.x + bhi.x) / 2), ((blo.y + bhi.y) / 2) - 0.14, 0)
mounds = []
for (x, y, r, h) in ((XC + 0.15, -0.15, 0.55, 0.22), (XC - 0.45, 0.25, 0.5, 0.2), (blo.x + 0.45, 0.3, 0.34, 0.14)):
    mounds.append(E.mound('congere_%d' % len(mounds), x, y, 0.0, r, h, sable, seed=21 + len(mounds)))
ground = [beach] + mounds

# ---------- les petites histoires du naufragé (Movsar, 2026-10-27, sur la porte : « je le voyais plus garni ») ----------
# Une rame plantée dans le sable et sa lanterne, la carte au trésor clouée d'une dague sur le tableau (elle renvoie à
# l'île au trésor, pièce 12), une bouteille à la mer, un cordage lové, deux étoiles de mer et une conque.
srgb = lambda h: tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5))
GARNI = []
gz = lambda x, y: E.surface_z(ground, x, y)
BC = Vector((beach.location.x, beach.location.y, 0))


def on_sand(x, y, need=0.03):
    """Ramène un point vers le milieu de la plage jusqu'à ce qu'il y ait assez de sable dessous."""
    p_ = Vector((x, y, 0))
    for _ in range(40):
        if gz(p_.x, p_.y) > need: break
        p_ = p_.lerp(BC, 0.06)
    return p_


alo, ahi = lib.bbox(arriere); vlo, vhi = lib.bbox(avant)
oak = lib.pbr('rame', 'wood_peeling_paint_weathered', 0.6, tint=(0.78, 0.72, 0.64))
hemp = lib.principled('chanvre', srgb('#8a6a45'), 0.0, 0.9)
# la rame, plantée derrière l'arrière, la pelle en l'air : un mât de fortune où pend la lanterne
OAR_L = float(A.get('oar', '2.10'))
ob = Vector((alo.x + 0.30, ahi.y + 0.02, gz(alo.x + 0.30, ahi.y + 0.02) - 0.30))     # 300 enfoncés dans le socle
od = (Matrix.Rotation(math.radians(-7), 3, 'Y') @ Matrix.Rotation(math.radians(5), 3, 'X') @ Vector((0, 0, 1))).normalized()
shaft = lib.cyl('rame_manche', ob, ob + od * (OAR_L - 0.52), 0.021, oak, verts=20, bevel_mm=3)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=1, depth=1); blade = bpy.context.active_object
blade.name = 'rame_pelle'; blade.data.materials.append(oak)
blade.scale = (0.072, 0.007, 0.54); blade.location = ob + od * (OAR_L - 0.27)
blade.rotation_mode = 'QUATERNION'; blade.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(od)
bv = blade.modifiers.new('arrondi', 'BEVEL'); bv.width = 0.004; bv.segments = 2
GARNI += [shaft, blade]
# la lanterne pendue au manche par un bout de corde, côté piste
lan = lib.load(lib.ph('wooden_lantern_01'), 'lanterne').fit('H', 300)
tie = ob + od * (OAR_L - 0.60) + Vector((0, -0.024, 0))
llo, lhi = lan.bbox()
lan.root.location += Vector((tie.x - (llo.x + lhi.x) / 2, tie.y - 0.04 - (llo.y + lhi.y) / 2, tie.z - 0.16 - lhi.z))
bpy.context.view_layer.update(); llo, lhi = lan.bbox()
GARNI += lan.meshes
GARNI.append(lib.rope('lanterne_corde', lib.smooth_path([tie, tie + Vector((0, -0.03, -0.06)), Vector(((llo.x + lhi.x) / 2, (llo.y + lhi.y) / 2 - 0.004, lhi.z - 0.01))], 0.006), 0.006, hemp))
GARNI.append(lib.rope('rame_ligature', [tie + Vector((0.026 * math.cos(t), 0.026 * math.sin(t), 0.006 * t)) for t in [i * 0.35 for i in range(36)]], 0.006, hemp))

# la carte au trésor clouée d'une dague sur le tableau de l'arrière
MX = alo.x + float(A.get('map_x', '0.42'))
zs_ = gz(MX, alo.y - 0.05)
hit = None
for zt in [zs_ + k * 0.02 for k in range(30, 6, -1)]:          # le plus haut point du flanc touché par un rayon horizontal
    h_ = E.ray_hit(arriere, Vector((MX, alo.y - 1.0, zt)), Vector((0, 1, 0)))
    if h_ is not None: hit = h_; break
if hit is not None: hit = hit - Vector((0, 0, 0.17))
if hit is not None: hit = E.ray_hit(arriere, Vector((MX, alo.y - 1.0, hit.z)), Vector((0, 1, 0))) or hit
dg = bpy.context.evaluated_depsgraph_get()
nrm = Vector((0, -1, 0))
if hit is not None:
    best = min(arriere, key=lambda o: (o.matrix_world.inverted() @ hit - o.evaluated_get(dg).closest_point_on_mesh(o.matrix_world.inverted() @ hit)[1]).length)
    oe = best.evaluated_get(dg); ok, loc, n_, _ = oe.closest_point_on_mesh(oe.matrix_world.inverted() @ hit)
    nrm = (oe.matrix_world.to_3x3() @ n_).normalized()
    if nrm.y > 0: nrm = -nrm
mc = (hit if hit is not None else Vector((MX, alo.y, 0.3))) + nrm * 0.004
mu = (Vector((0, 0, 1)) - nrm * nrm.z).normalized(); mr = mu.cross(nrm).normalized()
MW, MH = 0.36, 0.26
img = bpy.data.images.load(os.path.join(lib.ROOT, 'assets', 'derived', 'carte-tresor.png'))
mapm = bpy.data.materials.new('carte'); mapm.use_nodes = True
N_, L_ = mapm.node_tree.nodes, mapm.node_tree.links; pb = N_.get('Principled BSDF')
tx = N_.new('ShaderNodeTexImage'); tx.image = img
L_.new(tx.outputs['Color'], pb.inputs['Base Color']); L_.new(tx.outputs['Alpha'], pb.inputs['Alpha']); pb.inputs['Roughness'].default_value = 0.85
bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); nu, nv = 18, 13
grid = [[bm.verts.new(mc + mr * (MW * (i / nu - 0.5)) + mu * (MH * (j / nv - 0.5)) + nrm * (0.010 * math.sin(math.pi * i / nu) * (1 - j / nv) ** 2))
         for i in range(nu + 1)] for j in range(nv + 1)]
for j in range(nv):
    for i in range(nu):
        fc = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
        for lp, (a, b) in zip(fc.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): lp[uvl].uv = (a / nu, b / nv)
me = bpy.data.meshes.new('carte'); bm.to_mesh(me); bm.free(); me.materials.append(mapm)
carte = lib.link(bpy.data.objects.new('carte', me)); carte.modifiers.new('epaisseur', 'SOLIDIFY').thickness = 0.0015
GARNI.append(carte)
dag = lib.load(lib.ph('ornate_medieval_dagger'), 'dague')
sc = dag.part('ornate_medieval_dagger_scabbard'); dag.objs.remove(sc); bpy.data.objects.remove(sc)
blade_o = lib.detach(dag.meshes[0]); bpy.data.objects.remove(dag.root)
ddir = (-nrm * math.cos(math.radians(28)) - mu * math.sin(math.radians(28))).normalized()   # vers la coque, pointe en bas
pin = mc + mu * (MH * 0.36)
R_ = Matrix((mr.cross(ddir).normalized(), mr, ddir)).transposed().to_4x4()
blade_o.matrix_world = Matrix.Translation(pin - ddir * 0.20) @ R_ @ Matrix.Translation(-Vector((0, 0, -0.079))) @ blade_o.matrix_world
GARNI.append(blade_o)

# la bouteille à la mer, couchée à moitié dans le sable devant l'avant, un rouleau de papier dedans
glass = lib.principled('verre_bouteille', srgb('#2e5a3c'), 0.0, 0.08, **{'Transmission Weight': 0.85, 'IOR': 1.5})
parch = lib.principled('parchemin', srgb('#d8c294'), 0.0, 0.8)
corkm = lib.principled('bouchon', srgb('#7a5a3a'), 0.0, 0.85)


def lathe(name, prof, mat, seg=40):
    bm = bmesh.new()
    vs = [bm.verts.new((r, 0, z)) for r, z in prof]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=seg, use_merge=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for fc in bm.faces: fc.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    return lib.link(bpy.data.objects.new(name, me))


BR, BH = 0.040, 0.30
bot = [lathe('bouteille_mer', [(0, 0), (BR * 0.9, 0), (BR, 0.008), (BR, 0.60 * BH), (BR * 0.6, 0.72 * BH), (BR * 0.33, 0.78 * BH), (BR * 0.32, 0.95 * BH), (0, 0.95 * BH)], glass),
       lathe('message', [(0.0, 0.03), (0.016, 0.03), (0.016, 0.24), (0.0, 0.24)], parch),
       lathe('bouchon_mer', [(0, 0.93 * BH), (BR * 0.30, 0.93 * BH), (BR * 0.30, 1.0 * BH), (0, 1.0 * BH)], corkm)]
bp_ = on_sand(vlo.x + (vhi.x - vlo.x) * 0.40, vlo.y - 0.22, 0.06); bp_.z = gz(bp_.x, bp_.y) - 0.008
Rb = Matrix.Translation(bp_) @ Matrix.Rotation(math.radians(28), 4, 'Z') @ Matrix.Rotation(math.radians(80), 4, 'Y')
for o in bot: o.matrix_world = Rb @ Matrix.Translation((0, 0, -BH * 0.45))
GARNI += bot

# le cordage lové sur le sable devant l'arrière, un bout qui remonte dans le canot
cc = Vector((alo.x + 0.62, alo.y - 0.22, 0)); spiral = []
for i in range(150):
    t = i / 149; a = t * 3.2 * 2 * math.pi; r = 0.04 + 0.15 * t
    x, y = cc.x + r * math.cos(a), cc.y + r * math.sin(a)
    spiral.append(Vector((x, y, gz(x, y) + 0.011)))
end = spiral[-1]
tail_ = [end + Vector((0.08, 0.10, 0)), end + Vector((0.14, 0.22, 0)), end + Vector((0.18, 0.34, 0))]
spiral += [Vector((p_.x, p_.y, gz(p_.x, p_.y) + 0.011)) for p_ in tail_]
GARNI.append(lib.rope('cordage', lib.smooth_path(spiral, 0.01), 0.012, hemp))


def starfish(name, c, R, rot, mat):
    """Étoile de mer posée sur le sable : cinq bras bombés, le bord enfoncé de quelques millimètres."""
    rings, segs = 12, 150
    V_, F_ = [Vector((c.x, c.y, gz(c.x, c.y) + 0.28 * R))], []
    for i in range(1, rings + 1):
        s = i / rings
        for j in range(segs):
            t = 2 * math.pi * j / segs; arm = (0.5 + 0.5 * math.cos(5 * (t - math.radians(rot)))) ** 1.8
            rr = R * s * (0.32 + 0.68 * arm); x, y = c.x + rr * math.cos(t), c.y + rr * math.sin(t)
            V_.append(Vector((x, y, gz(x, y) + 0.28 * R * (1 - s * s) * (0.5 + 0.5 * arm) - 0.006 * s)))
    for j in range(segs): F_.append((0, 1 + j, 1 + (j + 1) % segs))
    for i in range(rings - 1):
        r0, r1 = 1 + i * segs, 1 + (i + 1) * segs
        for j in range(segs): F_.append((r0 + j, r1 + j, r1 + (j + 1) % segs, r0 + (j + 1) % segs))
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V_], [], F_); me.update(); me.materials.append(mat)
    o = lib.link(bpy.data.objects.new(name, me))
    for p in me.polygons: p.use_smooth = True
    return o


# la seconde rame, couchée en travers devant le canot, à moitié dans le sable
r0 = on_sand(alo.x + 0.95, alo.y - 0.30, 0.04); r1 = on_sand(vlo.x + 0.55, vlo.y - 0.36, 0.04)
rd = (r1 - r0).normalized(); r1 = r0 + rd * min((r1 - r0).length, 1.9)
zr = lambda p_: max(gz(p_.x, p_.y), gz(p_.x + 0.05, p_.y), gz(p_.x - 0.05, p_.y)) + 0.024
GARNI.append(lib.cyl('rame2_manche', Vector((r0.x, r0.y, zr(r0))), Vector((r1.x, r1.y, zr(r1))) - rd * 0.50 + Vector((0, 0, 0.004)), 0.021, oak, verts=20, bevel_mm=3))
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=1, depth=1); bl2 = bpy.context.active_object
bl2.name = 'rame2_pelle'; bl2.data.materials.append(oak); bl2.scale = (0.072, 0.007, 0.54)
pc_ = r1 - rd * 0.27; bl2.location = Vector((pc_.x, pc_.y, zr(pc_) + 0.004))
up_ = Vector((0, 0, 1)); bx_ = rd.cross(up_).normalized()          # la pelle à plat sur le sable
bl2.rotation_mode = 'QUATERNION'; bl2.rotation_quaternion = Matrix((bx_, up_, rd)).transposed().to_quaternion()
GARNI.append(bl2)
# un tonnelet échoué, couché, enfoncé d'un tiers dans le sable
keg = lib.load(lib.ph('wooden_barrels_01'), 'tonnelet')
gone = [o for o in keg.meshes if not o.name.startswith('wooden_barrels_01_barrel01')]
keg.objs = [o for o in keg.objs if o not in gone]
for o in gone: bpy.data.objects.remove(o)
keg.fit('H', 420); keg.root.rotation_euler = (math.radians(90), 0, math.radians(float(A.get('keg_yaw', '-62'))))
bpy.context.view_layer.update()
kp = on_sand(vhi.x - 0.25, vlo.y - 0.10, 0.06); klo_, khi_ = keg.bbox()
keg.ground(kp.x, kp.y, gz(kp.x, kp.y) - 0.33 * (khi_.z - klo_.z)); GARNI += keg.meshes
# des pièces d'or tombées, éparses entre la bouteille et le tonnelet
goldm = lib.principled('or_pieces', (1.0, 0.766, 0.336), 1.0, 0.3)
import random
rr_ = random.Random(5)
for i in range(30):
    a = rr_.uniform(0, 2 * math.pi); d_ = 0.16 * math.sqrt(rr_.random())
    c_ = on_sand(kp.x - 0.30 + d_ * math.cos(a), kp.y - 0.12 + d_ * 0.7 * math.sin(a), 0.03)
    nn = Vector((rr_.uniform(-0.35, 0.35), rr_.uniform(-0.35, 0.35), 1)).normalized()
    q_ = Vector((c_.x, c_.y, gz(c_.x, c_.y) + 0.001))
    GARNI.append(lib.cyl(f'piece_{i}', q_ - nn * 0.002, q_ + nn * 0.004, 0.019, goldm, verts=24, bevel_mm=1.2))

star = lib.principled('etoile', srgb('#d9692e'), 0.0, 0.7)
GARNI.append(starfish('etoile_1', on_sand(vhi.x - 0.70, vlo.y - 0.46, 0.05), 0.15, 12, star))
GARNI.append(starfish('etoile_2', on_sand(alo.x + 1.25, alo.y - 0.60, 0.05), 0.12, 40, star))
con = lib.load(lib.ph('lambis_shell'), 'conque').fit('L', 230)
con.rotz(-30); clo_, chi_ = con.bbox(); cs_ = on_sand(bp_.x + 0.30, bp_.y - 0.06, 0.05); cx_, cy_ = cs_.x, cs_.y
con.ground(cx_, cy_, gz(cx_, cy_) - 0.012); GARNI += con.meshes
bpy.context.view_layer.update()
print('GARNI', len(GARNI), 'objets ; lanterne bas à', round(llo.z, 3), '; carte au', [round(v, 3) for v in mc])

# ---------- studio et rendu ----------
lib.studio('studio_small_09', float(A.get('env', '0.22')), rot=40)
c = Vector((0, 0, 0.4))
lib.area('key', (2.6, -5.0, 4.2), c, 1800, 1.2, (1.0, 0.93, 0.84))
lib.area('rim', (-3.8, 4.0, 3.4), c, 1100, 1.8, (0.88, 0.94, 1.0))
lib.area('fill', (-5.0, -3.0, 1.4), c, 220, 3.5)
lib.shadow_catcher(40)
dev = lib.cycles(W, H, SAMPLES, exposure=float(A.get('exposure', '0')))
print('DEVICE', dev)
cam = lib.camera(float(A.get('lens', '55')))
objs = avant + arriere + ground + GARNI
lib.frame(cam, objs, az=float(A.get('az', '-28')), el=float(A.get('el', '22')), margin=0.05)
if not A.get('lines-only'):
    lib.render(os.path.join(OUT, 'hero.png'), white=True)
if not A.get('nolines'):
    marks = lib.marks_mm(avant=avant, arriere=arriere, plage=ground, longueur=LB, casse=XC, rame=[shaft, blade], lanterne=lan.meshes,
                         carte=carte, bouteille=bot)
    lib.line_views(OUT, objs, views=tuple(A.get('views', 'front,left,top').split(',')), marks=marks)
print('OK', OUT)
