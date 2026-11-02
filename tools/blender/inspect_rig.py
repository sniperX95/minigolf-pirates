# Liste les os d'un modèle rigué (nom, parent, tête et queue en mm) et rend la pose de repos de face et de profil.
#   blender -b -Y --factory-startup -P tools/blender/inspect_rig.py -- <uid> <dossier de sortie>
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import lib

uid, out = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(out, exist_ok=True)
lib.reset()
p = lib.load(os.path.join(lib.DL, 'sketchfab', uid, 'model.glb'), 'rig')
for o in list(p.objs):
    if o.type == 'MESH' and o.name.startswith('Icosphere'): o.hide_render = True
arm = next(o for o in p.objs if o.type == 'ARMATURE')
bpy.context.view_layer.update()
for b in arm.pose.bones:
    h = arm.matrix_world @ b.head; t = arm.matrix_world @ b.tail
    print(f'BONE {b.name:32s} parent={b.parent.name if b.parent else "-":28s} tete={tuple(round(v, 3) for v in h)} queue={tuple(round(v, 3) for v in t)}')
meshes = [o for o in p.objs if o.type == 'MESH' and not o.hide_render]
lo, hi = lib.bbox(meshes); print('BOX', [round(v, 3) for v in (*lo, *hi)])
lib.studio('studio_small_09', 0.7, rot=40); lib.shadow_catcher(50)
lib.cycles(700, 700, 32)
cam = lib.camera(50)
for az in (0, 90):
    lib.frame(cam, meshes, az=az, el=8, margin=0.05)
    lib.render(os.path.join(out, f'{uid[:6]}-{az}.png'))
