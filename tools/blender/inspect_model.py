# Liste les objets d'un modèle importé : nom, parent, dimensions (mm), sommets, matériaux.
#   blender -b -Y --factory-startup -P inspect_model.py -- modele.gltf
import bpy, sys, os
from mathutils import Vector

src = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
ext = os.path.splitext(src)[1].lower()
if ext in ('.glb', '.gltf'): bpy.ops.import_scene.gltf(filepath=src)
elif ext == '.fbx': bpy.ops.import_scene.fbx(filepath=src)
elif ext == '.obj': bpy.ops.wm.obj_import(filepath=src)
bpy.context.view_layer.update()
lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
for o in bpy.context.scene.objects:
    line = f'{o.name:32s} {o.type:8s} parent={o.parent.name if o.parent else "-":20s}'
    if o.type == 'MESH':
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        a = Vector(map(min, *pts)); b = Vector(map(max, *pts))
        lo = Vector(map(min, lo, a)); hi = Vector(map(max, hi, b))
        d = (b - a) * 1000
        line += f' {d.x:7.0f} x {d.y:7.0f} x {d.z:7.0f} mm  z {a.z*1000:6.0f}..{b.z*1000:6.0f}  verts={len(o.data.vertices):7d}  mats={[m.name for m in o.data.materials]}'
    if o.type == 'ARMATURE': line += f' bones={len(o.data.bones)}'
    print('OBJ', line)
d = (hi - lo) * 1000
print(f'TOTAL {d.x:.0f} x {d.y:.0f} x {d.z:.0f} mm  lo={tuple(round(v*1000) for v in lo)}')
print('ACTIONS', [a.name for a in bpy.data.actions])
