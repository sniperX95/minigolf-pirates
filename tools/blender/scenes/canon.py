# Pièce 06, le canon sur affût qui « tire ».
# Le canon de Poly Haven (CC0) à sa taille réelle, sur un pont de planches (texture Poly Haven) avec seau et
# lanterne de la même bibliothèque. --tir : la lueur dans l'âme et la bouffée de brume, l'effet LED + machine à brume.
# Garnie le 2026-10-27 des affaires du servant : écouvillon-refouloir, boulets sur leur rond, boutefeu dans sa baille.
#   blender -b -Y --factory-startup -P tools/blender/scenes/canon.py -- [--out dir] [--size 2000x1500] [--samples 256] [--tir] [--nolines]
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy, math
from mathutils import Vector, Matrix
import lib

A = lib.args()
FIRE = bool(A.get('tir'))
OUT = os.path.abspath(A.get('out', os.path.join(lib.ROOT, 'out', 'blender', 'canon-tir' if FIRE else 'canon')))
os.makedirs(OUT, exist_ok=True)
W, H = [int(v) for v in A.get('size', '2000x1500').split('x')]
SAMPLES = int(A.get('samples', '256'))
DECK = (2.70, 1.50, 0.15)                     # pont technique : longueur, largeur, hauteur (m)
lib.reset()

can = lib.load(lib.ph('cannon_01'), 'canon').rotz(float(A.get('rotz', '-90'))).ground(z=DECK[2])
deck = lib.box('pont', (-DECK[0] / 2, -DECK[1] / 2, 0), (DECK[0] / 2, DECK[1] / 2, DECK[2]),
               lib.pbr('planches', 'old_wood_floor', 1.6, tint=(0.8, 0.72, 0.62)), bevel_mm=8)
props = []
bucket = lib.load(lib.ph('wooden_bucket_02'), 'seau').fit('H', 300).ground(0.98, -0.40, DECK[2]); props += bucket.meshes
lant = lib.load(lib.ph('wooden_lantern_01'), 'lanterne').ground(1.12, 0.48, DECK[2]); props += lant.meshes

barrel = can.part('cannon_01_barrel')
blo, bhi = lib.bbox([barrel])
muzzle_x = blo.x                                # la bouche regarde -X
axis = Vector((blo.x, (blo.y + bhi.y) / 2, (blo.z + bhi.z) / 2))
print('BOUCHE', [round(v * 1000) for v in axis], 'CANON', [round(v * 1000) for v in (bhi - blo)])

# ---------- les affaires du servant (2026-10-27, Movsar sur la porte : « je le voyais plus garni ») ----------
# L'écouvillon-refouloir couché le long du bord côté joueur, quatre boulets sur leur rond de cordage sous la volée, le
# boutefeu planté dans sa baille à sable au coin, la mèche allumée. Rien devant la bouche : la brume sort libre.
DT = DECK[2]
srgb = lambda h: tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5))
hemp = lib.matte(lib.pbr('cordage_canon', 'hessian_230', 0.05, tint=(0.36, 0.28, 0.18)), 0.9)
ball0 = can.part('cannon_01_ball_01'); iron_m = ball0.material_slots[0].material
oak = lib.pbr('hampe_ecouvillon', 'rough_wood', 0.5, tint=(0.62, 0.50, 0.38))
GARNI = []
# la hampe de 2,25 m posée sur ses deux têtes : l'écouvillon en peau de mouton à gauche, le refouloir cerclé à droite
SY, SR = -0.68, 0.06
wool = lib.principled('peau_ecouvillon', srgb('#3a2b1e'), 0.0, 1.0, **{'Sheen Weight': 0.25, 'Sheen Tint': (*srgb('#8a6a48'), 1)})
nt = wool.node_tree; bs_ = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 140.0
bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6
nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], bs_.inputs['Normal'])
swab = [lib.cyl('hampe', (-1.10, SY, DT + SR), (0.95, SY, DT + SR), 0.022, oak, verts=24, bevel_mm=2),
        lib.cyl('ecouvillon', (-1.30, SY, DT + SR), (-1.10, SY, DT + SR), SR, wool, verts=32, bevel_mm=12),
        lib.cyl('refouloir', (0.95, SY, DT + SR), (1.11, SY, DT + SR), 0.055, oak, verts=32, bevel_mm=6),
        lib.cyl('frette_refouloir', (0.94, SY, DT + SR), (0.975, SY, DT + SR), 0.058, iron_m, verts=32, bevel_mm=1)]
GARNI += swab
# quatre boulets du canon (copies des siens) : trois sur un rond de cordage, le quatrième posé dessus
blo0, bhi0 = lib.bbox([ball0]); c0 = (blo0 + bhi0) / 2; BR = (bhi0.z - blo0.z) / 2
GC = Vector((-0.80, -0.40, 0)); RC = 2 * BR / math.sqrt(3)
shot = []
for k, ctr in enumerate([GC + Vector((RC * math.cos(a), RC * math.sin(a), DT + BR)) for a in (0.3, 0.3 + 2.094, 0.3 + 4.189)] +
                        [GC + Vector((0, 0, DT + BR + math.sqrt(4 * BR * BR - RC * RC)))]):
    o = lib.link(ball0.copy()); o.matrix_world = Matrix.Translation(ctr - c0) @ ball0.matrix_world; shot.append(o)
hr = math.sqrt(BR ** 2 - (BR - 0.014) ** 2)
shot.append(lib.rope('rond_boulets', [GC + Vector((math.cos(a) * (RC + hr + 0.014), math.sin(a) * (RC + hr + 0.014), DT + 0.014))
                                     for a in [2 * math.pi * q / 64 for q in range(65)]], 0.014, hemp))
GARNI += shot
# le boutefeu : une hampe plantée dans la baille à sable, la tête fourchue de fer, la mèche lente roulée autour
# (penché vers l'extérieur : rien ne touche la volée)
tub = lib.load(lib.ph('wooden_bucket_01'), 'baille').fit('H', 300).ground(-0.36, -0.50, DT)    # à côté de la volée, côté joueur
TP = lib.verts_world(tub.meshes); tlo, thi = tub.bbox(); tc = Vector(((tlo.x + thi.x) / 2, (tlo.y + thi.y) / 2, 0))
band = [p for p in TP if abs(p.z - (tlo.z + thi.z) / 2) < 0.02]
r_in = max(math.hypot(p.x - tc.x, p.y - tc.y) for p in band) - 0.018
SZ = thi.z - 0.035
sand = lib.cyl('sable_baille', (tc.x, tc.y, SZ - 0.03), (tc.x, tc.y, SZ), r_in, lib.principled('sable_baille', srgb('#b89a6a'), 0.0, 0.95), verts=48)
iron_b = lib.principled('fer_boutefeu', srgb('#2b2b2b'), 1.0, 0.55)
LT = Vector((tc.x + 0.05, tc.y - 0.03, 1.02)); LB = Vector((tc.x, tc.y, SZ - 0.10))
ld = (LT - LB).normalized()
staff = lib.cyl('boutefeu', LB, LT, 0.015, oak, verts=20, bevel_mm=2)
RIGHT = Vector((0.79, -0.62, 0)).normalized()
arms, tips = [], []
for sd in (1, -1):
    pts = [LT, LT + RIGHT * (0.034 * sd) + ld * 0.028, LT + RIGHT * (0.058 * sd) + ld * 0.070, LT + RIGHT * (0.046 * sd) + ld * 0.108]   # bras recourbés vers l'intérieur
    arms.append(lib.tube(f'fourche_{sd}', lib.smooth_path(pts, 0.005), 0.0065, iron_b, res=2)); tips.append(pts[-1])
helix = [LT - ld * (0.10 + 0.20 * j / 160) + Vector((math.cos(2 * math.pi * 4 * j / 160), math.sin(2 * math.pi * 4 * j / 160), 0)) * 0.022 for j in range(161)]
match = [lib.rope('meche_1', lib.smooth_path([tips[0] + ld * 0.018, tips[0], LT - ld * 0.05 + RIGHT * 0.022] + helix, 0.005), 0.0055, hemp),
         lib.rope('meche_2', lib.smooth_path([tips[1] + ld * 0.018, tips[1], LT - ld * 0.06 - RIGHT * 0.022, helix[0]], 0.005), 0.0055, hemp)]
glow = lib.principled('braise_meche', (1.0, 0.35, 0.08), 0.0, 1.0, **{'Emission Color': (1.0, 0.38, 0.08, 1), 'Emission Strength': 18.0})
embers = []
for k, tp in enumerate(tips):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.010, location=tp + ld * 0.022, segments=16, ring_count=8)
    e = bpy.context.active_object; e.name = f'braise_{k}'; e.data.materials.append(glow); embers.append(e)
linstock = tub.meshes + [sand, staff] + arms + match + embers
GARNI += linstock
props += GARNI
print('GARNI', len(GARNI), 'objets ; boulet Ø', round(2 * BR * 1000), '; baille', [round(v * 1000) for v in (thi - tlo)])

if FIRE:
    # lueur dans l'âme : un disque émissif au fond de la bouche et une petite source orange
    glow = lib.principled('lueur', (1.0, 0.45, 0.12), 0.0, 1.0, **{'Emission Color': (1.0, 0.42, 0.10, 1), 'Emission Strength': 60.0})
    bpy.ops.mesh.primitive_circle_add(vertices=32, radius=0.045, fill_type='NGON', location=axis + Vector((0.12, 0, 0)), rotation=(0, math.radians(90), 0))
    disc = bpy.context.active_object; disc.data.materials.append(glow)
    pl = bpy.data.lights.new('bouche', 'POINT'); pl.energy = 220; pl.color = (1.0, 0.5, 0.18); pl.shadow_soft_size = 0.04
    lo_ = lib.link(bpy.data.objects.new('bouche', pl)); lo_.location = axis + Vector((-0.06, 0, 0))
    # la brume : une vraie simulation de fumée (Mantaflow), une bouffée tirée de la bouche puis lâchée
    import tempfile
    FR = int(A.get('frame', '18'))
    bpy.context.scene.render.fps = 24
    bpy.ops.mesh.primitive_cube_add(size=1, location=axis + Vector((-1.05, 0, 0.12)))
    dom = bpy.context.active_object; dom.scale = (2.3, 1.3, 1.15)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    fm = dom.modifiers.new('Fluid', 'FLUID'); fm.fluid_type = 'DOMAIN'
    ds = fm.domain_settings; ds.domain_type = 'GAS'; ds.resolution_max = int(A.get('res', '160'))
    ds.cache_directory = tempfile.mkdtemp(prefix='fumee_'); ds.cache_type = 'ALL'
    ds.cache_frame_start, ds.cache_frame_end = 1, FR
    ds.vorticity = 0.5; ds.alpha = 0.6; ds.beta = 0.4
    for side in ('front', 'back', 'right', 'left', 'top'): setattr(ds, 'use_collision_border_' + side, False)
    if A.get('upres'): ds.use_noise = True; ds.noise_scale = int(A.get('upres'))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=axis + Vector((-0.03, 0, 0)))
    em = bpy.context.active_object; em.hide_render = True
    ef = em.modifiers.new('Fluid', 'FLUID'); ef.fluid_type = 'FLOW'
    fl = ef.flow_settings; fl.flow_type = 'SMOKE'; fl.flow_behavior = 'INFLOW'; fl.flow_source = 'MESH'
    fl.surface_distance = 0.04; fl.use_initial_velocity = True; fl.velocity_coord = (-9.0, 0.0, 0.6)
    fl.velocity_normal = 2.5; fl.velocity_factor = 1.0; fl.subframes = 2
    # la source part avec la bouffée : sa vitesse s'ajoute à celle de la fumée
    for f, dx in ((1, 0.0), (5, -0.28)):
        em.location = axis + Vector((-0.03 + dx, 0, 0)); em.keyframe_insert('location', frame=f)
    fl.smoke_color = (0.85, 0.85, 0.86); fl.temperature = 0.6
    for f, d in ((1, 1.0), (5, 1.0), (6, 0.0)):
        fl.density = d; fl.keyframe_insert('density', frame=f)
    with bpy.context.temp_override(object=dom, active_object=dom, selected_objects=[dom]):
        bpy.ops.fluid.bake_all()
    bpy.context.scene.frame_set(FR)
    m = bpy.data.materials.new('fumee'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    N.remove(N.get('Principled BSDF'))
    vol = N.new('ShaderNodeVolumePrincipled'); vol.inputs['Color'].default_value = (0.82, 0.82, 0.84, 1)
    vol.inputs['Density'].default_value = float(A.get('fog', '4')); vol.inputs['Anisotropy'].default_value = 0.3
    out = N.get('Material Output'); L.new(vol.outputs['Volume'], out.inputs['Volume'])
    dom.data.materials.append(m)

lib.studio('studio_small_09', float(A.get('env', '0.22' if not FIRE else '0.08')), rot=40)
c = Vector((0, 0, 0.5))
lib.area('key', (0.9, -2.6, 2.6), c, 520 if not FIRE else 160, 0.7, (1.0, 0.93, 0.84))
lib.area('rim', (-1.8, 2.0, 2.0), c, 360 if not FIRE else 140, 1.0, (0.9, 0.95, 1.0))
lib.area('fill', (-2.8, -1.6, 0.9), c, 70, 2.0)
if FIRE:      # salle sombre : vrai sol noir et fond visible, la fumée se lit sur le noir
    lib.box('sol', (-6, -6, -0.01), (6, 6, 0), lib.principled('sol_noir', (0.018, 0.018, 0.022), 0.0, 0.55))
else:
    lib.shadow_catcher(16)
dev = lib.cycles(W, H, SAMPLES, transparent=not FIRE, exposure=float(A.get('exposure', '0')))
print('DEVICE', dev)
cam = lib.camera(float(A.get('lens', '50')))
lib.frame(cam, can.meshes + [deck] + props, az=float(A.get('az', '-38')), el=float(A.get('el', '17')), margin=0.04,
          extra=[tuple(axis + Vector((-1.4, 0, 0)))] if FIRE else ())
if not A.get('lines-only'):
    lib.render(os.path.join(OUT, 'hero.png'), white=True)
if not (A.get('nolines') or FIRE):
    wheels = [o for o in can.meshes if 'wheel' in o.name]
    lib.line_views(OUT, can.meshes + [deck] + props, views=tuple(A.get('views', 'front,left,top').split(',')), marks=lib.marks_mm(
        tube=barrel, affut=can.part('cannon_01_frame'), roues=wheels, roue=wheels[0], pont=deck, axe=axis.z, bouche=axis.x,
        ecouvillon=swab, boulets=shot, boutefeu=linstock))
print('OK', OUT)
