# Pièce 12, la tête de kraken. Le scan d'une vraie pieuvre géante du Pacifique (« CC0 North Pacific Giant Octopus »,
# ffish.asia / floraZia.com, Sketchfab, CC0) mis à 5,2 m de long et dressé : le manteau monte, l'œil regarde la piste,
# les bras plongent dans un banc de sable et de galets (Poly Haven sand_rocks_small_01, CC0). Rien n'est sculpté en code.
#   blender -b -Y --factory-startup -P tools/blender/scenes/kraken.py -- [--size 2000x1500] [--samples 256] [--nolines] [--lines-only]
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy, math
from mathutils import Vector, Matrix
import lib, lib_epaves as E

A = lib.args()
OUT = os.path.abspath(A.get('out', os.path.join(lib.ROOT, 'out', 'blender', 'kraken')))
os.makedirs(OUT, exist_ok=True)
W, H = [int(v) for v in A.get('size', '2000x1500').split('x')]
SAMPLES = int(A.get('samples', '256'))
SRC = os.path.join(lib.DL, 'sketchfab', '7fb48f6cbcd54149bb23837a3ac09b2e', 'model.glb')
LEN = float(A.get('len', '5200')) / 1000          # longueur de l'animal, du bout du manteau au bout des bras
TILT = float(A.get('tilt', '68'))                  # le manteau se dresse de TILT degrés
lib.reset()

# ---------- la pieuvre : manteau vers +X dans le scan, bras vers -X ----------
m = lib.load(SRC, 'kraken')
for o in [o for o in m.objs if o.name.startswith('Object_4')]:
    m.objs.remove(o); bpy.data.objects.remove(o)            # le cube de la scène d'origine
m.fit('L', LEN * 1000).ground()
oc = E.weld(m.objs, 'kraken')
if m.root.name in bpy.data.objects: bpy.data.objects.remove(m.root)
lo, hi = lib.bbox([oc])
eye = Vector((hi.x - 0.30 * (hi.x - lo.x), (lo.y + hi.y) / 2, (lo.z + hi.z) / 2))    # le pied du manteau, à hauteur d'œil
# dresser : rotation autour de Y au pied du manteau, puis l'œil (flanc -Y du scan) tourné vers la piste
R = Matrix.Translation((0, 0, float(A.get('eyez', '0.55')))) @ Matrix.Rotation(math.radians(float(A.get('face', '-20'))), 4, 'Z') \
    @ Matrix.Rotation(math.radians(-TILT), 4, 'Y') @ Matrix.Translation(-eye)
oc.data.transform(R); oc.matrix_world = Matrix.Identity(4)
E.bisect_floor(oc, 0.0)                            # les bras sous le sable n'existent pas
bpy.context.view_layer.update()

# ---------- le banc de sable et de galets ----------
sand = lib.load(lib.ph('sand_rocks_small_01'), 'socle').fit('L', float(A.get('base', '2800'))).ground()
ground = sand.meshes
sable = lib.pbr('sable', 'coast_sand_02', 1.2, tint=(0.93, 0.86, 0.74))
klo, khi = lib.bbox([oc])
kc = (klo + khi) / 2
mounds = [E.mound('vague_sable', kc.x, kc.y, E.surface_z(ground, kc.x, kc.y) - 0.05, max(khi.x - klo.x, khi.y - klo.y) * 0.62, 0.16, sable, seed=5)]
ground = ground + mounds

# ---------- studio et rendu ----------
lib.studio('studio_small_09', float(A.get('env', '0.22')), rot=40)
c = Vector((0, 0, 0.9))
lib.area('key', (2.4, -5.0, 4.4), c, 1700, 1.1, (1.0, 0.93, 0.84))
lib.area('rim', (-3.6, 3.8, 3.6), c, 1200, 1.6, (0.88, 0.94, 1.0))
lib.area('fill', (-5.0, -3.0, 1.4), c, 220, 3.5)
lib.shadow_catcher(40)
dev = lib.cycles(W, H, SAMPLES, exposure=float(A.get('exposure', '0')))
print('DEVICE', dev)
cam = lib.camera(float(A.get('lens', '55')))
objs = [oc] + ground
lib.frame(cam, objs, az=float(A.get('az', '-30')), el=float(A.get('el', '12')), margin=0.05)
klo, khi = lib.bbox([oc]); print('KRAKEN', [round(v * 1000) for v in (*klo, *khi)])
if not A.get('lines-only'):
    lib.render(os.path.join(OUT, 'hero.png'), white=True)
if not A.get('nolines'):
    E.decimated(ground[:-1], 0.05)                 # la pieuvre reste entière : allégée, elle se hachure de faux plis
    marks = lib.marks_mm(kraken=oc, socle=ground, longueur=LEN)
    lib.line_views(OUT, objs, views=tuple(A.get('views', 'front,left,top').split(',')), marks=marks)
print('OK', OUT)
