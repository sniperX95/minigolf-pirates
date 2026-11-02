# Pièce 03, la pyramide de boulets et le baril de poudre, sur un morceau de pont.
# Boulets du canon Poly Haven (CC0, Ø 140 : du 24 livres) en pyramide carrée dans leur cadre de bois,
# baril Poly Haven réduit en baril de poudre, pochoir POUDRE posé lettre à lettre sur le bouge, lanterne.
#   blender -b -Y --factory-startup -P tools/blender/scenes/boulets.py -- [--out dir] [--size 2000x1500] [--samples 256] [--nolines] [--lines-only]
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy, math, random
from mathutils import Vector, Matrix
import lib

A = lib.args()
OUT = os.path.abspath(A.get('out', os.path.join(lib.ROOT, 'out', 'blender', 'boulets')))
os.makedirs(OUT, exist_ok=True)
W, H = [int(v) for v in A.get('size', '2000x1500').split('x')]
SAMPLES = int(A.get('samples', '256'))
DECK = (1.25, 0.90, 0.10)                     # morceau de pont : longueur, largeur, épaisseur (m)
N = 4                                         # côté de la base : 4 + 9 + ... = 30 boulets
lib.reset()
rnd = random.Random(5)

deck = lib.box('pont', (-DECK[0] / 2, -DECK[1] / 2, 0), (DECK[0] / 2, DECK[1] / 2, DECK[2]),
               lib.pbr('planches', 'old_wood_floor', 1.6, tint=(0.8, 0.72, 0.62)), bevel_mm=6)
Z0 = DECK[2]

# ---------- les boulets : ceux du canon Poly Haven, en pyramide carrée ----------
can = lib.load(lib.ph('cannon_01'), 'source_boulets')
src = [can.part(f'cannon_01_ball_0{i}') for i in (1, 2, 3)]
for o in can.meshes:
    if o not in src: o.hide_render = True
r = max(lib.bbox([src[0]])[1] - lib.bbox([src[0]])[0]) / 2
PX = -0.20                                    # centre de la pyramide en x
balls = []
for k in range(N):
    n = N - k
    for i in range(n):
        for j in range(n):
            s = rnd.choice(src)
            o = lib.link(bpy.data.objects.new(f'boulet_{k}_{i}_{j}', s.data))
            o.location = (PX + (i - (n - 1) / 2) * 2 * r, (j - (n - 1) / 2) * 2 * r, Z0 + 0.012 + r + k * math.sqrt(2) * r)
            o.rotation_euler = (rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28))
            balls.append(o)
for s in src: s.location.z -= 20                # les modèles d'origine, hors champ

# le cadre de bois qui tient la base (garniture) : 4 planches autour du premier lit
oak = lib.pbr('chene_cadre', 'dark_wooden_planks', 0.9, tint=(0.85, 0.75, 0.65))
half, th, hh = N * r + 0.004, 0.035, 0.6 * r
frame = []
for (x0, y0, x1, y1) in ((-half - th, -half - th, half + th, -half), (-half - th, half, half + th, half + th),
                         (-half - th, -half, -half, half), (half, -half, half + th, half)):
    frame.append(lib.box('cadre', (PX + x0, y0, Z0), (PX + x1, y1, Z0 + 0.012 + hh), oak, bevel_mm=4))

# ---------- le baril de poudre : le fût Poly Haven réduit, debout, POUDRE au pochoir ----------
keg = lib.load(lib.ph('wine_barrel_01'), 'baril').fit('H', 520).ground(0.36, 0.06, Z0)
for m in {s.material for o in keg.meshes for s in o.material_slots if s.material}:
    lib.tint_wood(m, (0.62, 0.50, 0.40))
kb = keg.part('wine_barrel_01')
klo, khi = lib.bbox([kb]); kc = (klo + khi) / 2
dg = bpy.context.evaluated_depsgraph_get(); ke = kb.evaluated_get(dg)
PTS = [ke.matrix_world @ v.co for v in ke.data.vertices]
def keg_r(z, band=0.012):
    return max((math.hypot(p.x - kc.x, p.y - kc.y) for p in PTS if abs(p.z - z) < band), default=(khi.x - klo.x) / 2)
paint = lib.principled('peinture_poudre', (0.74, 0.68, 0.54), 0.0, 0.85)
font = bpy.data.fonts.load('C:/Windows/Fonts/STENCIL.TTF')
letters = []
def wrap(word, z, size, face=-90.0):
    """Pose un mot lettre à lettre sur le bouge, centré sur la direction face (degrés, -90 = vers -Y)."""
    widths = []
    for ch in word:
        cu = bpy.data.curves.new(ch, 'FONT'); cu.body = ch; cu.font = font; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
        o = lib.link(bpy.data.objects.new('lettre_' + ch, cu)); o.data.materials.append(paint)
        bpy.context.view_layer.update(); widths.append(max(o.dimensions.x, size * 0.35) + size * 0.08); letters.append(o)
    rr = keg_r(z) + 0.0015
    a = math.radians(face) - (sum(widths) / 2) / rr            # la lecture va dans le sens des angles croissants
    for o, w in zip(letters[-len(word):], widths):
        a += (w / 2) / rr
        n = Vector((math.cos(a), math.sin(a), 0))                    # normale sortante
        t = Vector((-math.sin(a), math.cos(a), 0))                   # sens de lecture vu de dehors
        M = Matrix((t, Vector((0, 0, 1)), n)).transposed().to_4x4()
        o.matrix_world = Matrix.Translation((kc.x + n.x * rr, kc.y + n.y * rr, z)) @ M
        a += (w / 2) / rr
wrap('POUDRE', kc.z + 0.03, 0.085, face=-112.0)

lant = lib.load(lib.ph('wooden_lantern_01'), 'lanterne').fit('H', 420).ground(0.43, -0.30, Z0)

# ---------- studio et rendu ----------
lib.studio('studio_small_09', float(A.get('env', '0.25')), rot=40)
c = Vector((0, 0, 0.35))
lib.area('key', (0.9, -2.2, 2.2), c, 300, 0.6, (1.0, 0.93, 0.84))
lib.area('rim', (-1.5, 1.6, 1.7), c, 240, 0.9, (0.9, 0.95, 1.0))
lib.area('fill', (-2.2, -1.3, 0.8), c, 45, 2.0)
lib.shadow_catcher(14)
dev = lib.cycles(W, H, SAMPLES, exposure=float(A.get('exposure', '0')))
print('DEVICE', dev)
cam = lib.camera(float(A.get('lens', '55')))
objs = [deck] + balls + frame + keg.meshes + lant.meshes
lib.frame(cam, objs, az=float(A.get('az', '-34')), el=float(A.get('el', '24')), margin=0.05)
if not A.get('lines-only'):
    lib.render(os.path.join(OUT, 'hero.png'), white=True)
if not A.get('nolines'):
    lib.line_views(OUT, objs, hide=src, views=tuple(A.get('views', 'front,left,top').split(',')), marks=lib.marks_mm(pont=deck, pyramide=balls, cadre=frame, baril=keg.meshes,
                                                           lanterne=lant.meshes, boulet=balls[0], rayon=r))
print('OK', OUT, 'BOULETS', len(balls), 'R', round(r * 1000, 1))
