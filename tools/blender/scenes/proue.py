# Pièce 14, la proue d'épave. L'avant du navire « Dutch Ship Medium » (Poly Haven, CC0) cassé en arrière du mât de
# misaine, cabré et couché sur le flanc dans un banc de sable ; beaupré et mât brisés ; la licorne d'origine
# remplacée par la figure de proue du HMS Resistance (Scottish Maritime Museum, Sketchfab, CC0), le scan de la vraie
# sculpture. Rien n'est sculpté en code : le code casse, pose, et fait le sable.
#   blender -b -Y --factory-startup -P tools/blender/scenes/proue.py -- [--size 2000x1500] [--samples 256] [--nolines] [--lines-only]
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy, bmesh, math
from mathutils import Vector, Matrix
import lib, lib_epaves as E

A = lib.args()
OUT = os.path.abspath(A.get('out', os.path.join(lib.ROOT, 'out', 'blender', 'proue')))
os.makedirs(OUT, exist_ok=True)
W, H = [int(v) for v in A.get('size', '2000x1500').split('x')]
SAMPLES = int(A.get('samples', '256'))
SHIP = os.path.join(lib.DL, 'polyhaven', 'dutch_ship_medium', 'dutch_ship_medium_2k.gltf')
FIG = os.path.join(lib.DL, 'sketchfab', '1a8585f361794dea8b32dce4a2d67377', 'model.glb')
f = lambda k, d: float(A.get(k, d))
XC = f('xc', '3.2')             # la cassure, en mètres du navire réel (l'étrave est à 11,6 m, le mât de misaine à 6)
S = f('scale', '0.40')          # échelle de la pièce par rapport au navire
lib.reset()

# ---------- le navire, à l'échelle réelle : la coque et deux espars ; voiles, cordages et vergues n'existent plus ----------
ship = lib.load(SHIP, 'navire')
hull = next(o for o in ship.meshes if 'hull' in o.name)
rig = next(o for o in ship.meshes if 'rigging' in o.name)
for o in [o for o in ship.meshes if o not in (hull, rig)]: bpy.data.objects.remove(o)
hull = E.weld([hull], 'coque'); rig = E.weld([rig], 'espars')
if ship.root.name in bpy.data.objects: bpy.data.objects.remove(ship.root)
E.drop_islands(hull, lambda lo, hi: lo.x > 10.3 and lo.z > 2.85)          # la licorne de la poulaine
bow = lambda lo, hi: hi.x > 12.5 and hi.x - lo.x > 5                       # le beaupré
mast = lambda lo, hi: hi.z - lo.z > 5 and 5.6 < (lo.x + hi.x) / 2 < 6.4 and lo.z < 3.5   # le bas-mât de misaine
spars = {}
bm = bmesh.new(); bm.from_mesh(rig.data)
for comp in E.islands(bm):
    lo = Vector((min(v.co.x for v in comp), min(v.co.y for v in comp), min(v.co.z for v in comp)))
    hi = Vector((max(v.co.x for v in comp), max(v.co.y for v in comp), max(v.co.z for v in comp)))
    if bow(lo, hi): spars['beaupre'] = (lo, hi)
    if mast(lo, hi): spars['mat'] = (lo, hi)
bm.free()
E.drop_islands(rig, lambda lo, hi: not (bow(lo, hi) or mast(lo, hi)))
print('ESPARS', {k: [round(c * 1000) for c in (*v[0], *v[1])] for k, v in spars.items()})

# ---------- la casse : coque coupée, deux bordages arrachés côté piste ; beaupré brisé au ras de la poulaine ----------
casse = lib.pbr('bois_casse', 'wood_peeling_paint_weathered', 0.5, tint=(0.62, 0.55, 0.48))
for o in (hull, rig):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(XC - 1.0, 0, 0), plane_no=(-1, 0, 0), clear_outer=True)
    bm.to_mesh(o.data); bm.free()
cut = E.jagged_cutter('casse', XC, 6.5, 0.30, seed=7, res=0.05); cut.data.materials.append(casse)
E.boolean(hull, cut, 'INTERSECT'); E.boolean(rig, cut, 'INTERSECT')
vs = [v.co for v in hull.data.vertices]
slots = []
for (x0, x1, z0, z1) in ((XC + 0.15, XC + 1.9, 1.55, 1.95), (XC + 0.4, XC + 1.3, 2.35, 2.7)):
    ys = [v.y for v in vs if x0 < v.x < x1 and z0 < v.z < z1]
    y0 = min(ys) if ys else -2.6
    s = lib.box('bordage_%d' % len(slots), (x0, y0 - 0.4, z0), (x1, y0 + 0.28, z1), casse); s.hide_render = True
    E.boolean(hull, s); slots.append(s)
E.apply_modifiers(hull); E.apply_modifiers(rig)
for o in slots + [cut]: bpy.data.objects.remove(o)
lo, hi = spars['beaupre']; heel, tip = Vector((lo.x, 0, lo.z)), Vector((hi.x, 0, hi.z))
ax = (tip - heel).normalized()
E.break_along(rig, heel + ax * ((f('xb', '10.3') - heel.x) / ax.x), ax, size=0.6, amp=0.12, seed=3, mat=casse)
if 'mat' in spars and XC < spars['mat'][0].x:
    E.break_along(rig, Vector(((spars['mat'][0].x + spars['mat'][1].x) / 2, 0, f('zm', '4.4'))), (0, 0, 1), size=0.6, amp=0.12, seed=5, mat=casse)

# ---------- la figure de proue : le scan sans son socle de musée, posée sur la poulaine à la place de la licorne ----------
fig = lib.load(FIG, 'figure')
fo = E.weld(fig.meshes, 'figure')
if fig.root.name in bpy.data.objects: bpy.data.objects.remove(fig.root)
lo, hi = lib.bbox([fo])
E.bisect_floor(fo, lo.z + f('plinth', '0.205') * (hi.z - lo.z))         # le socle du musée n'existe pas
lo, hi = lib.bbox([fo]); k = f('figh', '1.4') / (hi.z - lo.z)
fo.data.transform(Matrix.Scale(k, 4)); lo, hi = lib.bbox([fo])
vs = [v.co for v in fo.data.vertices]; hz = hi.z - lo.z
top = sum((v for v in vs if v.z > hi.z - 0.15 * hz), Vector()) / max(1, len([v for v in vs if v.z > hi.z - 0.15 * hz]))
bot = sum((v for v in vs if v.z < lo.z + 0.15 * hz), Vector()) / max(1, len([v for v in vs if v.z < lo.z + 0.15 * hz]))
lean = math.atan2(top.y - bot.y, top.x - bot.x)                           # la figure penche vers l'avant : ce sens va vers +X
base = Vector((bot.x, bot.y, lo.z))
hv = [v.co for v in hull.data.vertices if v.co.x > 11.0 and abs(v.co.y) < 0.15]
knee = max(hv, key=lambda v: v.z)                                          # le haut de l'éperon, où se tenait la licorne
print('KNEE', [round(c * 1000) for c in knee])
R = Matrix.Translation(Vector((knee.x + f('fdx', '0.0'), 0, knee.z + f('fdz', '-0.05')))) \
    @ Matrix.Rotation(math.radians(f('fpitch', '38')), 4, 'Y') @ Matrix.Rotation(math.radians(f('frot', '0')) - lean, 4, 'Z') @ Matrix.Translation(-base)
fo.data.transform(R)

# ---------- la pose de l'épave : cabrée, couchée vers la piste, tournée, à l'échelle, enfoncée dans le sable ----------
parts = [hull, rig, fo]
YAW = math.radians(f('yaw', '-8'))
pivot = Vector((XC, 0, f('zw', '1.0')))
M = Matrix.Scale(S, 4) @ Matrix.Rotation(YAW, 4, 'Z') @ Matrix.Rotation(math.radians(f('heel', '18')), 4, 'X') \
    @ Matrix.Rotation(math.radians(-f('pitch', '24')), 4, 'Y') @ Matrix.Translation(-pivot)
for o in parts: o.data.transform(M)
bpy.context.view_layer.update()
parts = E.above_floor(parts)                                               # la partie enfouie n'existe pas
hull, rig, fo = parts
axis, side = Vector((math.cos(YAW), math.sin(YAW), 0)), Vector((-math.sin(YAW), math.cos(YAW), 0))
cutc = Vector((0, 0, 0)) + axis * f('bshift', '0.65')                       # le pied de l'épave : la cassure plonge ici
for o in parts: o.data.transform(Matrix.Translation(-cutc))
cutc = -axis * f('bshift', '0.65')
bpy.context.view_layer.update()
flo, fhi = lib.bbox([fo]); print('FIGURE_Z', round(flo.z * 1000), round(fhi.z * 1000))     # hors de portée des mains : vers 2 m et plus

# ---------- le banc de sable, un vrai socle à bord arrondi, et les congères contre la coque ----------
sable = lib.pbr('sable', 'coast_sand_02', 1.2, tint=(0.93, 0.86, 0.74))
if hull.data.materials: E.tint_skin(hull.data.materials[0], 0.5, 0.70, 0.92, 0.12)     # bois d'épave : délavé, terni
bank = E.sand_bank('socle', f('bl', '2.4'), f('bw', '1.8'), f('bank', '0.20'), sable, seed=13)
bank.rotation_euler.z = YAW
bpy.context.view_layer.update()
ground = [bank]
# les congères sont de petits bancs bombés posés au sol : bord arrondi jusqu'au sol, jamais de drap en l'air
for i, (u, v, r, h, rz) in enumerate(((0.0, -0.55, 0.60, 0.26, 20), (0.0, 0.50, 0.55, 0.24, -15), (-0.10, 0.0, 0.50, 0.28, 70), (0.9, -0.62, 0.42, 0.14, 35))):
    p = cutc + axis * u + side * v
    d = E.sand_bank('congere_%d' % i, 2 * r, 1.6 * r, E.surface_z([bank], p.x, p.y) + h, sable, seed=32 + i, shoulder=r, wob=0.15, bumps=0.2)
    d.location = (p.x, p.y, 0.0); d.rotation_euler.z = YAW + math.radians(rz)
    ground.append(d)
bpy.context.view_layer.update()
lo, hi = lib.bbox(parts + ground); print('EMPRISE', [round(v * 1000) for v in (hi - lo)], 'X', round(lo.x * 1000), round(hi.x * 1000))
if A.get('measure'): sys.exit(0)

# ---------- studio et rendu ----------
lib.studio('studio_small_09', f('env', '0.22'), rot=40)
c = Vector((0, 0, 0.9))
lib.area('key', (2.6, -5.0, 4.4), c, 1800, 1.2, (1.0, 0.93, 0.84))
lib.area('rim', (-3.8, 4.0, 3.6), c, 1200, 1.8, (0.88, 0.94, 1.0))
lib.area('fill', (-5.0, -3.0, 1.4), c, 240, 3.5)
lib.shadow_catcher(40)
dev = lib.cycles(W, H, SAMPLES, exposure=f('exposure', '0'))
print('DEVICE', dev)
cam = lib.camera(f('lens', '55'))
objs = parts + ground
E.frame_tight(cam, objs, az=f('az', '35'), el=f('el', '12'), margin=0.05)
if not A.get('lines-only'):
    lib.render(os.path.join(OUT, 'hero.png'), white=True)
if not A.get('nolines'):
    marks = lib.marks_mm(coque=hull, espars=rig, figure=fo, socle=ground, echelle=S, figure_h=f('figh', '1.4') * S)
    lib.line_views(OUT, objs, views=tuple(A.get('views', 'front,left,top').split(',')), marks=marks)
print('OK', OUT)
