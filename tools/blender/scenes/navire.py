# Pièce 04, le navire pirate. La pinasse « Ship Pinnace » de Poly Haven (CC0) : trois mâts, poupe sculptée, fenêtres
# de la grande chambre. Mise au 1:12,8 (3,1 m de long, mâts à 2,45 m du sol), voiles noircies, pavillon noir à tête de
# mort en poupe (« Pirate Flag animated », SusanKing, Sketchfab, CC BY, le même que la pièce 10). La coque est coupée à
# la flottaison et posée dans une mer sculptée aux crêtes d'écume : le socle porte le navire, rien n'est en équilibre.
#   blender -b -Y --factory-startup -P tools/blender/scenes/navire.py -- [--out dir] [--size 2000x1500] [--samples 256]
#       [--nolines] [--lines-only] [--preview]
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy, math
from mathutils import Vector, noise
import lib, lib_epaves as E

A = lib.args()
OUT = os.path.abspath(A.get('out', os.path.join(lib.ROOT, 'out', 'blender', 'navire')))
os.makedirs(OUT, exist_ok=True)
PREVIEW = bool(A.get('preview'))
W, H = [int(v) for v in A.get('size', '900x675' if PREVIEW else '2000x1500').split('x')]
SAMPLES = int(A.get('samples', '24' if PREVIEW else '256'))
FLAG = 'e6b2c8a5be864ad6afba3bdfdde1aff2'      # Pirate Flag animated, SusanKing, CC BY 4.0
TOP = 2.45                                     # haut du grand mât au-dessus du sol
SEA = 0.11                                     # niveau moyen de la mer au-dessus du sol
lib.reset()

# ---------- le navire : la flottaison du modèle est à z = 0, on le met à l'échelle autour d'elle ----------
ship = lib.load(lib.ph('ship_pinnace'), 'navire')
ship.rotz(90)                                  # la longueur en X : la vue de face montre le flanc
lo, hi = ship.bbox()
ship.scale((TOP - SEA) / hi.z)
ship.root.location.z += SEA; bpy.context.view_layer.update()
for o in ship.meshes: lib.cut_below(o, SEA - 0.03)
part = lambda key: next(o for o in ship.meshes if o.name.endswith(key))
hull, aft, sails = part('_hull'), part('_aft'), part('_sails')
hlo, hhi = lib.bbox([hull])
lo, hi = lib.bbox(ship.meshes)
print(f'NAVIRE {(hi.x-lo.x)*1000:.0f} x {(hi.y-lo.y)*1000:.0f} x {hi.z*1000:.0f}, coque {(hhi.x-hlo.x)*1000:.0f} x {(hhi.y-hlo.y)*1000:.0f}')

# ---------- les voiles noircies : la texture garde ses plis, la teinte passe au charbon ----------
def darken(mat, rgb):
    nt = mat.node_tree; N, Lk = nt.nodes, nt.links
    p = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); bc = p.inputs['Base Color']
    mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    if bc.is_linked: Lk.new(bc.links[0].from_socket, lib.sock(mul.inputs, 'A', 'RGBA'))
    else: lib.sock(mul.inputs, 'A', 'RGBA').default_value = bc.default_value
    lib.sock(mul.inputs, 'B', 'RGBA').default_value = (*rgb, 1)
    Lk.new(lib.sock(mul.outputs, 'Result', 'RGBA'), bc)

for m in {s.material for s in sails.material_slots if s.material}:
    darken(m, (0.13, 0.12, 0.12)); lib.matte(m, 0.85, 0.0)

# ---------- le pavillon noir sur sa hampe de poupe ----------
fl = lib.load(os.path.join(lib.DL, 'sketchfab', FLAG, 'model.glb'), 'pavillon')
bpy.context.scene.frame_set(int(A.get('frame', '14'))); bpy.context.view_layer.update()
flo, fhi = fl.bbox()
fl.scale(float(A.get('flag', '0.62')) / (fhi.z - flo.z))
pole = fl.part('post_pirate_flag_0'); plo, phi = lib.bbox([pole])
AP = lib.verts_world([aft])
cy = (hlo.y + hhi.y) / 2
stern = min(AP, key=lambda p: p.x) if abs(min(p.x for p in AP)) > abs(max(p.x for p in AP)) else max(AP, key=lambda p: p.x)
sx = 1 if stern.x > 0 else -1                  # la poupe est du côté de sx
foot = [p for p in AP if abs(p.y - cy) < 0.06 and abs(p.x - stern.x) < 0.10]
deck_z = max(p.z for p in foot) if foot else stern.z
fl.root.location += Vector((stern.x - sx * 0.07 - (plo.x + phi.x) / 2, cy - (plo.y + phi.y) / 2, deck_z - 0.01 - plo.z))
bpy.context.view_layer.update()

# ---------- la mer sculptée : un socle fermé, des vagues croisées et des crêtes d'écume ----------
water = bpy.data.materials.new('mer'); water.use_nodes = True
nt = water.node_tree; N, Lk = nt.nodes, nt.links
bsdf = N['Principled BSDF']
att = N.new('ShaderNodeAttribute'); att.attribute_name = 'crete'
mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.042
nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 38.0; nz.inputs['Detail'].default_value = 6.0
add = N.new('ShaderNodeMath'); add.operation = 'MULTIPLY_ADD'; add.inputs[1].default_value = 0.18
ramp = N.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.006, 0.030, 0.048, 1)
ramp.color_ramp.elements[1].position = 0.72; ramp.color_ramp.elements[1].color = (0.012, 0.062, 0.088, 1)
e = ramp.color_ramp.elements.new(0.86); e.color = (0.80, 0.86, 0.85, 1)   # l'écume ne tient que la pointe des crêtes
Lk.new(att.outputs['Fac'], mr.inputs['Value'])
Lk.new(nz.outputs['Fac'], add.inputs[0]); Lk.new(mr.outputs['Result'], add.inputs[2])
Lk.new(add.outputs['Value'], ramp.inputs['Fac'])
Lk.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
rr = N.new('ShaderNodeMapRange'); rr.inputs['From Min'].default_value = 0.7; rr.inputs['From Max'].default_value = 0.85
rr.inputs['To Min'].default_value = 0.10; rr.inputs['To Max'].default_value = 0.55
Lk.new(add.outputs['Value'], rr.inputs['Value']); Lk.new(rr.outputs['Result'], bsdf.inputs['Roughness'])

BL, BW = (hhi.x - hlo.x) * 1.16, max(1.30, (hhi.y - hlo.y) * 1.9)
sea = E.sand_bank('mer', BL, BW, SEA, water, seed=7, rings=90, segs=360, shoulder=0.16, wob=0.07, bumps=0.0)
for m in list(sea.modifiers): sea.modifiers.remove(m)
sea.location = Vector(((hlo.x + hhi.x) / 2, (hlo.y + hhi.y) / 2, 0)); bpy.context.view_layer.update()
vg = sea.vertex_groups['grain']; me = sea.data
crest = me.attributes.new('crete', 'FLOAT', 'POINT')
WAVES = [(math.radians(a), lam, amp, ph) for a, lam, amp, ph in
         ((12, 0.44, 0.016, 0.3), (-34, 0.31, 0.011, 1.7), (68, 0.56, 0.009, 2.9), (118, 0.23, 0.005, 0.8))]
for v in me.vertices:
    w = vg.weight(v.index)
    x, y = v.co.x, v.co.y
    h = 0.0
    for a, lam, amp, ph in WAVES:
        s = math.sin(2 * math.pi / lam * (x * math.cos(a) + y * math.sin(a)) + ph)
        h += amp * (2 * (0.5 + 0.5 * s) ** 2 - 0.5)          # crêtes pointues, creux plats
    h += 0.005 * noise.noise(Vector((x * 7, y * 7, 3.0)))
    v.co.z += w * h
    crest.data[v.index].value = max(0.0, w * h)
me.update()
print(f'MER {BL*1000:.0f} x {BW*1000:.0f}, niveau {SEA*1000:.0f}')

# ---------- studio et rendu ----------
lib.studio('studio_small_09', float(A.get('env', '0.22')), rot=40)
c = Vector((0, 0, 1.0))
lib.area('key', (-2.6, -4.4, 4.2), c, 950, 1.0, (1.0, 0.93, 0.84))
lib.area('rim', (3.2, 3.0, 3.6), c, 650, 1.5, (0.9, 0.95, 1.0))
lib.area('fill', (3.8, -2.6, 1.4), c, 160, 2.5)
lib.shadow_catcher(16)
dev = lib.cycles(W, H, SAMPLES, exposure=float(A.get('exposure', '0')))
print('DEVICE', dev)
cam = lib.camera(float(A.get('lens', '55')))
piece = ship.meshes + fl.meshes + [sea]
if PREVIEW:
    for az, el, nm in ((-35, 12, 'apercu-34'), (0, 6, 'apercu-flanc'), (35, 14, 'apercu-34b')):
        lib.frame(cam, piece, az=az, el=el, margin=0.04)
        lib.render(os.path.join(OUT, nm + '.png'), white=True)
    raise SystemExit(0)
lib.frame(cam, piece, az=float(A.get('az', '-35')), el=float(A.get('el', '12')), margin=0.04)
if not A.get('lines-only'):
    lib.render(os.path.join(OUT, 'hero.png'), white=True)
if not A.get('nolines'):
    # les mâts et les vergues sont dans le même objet que les cordages : le cacher laissait les voiles en l'air
    lib.line_views(OUT, piece, views=tuple(A.get('views', 'front,left,top').split(',')), marks=lib.marks_mm(
        navire=ship.meshes, coque=[hull], voiles=[sails], pavillon=fl.meshes, mer=[sea], flottaison=SEA))
print('OK', OUT)
