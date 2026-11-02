# Aperçu rapide d'un modèle : chaque objet d'une couleur, son nom au-dessus, pour savoir quoi prendre.
#   blender -b -Y --factory-startup -P preview_parts.py -- modele.gltf sortie.png [az el]
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random
import lib

argv = sys.argv[sys.argv.index('--') + 1:]
src, out = argv[0], argv[1]
az, el = (float(argv[2]), float(argv[3])) if len(argv) > 3 else (-35.0, 28.0)
lib.reset()
p = lib.load(src, 'm')
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.color_type = 'OBJECT'; sc.display.shading.light = 'STUDIO'
sc.render.resolution_x, sc.render.resolution_y = 1400, 1000
rnd = random.Random(3)
for o in p.meshes: o.color = (rnd.random(), rnd.random(), rnd.random(), 1)
cam = lib.camera(50)
lib.frame(cam, p.meshes, az, el, margin=0.06)
for o in p.meshes:
    lo, hi = lib.bbox([o])
    bpy.ops.object.text_add(location=((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, hi.z + 0.02))
    t = bpy.context.active_object; t.data.body = o.name.split('_')[-1]
    t.data.size = max(0.05, 0.03 * max((hi - lo).length, 0.5)); t.rotation_euler = cam.rotation_euler; t.color = (0, 0, 0, 1)
lib.render(out)
