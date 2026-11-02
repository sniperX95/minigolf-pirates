# Aperçus rapides de modèles candidats, un par fichier, pour choisir sur pièce et pas sur vignette.
#   blender -b -Y --factory-startup -P tools/blender/preview_candidates.py -- --out dir --az -35 uid1 uid2 ...
# Pour chaque uid (dossier assets/downloads/sketchfab/<uid>) : <out>/<uid>.png et une ligne INFO
# (dimensions brutes, objets, armatures, animations).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math
import lib

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[argv.index('--out') + 1]
AZ = float(argv[argv.index('--az') + 1]) if '--az' in argv else -35
UIDS = [a for a in argv if (len(a) == 32 and all(c in '0123456789abcdef' for c in a)) or a.startswith('ph:')]
os.makedirs(OUT, exist_ok=True)

for uid in UIDS:
    lib.reset()
    path = lib.ph(uid[3:]) if uid.startswith('ph:') else os.path.join(lib.DL, 'sketchfab', uid, 'model.glb')
    uid = uid.replace(':', '_')
    p = lib.load(path, uid)
    lo, hi = p.bbox(); d = (hi - lo) * 1000
    arm = [o for o in p.objs if o.type == 'ARMATURE']
    print(f'INFO {uid} {d.x:.0f} x {d.y:.0f} x {d.z:.0f} mm  meshes={len(p.meshes)} '
          f'armatures={[(a.name, len(a.data.bones)) for a in arm]} actions={[a.name for a in bpy.data.actions][:4]}', flush=True)
    k = 1.0 / max(d) * 1000
    p.scale(k).ground()
    lib.studio('studio_small_09', 0.7, rot=40)
    lib.area('key', (1.2, -2.4, 2.4), (0, 0, 0.4), 260, 0.8, (1.0, 0.95, 0.88))
    lib.shadow_catcher(10)
    lib.cycles(640, 480, 48)
    cam = lib.camera(55)
    lib.frame(cam, p.meshes, az=AZ, el=18, margin=0.06)
    lib.render(os.path.join(OUT, uid + '.png'))
print('FIN')
