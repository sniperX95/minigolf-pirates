# Sépare un objet d'un modèle en morceaux disjoints et liste les plus grands : pour trouver un mât, une vergue...
#   blender -b -Y --factory-startup -P probe_parts.py -- modele.gltf nom_objet [hauteur_mini_m]
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import lib

argv = sys.argv[sys.argv.index('--') + 1:]
src, name = argv[0], argv[1]
hmin = float(argv[2]) if len(argv) > 2 else 2.0
lib.reset()
p = lib.load(src, 'm')
o = p.part(name)
bpy.context.view_layer.objects.active = o
for x in bpy.context.scene.objects: x.select_set(x is o)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT')
parts = [x for x in bpy.context.scene.objects if x.type == 'MESH' and x.name.startswith(o.name.split('.')[0])]
rows = []
for x in parts:
    lo, hi = lib.bbox([x]); d = hi - lo
    if max(d) >= hmin: rows.append((max(d), x.name, d, lo, hi, len(x.data.vertices)))
rows.sort(reverse=True)
print('PARTS', len(parts))
for m, n, d, lo, hi, nv in rows[:60]:
    print(f'P {n:34s} {d.x*1000:7.0f} x {d.y*1000:7.0f} x {d.z*1000:7.0f}  lo=({lo.x:6.2f},{lo.y:6.2f},{lo.z:6.2f}) hi=({hi.x:6.2f},{hi.y:6.2f},{hi.z:6.2f}) v={nv}')
