# Pièce 01, le tonneau de rhum. Le fût Poly Haven (CC0) couché sur son chantier, bonde en l'air,
# pochoir RHUM usé sur le fond ; seau et lanterne Poly Haven autour.
#   blender -b -Y --factory-startup -P tools/blender/scenes/tonneau.py -- [--out dir] [--size 2000x1500] [--samples 256] [--nolines] [--lines-only]
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy, math
from mathutils import Vector, Matrix
import lib

A = lib.args()
OUT = os.path.abspath(A.get('out', os.path.join(lib.ROOT, 'out', 'blender', 'tonneau')))
os.makedirs(OUT, exist_ok=True)
W, H = [int(v) for v in A.get('size', '2000x1500').split('x')]
SAMPLES = int(A.get('samples', '256'))
AXIS = 0.505                                  # hauteur d'axe du fût couché
lib.reset()

bar = lib.load(lib.ph('wine_barrel_01'), 'tonneau')
body, bung, lid = bar.part('wine_barrel_01'), bar.part('wine_barrel_01_bung'), bar.part('wine_barrel_01_Lid')
# debout : on tourne la bonde vers +X, puis on couche le fût, fond (Lid) vers -X : la bonde passe en haut
lo, hi = lib.bbox([body]); c0 = (lo + hi) / 2
blo, bhi = lib.bbox([bung]); bc = (blo + bhi) / 2
lib.rotate_about(bar.root, c0, 'Z', -math.degrees(math.atan2(bc.y - c0.y, bc.x - c0.x)))
lib.rotate_about(bar.root, c0, 'Y', -90)
bar.fit('L', 889)
lo, hi = lib.bbox([body])
bar.root.location += Vector((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, AXIS - (lo.z + hi.z) / 2)); bpy.context.view_layer.update()
lo, hi = lib.bbox([body]); R = (hi.z - lo.z) / 2
for m in {s.material for o in bar.meshes for s in o.material_slots if s.material}:
    lib.tint_wood(m, (0.78, 0.66, 0.56))

# rayon du fût à l'abscisse x : on lit les sommets du maillage
dg = bpy.context.evaluated_depsgraph_get(); be = body.evaluated_get(dg); M = be.matrix_world
PTS = [M @ v.co for v in be.data.vertices]
def radius_at(x, band=0.02):
    r = [math.hypot(p.y, p.z - AXIS) for p in PTS if abs(p.x - x) < band]
    return max(r) if r else R

# ---------- le chantier : deux selles creusées au rayon du fût, sur deux longrines ----------
oak = lib.pbr('chene_chantier', 'dark_wooden_planks', 0.9, tint=(0.85, 0.75, 0.65))
parts = []
for sx in (-0.27, 0.27):
    rs = radius_at(sx) + 0.003
    sad = lib.box(f'selle_{sx}', (sx - 0.055, -0.31, 0.07), (sx + 0.055, 0.31, AXIS - rs * 0.55), oak)
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=rs, depth=0.3, location=(sx, 0, AXIS), rotation=(0, math.radians(90), 0))
    cut = bpy.context.active_object
    bo = sad.modifiers.new('creux', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = cut; bo.solver = 'EXACT'
    bv = sad.modifiers.new('chanfrein', 'BEVEL'); bv.width = 0.006; bv.segments = 2; bv.limit_method = 'ANGLE'
    cut.hide_render = True
    parts.append(sad)
for sy in (-0.22, 0.22):
    parts.append(lib.box(f'longrine_{sy}', (-0.43, sy - 0.04, 0), (0.43, sy + 0.04, 0.07), oak, bevel_mm=5))

# ---------- le pochoir RHUM sur le fond, vu de l'extérieur (-X) ----------
def worn_paint(name, color):
    """Peinture au pochoir usée : un bruit fin ronge la couche (écaillures), le reste est mat et un peu sale."""
    m = lib.principled(name, color, 0.0, 0.85)
    nt = m.node_tree; N, L = nt.nodes, nt.links
    p = N.get('Principled BSDF')
    tc = N.new('ShaderNodeTexCoord')
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 90; nz.inputs['Detail'].default_value = 10; nz.inputs['Roughness'].default_value = 0.7
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    cut = N.new('ShaderNodeMapRange'); cut.inputs['From Min'].default_value = 0.46; cut.inputs['From Max'].default_value = 0.50
    L.new(nz.outputs['Fac'], cut.inputs['Value']); L.new(cut.outputs['Result'], p.inputs['Alpha'])
    return m

llo, lhi = lib.bbox([lid])
paint = worn_paint('peinture_pochoir', (0.74, 0.68, 0.54))
font = bpy.data.fonts.load('C:/Windows/Fonts/STENCIL.TTF')
# texte : lecture vers -Y, haut des lettres vers +Z, normale vers -X
rot = Matrix(((0, 0, -1), (-1, 0, 0), (0, 1, 0))).to_4x4()
for body_txt, size, dz in (('RHUM', 0.15, 0.025), ('1718', 0.07, -0.085)):
    cu = bpy.data.curves.new(body_txt, 'FONT'); cu.body = body_txt; cu.font = font; cu.size = size
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.0004
    tx = lib.link(bpy.data.objects.new('pochoir_' + body_txt, cu)); tx.data.materials.append(paint)
    tx.matrix_world = Matrix.Translation((llo.x - 0.0012, 0, AXIS + dz)) @ rot
    parts.append(tx)

# ---------- autour : gobelet sur le fût, seau sous le fond, lanterne au pied ----------
props = []
bucket = lib.load(lib.ph('wooden_bucket_02'), 'seau').fit('H', 260).ground(lo.x - 0.26, -0.12, 0); props += bucket.meshes
lant = lib.load(lib.ph('wooden_lantern_01'), 'lanterne').ground(0.66, -0.30, 0); props += lant.meshes

# ---------- studio et rendu ----------
lib.studio('studio_small_09', float(A.get('env', '0.25')), rot=40)
c = Vector((0, 0, 0.45))
lib.area('key', (0.9, -2.4, 2.4), c, 340, 0.6, (1.0, 0.93, 0.84))
lib.area('rim', (-1.6, 1.7, 1.8), c, 260, 0.9, (0.9, 0.95, 1.0))
lib.area('fill', (-2.4, -1.4, 0.8), c, 50, 2.0)
lib.shadow_catcher(14)
dev = lib.cycles(W, H, SAMPLES, exposure=float(A.get('exposure', '0')))
print('DEVICE', dev)
cam = lib.camera(float(A.get('lens', '55')))
objs = bar.meshes + [p for p in parts if p.type == 'MESH'] + props
lib.frame(cam, objs, az=float(A.get('az', '-38')), el=float(A.get('el', '20')), margin=0.05)
if not A.get('lines-only'):
    lib.render(os.path.join(OUT, 'hero.png'), white=True)
if not A.get('nolines'):
    # au plan : le fût et son chantier ; le seau et la lanterne sont des pièces à part
    lib.line_views(OUT, bar.meshes + [p for p in parts if p.type == 'MESH'], hide=props, views=tuple(A.get('views', 'front,left,top').split(',')), marks=lib.marks_mm(fut=body, fond=lid, bonde=bung, chantier=parts[:4],
                                                   seau=bucket.meshes, lanterne=lant.meshes, axe=AXIS, rayon=R))
print('OK', OUT)
