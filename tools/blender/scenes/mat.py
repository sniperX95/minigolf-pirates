# Pièce 10, le mât brisé et le pavillon. Un vrai tronc mort scanné (Poly Haven « Dead Tree Trunk », CC0) dressé
# en tronçon de mât, le bout éclaté en haut, planté dans un fragment de pont ; deux cercles de fer, le pavillon noir
# « Pirate Flag animated » de SusanKing (Sketchfab, CC BY) figé dans le vent et sa hampe ligaturée au mât,
# une poulie scannée (Portland Museum, CC BY) qui pend à son cordage. Le code fait les fers, les cordages et le pont.
# Garnie le 2026-10-27 : la vergue cassée et sa voile déchirée sur le pont, la glène, la hache plantée dans le mât.
#   blender -b -Y --factory-startup -P tools/blender/scenes/mat.py -- [--out dir] [--size 2000x1500] [--samples 256] [--nolines] [--lines-only]
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy, math
from mathutils import Vector
import lib

A = lib.args()
OUT = os.path.abspath(A.get('out', os.path.join(lib.ROOT, 'out', 'blender', 'mat')))
os.makedirs(OUT, exist_ok=True)
W, H = [int(v) for v in A.get('size', '2000x1500').split('x')]
SAMPLES = int(A.get('samples', '256'))
FLAG = 'e6b2c8a5be864ad6afba3bdfdde1aff2'      # Pirate Flag animated, SusanKing, CC BY 4.0
BLOCK = '5521a488ecb542bf80f3aa45ca3170bd'     # Medium Pulley Block EOA:2022.24, Portland Museum, CC BY 4.0
MAST_UP = float(A.get('mast', '2.25'))         # hauteur visible du tronçon au-dessus du sol
DECK = (1.40, 1.20, 0.08)
lib.reset()

# ---------- le tronçon : le tronc debout, bout mince et éclaté en haut, le pied coupé au sol ----------
tr = lib.load(lib.ph('dead_tree_trunk'), 'mat')
tr.root.rotation_euler.y = math.radians(90); bpy.context.view_layer.update()
lo, hi = tr.bbox()
tr.root.location += Vector((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, MAST_UP - hi.z)); bpy.context.view_layer.update()
mast = tr.meshes
for o in mast: lib.cut_below(o, 0.0)
MP = lib.verts_world(mast)
def radius_at(z, band=0.03):
    sl = [p for p in MP if abs(p.z - z) < band]
    cx = sum(p.x for p in sl) / len(sl); cy = sum(p.y for p in sl) / len(sl)
    return Vector((cx, cy, z)), max(math.hypot(p.x - cx, p.y - cy) for p in sl)
c0, r0 = radius_at(0.2)
print(f'MAT haut {max(p.z for p in MP)*1000:.0f}  Ø pied {2*r0*1000:.0f}')
for m in {s.material for o in mast for s in o.material_slots if s.material}:
    lib.tint_wood(m, (0.80, 0.78, 0.76))                    # bois délavé gris, comme un mât resté à la mer

iron = lib.matte(lib.pbr('fer_mat', 'rusty_metal_02', 0.3, tint=(0.11, 0.105, 0.10)), 0.6, 0.2)
hemp = lib.matte(lib.pbr('cordage_mat', 'hessian_230', 0.05, tint=(0.36, 0.28, 0.18)), 0.9)
hoops = []
for z in (1.05, 1.75):
    c, r = radius_at(z)
    loop = [c + Vector((math.cos(a) * (r + 0.006), math.sin(a) * (r + 0.006), 0)) for a in [i * 2 * math.pi / 64 for i in range(64)]]
    hoops.append(lib.sweep(f'cercle_{z}', loop, 0.05, 0.010, iron, up=(0, 0, 1), closed=True))

# ---------- le pont et l'étambrai ----------
planks = lib.pbr('bordages_mat', 'rough_wood', 1.1, tint=(0.62, 0.55, 0.48))
tar = lib.principled('brai', (0.035, 0.028, 0.022), 0.0, 0.55)
deckp = lib.deck('pont', -DECK[0] / 2, DECK[0] / 2, -DECK[1] / 2, DECK[1] / 2, 0, DECK[2], 0.2, planks, gap=0.008, ragged=0.05,
                 seed=5, caulk=tar, nails=iron)
oak = lib.pbr('etambrai', 'rough_wood', 0.5, tint=(0.45, 0.38, 0.32))
collar = lib.cyl('etambrai', (c0.x, c0.y, DECK[2] - 0.01), (c0.x, c0.y, DECK[2] + 0.06), r0 + 0.07, oak, verts=48, bevel_mm=8)

# ---------- le pavillon et sa hampe, ligaturée au mât, côté +X ----------
fl = lib.load(os.path.join(lib.DL, 'sketchfab', FLAG, 'model.glb'), 'pavillon')
bpy.context.scene.frame_set(int(A.get('frame', '14'))); bpy.context.view_layer.update()
flo, fhi = fl.bbox()
fl.scale(float(A.get('flag', '2.05')) / (fhi.z - flo.z))
flo, fhi = fl.bbox()
pole = fl.part('post_pirate_flag_0'); plo, phi = lib.bbox([pole])
ctop, rtop = radius_at(MAST_UP - 0.25)
off = Vector((ctop.x + rtop + 0.035 - (plo.x + phi.x) / 2, ctop.y - (plo.y + phi.y) / 2, DECK[2] + 0.02 - plo.z))
fl.root.location += off; bpy.context.view_layer.update()
lashes = []
for z in (0.95, 1.65, MAST_UP - 0.35):
    c, r = radius_at(z)
    px = c.x + r + 0.035
    pts = []
    for j in range(5 * 48 + 1):
        a = 2 * math.pi * j / 48
        # un ovale qui embrasse le mât et la hampe, 5 tours serrés
        pts.append(Vector(((c.x + px) / 2 + math.cos(a) * ((px - c.x) / 2 + 0.03), c.y + math.sin(a) * (r * 0.95 + 0.004), z + 0.012 * j / 48)))
    lashes.append(lib.tube(f'ligature_{z}', pts, 0.006, hemp, res=2))

# ---------- une poulie qui pend du cercle haut, son cordage jusqu'au pont ----------
# Le scan du musée est couché sur une joue : on le met debout, la caisse en long, la joue face au joueur.
blk = lib.load(os.path.join(lib.DL, 'sketchfab', BLOCK, 'model.glb'), 'poulie')
blk.root.rotation_euler.x = math.radians(90); bpy.context.view_layer.update()
blk.fit('H', 300)
for m in {s.material for o in blk.meshes for s in o.material_slots if s.material}:
    lib.lit(m); lib.tint_wood(m, (1.0, 0.80, 0.60)); lib.matte(m, 0.8)   # scan sans ombrage, gris pierre : bois brun, mat
blo, bhi = blk.bbox()
cH, rH = radius_at(1.75)
hang = Vector((cH.x - rH - 0.11, cH.y - 0.09, 1.34))              # haut de la caisse, pendue libre à 11 cm du mât
blk.root.location += hang - Vector(((blo.x + bhi.x) / 2, (blo.y + bhi.y) / 2, bhi.z)); bpy.context.view_layer.update()
blo, bhi = blk.bbox()
ropes = [lib.rope('pendeur', lib.smooth_path([Vector((cH.x - rH, cH.y - 0.02, 1.73)), Vector((cH.x - rH - 0.06, cH.y - 0.06, 1.54)),
                                              Vector(((blo.x + bhi.x) / 2, (blo.y + bhi.y) / 2, bhi.z + 0.01))], 0.008), 0.012, hemp)]
# le garant descend au pont et finit en glène : 3 tours à plat, spires jointives (Ø 24)
CC, RO, RI, TURNS = Vector((-0.27, -0.33, 0)), 0.10, 0.028, 3.0
spiral = []
for j in range(int(TURNS * 72) + 1):
    f = j / (TURNS * 72); a = -math.pi / 2 + 2 * math.pi * TURNS * f; r = RO + (RI - RO) * f
    spiral.append(Vector((CC.x + r * math.cos(a), CC.y + r * math.sin(a), DECK[2] + 0.012)))
ropes.append(lib.rope('garant', lib.smooth_path([Vector(((blo.x + bhi.x) / 2, (blo.y + bhi.y) / 2 - 0.02, blo.z + 0.02)),
                                                 Vector((blo.x - 0.10, -0.28, 0.55)), Vector((-0.50, -0.42, DECK[2] + 0.035)),
                                                 Vector((-0.40, -0.432, DECK[2] + 0.012))] + spiral, 0.008), 0.012, hemp))

# ---------- ce qui est tombé avec le mât (2026-10-27, Movsar sur la porte : « je le voyais plus garni ») ----------
# Le bout de vergue cassé couché sur le pont, sa voile déchirée retombée par-dessus jusqu'au bord ; le garant de la
# poulie fini en glène ; la hache d'abordage encore plantée dans le mât. Tout se moule avec le pont ou s'y colle.
import bmesh, random
from mathutils import Matrix, noise
rnd = random.Random(10)
srgb = lambda h: tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5))
DT = DECK[2]
GARNI = []

# la vergue : un espar tourné couché sur le pont, cassé côté joueur (bout éclaté), un cercle de fer au bout de vergue
spar_m = lib.pbr('vergue_mat', 'rough_wood', 0.6, tint=(0.72, 0.58, 0.44))
YA, YB, R0, R1 = Vector((0.00, -0.50, 0)), Vector((0.64, 0.08, 0)), 0.055, 0.042
YA.z, YB.z = DT + R0, DT + R1
YD = (YB - YA).normalized(); YL = (YB - YA).length
YU = Vector((0, 0, 1)).cross(YD).normalized(); YV = YD.cross(YU)


def yard_at(t):
    return YA + (YB - YA) * t, R0 + (R1 - R0) * t


bm = bmesh.new(); NV, NR = 40, 36; rings = []
for i in range(NR + 1):
    c, r = yard_at(i / NR); ring = []
    for k in range(NV):
        a = 2 * math.pi * k / NV
        # le bout cassé : des échardes de longueurs inégales sur les deux premiers anneaux, le cœur plus court
        off = (-rnd.uniform(0.02, 0.11) if k % 3 else 0.012) if i == 0 else (-rnd.uniform(0.0, 0.03) if i == 1 else 0.0)
        sh = rnd.uniform(0.55, 0.95) if i == 0 else 1.0
        ring.append(bm.verts.new(c + YD * off + (YU * math.cos(a) + YV * math.sin(a)) * r * sh))
    rings.append(ring)
for i in range(NR):
    for k in range(NV):
        bm.faces.new((rings[i][k], rings[i][(k + 1) % NV], rings[i + 1][(k + 1) % NV], rings[i + 1][k]))
ca, cb = bm.verts.new(YA + YD * 0.03), bm.verts.new(YB)
for k in range(NV):
    bm.faces.new((rings[0][(k + 1) % NV], rings[0][k], ca)); bm.faces.new((rings[-1][k], rings[-1][(k + 1) % NV], cb))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new('vergue'); bm.to_mesh(me); bm.free(); me.materials.append(spar_m)
yard = lib.link(bpy.data.objects.new('vergue', me))
for pl in me.polygons: pl.use_smooth = True
cy_, ry_ = yard_at(0.90)
GARNI.append(lib.cyl('cercle_vergue', cy_ - YD * 0.025, cy_ + YD * 0.025, ry_ + 0.006, iron, verts=40, bevel_mm=2))

# la voile : une toile enverguée sur la vergue, retombée côté joueur, simulée (tissu) sur le pont, déchirée et trouée
canvas = lib.principled('toile_voile', srgb('#c9bb98'), 0.0, 0.92, **{'Sheen Weight': 0.3})
nt = canvas.node_tree; bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 5.0; nz.inputs['Detail'].default_value = 8.0
rp = nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position = 0.38; rp.color_ramp.elements[1].position = 0.66
rp.color_ramp.elements[0].color = (*srgb('#6b5b45'), 1); rp.color_ramp.elements[1].color = (*srgb('#cbbd9b'), 1)
nt.links.new(nz.outputs['Fac'], rp.inputs['Fac']); nt.links.new(rp.outputs['Color'], bsdf.inputs['Base Color'])
SL, SD, STEP = 0.78, float(A.get('sail_d', '0.58')), 0.012
ns, nd = int(SL / STEP), int(SD / STEP)
FRONT = Vector((YD.y, -YD.x, 0)).normalized()
TILT = math.radians(float(A.get('sail_tilt', '28')))
bm = bmesh.new(); grid = {}
for i in range(ns + 1):
    c, r = yard_at((0.05 + SL * i / ns) / YL)
    head = c + Vector((0, 0, r + 0.004))
    for j in range(nd + 1):
        q = head + (Vector((0, 0, 1)) * math.cos(TILT) + FRONT * math.sin(TILT)) * (SD * j / nd)
        if j: q += Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * 0.002
        grid[i, j] = bm.verts.new(q)
pins_co = [grid[i, 0].co.copy() for i in range(ns + 1)]


def torn(i, j):
    u, d = SL * (i + 0.5) / ns, SD * (j + 0.5) / nd
    n_ = 0.5 + 0.5 * noise.noise(Vector((u * 9.0, d * 9.0, 0.7)))
    if min(u, SL - u, SD - d) < 0.012 + 0.07 * n_ ** 2: return True           # bas et côtés effilochés
    return any(math.hypot(u - hu, (d - hd) * 1.2) < hr * (0.75 + 0.5 * n_) for hu, hd, hr in
               ((0.40, 0.30, 0.07), (0.16, 0.42, 0.05), (0.60, 0.46, 0.045)))


for i in range(ns):
    for j in range(nd):
        if not torn(i, j): bm.faces.new((grid[i, j], grid[i + 1, j], grid[i + 1, j + 1], grid[i, j + 1]))
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
me = bpy.data.meshes.new('voile'); bm.to_mesh(me); bm.free(); me.materials.append(canvas)
sail = lib.link(bpy.data.objects.new('voile', me))
sail.vertex_groups.new(name='pin').add([v.index for v in me.vertices if min((v.co - pc).length for pc in pins_co) < 1e-5], 1.0, 'REPLACE')
col_deck = lib.box('col_pont', (-0.69, -0.59, 0.0), (0.69, 0.59, DT)); col_floor = lib.box('col_sol', (-2, -2, -0.05), (2, 2, 0.0))
colliders = [col_deck, col_floor, yard, collar]
for o in colliders:
    o.modifiers.new('collision', 'COLLISION'); o.collision.thickness_outer = 0.004; o.collision.cloth_friction = 8.0
cm = sail.modifiers.new('toile', 'CLOTH'); cs = cm.settings
cs.quality = 8; cs.mass = 0.2; cs.air_damping = 2.0
cs.tension_stiffness = cs.compression_stiffness = 25.0; cs.shear_stiffness = 10.0; cs.bending_stiffness = 0.2
cs.vertex_group_mass = 'pin'
cm.collision_settings.distance_min = 0.004; cm.collision_settings.use_self_collision = True; cm.collision_settings.self_distance_min = 0.003
sc = bpy.context.scene; NF = int(A.get('sail_frames', '80'))
sc.frame_start, sc.frame_end = 1, NF; cm.point_cache.frame_start, cm.point_cache.frame_end = 1, NF
for f in range(1, NF + 1): sc.frame_set(f)
me2 = bpy.data.meshes.new_from_object(sail.evaluated_get(bpy.context.evaluated_depsgraph_get()))
sail.modifiers.remove(cm); old = sail.data; sail.data = me2; bpy.data.meshes.remove(old)
for o in colliders:
    for m in [m for m in o.modifiers if m.type == 'COLLISION']: o.modifiers.remove(m)
for o in (col_deck, col_floor): bpy.data.objects.remove(o, do_unlink=True)
sc.frame_set(int(A.get('frame', '14'))); bpy.context.view_layer.update()
sail.modifiers.new('epaisseur', 'SOLIDIFY').thickness = 0.004
for pl in sail.data.polygons: pl.use_smooth = True
SPZ = max(v.co.z for v in sail.data.vertices)
print(f'VOILE {len(sail.data.vertices)} sommets, haut {SPZ*1000:.0f}, mini {min(v.co.z for v in sail.data.vertices)*1000:.0f}')
# les rabans : la tête de la voile amarrée à la vergue
for k in range(6):
    c, r = yard_at((0.10 + 0.13 * k) / YL)
    GARNI.append(lib.tube(f'raban_{k}', [c + (YU * math.cos(a) + YV * math.sin(a)) * (r + 0.009) for a in [2 * math.pi * q / 32 for q in range(33)]], 0.0045, hemp, res=2))

# la hache d'abordage plantée dans le mât (« Wooden Axe 02 », Poly Haven, CC0)
axe = lib.load(lib.ph('wooden_axe_02'), 'hache')
for m in {sl.material for o in axe.meshes for sl in o.material_slots if sl.material}:
    lib.tint_wood(m, (0.62, 0.56, 0.50))                    # manche et fer vieillis, pas sortis du magasin
XP = lib.verts_world(axe.meshes)
z0_, z1_ = min(p.z for p in XP), max(p.z for p in XP)
mid = sorted(p.y for p in XP if z0_ + 0.3 * (z1_ - z0_) < p.z < z0_ + 0.7 * (z1_ - z0_)); yc = mid[len(mid) // 2]
top_ = [p for p in XP if p.z > z1_ - 0.14]; bot_ = [p for p in XP if p.z < z0_ + 0.14]
spread = lambda P: max(p.y for p in P) - min(p.y for p in P)
head_top = spread(top_) > spread(bot_); hp = top_ if head_top else bot_
ha = Vector((0, 0, -1 if head_top else 1))                                    # de la tête vers le bout du manche
yhi, ylo = max(p.y for p in hp), min(p.y for p in hp)
bd = Vector((0, 1, 0)) if yhi - yc > yc - ylo else Vector((0, -1, 0))         # côté du tranchant
ext = yhi if bd.y > 0 else ylo
edge = [p for p in hp if abs(p.y - ext) < 0.006]; BL = sum(edge, Vector()) / len(edge)
# plantée sur le flanc droit vu du joueur, le manche qui retombe vers lui : le fer se lit de profil
PHI, AXE_Z, AXE_TILT = math.radians(float(A.get('axe_phi', '-38'))), float(A.get('axe_z', '0.80')), math.radians(float(A.get('axe_tilt', '50')))
nA = Vector((math.cos(PHI), math.sin(PHI), 0)); tA = -Vector((-nA.y, nA.x, 0))
hA = (tA * math.cos(AXE_TILT) - Vector((0, 0, 1)) * math.sin(AXE_TILT)).normalized()
cA, rA = radius_at(AXE_Z)
hit, SA, *_ = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), cA + nA * 0.6, -nA)
if not hit: SA = cA + nA * rA
fr3 = lambda a, b: Matrix((a, b, a.cross(b))).transposed()
RA = fr3(hA, -nA) @ fr3(ha, bd).transposed()
axe.root.matrix_world = Matrix.Translation(SA - nA * 0.03 - RA @ BL) @ RA.to_4x4(); bpy.context.view_layer.update()
XP = lib.verts_world(axe.meshes)
print(f'HACHE tête à {AXE_Z*1000:.0f}, bout du manche à {min(p.z for p in XP)*1000:.0f}, tranchant {"haut" if head_top else "bas"} {bd.y:+.0f}')
GARNI += [yard, sail] + axe.meshes

# ---------- studio et rendu ----------
lib.studio('studio_small_09', float(A.get('env', '0.22')), rot=40)
c = Vector((0, 0, 1.1))
lib.area('key', (-1.0, -2.9, 3.0), c, 440, 0.6, (1.0, 0.93, 0.84))
lib.area('rim', (2.0, 2.2, 2.6), c, 360, 1.0, (0.9, 0.95, 1.0))
lib.area('fill', (2.6, -1.8, 1.2), c, 70, 2.0)
lib.shadow_catcher(14)
dev = lib.cycles(W, H, SAMPLES, exposure=float(A.get('exposure', '0')))
print('DEVICE', dev)
cam = lib.camera(float(A.get('lens', '55')))
piece = mast + hoops + deckp + [collar] + fl.meshes + lashes + blk.meshes + ropes + GARNI
lib.frame(cam, piece, az=float(A.get('az', '-32')), el=float(A.get('el', '10')), margin=0.05)
if not A.get('lines-only'):
    lib.render(os.path.join(OUT, 'hero.png'), white=True)
if not A.get('nolines'):
    lib.line_views(OUT, piece, outline_only=[sail], views=tuple(A.get('views', 'front,left,top').split(',')), marks=lib.marks_mm(
        mat=mast, cercles=hoops, pont=deckp, etambrai=collar, pavillon=fl.meshes, drapeau=fl.part('0'), hampe=pole,
        ligatures=lashes, poulie=blk.meshes, cordages=ropes, haut_mat=max(p.z for p in MP),
        vergue=yard, voile=sail, hache=axe.meshes))
print('OK', OUT)
