# Rend un modèle rigué dans chacune de ses animations (une image par action), à taille humaine (H 1800).
#   blender -b -Y --factory-startup -P tools/blender/pose_test.py -- <uid> <dossier> [frame]
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import lib

argv = sys.argv[sys.argv.index('--') + 1:]
uid, out = argv[0], argv[1]; fr = int(argv[2]) if len(argv) > 2 else 1
os.makedirs(out, exist_ok=True)
lib.reset()
p = lib.load(os.path.join(lib.DL, 'sketchfab', uid, 'model.glb'), 'rig')
for o in list(p.objs):
    if o.type == 'MESH' and o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
p.objs = [o for o in bpy.data.objects if o.name != 'rig' and (o.parent or o.type != 'EMPTY')] + [p.root]
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
lo, hi = lib.bbox(meshes); p.scale(1.8 / (hi.z - lo.z)); p.ground()
lib.studio('studio_small_09', 0.7, rot=40); lib.shadow_catcher(20)
lib.cycles(600, 600, 24)
cam = lib.camera(50)
for act in [None] + list(bpy.data.actions):
    if arm.animation_data is None: arm.animation_data_create()
    arm.animation_data.action = act
    bpy.context.scene.frame_set(fr); bpy.context.view_layer.update()
    lib.frame(cam, meshes, az=-30, el=8, margin=0.05)
    name = act.name.replace('|', '_') if act else 'repos'
    lib.render(os.path.join(out, f'{name}.png'))
    print('POSE', name)
