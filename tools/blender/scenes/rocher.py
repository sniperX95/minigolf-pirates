# Pièce 15, le rocher à tête de mort. Le crâne scanné « Human skull FREE » (Roxyjungle, Sketchfab, CC BY 4.0)
# mis à 1,95 m, refondu en roche (maillage refait, bosses, strates et fissures, texture de grès Poly Haven), posé
# dans un îlot de sable fermé en talus et de blocs de grès (Poly Haven, CC0) ; lueur rouge au fond des orbites,
# grotte éclairée derrière les dents ; un fût échoué au pied (Poly Haven, CC0). Le tout tient dans 3,4 × 2,5 m.
#   blender -b -Y --factory-startup -P tools/blender/scenes/rocher.py -- [--size 2000x1500] [--samples 256] [--nolines] [--lines-only]
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy, bmesh, math
from mathutils import Vector, Matrix, noise
import lib, lib_epaves as E

A = lib.args()
OUT = os.path.abspath(A.get('out', os.path.join(lib.ROOT, 'out', 'blender', 'rocher')))
os.makedirs(OUT, exist_ok=True)
W, H = [int(v) for v in A.get('size', '2000x1500').split('x')]
SAMPLES = int(A.get('samples', '256'))
SKULL = os.path.join(lib.DL, 'sketchfab', '7081b32caeda47b5a0ef4d039f244b6e', 'model.glb')
HS = float(A.get('hs', '1950')) / 1000          # hauteur du crâne, du vertex au menton ; sa profondeur fait 1,26 fois plus
Z0 = 0.10                                          # le menton s'enfonce dans le sable
lib.reset()

# ---------- l'îlot de sable : le socle, son bord fermé en talus jusqu'au sol ----------
sand = lib.load(lib.ph('sand_rocks_small_01'), 'socle').fit('L', float(A.get('base', '2600'))).ground()
ground = sand.meshes
sable = lib.pbr('sable', 'coast_sand_02', 1.2, tint=(0.93, 0.86, 0.74))
ground = ground + [E.talus_skirt(ground, sable, width=0.12, seed=4)]

# ---------- le crâne, face vers l'avant (-Y) ----------
m = lib.load(SKULL, 'crane')
m.rotz(float(A.get('rot', '-28'))).fit('H', HS * 1000).ground(0.0, float(A.get('sy', '0.05')), Z0)
crane = E.weld(m.objs, 'crane')
if m.root.name in bpy.data.objects: bpy.data.objects.remove(m.root)
# refonte en roche : surface recousue et subdivisée, grosses bosses, puis strates horizontales et fissures
E.merge(crane, 0.0008)
sd = crane.modifiers.new('densite', 'SUBSURF'); sd.subdivision_type = 'SIMPLE'; sd.levels = sd.render_levels = int(A.get('subd', '1'))
cl = bpy.data.textures.new('bosses', 'CLOUDS'); cl.noise_scale = 0.45; cl.noise_depth = 2
d1 = crane.modifiers.new('bosses', 'DISPLACE'); d1.texture = cl; d1.strength = 0.07 * HS / 2.35; d1.mid_level = 0.5
E.apply_modifiers(crane)
LAYER = 0.19 * HS / 2.35
bm = bmesh.new(); bm.from_mesh(crane.data); bm.normal_update()
for v in bm.verts:
    p = v.co
    u = p.z / LAYER + 0.30 * noise.noise(Vector((p.x * 1.1, p.y * 1.1, 0.0)))
    s = 0.5 + 0.5 * math.sin(2 * math.pi * u)
    v.co = p + v.normal * (float(A.get('strata', '0.018')) * (s ** 4 - 0.2))   # bancs qui ressortent, joints creusés
bm.to_mesh(crane.data); bm.free()
for p in crane.data.polygons: p.use_smooth = True
vo = bpy.data.textures.new('fissures', 'VORONOI'); vo.noise_scale = 0.16; vo.distance_metric = 'DISTANCE'
d2 = crane.modifiers.new('fissures', 'DISPLACE'); d2.texture = vo; d2.strength = float(A.get('cracks', '-0.010')); d2.mid_level = 0.0
crane.data.materials.clear()

# la roche du crâne : grès fissuré Poly Haven projeté à l'échelle réelle, noirci dans les creux (orbites, bouche)
roche = lib.pbr('roche_crane', A.get('rock', 'cliff_side'), 1.6, tint=tuple(float(v) for v in A.get('tint', '0.82,0.76,0.70').split(',')))
nt = roche.node_tree; N, Lk = nt.nodes, nt.links
pr = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); bc = pr.inputs['Base Color']; src = bc.links[0].from_socket
ao = N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.35; ao.samples = 16
pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.2
Lk.new(ao.outputs['AO'], pw.inputs[0])
mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
Lk.new(pw.outputs[0], mul.inputs['Factor']); Lk.new(src, lib.sock(mul.inputs, 'A', 'RGBA'))
lib.sock(mul.inputs, 'B', 'RGBA').default_value = (0.02, 0.018, 0.016, 1)
inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
Lk.new(pw.outputs[0], inv.inputs[1]); Lk.new(inv.outputs[0], mul.inputs['Factor'])
Lk.new(lib.sock(mul.outputs, 'Result', 'RGBA'), bc)
crane.data.materials.append(roche)

lo, hi = lib.bbox([crane]); cx, wd, ht, dp = (lo.x + hi.x) / 2, hi.x - lo.x, hi.z - lo.z, hi.y - lo.y
# ---------- les orbites et la bouche : de face, le rayon qui entre le plus loin donne leur centre ----------
# le scan est une coque : par l'orbite ou la bouche, le rayon traverse jusqu'au fond du crâne. On garde le
# centre (x, z) de l'ouverture et on pose la source à une profondeur d'orbite (le quart avant du crâne).
eyes = []
THROUGH = lo.y + float(A.get('through', '0.17')) * dp      # au-delà : le rayon est entré dans une orbite
for side in (-1, 1):
    xa, xb = (cx + side * 0.06 * wd, cx + side * 0.40 * wd)
    pc, n = E.opening_center([crane], min(xa, xb), max(xa, xb), lo.z + 0.50 * ht, lo.z + 0.78 * ht, THROUGH, step=0.025)
    loc = Vector((pc.x, lo.y + 0.28 * dp, pc.z))
    eyes.append(E.emitter('oeil_' + ('g' if side < 0 else 'd'), loc, 0.07 * HS / 2.35, (1.0, 0.03, 0.01), float(A.get('eye', '1.6'))))
    gl = bpy.data.lights.new('lueur', 'POINT'); gl.energy = float(A.get('glow', '10')); gl.color = (1.0, 0.08, 0.03); gl.shadow_soft_size = 0.06
    lib.link(bpy.data.objects.new('lueur', gl)).location = loc + Vector((0, -0.12, 0))
mc, mn = E.opening_center([crane], cx - 0.16 * wd, cx + 0.16 * wd, lo.z + 0.05 * ht, lo.z + 0.32 * ht, THROUGH, step=0.02)
fx = (eyes[0].location.x + eyes[1].location.x) / 2            # axe du visage, entre les orbites
# la bouche s'ouvre en grotte : on ôte la roche entre les mâchoires (le scan est une coque, la grotte est le crâne)
GC = Vector((fx, lo.y + 0.04 * dp, mc.z + 0.01)); GR = Vector((0.17 * wd, 0.26 * dp, 0.075 * ht))
bm = bmesh.new(); bm.from_mesh(crane.data)
gone = [f for f in bm.faces if sum(((f.calc_center_median()[i] - GC[i]) / GR[i]) ** 2 for i in range(3)) < 1.0]
bmesh.ops.delete(bm, geom=gone, context='FACES'); bm.to_mesh(crane.data); bm.free()
mouth = Vector((fx, lo.y + 0.30 * dp, mc.z))
cave = bpy.data.lights.new('grotte', 'POINT'); cave.energy = float(A.get('cave', '25')); cave.color = (1.0, 0.55, 0.22); cave.shadow_soft_size = 0.05
lc = lib.link(bpy.data.objects.new('grotte', cave)); lc.location = mouth
print('ORBITES', [tuple(round(c, 3) for c in e.location) for e in eyes], 'BOUCHE', tuple(round(c, 3) for c in mouth), mn)

# ---------- les blocs de grès autour : le crâne sort de la roche ; rien ne passe sous le sol ----------
rocks = []
for asset, mm, x, y, rz in (('boulder_01', 1150, -1.05, 0.35, 75),
                            ('namaqualand_boulder_02', 1050, -1.00, -0.55, -25),
                            ('namaqualand_boulder_06', 850, 1.10, 0.40, 60),
                            ('namaqualand_boulder_05', 750, 1.00, -0.62, 10)):
    r = lib.load(lib.ph(asset), asset).rotz(rz).fit('L', mm)
    r.ground(x, y, E.surface_z(ground, x, y) - 0.06)
    rocks += r.meshes
# ---------- au pied : un fût échoué (la caisse du modèle portait une marque de compagnie : retirée) ----------
barrel = lib.load(lib.ph('wine_barrel_01'), 'fut')
barrel.at(Vector((0, 0, 0)), (90, 0, 72)); barrel.fit('W', 600).ground(-0.50, -0.82, E.surface_z(ground, -0.50, -0.82) - 0.12)
props = barrel.meshes
for o in rocks + props: E.bisect_floor(o, 0.0)
lo, hi = lib.bbox([crane] + rocks + ground + props); print('EMPRISE', [round(v * 1000) for v in (hi - lo)], [round(v * 1000) for v in (*lo, *hi)])
if A.get('measure'): sys.exit(0)

# ---------- studio et rendu ----------
lib.studio('studio_small_09', float(A.get('env', '0.20')), rot=40)
c = Vector((0, 0, 1.0))
lib.area('key', (2.6, -5.4, 5.0), c, 2200, 1.2, (1.0, 0.93, 0.84))
lib.area('rim', (-3.8, 4.2, 4.0), c, 1500, 1.8, (0.88, 0.94, 1.0))
lib.area('fill', (-5.6, -3.0, 1.6), c, 260, 3.5)
lib.shadow_catcher(40)
dev = lib.cycles(W, H, SAMPLES, exposure=float(A.get('exposure', '0')))
print('DEVICE', dev)
cam = lib.camera(float(A.get('lens', '55')))
objs = [crane] + rocks + ground + props
E.frame_tight(cam, objs, az=float(A.get('az', '-30')), el=float(A.get('el', '12')), margin=0.05)
if not A.get('lines-only'):
    lib.render(os.path.join(OUT, 'hero.png'), white=True)
if not A.get('nolines'):
    for o in rocks:                                # un bloc de scan en triangles séparés se dessine en gribouillis : recousu
        E.merge(o, 0.0005 / max(o.matrix_world.to_scale()))
    E.decimated(ground[:-1], 0.05); E.decimated(rocks, 0.2)
    marks = lib.marks_mm(crane=crane, socle=ground, rochers=rocks, fut=barrel.meshes,
                         oeil_g=eyes[0], oeil_d=eyes[1], bouche=mouth.z, bouche_y=mouth.y)
    lib.line_views(OUT, objs, hide=eyes, views=tuple(A.get('views', 'front,left,top').split(',')), marks=marks)
print('OK', OUT)
