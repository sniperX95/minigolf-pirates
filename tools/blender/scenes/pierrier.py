# Pièce 04, le pierrier. Le fût de bronze rouge scanné par les Musées virtuels de Petite-Pologne (Sketchfab, CC0),
# mis à 1100 mm, sur son chandelier de fer forgé planté dans un poteau de bastingage, sur un fragment de pont.
# Le code ne fait que ce qu'aucune bibliothèque n'a : chandelier, queue, frette, poteau et pont (textures Poly Haven).
#   blender -b -Y --factory-startup -P tools/blender/scenes/pierrier.py -- [--out dir] [--size 2000x1500] [--samples 256] [--nolines] [--lines-only]
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy, math
from mathutils import Vector
import lib

A = lib.args()
OUT = os.path.abspath(A.get('out', os.path.join(lib.ROOT, 'out', 'blender', 'pierrier')))
os.makedirs(OUT, exist_ok=True)
W, H = [int(v) for v in A.get('size', '2000x1500').split('x')]
SAMPLES = int(A.get('samples', '256'))
UID = '3e3eddb7019d4fcabfd4501e81fca98e'       # Barrel of red bronze cannon, Wirtualne Muzea Małopolski, CC0
TUBE = 1100                                    # longueur du fût, mm
AXE = 1.05                                     # axe des tourillons au-dessus du sol : à hauteur d'enfant
DECK_T = 0.05
lib.reset()

# ---------- le fût scanné, bouche vers -X ----------
gun = lib.load(os.path.join(lib.DL, 'sketchfab', UID, 'model.glb'), 'pierrier').fit('L', TUBE)
P = lib.verts_world(gun.meshes)
x0 = min(p.x for p in P); x1 = max(p.x for p in P); L = x1 - x0
s = [p for p in P if x0 + 0.10 * L <= p.x < x0 + 0.20 * L]
ya = (min(p.y for p in s) + max(p.y for p in s)) / 2
za = (min(p.z for p in s) + max(p.z for p in s)) / 2
tr = [p for p in P if abs(p.y - ya) > 0.09 * L]                    # les tourillons dépassent loin en Y
xt = (min(p.x for p in tr) + max(p.x for p in tr)) / 2
zt = (min(p.z for p in tr) + max(p.z for p in tr)) / 2
dt = max(p.z for p in tr) - min(p.z for p in tr)
ye = max(abs(p.y - ya) for p in tr)
near = [p for p in P if abs(p.x - xt) < 0.012 and abs(p.y - ya) < 0.09 * L]
rb = za - min(p.z for p in near)                 # les tourillons partent du fût : son rayon se lit en Z, dessous
gun.root.location += Vector((-xt, -ya, AXE - zt)); bpy.context.view_layer.update()
za += AXE - zt
MX, CX = x0 - xt, x1 - xt
print(f'FUT L {L*1000:.0f}  tourillons x {(xt-x0)*1000:.0f} de la bouche, Ø {dt*1000:.0f}, bout {ye*1000:.0f}  '
      f'rayon {rb*1000:.0f}  axe du fût {za*1000:.0f}')

iron = lib.pbr('fer_forge', 'rusty_metal_02', 0.3, tint=(0.13, 0.125, 0.12))
_p = iron.node_tree.nodes.get('Principled BSDF')         # fer goudronné : mat, pas un métal nu qui renvoie le studio en or
for _l in list(_p.inputs['Metallic'].links): iron.node_tree.links.remove(_l)
_p.inputs['Metallic'].default_value = 0.2
oak = lib.pbr('chene_poteau', 'rough_wood', 0.9, tint=(0.62, 0.55, 0.48))
planks = lib.pbr('bordages', 'rough_wood', 1.1, tint=(0.70, 0.62, 0.54))


def tint_all(mat, tint):
    """Multiplie la couleur de base d'un matériau glTF, métal compris : le bronze scanné tire vers l'acier."""
    nt = mat.node_tree; N, Lk = nt.nodes, nt.links
    p = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); bc = p.inputs['Base Color']
    if not bc.is_linked: bc.default_value = (*[a * b for a, b in zip(bc.default_value[:3], tint)], 1); return
    mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    Lk.new(bc.links[0].from_socket, lib.sock(mul.inputs, 'A', 'RGBA')); lib.sock(mul.inputs, 'B', 'RGBA').default_value = (*tint, 1)
    Lk.new(lib.sock(mul.outputs, 'Result', 'RGBA'), bc)


for m in {s.material for o in gun.meshes for s in o.material_slots if s.material}:
    tint_all(m, (0.98, 0.80, 0.58))
tar = lib.principled('brai', (0.035, 0.028, 0.022), 0.0, 0.55)
hemp = lib.pbr('ligne_goudronnee', 'hessian_230', 0.05, tint=(0.13, 0.10, 0.07))

# ---------- le chandelier : deux yeux sur les tourillons, une fourche en fer plat, une broche ----------
yE = (rb + ye) / 2
wE = min(0.03, (ye - rb) * 0.75)
rr = dt / 2 + 0.004 + 0.009
yoke = []
for sy in (-1, 1):
    ring = [Vector((math.cos(a) * rr, sy * yE, AXE + math.sin(a) * rr)) for a in [i * 2 * math.pi / 48 for i in range(48)]]
    yoke.append(lib.sweep(f'oeil_{sy}', ring, wE, 0.018, iron, up=(0, 1, 0), closed=True))
zU = (za - rb) - 0.035 - 0.011                 # fond de la fourche, sous le fût avec du jeu
arm = [Vector((0, -yE, AXE - rr - 0.009))]
arm += [Vector((0, -yE, zU + yE))]
arm += [Vector((0, -math.cos(a) * yE, zU + yE - math.sin(a) * yE)) for a in [i * math.pi / 24 for i in range(1, 24)]]
arm += [Vector((0, yE, zU + yE)), Vector((0, yE, AXE - rr - 0.009))]
yoke.append(lib.sweep('fourche', lib.smooth_path(arm, 0.008), 0.042, 0.022, iron, up=(1, 0, 0)))
zP1 = zU - 0.011 - 0.025                       # dessus du plateau tournant
yoke.append(lib.cyl('broche', (0, 0, zP1 - 0.01), (0, 0, zU + 0.004), 0.024, iron, bevel_mm=2))
plate = lib.cyl('plateau', (0, 0, zP1 - 0.012), (0, 0, zP1), 0.08, iron, verts=48, bevel_mm=2)
zPost = zP1 - 0.012

# ---------- la queue : tige de fer, pommeau, poignée gainée de ligne goudronnée ----------
tail = []
q0 = Vector((CX - 0.03, 0, za)); q1 = Vector((CX + 0.40, 0, za - 0.055))
tail.append(lib.tube('queue', [q0, q1], 0.014, iron))
tail.append(lib.cyl('pommeau_col', q1 - (q1 - q0).normalized() * 0.012, q1 + (q1 - q0).normalized() * 0.004, 0.018, iron))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.024, segments=32, ring_count=16, location=q1 + (q1 - q0).normalized() * 0.018)
knob = bpy.context.active_object; knob.name = 'pommeau'; knob.data.materials.append(iron)
for poly in knob.data.polygons: poly.use_smooth = True
tail.append(knob)
dq = (q1 - q0).normalized(); g0 = q1 - dq * 0.21; g1 = q1 - dq * 0.03
side = Vector((0, 1, 0)); upv = dq.cross(side).normalized()
turns, rline = 26, 0.0032
helix = [g0.lerp(g1, i / 600) + (side * math.cos(2 * math.pi * turns * i / 600) + upv * math.sin(2 * math.pi * turns * i / 600)) * (0.014 + rline)
         for i in range(601)]
tail.append(lib.tube('poignee', helix, rline, hemp, res=2))

# ---------- poteau de bastingage, frette, fragment de pont ----------
post = lib.box('poteau', (-0.10, -0.10, DECK_T), (0.10, 0.10, zPost), oak, bevel_mm=18)
band = []
corner = []
for k in range(4):
    cx_, cy_ = [(0.085, 0.085), (-0.085, 0.085), (-0.085, -0.085), (0.085, -0.085)][k]
    a0 = k * math.pi / 2
    corner += [Vector((cx_ + math.cos(a0 + j * math.pi / 16) * 0.021, cy_ + math.sin(a0 + j * math.pi / 16) * 0.021, zPost - 0.05)) for j in range(9)]
band.append(lib.sweep('frette', corner, 0.06, 0.006, iron, up=(0, 0, 1), closed=True))
for sx, sy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
    for d in (-0.055, 0.055):
        c = Vector((sx * 0.1065 + (d if sy else 0), sy * 0.1065 + (d if sx else 0), zPost - 0.05))
        n = Vector((sx, sy, 0))
        band.append(lib.cyl('boulon', c - n * 0.002, c + n * 0.007, 0.011, iron, verts=6, bevel_mm=1))
deckp = lib.deck('pont', -0.35, 0.35, -0.35, 0.35, 0, DECK_T, 0.175, planks, gap=0.008, ragged=0.035, seed=4, caulk=tar, nails=iron)

# ---------- quatre boulets d'une livre, collés sur le pont ----------
balls = []
rB = 0.025
for i, (bx, by, bz) in enumerate(((-0.27, -0.23, rB), (-0.22, -0.23, rB), (-0.245, -0.187, rB), (-0.245, -0.215, rB + 0.041))):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=rB, segments=32, ring_count=16, location=(bx, by, DECK_T + bz))
    b = bpy.context.active_object; b.name = f'boulet_{i}'; b.data.materials.append(iron)
    for poly in b.data.polygons: poly.use_smooth = True
    balls.append(b)

# ---------- à côté : le seau d'écouvillon (pièce à part) ----------
bucket = lib.load(lib.ph('wooden_bucket_01'), 'seau').fit('H', 320).ground(0.60, -0.28, 0)
for m in {s.material for o in bucket.meshes for s in o.material_slots if s.material}:
    lib.tint_wood(m, (0.74, 0.64, 0.55))
props = bucket.meshes

# ---------- studio et rendu ----------
lib.studio('studio_small_09', float(A.get('env', '0.22')), rot=40)
c = Vector((0, 0, 0.75))
lib.area('key', (-0.6, -2.6, 2.6), c, 380, 0.6, (1.0, 0.93, 0.84))
lib.area('rim', (1.8, 1.9, 2.0), c, 300, 0.9, (0.9, 0.95, 1.0))
lib.area('fill', (-2.6, -1.0, 1.0), c, 60, 2.0)
lib.shadow_catcher(14)
dev = lib.cycles(W, H, SAMPLES, exposure=float(A.get('exposure', '0')))
print('DEVICE', dev)
cam = lib.camera(float(A.get('lens', '55')))
piece = gun.meshes + yoke + [plate] + tail + [post] + band + deckp + balls
lib.frame(cam, piece + props, az=float(A.get('az', '-36')), el=float(A.get('el', '16')), margin=0.05)
if not A.get('lines-only'):
    lib.render(os.path.join(OUT, 'hero.png'), white=True)
if not A.get('nolines'):
    marks = lib.marks_mm(canon=gun.meshes, chandelier=yoke, plateau=plate, queue=tail, poteau=post, frette=band,
                         pont=deckp, boulets=balls, seau=bucket.meshes, axe=AXE, fut_axe=za, bouche=MX)
    marks['tourillons'] = [round(v * 1000, 1) for v in (-dt / 2, -ye, AXE - dt / 2, dt / 2, ye, AXE + dt / 2)]
    lib.line_views(OUT, piece, hide=props, views=tuple(A.get('views', 'front,left,top').split(',')), marks=marks)
print('OK', OUT)
