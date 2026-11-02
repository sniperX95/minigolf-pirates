# Pièce 05, le perroquet. L'ara rouge « Parrot » de SDPM Esare (Sketchfab, CC BY) à sa taille réelle (840 du bec
# au bout de la queue), sur un perchoir en T : barre en branche sèche Poly Haven (CC0) sur un poteau tourné, ligaturé
# au chanvre, planté dans une souche aux racines étalées (Poly Haven, CC0). Le code ne fait que le poteau et la
# ligature. Le tonnelet du premier jet (poteau de 56 sur un fût de 460) avait l'air de tenir en équilibre (2026-10-27).
#   blender -b -Y --factory-startup -P tools/blender/scenes/perroquet.py -- [--out dir] [--size 2000x1500] [--samples 256] [--nolines] [--lines-only]
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy, math
from mathutils import Vector
import lib

A = lib.args()
OUT = os.path.abspath(A.get('out', os.path.join(lib.ROOT, 'out', 'blender', 'perroquet')))
os.makedirs(OUT, exist_ok=True)
W, H = [int(v) for v in A.get('size', '2000x1500').split('x')]
SAMPLES = int(A.get('samples', '256'))
UID = 'eedf3a271ae742129282ff74ab8603f9'       # Parrot, SDPM Esare, CC BY 4.0
ARA = 0.840                                    # bec - bout de queue, ara rouge adulte
BAR_Z = 1.270                                  # axe de la barre : dessus vers 1300
STUMP_L = 0.95                                 # emprise de la souche, racines comprises
lib.reset()

# ---------- la souche : large et basse, les racines au sol ; le poteau est planté dans son cœur ----------
stump = lib.load(lib.ph('tree_stump_01'), 'souche').fit('L', STUMP_L * 1000).ground()
slo, shi = stump.bbox()
SP = lib.verts_world(stump.meshes)
core = [p for p in SP if (p.x - (slo.x + shi.x) / 2) ** 2 + (p.y - (slo.y + shi.y) / 2) ** 2 < 0.09 ** 2]
hx = sum(p.x for p in core) / len(core); hy = sum(p.y for p in core) / len(core)
stump.root.location += Vector((-hx, -hy, 0)); bpy.context.view_layer.update()
kegtop = max(p.z for p in core)                # le dessus de la souche, là où entre le poteau
print(f'SOUCHE {(shi.x-slo.x)*1000:.0f} × {(shi.y-slo.y)*1000:.0f} × {(shi.z-slo.z)*1000:.0f}, dessus {kegtop*1000:.0f}')

# ---------- la barre : la plus courte des trois branches sèches, le long de Y ----------
br = lib.load(lib.ph('dry_branches_medium_01'), 'branches')
bar = lib.detach(br.part('dry_branches_medium_01_c'))
for o in br.meshes:
    if o is not bar: bpy.data.objects.remove(o)
blo, bhi = lib.bbox([bar])
bar.location -= (blo + bhi) / 2; bpy.context.view_layer.update()
k = 0.66 / (bhi.y - blo.y)
bar.scale = bar.scale * k; bpy.context.view_layer.update()
# rayon de la barre au milieu, lu sur le maillage : la branche se pose sur le poteau par son dessous
BP = lib.verts_world([bar])
mid = [p for p in BP if abs(p.y) < 0.03]
r_bar = (max(p.z for p in mid) - min(p.z for p in mid)) / 2
cz = (max(p.z for p in mid) + min(p.z for p in mid)) / 2
cx = (max(p.x for p in mid) + min(p.x for p in mid)) / 2
bar.location += Vector((-cx, 0, BAR_Z - cz)); bpy.context.view_layer.update()
print(f'BARRE L {(bhi.y-blo.y)*k*1000:.0f}  Ø milieu {2*r_bar*1000:.0f}')

# ---------- le poteau tourné et la ligature ----------
wood = lib.pbr('poteau_perchoir', 'rough_wood', 0.6, tint=(0.66, 0.58, 0.50))
hemp = lib.pbr('ligature', 'hessian_230', 0.05, tint=(0.42, 0.33, 0.22))
R_POST = 0.045                                 # Ø 90 : un vrai poteau, il cache un tube acier Ø 60
post = lib.cyl('poteau', (0, 0, kegtop - 0.05), (0, 0, BAR_Z - r_bar * 0.6), R_POST, wood, verts=40, bevel_mm=3)
collar = lib.cyl('virole', (0, 0, kegtop - 0.002), (0, 0, kegtop + 0.03), R_POST + 0.012, wood, verts=40, bevel_mm=4)
lash = []
for i, (ax, n) in enumerate(((Vector((1, 1, 0)).normalized(), 7), (Vector((1, -1, 0)).normalized(), 7))):
    # deux croix de ligature autour du T : des tours de ligne qui passent sous la barre et autour du poteau
    pts = []
    for j in range(n * 40 + 1):
        a = 2 * math.pi * j / 40
        off = (j / (n * 40) - 0.5) * 0.03
        r = r_bar + 0.004
        v = Vector((math.cos(a) * r * ax.x, math.cos(a) * r * ax.y * 0.6 + off, BAR_Z - r_bar * 0.25 + math.sin(a) * r))
        pts.append(v)
    lash.append(lib.tube(f'ligature_{i}', pts, 0.0035, hemp, res=2))
wrap = [Vector((math.cos(2 * math.pi * 9 * j / 360) * (R_POST + 0.0035), math.sin(2 * math.pi * 9 * j / 360) * (R_POST + 0.0035),
                BAR_Z - r_bar - 0.075 + 0.06 * j / 360)) for j in range(361)]
lash.append(lib.tube('surliure', wrap, 0.0035, hemp, res=2))

# ---------- l'ara : bec vers +X, queue vers -X, les doigts sur la barre ----------
ara = lib.load(os.path.join(lib.DL, 'sketchfab', UID, 'model.glb'), 'ara')
AP = lib.verts_world(ara.meshes)
tail = min(AP, key=lambda p: p.z); beak = max(AP, key=lambda p: p.x)
ara.scale(ARA / (beak - tail).length)
AP = lib.verts_world(ara.meshes)
x0 = min(p.x for p in AP); x1 = max(p.x for p in AP); Lx = x1 - x0
reg = [p for p in AP if x0 + 0.52 * Lx <= p.x <= x0 + 0.80 * Lx]
zf = min(p.z for p in reg)
claws = [p for p in reg if p.z < zf + 0.03]
fx = sum(p.x for p in claws) / len(claws); fy = sum(p.y for p in claws) / len(claws)
ara.root.location += Vector((-fx, -fy, (BAR_Z - r_bar * float(A.get('grip', '0.35'))) - zf)); bpy.context.view_layer.update()
AP = lib.verts_world(ara.meshes)
print(f'ARA {ARA*1000:.0f} bec-queue, haut {max(p.z for p in AP)*1000:.0f}, bout de queue {min(p.z for p in AP)*1000:.0f}')

# ---------- ce que l'ara garde pour son capitaine (2026-10-27, la porte : « je le voyais plus garni ») ----------
# Le tricorne posé sur la souche contre le poteau, un collier de perles volé pendu au bout de la barre, la longue-vue
# couchée au pied, son petit tas de pièces d'or, deux plumes tombées. Tout se moule avec la pièce ou s'y colle.
import bmesh, random
import treasure as T
srgb = lambda h: tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5))
GARNI = []
rnd = random.Random(5)
SP = lib.verts_world(stump.meshes)


def stump_z(x, y, r=0.03):
    """Le dessus de la souche (ou du sol) sous un point : le plus haut sommet de la souche à moins de r."""
    near = [p.z for p in SP if (p.x - x) ** 2 + (p.y - y) ** 2 < r * r]
    return max(near) if near else 0.0


# le tricorne du capitaine, posé sur la souche au pied du poteau, de travers : il porte sur ses bords
hat = lib.load(os.path.join(lib.DL, 'sketchfab', 'ac0ecde570ba49c9adecd0b6820a84c0', 'model.glb'), 'tricorne')
hlo, hhi = hat.bbox(); hat.scale(0.40 / (hhi.x - hlo.x))
hat.root.rotation_euler = (math.radians(float(A.get('hat_tilt', '9'))), math.radians(-6), math.radians(float(A.get('hat_yaw', '-35'))))
bpy.context.view_layer.update()
HPOS = Vector((float(A.get('hat_x', '-0.15')), float(A.get('hat_y', '-0.10')), 0))
hlo, hhi = hat.bbox()
hat.root.location += Vector((HPOS.x - (hlo.x + hhi.x) / 2, HPOS.y - (hlo.y + hhi.y) / 2, 0)); bpy.context.view_layer.update()
HP = lib.verts_world(hat.meshes)
lift = max(stump_z(p.x, p.y, 0.02) - p.z for p in HP[::2])
hat.root.location.z += lift + 0.002; bpy.context.view_layer.update()
hlo, hhi = hat.bbox()
for o in hat.meshes:
    for pl in o.data.polygons: pl.use_smooth = True
    o.modifiers.new('epaisseur', 'SOLIDIFY').thickness = 0.004
GARNI += hat.meshes
# le collier de perles volé, passé sur la barre au bout +Y, qui pend en boucle
PY = 0.33 - 0.07
loop = []
for i in range(73):
    t = 2 * math.pi * i / 72
    x, z = (r_bar + 0.006) * math.sin(t) * (1.0 if math.cos(t) > 0 else 1.25), math.cos(t)
    loop.append((x, PY + 0.010 * math.sin(2 * t), BAR_Z + (r_bar + 0.006) * z if z > 0 else BAR_Z + 0.115 * z - 0.004))
collier = T.pearls('collier', loop, d_mm=11); GARNI.append(collier)
# la longue-vue, à moitié tirée, couchée à plat au pied de la souche côté piste : corps gainé de cuir, tubes de laiton
brass = lib.principled('laiton', (0.80, 0.58, 0.25), 1.0, 0.28)
leather = lib.principled('cuir_longue_vue', srgb('#4a2c18'), 0.0, 0.6)
sd = Vector((math.cos(math.radians(-160)), math.sin(math.radians(-160)), 0.0)).normalized()
s0 = Vector((float(A.get('spy_x', '0.10')), float(A.get('spy_y', '-0.44')), 0)); s1 = s0 + sd * 0.31
s0.z = stump_z(s0.x, s0.y, 0.04) + 0.029; s1.z = stump_z(s1.x, s1.y, 0.04) + 0.021
ax_ = (s1 - s0).normalized()
segs = [(0.000, 0.170, 0.026, leather), (0.170, 0.183, 0.028, brass), (0.183, 0.250, 0.021, brass), (0.250, 0.261, 0.023, brass),
        (0.261, 0.302, 0.017, brass), (0.302, 0.310, 0.019, brass), (-0.012, 0.000, 0.029, brass)]
spy = [lib.cyl(f'longue_vue_{k}', s0 + ax_ * a, s0 + ax_ * b, r, m, verts=32, bevel_mm=1.5) for k, (a, b, r, m) in enumerate(segs)]
GARNI += spy
# le petit tas de pièces d'or de l'ara, au pied de la souche côté piste, et quelques pièces éparses
coins = T.coin_set([(os.path.join(lib.DL, 'commons', 'coins', 'Spain_1687_8_Escudo.jpg'), 38.0),
                    (os.path.join(lib.DL, 'commons', 'coins', 'Portugal_1729_8_Escudos.jpg'), 35.0)])
gold_mass = lib.principled('masse_or', (0.30, 0.19, 0.06), 1.0, 0.55)
HC = Vector((float(A.get('heap_x', '0.36')), float(A.get('heap_y', '-0.30')), 0))
hz = lambda x, y: stump_z(x, y, 0.025)
heap = T.heightfield('tas', HC.x - 0.14, HC.x + 0.14, HC.y - 0.11, HC.y + 0.11, 0.008,
                     lambda x, y: hz(x, y) + 0.004 + 0.055 * max(0.0, 1 - ((x - HC.x) / 0.13) ** 2 - ((y - HC.y) / 0.10) ** 2) ** 0.9,
                     keep=lambda x, y: ((x - HC.x) / 0.135) ** 2 + ((y - HC.y) / 0.105) ** 2 < 1.0, mat=gold_mass)
T.scatter(heap, coins, 0.019, layers=((-0.004, 0, 0.55), (0.0, 1, 0.35)), seed=3)
GARNI.append(heap)
stacks = T.stack(coins, Vector((0.16, -0.28, hz(0.16, -0.28) - 0.006)), 6, seed=2)   # sur la souche, un peu enfoncée
# deux plumes tombées sur la souche, une rouge sur le flanc droit, une bleue entre le tricorne et le tas
red = lib.principled('plume_rouge', srgb('#d22a1e'), 0.0, 0.55, **{'Sheen Weight': 0.6})
blue = lib.principled('plume_bleue', srgb('#1f4fc4'), 0.0, 0.55, **{'Sheen Weight': 0.6})


def feather(name, c, L, ang, mat):
    """Une plume posée à plat : un rachis et une vexille en amande, un peu cambrée."""
    bm = bmesh.new(); n = 16; d = Vector((math.cos(ang), math.sin(ang), 0)); s = Vector((-d.y, d.x, 0))
    rows = []
    for i in range(n + 1):
        t = i / n; w = L * 0.13 * math.sin(math.pi * min(1, t * 1.15)) ** 0.8
        base = c + d * (L * (t - 0.5)); z = hz(base.x, base.y) + 0.003 + 0.010 * math.sin(math.pi * t)
        rows.append([bm.verts.new(base + s * (w * k) + Vector((0, 0, z + 0.002 * (1 - abs(k))))) for k in (-1, 0, 1)])
    for i in range(n):
        for k in range(2):
            bm.faces.new((rows[i][k], rows[i][k + 1], rows[i + 1][k + 1], rows[i + 1][k]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = lib.link(bpy.data.objects.new(name, me)); o.modifiers.new('epaisseur', 'SOLIDIFY').thickness = 0.0015
    for pl in me.polygons: pl.use_smooth = True
    return o


GARNI += [feather('plume_1', Vector((0.36, -0.02, 0)), 0.17, 1.6, red), feather('plume_2', Vector((0.15, -0.10, 0)), 0.13, 0.3, blue)]
bpy.context.view_layer.update()
print('GARNI', len(GARNI), 'objets ; tricorne', [round(v, 3) for v in (*hlo, *hhi)])

# ---------- studio et rendu ----------
lib.studio('studio_small_09', float(A.get('env', '0.22')), rot=40)
c = Vector((0, 0, 1.1))
lib.area('key', (1.6, -2.4, 2.8), c, 380, 0.6, (1.0, 0.94, 0.86))
lib.area('rim', (-1.9, 1.6, 2.4), c, 300, 0.9, (0.9, 0.95, 1.0))
lib.area('fill', (-2.2, -1.8, 1.2), c, 70, 2.0)
lib.shadow_catcher(14)
dev = lib.cycles(W, H, SAMPLES, exposure=float(A.get('exposure', '0')))
print('DEVICE', dev)
cam = lib.camera(float(A.get('lens', '60')))
piece = ara.meshes + [bar, post, collar] + lash + stump.meshes + GARNI
if not A.get('lines-only'):
    if not A.get('close-only'):
        lib.frame(cam, piece, az=float(A.get('az', '40')), el=float(A.get('el', '12')), margin=0.05)
        lib.render(os.path.join(OUT, 'hero.png'), white=True)
    # gros plan sur l'oiseau : le plumage et la prise des doigts, ce que le sculpteur doit voir
    lib.frame(cam, ara.meshes + [bar], az=float(A.get('caz', '58')), el=float(A.get('cel', '8')), margin=0.04)
    lib.render(os.path.join(OUT, 'gros-plan.png'), white=True)
if not A.get('nolines'):
    lib.line_views(OUT, piece, hide=stacks, outline_only=[heap], views=tuple(A.get('views', 'front,left,top').split(',')), marks=lib.marks_mm(
        ara=ara.meshes, barre=bar, poteau=post, virole=collar, ligature=lash, souche=stump.meshes, axe_barre=BAR_Z,
        tricorne=hat.meshes, tas=heap, collier=collier, longue_vue=spy))
print('OK', OUT)
