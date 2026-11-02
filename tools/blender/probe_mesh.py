# Lit la géométrie d'un modèle pour placer nos pièces dessus : boîte, et profil (étendue en Y et Z)
# tranche par tranche le long d'un axe. Sert à trouver tourillons, bouche, bouton de culasse, attaches.
#   blender -b -Y --factory-startup -P tools/blender/probe_mesh.py -- <uid|ph:id> [--axis X] [--slices 40]
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import lib

argv = sys.argv[sys.argv.index('--') + 1:]
src = argv[0]
axis = 'XYZ'.index(argv[argv.index('--axis') + 1]) if '--axis' in argv else 0
n = int(argv[argv.index('--slices') + 1]) if '--slices' in argv else 40
lib.reset()
path = lib.ph(src[3:]) if src.startswith('ph:') else os.path.join(lib.DL, 'sketchfab', src, 'model.glb')
p = lib.load(path, 'm')
lo, hi = p.bbox(); k = 1.0 / max(hi - lo)
print('BOX raw', [round(v, 4) for v in (*lo, *hi)])
dg = bpy.context.evaluated_depsgraph_get()
pts = []
for o in p.meshes:
    oe = o.evaluated_get(dg); M = oe.matrix_world
    pts += [M @ v.co for v in oe.data.vertices]
print('VERTS', len(pts))
a0, a1 = lo[axis], hi[axis]
o1, o2 = [i for i in range(3) if i != axis]
for i in range(n):
    s0 = a0 + (a1 - a0) * i / n; s1 = a0 + (a1 - a0) * (i + 1) / n
    sl = [q for q in pts if s0 <= q[axis] < s1]
    if not sl: print(f'{i:3d} vide'); continue
    e1 = (min(q[o1] for q in sl), max(q[o1] for q in sl)); e2 = (min(q[o2] for q in sl), max(q[o2] for q in sl))
    print(f'{i:3d} {"XYZ"[axis]} {((s0+s1)/2-a0)*k:6.3f}  {"XYZ"[o1]} {e1[0]*k:7.3f}..{e1[1]*k:7.3f} ({(e1[1]-e1[0])*k:6.3f})  '
          f'{"XYZ"[o2]} {e2[0]*k:7.3f}..{e2[1]*k:7.3f} ({(e2[1]-e2[0])*k:6.3f})  n={len(sl)}')
