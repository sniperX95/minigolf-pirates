# Pièce 02, le coffre au trésor qui déborde.
# Le coffre est celui de Poly Haven (CC0), ouvert sur sa charnière ; le tas est fait de doublons dont les faces
# sont des photos de vraies pièces (Smithsonian, domaine public) ; gobelets, montre, dague et boussole Poly Haven.
#   blender -b -Y --factory-startup -P tools/blender/scenes/coffre.py -- [--out dir] [--size 2000x1500] [--samples 256] [--nolines]
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy, math, random
from mathutils import Vector, Matrix
import lib, treasure as T

A = lib.args()
OUT = os.path.abspath(A.get('out', os.path.join(lib.ROOT, 'out', 'blender', 'coffre')))
os.makedirs(OUT, exist_ok=True)
W, H = [int(v) for v in A.get('size', '2000x1500').split('x')]
SAMPLES = int(A.get('samples', '256'))
OPEN = float(A.get('open', '104'))              # ouverture du couvercle, degrés
lib.reset()
rnd = random.Random(7)

# ---------- le coffre, 950 de long ----------
chest = lib.load(lib.ph('treasure_chest'), 'coffre').fit('L', 950).ground()
body, lid = chest.part('treasure_chest_bottom'), chest.part('treasure_chest_lid')
blo, bhi = lib.bbox([body]); llo, lhi = lib.bbox([lid])
RIM, FRONT = bhi.z, blo.y                       # dessus des parois ; face avant (la pièce regarde -Y)
lib.rotate_about(lid, Vector((0, lhi.y, llo.z + 0.004)), 'X', -OPEN)
for m in {s.material for o in chest.meshes for s in o.material_slots if s.material}:
    lib.tint_wood(m, (0.60, 0.46, 0.34))       # chêne huilé, plus sombre que le bois gris d'origine

# ---------- le tas de pièces ----------
gold_mass = lib.principled('masse_or', (0.30, 0.19, 0.06), 1.0, 0.55)   # le fond entre les pièces : de la profondeur, pas un aplat
coins = T.coin_set([(os.path.join(lib.DL, 'commons', 'coins', 'Spain_1687_8_Escudo.jpg'), 38.0),
                    (os.path.join(lib.DL, 'commons', 'coins', 'Portugal_1729_8_Escudos.jpg'), 35.0)])
ax, by = (bhi.x - blo.x) / 2 - 0.032, (bhi.y - blo.y) / 2 - 0.03       # intérieur
SPILL = (-0.40, -0.03)                                                  # déversement, à l'avant gauche


def g(x, y, cx, cy, sx, sy): return math.exp(-((x - cx) / sx) ** 2 - ((y - cy) / sy) ** 2)
def smooth(e0, e1, v): t = min(1.0, max(0.0, (v - e0) / (e1 - e0))); return t * t * (3 - 2 * t)
def in_spill(x, m=0.0): return SPILL[0] - m <= x <= SPILL[1] + m
LUMPS = [(rnd.uniform(-ax, ax), rnd.uniform(-by, by), rnd.uniform(-0.010, 0.016)) for _ in range(30)]


def heap(x, y):
    r2 = ((x + 0.04) / 0.50) ** 2 + ((y - 0.03) / 0.31) ** 2
    h = 0.19 * max(0.0, 1 - r2) ** 0.85
    h += 0.07 * g(x, y, 0.24, -0.06, 0.13, 0.12) + 0.05 * g(x, y, -0.26, 0.08, 0.11, 0.10)
    h += 0.09 * g(x, y, -0.21, -0.19, 0.15, 0.10)                       # haut là où ça déborde
    h += sum(a * g(x, y, cx, cy, 0.045, 0.045) for cx, cy, a in LUMPS)
    return max(0.0, h)


def mound_z(x, y):
    e = smooth(0, 0.07, ax - abs(x)) * smooth(0, 0.06, by - y)          # côtés et dos : retour au ras du bord
    w = smooth(SPILL[0] - 0.06, SPILL[0] + 0.04, x) * (1 - smooth(SPILL[1] - 0.04, SPILL[1] + 0.06, x))
    ef = max(w, smooth(0, 0.06, y + by))                                 # avant : au ras du bord hors déversement
    if y >= -by: return RIM + 0.004 + heap(x, y) * e * ef
    zb = RIM + 0.004 + heap(x, -by) * e * w                              # sur la paroi, puis en surplomb
    over = max(0.0, FRONT - y)
    return max(RIM - 0.05, zb - 2.2 * over ** 1.4 - 0.02 * smooth(0, 0.03, over))


mound = T.heightfield('tas', -ax, ax, FRONT - 0.07, by, 0.012, mound_z,
                      keep=lambda x, y: y >= -by - 0.004 or in_spill(x, 0.02), mat=gold_mass)
T.scatter(mound, coins, 0.019, layers=((-0.006, 0, 0.55), (0.0, 1, 0.32)), seed=2)

FL = [(rnd.uniform(-0.5, 0.1), FRONT - rnd.uniform(0.0, 0.25), rnd.uniform(-0.008, 0.014)) for _ in range(14)]
def floor_r2(x, y):
    """Rayon réduit du tas au sol, contour irrégulier (coulées)."""
    t = math.atan2(y - FRONT, x + 0.21)
    k = 1 + 0.16 * math.sin(3 * t + 1.0) + 0.09 * math.sin(5 * t + 2.3) + 0.05 * math.sin(9 * t + 0.4)
    return (((x + 0.21) / 0.34) ** 2 + ((y - FRONT) / 0.27) ** 2) / (k * k)
def floor_z(x, y):
    h = 0.22 * max(0.0, 1 - floor_r2(x, y)) ** 1.2
    if h > 0.004: h += sum(a * g(x, y, cx, cy, 0.04, 0.04) for cx, cy, a in FL)
    return 0.002 + max(0.0, h)
floor_heap = T.heightfield('tas_sol', -0.66, 0.22, FRONT - 0.36, FRONT - 0.002, 0.012, floor_z,
                           keep=lambda x, y: floor_r2(x, y) < 1.06, mat=gold_mass)
T.scatter(floor_heap, coins, 0.019, layers=((-0.005, 0, 0.6), (0.0, 1, 0.38)), seed=3)

# pièces éparpillées au sol, plus serrées près du tas
fl = T.heightfield('pieces_sol', -0.95, 0.75, FRONT - 0.75, FRONT - 0.01, 0.03, lambda x, y: 0.0013,
                   keep=lambda x, y: floor_r2(x, y) > 1.0)
vg = fl.vertex_groups.new(name='dens')
for v in fl.data.vertices:
    d = math.hypot(v.co.x + 0.21, (v.co.y - FRONT + 0.05) / 0.8)
    vg.add([v.index], 0.04 + 0.9 * math.exp(-(d / 0.40) ** 2), 'REPLACE')
T.scatter(fl, coins, 0.045, tilt=0.08, keep_surface=False, seed=4, density='dens')
stacks = []
for k, (x, y, n, lean) in enumerate(((0.13, FRONT - 0.15, 9, 0.0), (0.24, FRONT - 0.09, 6, 0.0), (-0.57, FRONT - 0.22, 5, 0.25))):
    stacks += T.stack(coins, Vector((x, y, 0.0)), n, seed=k, lean=lean)


def on_mound(x, y, sink=0.0):
    return Vector((x, y, mound_z(x, y) - sink))


# ---------- ce qui brille dessus (Poly Haven) ----------
props = []
gob = lib.load(lib.ph('brass_goblets'), 'gobelets')
g1, g3 = lib.detach(gob.part('brass_goblet_01')), lib.detach(gob.part('brass_goblet_03'))
gob.part('brass_goblet_02').hide_render = True
g1.location = on_mound(0.20, 0.07, 0.05); g1.rotation_euler = (math.radians(6), math.radians(-9), 0.4)
g3.location = (-0.52, FRONT - 0.21, 0.074); g3.rotation_euler = (math.radians(92), 0, math.radians(-30))
props += [g1, g3]

watch = lib.load(lib.ph('vintage_pocket_watch'), 'montre')
watch.at(on_mound(0.17, -0.13, -0.004), (-90 + 14, 8, 25)); props += watch.meshes

dag = lib.load(lib.ph('ornate_medieval_dagger'), 'dague')
sc = lib.detach(dag.part('ornate_medieval_dagger_scabbard'))
dag.at(on_mound(-0.10, -0.06, -0.13), (180 + 14, -12, 30)); props += [dag.part('ornate_medieval_dagger')]
sc.hide_render = True

# un sabre d'abordage posé contre l'avant : pointe au sol, lame appuyée sur l'arête du coffre
sab = lib.load(lib.ph('wooden_handle_saber'), 'sabre')
tip, edge = Vector((0.43, FRONT - 0.22, 0.0)), Vector((0.385, FRONT - 0.006, RIM + 0.008))
zl = (tip - edge).normalized(); guard = tip - zl * 0.839         # 839 mm de la garde à la pointe
yl = (Vector((1, 0, 0)) - zl * zl.x).normalized()                # plat de la lame posé sur l'arête
sab.root.rotation_mode = 'QUATERNION'
sab.root.rotation_quaternion = Matrix((yl.cross(zl), yl, zl)).transposed().to_quaternion()
sab.root.location = guard; props += sab.meshes

comp = lib.load(lib.ph('seadogs_compass'), 'boussole')
comp.at((0.47, FRONT - 0.22, 0.0), (0, 0, -32)); props += comp.meshes

GEMS = [((0.85, 0.02, 0.04), 1.76), ((0.03, 0.55, 0.16), 1.58), ((0.03, 0.10, 0.75), 1.77), ((0.45, 0.10, 0.65), 1.54)]
for k, (x, y) in enumerate(((-0.12, -0.10), (0.06, 0.12), (-0.30, 0.02), (0.30, -0.02), (-0.20, -0.19), (0.00, -0.15),
                            (0.12, 0.00), (-0.36, -0.12), (0.26, 0.10), (-0.02, 0.06))):
    col, ior = GEMS[k % 4]
    gm = T.gem(f'gemme_{k}', rnd.uniform(23, 28) if k < 3 else rnd.uniform(14, 19), col, ior)
    gm.location = on_mound(x, y, -0.004); gm.rotation_euler = (rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), rnd.uniform(0, 6.28))
    props.append(gm)
for k, (x, y) in enumerate(((-0.30, FRONT - 0.12), (-0.08, FRONT - 0.20), (-0.40, FRONT - 0.05))):
    gm = T.gem(f'gemme_sol_{k}', 15, GEMS[(k + 1) % 4][0], GEMS[(k + 1) % 4][1])
    gm.location = (x, y, floor_z(x, y) + 0.003); gm.rotation_euler = (0.3, -0.2, k); props.append(gm)

# un collier de perles qui pend sur la face avant, à droite de la serrure
def catmull(P, n=24):
    P = [Vector(p) for p in P]; P = [P[0]] + P + [P[-1]]; out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2]); return out
z0 = lambda x, y: mound_z(x, y) + 0.004
pearl = T.pearls('perles', catmull([(0.06, -0.07, z0(0.06, -0.07)), (0.12, FRONT + 0.012, RIM + 0.014),
                                        (0.135, FRONT - 0.014, RIM - 0.05), (0.18, FRONT - 0.018, RIM - 0.135),
                                        (0.225, FRONT - 0.014, RIM - 0.05), (0.235, FRONT + 0.012, RIM + 0.014),
                                        (0.28, -0.10, z0(0.28, -0.10))]))
props.append(pearl)

# ---------- studio et rendu ----------
lib.studio('studio_small_09', float(A.get('env', '0.18')), rot=40)
c = Vector((0, -0.2, 0.45))
# lumière croisée : la principale à droite de l'appareil, petite (des éclats sur l'or, des ombres entre les pièces)
lib.area('key', (0.9, -2.2, 2.4), c, 340, 0.5, (1.0, 0.93, 0.84))
lib.area('rim', (-1.4, 1.6, 1.8), c, 260, 0.8, (0.9, 0.95, 1.0))
lib.area('fill', (-2.4, -1.2, 0.8), c, 40, 2.0)
floor = lib.shadow_catcher(14)
dev = lib.cycles(W, H, SAMPLES, exposure=float(A.get('exposure', '0')))
print('DEVICE', dev)
cam = lib.camera(float(A.get('lens', '55')))
if A.get('closeup'):            # gros plan sur le déversement, pour juger les pièces
    lib.frame(cam, [floor_heap], az=-18, el=30, margin=0.02, extra=[(-0.30, FRONT + 0.05, RIM + 0.10)])
else:
    lib.frame(cam, chest.meshes + [mound, floor_heap], az=float(A.get('az', '-30')), el=float(A.get('el', '24')), margin=0.045,
              extra=[(-0.80, FRONT - 0.55, 0), (0.60, FRONT - 0.45, 0)])
if not A.get('lines-only'):
    lib.render(os.path.join(OUT, 'hero.png'), white=True)
if not A.get('nolines'):
    # au plan : la pièce moulée seule ; les pièces éparses et les piles sont des moulages à part, collés au sol
    lib.line_views(OUT, chest.meshes + [mound, floor_heap] + props, hide=[fl] + stacks, views=tuple(A.get('views', 'front,left,top').split(',')),
                   marks=lib.marks_mm(corps=body, couvercle=lid, tas=mound, tas_sol=floor_heap, sabre=sab.meshes, rim=RIM,
                                      gobelet=g1, gobelet_sol=g3, dague=dag.part('ornate_medieval_dagger'), montre=watch.meshes,
                                      perles=pearl, boussole=comp.meshes, gemme=bpy.data.objects['gemme_0']))
print('OK', OUT)
