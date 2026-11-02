# Rend un modèle 3D de bibliothèque à NOS cotes : une vue 3/4 réaliste pour la planche 1,
# et des vues orthographiques au trait (Freestyle) à échelle connue pour le plan coté.
#
#   blender -b -P render_model.py -- --in modele.glb --out dossier/ --fit H=1300 [--rotz 90] [--test barrel]
#
# Sorties : hero.png, front.png, left.png, top.png, meta.json (boîte en mm, mm par pixel de chaque vue).
# Conventions : Blender en mètres, Z vers le haut. La face de la pièce regarde -Y (vue de face = depuis -Y).
# Vue de gauche en premier dièdre : on regarde la pièce depuis sa gauche, c'est-à-dire depuis -X.
import bpy, sys, os, json, math
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default

SRC = arg('--in')
OUT = arg('--out', os.getcwd())
FIT = arg('--fit', 'H=1000')          # axe et cote visée en mm : L (x), W (y), H (z)
ROTZ = float(arg('--rotz', '0'))       # rotation pour tourner la face vers -Y
TEST = arg('--test')                   # pièce de test générée, sans fichier
PXMM = float(arg('--pxmm', '1'))       # pixels par mm monde des vues orthographiques (1 px = 1 mm : 254 dpi à 1:10)
HERO = [int(v) for v in arg('--hero', '2000x1500').split('x')]
os.makedirs(OUT, exist_ok=True)

# ---------- scène vide ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def import_any(path):
    ext = os.path.splitext(path)[1].lower()
    if ext in ('.glb', '.gltf'): bpy.ops.import_scene.gltf(filepath=path)
    elif ext == '.fbx': bpy.ops.import_scene.fbx(filepath=path)
    elif ext == '.obj': bpy.ops.wm.obj_import(filepath=path)
    elif ext == '.stl': bpy.ops.wm.stl_import(filepath=path)
    elif ext == '.ply': bpy.ops.wm.ply_import(filepath=path)
    else: raise SystemExit('format non pris en charge : ' + ext)

def test_barrel():
    # fût bombé : un cylindre dont les anneaux sont gonflés au milieu, cerclé
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.32, depth=0.889, location=(0, 0, 0))
    o = bpy.context.active_object
    o.rotation_euler = (0, math.radians(90), 0)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.subdivide(number_cuts=12); bpy.ops.object.mode_set(mode='OBJECT')
    for v in o.data.vertices:
        z = v.co.z / 0.4445
        r = math.hypot(v.co.x, v.co.y)
        if r > 1e-4:
            k = (0.2665 + (0.32 - 0.2665) * (1 - z * z)) / 0.32
            v.co.x *= k; v.co.y *= k
    for z in (-0.40, -0.26, 0.26, 0.40):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.2665 + (0.32 - 0.2665) * (1 - (z / 0.4445) ** 2) + 0.004, minor_radius=0.012, location=(z, 0, 0), rotation=(0, math.radians(90), 0))
    bpy.ops.object.select_all(action='SELECT')
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.join()
    bpy.ops.object.shade_smooth()

if TEST == 'barrel': test_barrel()
elif SRC: import_any(SRC)
else: raise SystemExit('--in ou --test')

meshes = [o for o in scene.objects if o.type == 'MESH']
# Racine commune : on oriente et on met à l'échelle l'ensemble d'un bloc.
root = bpy.data.objects.new('ROOT', None); scene.collection.objects.link(root)
for o in scene.objects:
    if o is not root and o.parent is None: o.parent = root
root.rotation_euler = (0, 0, math.radians(ROTZ))
bpy.context.view_layer.update()

def bbox_world(objs):
    lo = Vector((1e9, 1e9, 1e9)); hi = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        for c in o.bound_box:
            p = o.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, p)); hi = Vector(map(max, hi, p))
    return lo, hi

lo, hi = bbox_world(meshes)
axis, target = FIT.split('=')
idx = {'L': 0, 'W': 1, 'H': 2}[axis]
s = (float(target) / 1000.0) / (hi[idx] - lo[idx])
root.scale = (s, s, s)
bpy.context.view_layer.update()
lo, hi = bbox_world(meshes)
# posée au sol, centrée en plan
root.location = (root.location.x - (lo.x + hi.x) / 2, root.location.y - (lo.y + hi.y) / 2, root.location.z - lo.z)
bpy.context.view_layer.update()
lo, hi = bbox_world(meshes)
size = hi - lo
center = (lo + hi) / 2

# ---------- caméra et lumières ----------
cam_data = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cam_data); scene.collection.objects.link(cam); scene.camera = cam
def look(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def area(name, loc, energy, size_m):
    L = bpy.data.lights.new(name, 'AREA'); L.energy = energy; L.size = size_m
    o = bpy.data.objects.new(name, L); o.location = loc; scene.collection.objects.link(o); look(o, center); return o

R = max(size) * 1.0
area('key', (center.x - 1.6 * R, center.y - 2.2 * R, center.z + 2.2 * R), 220 * R * R, 1.2 * R)
area('fill', (center.x + 2.4 * R, center.y - 1.4 * R, center.z + 0.9 * R), 60 * R * R, 1.6 * R)
area('rim', (center.x + 0.6 * R, center.y + 2.6 * R, center.z + 2.0 * R), 140 * R * R, 1.0 * R)

world = bpy.data.worlds.new('w'); scene.world = world; world.use_nodes = True
bg = world.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = 0.2

# sol attrape-ombre
bpy.ops.mesh.primitive_plane_add(size=max(size) * 12, location=(center.x, center.y, lo.z))
floor = bpy.context.active_object; floor.is_shadow_catcher = True

def set_engine_cycles(samples=96):
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    try: scene.cycles.device = 'GPU'
    except Exception: pass
    scene.render.film_transparent = True

def render(path, w, h):
    scene.render.resolution_x = w; scene.render.resolution_y = h; scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'; scene.render.image_settings.color_mode = 'RGBA'
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)

meta = {'bbox_mm': [round(v * 1000, 1) for v in (lo.x, lo.y, lo.z, hi.x, hi.y, hi.z)], 'views': {}}

# ---------- vue 3/4 réaliste ----------
set_engine_cycles()
cam_data.type = 'PERSP'; cam_data.lens = 60
d = 2.6 * R
cam.location = (center.x - 0.62 * d, center.y - 0.95 * d, center.z + 0.55 * d)
look(cam, (center.x, center.y, center.z - 0.08 * size.z))
if '--nohero' not in argv: render(os.path.join(OUT, 'hero.png'), HERO[0], HERO[1])

# ---------- vues orthographiques au trait ----------
floor.hide_render = True
scene.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
scene.render.film_transparent = False
bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = 1.0
white = bpy.data.materials.new('white'); white.use_nodes = True
nt = white.node_tree; nt.nodes.clear()
em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (1, 1, 1, 1); em.inputs[1].default_value = 1.0
outn = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], outn.inputs[0])
bpy.context.view_layer.material_override = white
scene.view_settings.view_transform = 'Standard'
scene.render.use_freestyle = True
scene.render.line_thickness_mode = 'ABSOLUTE'
scene.render.line_thickness = 1.6
fs = bpy.context.view_layer.freestyle_settings
fs.crease_angle = math.radians(140)
# Deux épaisseurs, comme au plan : silhouette et bords à 0,35 mm papier, arêtes vives à 0,18 mm (pour une sortie à 1:10).
OUTW = float(arg('--outw', str(0.35 * 10 * PXMM)))
DETW = float(arg('--detw', str(0.18 * 10 * PXMM)))
for l in list(fs.linesets): fs.linesets.remove(l)
def lineset(name, sil, crease, w):
    l = fs.linesets.new(name)
    l.select_by_visibility = True; l.visibility = 'VISIBLE'; l.select_by_edge_types = True
    l.select_silhouette = sil; l.select_border = sil; l.select_crease = crease
    l.select_contour = sil; l.select_external_contour = sil
    if l.linestyle is None: l.linestyle = bpy.data.linestyles.new(name)
    l.linestyle.color = (0.07, 0.07, 0.07); l.linestyle.thickness = w
    return l
lineset('crease', False, True, DETW)
lineset('outline', True, False, OUTW)

cam_data.type = 'ORTHO'
VIEWS = {
    # nom : (direction de regard, axe horizontal image, axe vertical image)
    'front': ((0, 1, 0), 0, 2),
    'left': ((1, 0, 0), 1, 2),
    'top': ((0, 0, -1), 0, 1),
}
for name, (dirv, ax_h, ax_v) in VIEWS.items():
    wm, hm = size[ax_h], size[ax_v]
    pad = 0.04 * max(wm, hm)
    W, H = wm + 2 * pad, hm + 2 * pad
    pw, ph = max(8, round(W * 1000 * PXMM)), max(8, round(H * 1000 * PXMM))
    cam_data.ortho_scale = max(W, H)
    scene.render.resolution_x = pw; scene.render.resolution_y = ph
    dv = Vector(dirv)
    cam.location = center - dv * (max(size) * 3)
    up = 'Y' if name != 'top' else 'Y'
    cam.rotation_euler = dv.to_track_quat('-Z', 'Z' if name != 'top' else 'Y').to_euler()
    cam_data.clip_end = max(size) * 10
    render(os.path.join(OUT, name + '.png'), pw, ph)
    meta['views'][name] = {'px': [pw, ph], 'mm_per_px': round(1 / PXMM, 4), 'world_mm': [round((center[ax_h] - W / 2) * 1000, 1), round((center[ax_v] - H / 2) * 1000, 1), round((center[ax_h] + W / 2) * 1000, 1), round((center[ax_v] + H / 2) * 1000, 1)]}

with open(os.path.join(OUT, 'meta.json'), 'w') as f: json.dump(meta, f, indent=1)
print('META', json.dumps(meta))
