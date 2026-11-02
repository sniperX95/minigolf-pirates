# Pièce 08, la barre à roue. Le scan de la vraie double roue de l'HMS Unicorn (1824), tambour et drosse compris
# (HMS Unicorn, Sketchfab, CC BY), mis à Ø 1600 poignées comprises, sur un fragment de pont. La drosse descend du
# tambour à deux poulies scannées (Portland Museum, Sketchfab, CC BY) crochées au pont. Le code fait le pont et la drosse.
#   blender -b -Y --factory-startup -P tools/blender/scenes/barre.py -- [--out dir] [--size 2000x1500] [--samples 256] [--nolines] [--lines-only]
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy, math
from mathutils import Vector, Matrix
import lib

A = lib.args()
OUT = os.path.abspath(A.get('out', os.path.join(lib.ROOT, 'out', 'blender', 'barre')))
os.makedirs(OUT, exist_ok=True)
W, H = [int(v) for v in A.get('size', '2000x1500').split('x')]
SAMPLES = int(A.get('samples', '256'))
UID = 'f9d578094bc5438b9ae6531861a1d094'       # Ship's Wheel from HMS Unicorn, HMS Unicorn, CC BY 4.0
BLOCK = '5521a488ecb542bf80f3aa45ca3170bd'     # Medium Pulley Block EOA:2022.24, Portland Museum, CC BY 4.0
WHEEL_D = 1.600                                # roue, poignées comprises
DECK = (1.30, 1.25, 0.06)
lib.reset()

# ---------- la roue : axe le long de Y, la roue se voit de face depuis -Y ----------
wh = lib.load(os.path.join(lib.DL, 'sketchfab', UID, 'model.glb'), 'barre')
plane = wh.part('Object_2')                                        # le plan de sol du scan
wh.objs = [o for o in wh.objs if o is not plane]; bpy.data.objects.remove(plane)
wh.rotz(90)
P = lib.verts_world(wh.meshes)
lo, hi = wh.bbox()
# la roue : les sommets les plus loin de l'axe ; son diamètre se lit en X une fois tournée
k = WHEEL_D / (hi.x - lo.x)
wh.scale(k).ground(0, 0, DECK[2])
lo, hi = wh.bbox(); P = lib.verts_world(wh.meshes)
mid = [p for p in P if abs(p.y - (lo.y + hi.y) / 2) < 0.08 * (hi.y - lo.y)]   # tranche du tambour
dz0, dz1 = min(p.z for p in mid), max(p.z for p in mid)
AXE = (dz0 + dz1) / 2; RD = (dz1 - dz0) / 2
hub = [p for p in P if abs(p.z - AXE) < 0.05 and abs(p.x) < 0.25]
print(f'ROUE Ø {(hi.x-lo.x)*1000:.0f}  largeur {(hi.y-lo.y)*1000:.0f}  haut {hi.z*1000:.0f}  axe {AXE*1000:.0f}  tambour Ø {2*RD*1000:.0f}')

# ---------- le pont ----------
planks = lib.pbr('bordages_barre', 'rough_wood', 1.1, tint=(0.66, 0.59, 0.52))
tar = lib.principled('brai', (0.035, 0.028, 0.022), 0.0, 0.55)
iron = lib.matte(lib.pbr('fer_barre', 'rusty_metal_02', 0.3, tint=(0.11, 0.105, 0.10)), 0.6, 0.2)
deckp = lib.deck('pont', -DECK[0] / 2, DECK[0] / 2, -DECK[1] / 2, DECK[1] / 2, 0, DECK[2], 0.186, planks, gap=0.008, ragged=0.04,
                 seed=7, caulk=tar, nails=iron)

# ---------- la drosse : du dessous du tambour à deux poulies crochées au pont, puis dans le pont ----------
hemp = lib.matte(lib.pbr('drosse', 'hessian_230', 0.05, tint=(0.40, 0.31, 0.20)), 0.9)
brass = lib.principled('laiton_bague', (0.72, 0.52, 0.22), 1.0, 0.32)
blocks, ropes, rings = [], [], []
for side, (bx, by) in ((-1, (-0.30, -0.16)), (1, (0.30, 0.16))):
    b = lib.load(os.path.join(lib.DL, 'sketchfab', BLOCK, 'model.glb'), f'poulie_{side}')
    b.fit('H', 170)
    blo, bhi = b.bbox()
    b.ground(bx, by, DECK[2]); blocks += b.meshes
    blo, bhi = b.bbox(); top = Vector(((blo.x + bhi.x) / 2, (blo.y + bhi.y) / 2, bhi.z))
    start = Vector((side * 0.03, by, AXE - RD - 0.012))
    hole = Vector((bx + side * 0.16, by, DECK[2]))
    path = lib.smooth_path([start, start + Vector((side * 0.04, 0, -0.12)), top + Vector((-side * 0.04, 0, 0.10)), top + Vector((0, 0, -0.02)),
                            top + Vector((side * 0.09, 0, -0.06)), hole + Vector((0, 0, 0.05)), hole + Vector((0, 0, -0.02))], 0.008)
    ropes.append(lib.rope(f'drosse_{side}', path, 0.015, hemp, lay=3.2))
    rings.append(lib.cyl(f'bague_{side}', hole + Vector((0, 0, -0.004)), hole + Vector((0, 0, 0.012)), 0.03, brass, verts=32, bevel_mm=2))

# ---------- studio et rendu ----------
lib.studio('studio_small_09', float(A.get('env', '0.22')), rot=40)
c = Vector((0, 0, 0.9))
lib.area('key', (-0.9, -2.8, 2.9), c, 440, 0.6, (1.0, 0.93, 0.84))
lib.area('rim', (2.0, 2.0, 2.4), c, 320, 1.0, (0.9, 0.95, 1.0))
lib.area('fill', (2.6, -1.8, 1.0), c, 70, 2.0)
lib.shadow_catcher(14)
dev = lib.cycles(W, H, SAMPLES, exposure=float(A.get('exposure', '0')))
print('DEVICE', dev)
cam = lib.camera(float(A.get('lens', '55')))
piece = wh.meshes + deckp + blocks + ropes + rings
lib.frame(cam, piece, az=float(A.get('az', '-32')), el=float(A.get('el', '14')), margin=0.05)
if not A.get('lines-only'):
    lib.render(os.path.join(OUT, 'hero.png'), white=True)
if not A.get('nolines'):
    lib.line_views(OUT, piece, views=tuple(A.get('views', 'front,left,top').split(',')), marks=lib.marks_mm(
        roue=wh.meshes, pont=deckp, poulies=blocks, drosse=ropes, bagues=rings, axe=AXE, tambour=2 * RD))
print('OK', OUT)
