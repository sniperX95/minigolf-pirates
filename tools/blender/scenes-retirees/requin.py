# RANGÉE le 2026-10-29, non retenue : les 15 pièces étaient déjà données à Seb, le rocher à tête de mort reste en 15 (Movsar).
# Pièce 15, le requin : un grand requin blanc qui jaillit de la mer, gueule ouverte, porté par une mer sculptée qui le
# tient. Remplace le rocher à tête de mort (archivé dans scenes-retirees/rocher.py), qui doublait l'entrée 16 devenue la
# bouche d'un crâne géant. Le requin est « White Pointer » (VFX Stevenz, Sketchfab, CC BY 4.0) : un modèle rigué, posé
# os par os (mâchoire ouverte, corps ondulé), figé, puis mis à nos cotes.
#   blender -b -Y --factory-startup -P tools/blender/scenes/requin.py -- [--out dir] [--size 2000x1500] [--samples 256]
#       [--clay] [--preview] [--measure] [--nolines] [--lines-only] [--views front,left,top]
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, noise
import lib, lib_epaves as E

A = lib.args()
OUT = os.path.abspath(A.get('out', os.path.join(lib.ROOT, 'out', 'blender', 'requin')))
os.makedirs(OUT, exist_ok=True)
CLAY, PREVIEW = bool(A.get('clay')), bool(A.get('preview'))
W, H = [int(v) for v in A.get('size', '900x675' if (CLAY or PREVIEW) else '2000x1500').split('x')]
SAMPLES = int(A.get('samples', '24' if (CLAY or PREVIEW) else '256'))
f = lambda k, d: float(A.get(k, d))
SF = os.path.join(lib.DL, 'sketchfab')
SHARK = os.path.join(SF, '8e429052939a4677861d0d550a0e27cd', 'model.glb')   # White Pointer, VFX Stevenz, CC BY 4.0
REST_LEN = 289.1                       # longueur du modèle au repos, du bout du museau à la pointe de la caudale (unités du modèle)
LEN = f('len', '3.20')                 # longueur du requin, museau à caudale : un jeune grand blanc, grandeur réelle
TOPMAX = f('topmax', '2.45')           # la plus haute des 15 autres pièces : le requin ne la dépasse pas
rng = random.Random(int(A.get('seed', '7')))
lib.reset()


def bake(o):
    """Transformation monde cuite dans le maillage : objet sans parent, à l'identité."""
    M = o.matrix_world.copy(); o.parent = None
    o.data.transform(M); o.matrix_world = Matrix.Identity(4)
    return o


def world_co(o):
    co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    M = np.array(o.matrix_world); return co @ M[:3, :3].T + M[:3, 3]


def vbox(objs):
    co = np.concatenate([world_co(o) for o in objs if o.type == 'MESH' and len(o.data.vertices)])
    return Vector(co.min(0)), Vector(co.max(0))


# ---------- le requin, au repos : debout, museau vers +Z, ventre vers -Y, flancs vers ±X ----------
shark = lib.load(SHARK, 'requin')
for o in list(bpy.data.objects):                     # le liseré noir du modèle (coques inversées) et la sphère des os
    if o.type == 'MESH' and (o.name.startswith('Icosphere') or any(s.material and s.material.name == 'Border_mat' for s in o.material_slots)):
        bpy.data.objects.remove(o)
shark.objs = [o for o in bpy.data.objects if o != shark.root]
arm = next(o for o in shark.objs if o.type == 'ARMATURE')
arm.animation_data.action = None
PB = arm.pose.bones
for pb in PB: pb.matrix_basis = Matrix.Identity(4)
bpy.context.view_layer.update()
AW = arm.matrix_world.to_3x3().normalized()


def turn(name, axis, deg):
    """Tourne l'os autour de sa tête, d'un angle pris autour d'un axe du monde (repère du requin debout) ; ses enfants suivent."""
    pb = PB[name]; a = (AW.inverted() @ Vector(axis)).normalized()
    M = pb.matrix.copy(); h = M.translation.copy()
    pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, a) @ Matrix.Translation(-h) @ M
    bpy.context.view_layer.update()


# la gueule : la mâchoire tombe, le museau se relève un peu, comme un grand blanc qui mord
turn('Jaw_02_07', (1, 0, 0), f('jaw', '34'))
turn('Head_05', (1, 0, 0), f('head', '-6'))
# l'avant du corps se courbe vers le ventre : la gueule regarde le visiteur au lieu du plafond
for nm, k in (('Spine_02_03', 0.4), ('Spine_03_04', 0.6)):
    turn(nm, (1, 0, 0), k * f('bendf', '10'))
# le corps ondule de côté (un requin nage en balayant la queue) : un S léger, la tête d'un côté, la queue de l'autre
for nm, k in (('Spine_01_02', 0.5), ('Spine_02_03', 0.7), ('Spine_03_04', 0.8)):
    turn(nm, (0, 1, 0), k * f('swayf', '5'))
for nm, k in (('Tail_01_012', 0.6), ('Tail_02_013', 0.8), ('Tail_03_014', 1.0), ('Tail_04_00', 1.0), ('Tail_05_015', 0.8)):
    turn(nm, (0, 1, 0), k * f('sway', '-7'))
# l'arrière du corps reste dans l'eau, couché vers l'horizontale : le requin nageait en surface et se cabre. Debout sur sa
# queue, il avait l'air en équilibre sur une pointe ; la mer le prend maintenant à mi-corps
for nm, k in (('Tail_01_012', 0.22), ('Tail_02_013', 0.24), ('Tail_03_014', 0.22), ('Tail_04_00', 0.17), ('Tail_05_015', 0.15)):
    turn(nm, (1, 0, 0), k * f('tailbend', '65'))

# ---------- figé : chaque maillage posé devient un objet simple, l'armature part ----------
dg = bpy.context.evaluated_depsgraph_get()
parts = []
for o in [o for o in shark.objs if o.type == 'MESH']:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    n = lib.link(bpy.data.objects.new('requin_' + o.name.split('.')[0], me)); n.matrix_world = o.matrix_world.copy()
    parts.append(bake(n))
for o in shark.objs:
    if o.name in bpy.data.objects: bpy.data.objects.remove(o)
bpy.data.objects.remove(shark.root)
body = max(parts, key=lambda o: (lambda b: (b[1] - b[0]).length)(vbox([o])))      # le corps : la plus grande boîte (les dents ont plus de sommets)
print('PARTS', [(o.name, len(o.data.vertices)) for o in parts])

# ---------- orienté : le corps monte vers -X sous l'angle ELEV, roulé vers le visiteur, tourné vers lui ----------
ELEV, ROLL, YAW = f('elev', '66'), f('roll', '20'), f('yaw', '15')
d = Vector((-math.cos(math.radians(ELEV)), 0, math.sin(math.radians(ELEV))))
R = (Matrix.Rotation(math.radians(YAW), 4, 'Z') @ Matrix.Rotation(math.radians(ROLL), 4, d)
     @ Matrix.Rotation(-math.radians(90 - ELEV), 4, 'Y') @ Matrix.Rotation(math.radians(-90), 4, 'Z'))
S = Matrix.Scale(LEN / REST_LEN, 4)
for o in parts:
    o.data.transform(R @ S); o.data.update()
lo, hi = vbox(parts)
ZLOW = f('zlow', '0.06')                                                     # la queue reste au-dessus de la dalle, dans la mer
shift = Vector((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, ZLOW - lo.z))
for o in parts:
    o.data.transform(Matrix.Translation(shift)); o.data.update()
lo, hi = vbox(parts)
print(f'REQUIN {1000 * (hi.x - lo.x):.0f} x {1000 * (hi.y - lo.y):.0f} x {1000 * hi.z:.0f}, haut {1000 * hi.z:.0f} (max {1000 * TOPMAX:.0f})')
if A.get('measure'): raise SystemExit(0)

# ---------- où le requin perce la mer : la section du corps au niveau de l'eau ----------
SEA0, SEAF = f('sea', '0.42'), f('sea_far', '0.20')          # l'eau gonflée contre le corps, et loin de lui
co = world_co(body)
DF = Matrix.Rotation(math.radians(YAW), 3, 'Z') @ d                          # l'axe de l'avant du corps
snout = co[np.argmax(co @ np.array(DF))]
P0 = Vector(snout) - DF * ((snout[2] - SEA0) / DF.z)                         # où cet axe passe la surface
sl = co[(np.abs(co[:, 2] - SEA0) < 0.025) & (np.hypot(co[:, 0] - P0.x, co[:, 1] - P0.y) < f('sec_r', '0.55'))]   # l'avant seul, pas le dos couché sous l'eau
CX, CY = float(sl[:, 0].mean()), float(sl[:, 1].mean())
AX = math.atan2(snout[1] - CY, snout[0] - CX)                                # la direction où monte le requin, vue de dessus
NB = 72
ang = np.arctan2(sl[:, 1] - CY, sl[:, 0] - CX); rad = np.hypot(sl[:, 0] - CX, sl[:, 1] - CY)
rs_bins = np.full(NB, np.nan)
for i in range(NB):
    m = (np.floor((ang + math.pi) / (2 * math.pi) * NB).astype(int) % NB) == i
    if m.any(): rs_bins[i] = np.percentile(rad[m], 90)
ok = ~np.isnan(rs_bins); idx = np.arange(NB)
rs_bins = np.interp(idx, idx[ok], rs_bins[ok], period=NB)
rs_bins = np.convolve(np.concatenate([rs_bins[-3:], rs_bins, rs_bins[:3]]), np.ones(7) / 7, 'valid')


def rs(th):
    """Le rayon de la section du corps dans la direction th, vu du centre de la section."""
    u = ((th + math.pi) / (2 * math.pi) * NB - 0.5) % NB; i = int(u); t = u - i
    return float(rs_bins[i] * (1 - t) + rs_bins[(i + 1) % NB] * t)


print(f'SECTION centre ({CX:.3f}, {CY:.3f}), rayon {min(rs_bins):.3f} à {max(rs_bins):.3f}')

# ---------- la mer sculptée : un socle fermé, des vagues qui partent du requin en anneaux, une lèvre et un creux sur leur
# front, des stries sculptées le long des crêtes, bleu nuit au pied jusqu'au turquoise presque blanc au bord des crêtes ----------
up = co[co[:, 2] > SEA0]
MX, MY = float(up[:, 0].mean()), float(up[:, 1].mean())                 # l'aplomb du requin hors de l'eau : le socle s'étend dessous
EA, EB = f('sea_a', '1.30'), f('sea_b', '0.92')
EX0, EY0 = CX + f('sea_k', '0.55') * (MX - CX), CY + f('sea_k', '0.55') * (MY - CY)
EPHI = math.atan2(MY - CY, MX - CX) if f('sea_rot', '1') else 0.0     # le grand axe du socle suit le requin
SHOULDER = f('shoulder', '0.14')
CRESTS = [(0.22, 0.120, 0.20), (0.58, 0.090, 0.19), (0.95, 0.060, 0.17), (1.30, 0.040, 0.15)]   # (distance au corps, hauteur, demi-dos)
FRONT = 0.5
rnd_ph = [rng.uniform(0, 2 * math.pi) for _ in range(16)]


def ell_r(th):
    """La distance du centre de la section au bord du socle dans la direction th (rayon contre une ellipse tournée)."""
    ox, oy = CX - EX0, CY - EY0; dx, dy = math.cos(th), math.sin(th)
    c, s = math.cos(-EPHI), math.sin(-EPHI)
    ox, oy, dx, dy = ox * c - oy * s, ox * s + oy * c, dx * c - dy * s, dx * s + dy * c
    a = (dx / EA) ** 2 + (dy / EB) ** 2; b = 2 * (ox * dx / EA ** 2 + oy * dy / EB ** 2); cc = (ox / EA) ** 2 + (oy / EB) ** 2 - 1
    wob = 1 + 0.035 * math.sin(3 * th + rnd_ph[0]) + 0.025 * math.sin(5 * th + rnd_ph[1])
    return (-b + math.sqrt(b * b - 4 * a * cc)) / (2 * a) * wob


def crest(t):
    """Profil d'une vague, 0 au creux, 1 sur la crête (t = 0) : un long dos doux (t de -1 à 0), un front court et plein ;
    le haut est rond (une crête pointue fait une montagne)."""
    if t <= -1 or t >= 1: return 0.0
    return math.sin(math.pi / 2 * (t + 1)) if t < 0 else math.cos(math.pi / 2 * t) ** 0.55


def sea_z(r, th):
    """Hauteur de la mer à la distance r du centre de la section, direction th ; et 'flow' (0 au bord d'une crête, 1 au
    creux et au pied), 'band' (la distance à la crête la plus proche) pour la peinture."""
    s = r - rs(th)
    if s < 0: s = 0.0
    base = SEAF + (SEA0 - SEAF) * math.exp(-(max(s, 0) / 0.32) ** 2)
    best, fl, bd = 0.0, 1.0, 9.0
    for k, (s0, h, w) in enumerate(CRESTS):
        s0 += 0.035 * math.sin(2 * th + rnd_ph[2 + k]) + 0.02 * math.sin(5 * th + rnd_ph[6 + k])
        h *= 0.80 + 0.20 * math.sin(3 * th + rnd_ph[10 + k]) + 0.12 * math.sin(7 * th + rnd_ph[k])
        h *= min(1.0, max(0.12, 0.55 + 0.75 * math.sin((1 + k % 2) * th + rnd_ph[(5 + 3 * k) % 16])))   # un anneau ne fait pas tout le tour
        t = (s - s0) / (w if s < s0 else FRONT * w)
        v = h * crest(t)
        if 0 < t < 1:                                          # le front se brise : une lèvre sous la crête, un creux dessous
            v += h * (0.10 * math.exp(-((t - 0.22) / 0.10) ** 2) - 0.22 * math.exp(-((t - 0.58) / 0.16) ** 2))
        if v > best: best = v
        if -1 < t < 1: fl = min(fl, 1 - crest(t) * min(1.0, h / 0.05)); bd = min(bd, abs(s - s0))
    st = 0.0045 * math.sin(2 * math.pi * s / 0.031 + 1.5 * math.sin(th * 4 + rnd_ph[14])) * min(1.0, best / 0.02)
    z = base + best + st + 0.004 * math.sin(r * 23 + th * 9 + rnd_ph[15])
    rho = r / ell_r(th); t = (1 - rho) * ell_r(th) / SHOULDER
    if t < 1: z *= max(0.0, math.sin(max(t, 0.0) * math.pi / 2)) ** 0.6; fl = max(fl, 1 - max(t, 0.0))
    return z, fl, bd


def polar_sea(name, mat, nt=360, nr=150):
    bm = bmesh.new(); lf = bm.verts.layers.float.new('flow'); lb = bm.verts.layers.float.new('band'); ln = bm.verts.layers.float.new('near')
    grid = []
    for i in range(nt):
        th = -math.pi + 2 * math.pi * i / nt; r0, r1 = 0.65 * rs(th), ell_r(th); col = []
        for j in range(nr):
            u = j / (nr - 1); u = 0.5 - 0.5 * math.cos(math.pi * u) if u > 0.5 else u   # serré vers le bord : un talus lisse
            r = r0 + (r1 - r0) * u
            z, fl, bd = sea_z(r, th)
            v = bm.verts.new((CX + r * math.cos(th), CY + r * math.sin(th), z)); v[lf] = fl; v[lb] = bd
            v[ln] = math.exp(-max(0.0, r - rs(th)) / f('near', '0.55'))
            col.append(v)
        grid.append(col)
    for i in range(nt):
        a_, b_ = grid[i], grid[(i + 1) % nt]
        for j in range(nr - 1):
            bm.faces.new((a_[j], b_[j], b_[j + 1], a_[j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for pl in me.polygons: pl.use_smooth = True
    o = lib.link(bpy.data.objects.new(name, me)); me.materials.append(mat)
    return o


def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def sea_mat(name, stops, coat=0.12):
    """La peinture de la mer : la couleur suit 'flow' (0 au bord d'une crête, 1 au creux), barrée de bandes claires et
    sombres parallèles aux crêtes ('band') et d'un bruit étiré dans leur sens, sous un vernis léger (fort et lisse, il
    renvoyait le studio et le bleu nuit sortait lavande). Près du requin ('near'), l'écume qui retombe blanchit l'eau par
    plaques : le blanc que le peintre passe au pinceau sec, pas des pastilles posées."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links; pb = N.get('Principled BSDF')
    pb.inputs['Roughness'].default_value = 0.45; pb.inputs['Coat Weight'].default_value = coat; pb.inputs['Coat Roughness'].default_value = 0.3

    def op(kind, a, b=None):
        n = N.new('ShaderNodeMath'); n.operation = kind
        for i, s_ in enumerate((a, b)):
            if s_ is None: continue
            if isinstance(s_, (int, float)): n.inputs[i].default_value = s_
            else: L.new(s_, n.inputs[i])
        return n.outputs[0]

    fl = N.new('ShaderNodeAttribute'); fl.attribute_name = 'flow'
    bd = N.new('ShaderNodeAttribute'); bd.attribute_name = 'band'
    nr_ = N.new('ShaderNodeAttribute'); nr_.attribute_name = 'near'
    rp = N.new('ShaderNodeValToRGB'); el = rp.color_ramp.elements
    for i, (pos, hx) in enumerate(sorted(stops)):
        e = el[i] if i < 2 else el.new(pos)
        e.position, e.color = pos, (*srgb(hx), 1)
    L.new(fl.outputs['Fac'], rp.inputs['Fac'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 6.0; nz.inputs['Detail'].default_value = 5.0
    wav = op('SINE', op('ADD', op('MULTIPLY', bd.outputs['Fac'], 2 * math.pi / 0.031), op('MULTIPLY', nz.outputs['Fac'], 4.0)))
    k = op('ADD', 0.97, op('ADD', op('MULTIPLY', wav, 0.10), op('MULTIPLY', op('SUBTRACT', nz.outputs['Fac'], 0.5), 0.30)))
    mul = N.new('ShaderNodeVectorMath'); mul.operation = 'SCALE'
    L.new(rp.outputs['Color'], mul.inputs[0]); L.new(k, mul.inputs['Scale'])
    # l'écume peinte au pinceau sec près du requin : des plaques blanches douces qui s'éteignent en s'éloignant (le bord des
    # cellules d'un Voronoi faisait du marbre fissuré)
    pz = N.new('ShaderNodeTexNoise'); pz.inputs['Scale'].default_value = 7.0; pz.inputs['Detail'].default_value = 8.0
    pz.inputs['Roughness'].default_value = 0.65
    patch = N.new('ShaderNodeMapRange'); patch.inputs['From Min'].default_value = 0.50; patch.inputs['From Max'].default_value = 0.68
    L.new(pz.outputs['Fac'], patch.inputs['Value'])
    near = op('POWER', nr_.outputs['Fac'], f('near_pow', '2.6'))
    crestw = op('SUBTRACT', 1.0, op('MINIMUM', 1.0, op('MULTIPLY', fl.outputs['Fac'], 6.0)))     # le haut des crêtes en garde aussi
    fac = op('MULTIPLY', patch.outputs['Result'], op('MINIMUM', 1.0, op('ADD', near, op('MULTIPLY', crestw, 0.5))))
    fac = op('MULTIPLY', fac, f('lace_k', '0.5'))
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mins = {s_.identifier: s_ for s_ in mx.inputs}
    L.new(fac, mins['Factor_Float']); L.new(mul.outputs[0], mins['A_Color']); mins['B_Color'].default_value = (*srgb('#eef6f5'), 1)
    L.new(next(s_ for s_ in mx.outputs if s_.identifier == 'Result_Color'), pb.inputs['Base Color'])
    return m


mer = sea_mat('mer', [(0.0, '#7cc4c2'), (0.14, '#3aa2ad'), (0.32, '#1a879d'), (0.55, '#0e5f7d'), (0.8, '#083f5e'), (1.0, '#052a40')])
sea = polar_sea('mer', mer)
lo, hi = vbox([sea]); print(f'MER {1000 * (hi.x - lo.x):.0f} x {1000 * (hi.y - lo.y):.0f} x {1000 * hi.z:.0f}, x {lo.x:.2f} à {hi.x:.2f}, y {lo.y:.2f} à {hi.y:.2f}')

# ---------- l'écume : des bulles fondues (métaballes), blanches, grises bleues au creux entre elles ----------
foam = lib.principled('ecume', srgb('#f3f7f6'), 0.0, 0.55, **{'Subsurface Weight': 0.25})
fn = foam.node_tree.nodes; fpb = next(n for n in fn if n.type == 'BSDF_PRINCIPLED')
ao = fn.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.02; ao.inputs['Color'].default_value = (*srgb('#f3f7f6'), 1)
mixf = fn.new('ShaderNodeMix'); mixf.data_type = 'RGBA'; ins_f = {s_.identifier: s_ for s_ in mixf.inputs}
ins_f['A_Color'].default_value = (*srgb('#7f9fae'), 1)                       # le creux entre les bulles, gris bleu
foam.node_tree.links.new(ao.outputs['AO'], ins_f['Factor_Float']); foam.node_tree.links.new(ao.outputs['Color'], ins_f['B_Color'])
foam.node_tree.links.new(next(s_ for s_ in mixf.outputs if s_.identifier == 'Result_Color'), fpb.inputs['Base Color'])


def blobs_mesh(name, blobs, mat, res=0.006):
    mb = bpy.data.metaballs.new(name); mb.resolution = mb.render_resolution = res; mb.threshold = 0.6
    o = lib.link(bpy.data.objects.new(name, mb))
    for (x, y, z), r in blobs:
        e = mb.elements.new(type='BALL'); e.co = (x, y, z); e.radius = r * 1.5     # rayon visible : les deux tiers du rayon donné
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o); bpy.data.metaballs.remove(mb)
    out = lib.link(bpy.data.objects.new(name, me)); out.data.materials.append(mat)
    for pl in out.data.polygons: pl.use_smooth = True
    return out


# la gerbe : le requin crève la surface, l'eau qu'il soulève monte en écume blanche autour de son corps, en langues qui
# s'évasent et retombent vers l'extérieur, plus hautes sur ses flancs que devant et derrière ; les gouttes du bout des langues
# restent soudées (une goutte seule casserait). C'est elle qui tient le requin à la mer
GH = f('gerbe_h', '0.78')
blobs = []
NJ = int(f('jets', '30'))
for i in range(NJ):
    th = -math.pi + 2 * math.pi * (i + rng.uniform(-0.3, 0.3)) / NJ
    r0 = rs(th)
    side = abs(math.sin(th - AX))
    hj = GH * (0.30 + 0.70 * side ** 1.5) * rng.uniform(0.55, 1.0)
    lean = math.tan(math.radians(rng.uniform(12, 34)))
    n = 12
    for k in range(n):
        u = k / (n - 1)
        rr = r0 + 0.015 + hj * (lean * u + 0.45 * u * u)                  # elle monte, s'évase, et le haut retombe vers l'extérieur
        z = SEA0 - 0.03 + hj * (u - 0.18 * u ** 3)
        rad = 0.080 * (1 - u) ** 0.8 + 0.024
        blobs.append(((CX + rr * math.cos(th), CY + rr * math.sin(th), z), rad))
    for q in range(rng.randint(1, 3)):                                     # gouttes au bout, qui touchent la langue
        u = 1.0 + 0.06 * (q + 1); rr = r0 + 0.015 + hj * (lean * u + 0.45 * u * u); z = SEA0 - 0.03 + hj * (u - 0.18 * u ** 3) - 0.015 * q
        blobs.append(((CX + rr * math.cos(th), CY + rr * math.sin(th), z), 0.026 - 0.003 * q))
for i in range(200):                                                         # le bourrelet d'écume au pied de la gerbe, contre le corps
    th = -math.pi + 2 * math.pi * i / 200
    for row in range(3):
        rr = rs(th) + 0.02 + 0.06 * row + rng.uniform(-0.01, 0.01); z, _, _ = sea_z(rr, th)
        blobs.append(((CX + rr * math.cos(th), CY + rr * math.sin(th), z + 0.05 - 0.012 * row), rng.uniform(0.045, 0.075) * (1 - 0.22 * row)))
gerbe = blobs_mesh('gerbe', blobs, foam, res=f('gerbe_res', '0.008'))
# l'écume des crêtes : un bourrelet continu de bulles sur le haut des deux premiers anneaux, là où ils se brisent
fb = []
for k in (0, 1):
    s0_, h_, w_ = CRESTS[k]
    for i in range(720):
        th = -math.pi + 2 * math.pi * i / 720
        hh = h_ * (0.80 + 0.20 * math.sin(3 * th + rnd_ph[10 + k]) + 0.12 * math.sin(7 * th + rnd_ph[k]))
        hh *= min(1.0, max(0.12, 0.55 + 0.75 * math.sin((1 + k % 2) * th + rnd_ph[(5 + 3 * k) % 16])))
        if hh < 0.045: continue                                            # une crête basse ne brise pas
        if noise.noise(Vector((3 * math.cos(th), 3 * math.sin(th), 1.7 * k))) < -0.15: continue   # le bourrelet se coupe par endroits
        s = s0_ + 0.035 * math.sin(2 * th + rnd_ph[2 + k]) + 0.02 * math.sin(5 * th + rnd_ph[6 + k])
        for q in range(2):
            rr = rs(th) + s + 0.012 + 0.02 * q + rng.uniform(-0.006, 0.006); z, _, _ = sea_z(rr, th)
            fb.append(((CX + rr * math.cos(th), CY + rr * math.sin(th), z + 0.004), rng.uniform(0.008, 0.016) * (hh / 0.07) * (1 - 0.3 * q)))
ecume = blobs_mesh('ecume', fb, foam, res=f('foam_res', '0.005'))
SEA_OBJS = [sea, gerbe, ecume]
if CLAY:
    clay = lib.principled('argile', (0.30, 0.30, 0.29), 0.0, 0.6)
    bpy.context.view_layer.material_override = clay


def sea_at(x, y):
    """La hauteur de la mer sous le point (x, y)."""
    r, th = math.hypot(x - CX, y - CY), math.atan2(y - CY, x - CX)
    return sea_z(r, th)[0]


def at_polar(th_deg, k):
    """Le point de la mer dans la direction th_deg, à la fraction k du chemin entre le corps et le bord du socle."""
    th = math.radians(th_deg); r = rs(th) + k * (ell_r(th) - SHOULDER - rs(th))
    return CX + r * math.cos(th), CY + r * math.sin(th)


def hexc(h):
    return (*srgb(h), 1.0)


# ---------- la peinture du requin : la texture du modèle, assombrie dans les creux (gueule, ouïes), sans transparence ;
# le blanc du ventre un peu baissé, sinon il brûle sous la lampe principale ----------
def shark_paint():
    for o in parts:
        for sl in o.material_slots:
            m = sl.material
            if not m or m.get('peint'): continue
            m['peint'] = True
            N, Lk = m.node_tree.nodes, m.node_tree.links
            pb = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
            if pb.inputs['Alpha'].is_linked: Lk.remove(pb.inputs['Alpha'].links[0])
            pb.inputs['Alpha'].default_value = 1.0
            bc = pb.inputs['Base Color']
            if not bc.is_linked: continue
            src = bc.links[0].from_socket
            ao = N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = f('ao_d', '0.16'); ao.samples = 16
            pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.5; Lk.new(ao.outputs['AO'], pw.inputs[0])
            k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY_ADD'; Lk.new(pw.outputs[0], k.inputs[0])
            k.inputs[1].default_value = 0.65 * f('peau', '0.86'); k.inputs[2].default_value = 0.35 * f('peau', '0.86')
            sc_ = N.new('ShaderNodeVectorMath'); sc_.operation = 'SCALE'; Lk.new(src, sc_.inputs[0]); Lk.new(k.outputs[0], sc_.inputs['Scale'])
            Lk.new(sc_.outputs[0], bc)
            m['couleur'] = src.node.name                                    # la texture, pour la nuit
            pb.inputs['Coat Weight'].default_value = 0.10; pb.inputs['Coat Roughness'].default_value = 0.35


if not CLAY: shark_paint()


def aged(m, tint, rough_add):
    """La couleur de base multipliée par une teinte, le poli terni : un acier vieilli, un bois patiné."""
    N, Lk = m.node_tree.nodes, m.node_tree.links; pb_ = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None)
    if pb_ is None: return
    bc = pb_.inputs['Base Color']
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; ins = {s_.identifier: s_ for s_ in mx.inputs}
    ins['Factor_Float'].default_value = 1.0
    if bc.is_linked: Lk.new(bc.links[0].from_socket, ins['A_Color'])
    else: ins['A_Color'].default_value = tuple(bc.default_value)
    ins['B_Color'].default_value = hexc(tint)
    Lk.new(next(s_ for s_ in mx.outputs if s_.identifier == 'Result_Color'), bc)
    lr = pb_.inputs['Roughness'].links
    if lr:
        ad = N.new('ShaderNodeMath'); ad.operation = 'ADD'; ad.use_clamp = True
        Lk.new(lr[0].from_socket, ad.inputs[0]); ad.inputs[1].default_value = rough_add; Lk.new(ad.outputs[0], pb_.inputs['Roughness'])
    else: pb_.inputs['Roughness'].default_value = min(1.0, pb_.inputs['Roughness'].default_value + rough_add)


# ---------- le pirate est passé par-dessus bord : son tricorne flotte, son sabre coule ; le requin l'a raté de peu ----------
HAT = os.path.join(SF, '05360cf92138434d87fddbf5d504d8a1', 'model.glb')     # Tricorn, Benjamin Huguenin, CC BY 4.0
garni, hat, sabre, chemise = [], [], [], []
wl_foam = []                                                                 # l'écume au ras de l'eau autour de ce qui flotte


def ring_foam(cx_, cy_, rx, ry, n=60, rmin=0.008, rmax=0.016, ang=0.0):
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-0.03, 0.03)
        lx, ly = rx * math.cos(a) * rng.uniform(0.95, 1.12), ry * math.sin(a) * rng.uniform(0.95, 1.12)
        x = cx_ + lx * math.cos(ang) - ly * math.sin(ang); y = cy_ + lx * math.sin(ang) + ly * math.cos(ang)
        if math.hypot(sea_at(x + 0.02, y) - sea_at(x - 0.02, y), sea_at(x, y + 0.02) - sea_at(x, y - 0.02)) / 0.04 > 0.35: continue   # pas sur un front raide : un chapelet pendu
        wl_foam.append(((x, y, sea_at(x, y) + 0.004), rng.uniform(rmin, rmax)))


if f('garni', '1') > 0 and not CLAY:
    hp_ = lib.load(HAT, 'tricorne_src')
    hat_o = E.weld(hp_.objs, 'tricorne')
    if hp_.root.name in bpy.data.objects: bpy.data.objects.remove(hp_.root)
    E.unify_materials(hat_o); E.merge(hat_o, 0.0005)
    for m in hat_o.data.materials: lib.matte(m, 0.62)
    lo_, hi_ = vbox([hat_o])
    hat_o.data.transform(Matrix.Translation(Vector((-(lo_.x + hi_.x) / 2, -(lo_.y + hi_.y) / 2, -lo_.z))))
    HATW = f('hat_w', '0.50')
    hat_o.data.transform(Matrix.Scale(HATW / (hi_.x - lo_.x), 4))
    sub = hat_o.modifiers.new('lisse', 'SUBSURF'); sub.levels = sub.render_levels = 1
    hx, hy = at_polar(f('hat_th', '-112'), f('hat_k', '0.55'))
    hz = sea_at(hx, hy); hgx = (sea_at(hx + 0.03, hy) - sea_at(hx - 0.03, hy)) / 0.06; hgy = (sea_at(hx, hy + 0.03) - sea_at(hx, hy - 0.03)) / 0.06
    hat_o.matrix_world = (Matrix.Translation((hx, hy, hz - f('hat_sink', '0.035'))) @ Matrix.Rotation(-math.atan(hgy) + math.radians(f('hat_tx', '14')), 4, 'X')
                          @ Matrix.Rotation(math.atan(hgx) + math.radians(f('hat_ty', '6')), 4, 'Y') @ Matrix.Rotation(math.radians(f('hat_yaw', '25')), 4, 'Z'))
    bpy.context.view_layer.update()
    ring_foam(hx, hy, 0.47 * HATW, 0.40 * HATW, n=130, rmin=0.010, rmax=0.018, ang=math.radians(f('hat_yaw', '25')))
    hat = [hat_o]
    # le sabre d'abordage qui coule, la garde en l'air, la lame plantée de biais dans l'eau. « Wooden Handle Saber » (Poly
    # Haven, CC0) : la garde à l'origine, le pommeau 96 dessous, la pointe 839 au-dessus, la largeur de la lame en Y
    sb_ = lib.load(lib.ph('wooden_handle_saber'), 'sabre')
    ex, ey = at_polar(f('sab_th', '-56'), f('sab_k', '0.66'))
    ez = sea_at(ex, ey)
    sa = math.radians(f('sab_az', '85')); SK = f('sab_size', '1.15')       # la lame part vers l'arrière, la garde vers le visiteur
    for inc in range(int(f('sab_inc', '38')), 86, 2):
        si = math.radians(inc)
        dd = Vector((math.sin(si) * math.cos(sa), math.sin(si) * math.sin(sa), -math.cos(si)))   # de la garde vers la pointe, dans l'eau
        guard = Vector((ex, ey, ez)) - dd * f('sab_vis', '0.55') * SK; tip = guard + dd * 0.839 * SK
        if tip.z > 0.05 and sea_at(tip.x, tip.y) - tip.z > 0.03: break
    print('SABRE incliné à', inc, 'degrés de la verticale')
    cdir = Vector((math.sin(math.radians(f('az', '-35'))), -math.cos(math.radians(f('az', '-35'))), 0.0))
    Zw = dd; Xw = (cdir - cdir.dot(dd) * dd).normalized(); Yw = Zw.cross(Xw)     # le plat de la lame vers le visiteur
    sb_.root.rotation_mode = 'QUATERNION'; sb_.root.rotation_quaternion = Matrix((Xw, Yw, Zw)).transposed().to_quaternion()
    sb_.root.scale = (SK, SK, SK); sb_.root.location = guard; bpy.context.view_layer.update()
    print('SABRE garde', tuple(round(v, 3) for v in guard), 'pointe', tuple(round(v, 3) for v in tip), 'mer au-dessus de la pointe', round(sea_at(tip.x, tip.y) - tip.z, 3))
    seen = set()
    for o in sb_.meshes:
        for sl in o.material_slots:
            if sl.material and sl.material.name not in seen:
                seen.add(sl.material.name); aged(sl.material, A.get('sabre_teinte', '#857e72'), f('sabre_terne', '0.15'))
    sabre = sb_.meshes
    ring_foam(ex, ey, 0.035, 0.02, n=26, rmin=0.006, rmax=0.012, ang=sa)
    garni = hat + sabre
    # un lambeau de la marinière du pirate, accroché aux dents de devant de la mâchoire du bas : le requin l'a raté de peu.
    # Une toile simulée (tissu), épinglée sur trois dents, qui retombe sur le menton ; rayée bleu marine et blanc cassé
    if f('chemise', '1') > 0:
        tdown = next(o for o in parts if o.name.startswith('requin_teeth_down'))
        tc_ = world_co(tdown); proj = tc_ @ np.array(DF)
        front = tc_[proj > np.percentile(proj, 88)]
        Pp = Vector(front.mean(0))
        R3 = R.to_3x3()
        lat = (R3 @ Vector((1, 0, 0))).normalized(); ven = (R3 @ Vector((0, -1, 0))).normalized()
        down = (Vector((0, 0, -1)) * math.cos(math.radians(35)) + ven * math.sin(math.radians(35))).normalized()
        CW, CD, CS = f('chem_w', '0.34'), f('chem_d', '0.30'), 0.010
        nu, nv = int(CW / CS), int(CD / CS)
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap'); grid = {}
        for i in range(nu + 1):
            for j in range(nv + 1):
                u, v = -CW / 2 + CW * i / nu, CD * j / nv
                q = Pp + ven * 0.02 + lat * u + down * v + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * 0.001 * (j > 0)
                grid[i, j] = bm.verts.new(q)

        pins = [grid[i, 0].co.copy() for i in range(nu + 1) if abs(-CW / 2 + CW * i / nu) < f('chem_pin', '0.07')]

        def torn_c(i, j):
            u, v = CW * (i + 0.5) / nu, CD * (j + 0.5) / nv
            n_ = 0.5 + 0.5 * noise.noise(Vector((u * 11.0, v * 11.0, 3.3)))
            if min(u, CW - u) < 0.006 + 0.05 * n_ ** 2: return True             # bords effilochés
            if v > CD - (0.01 + 0.09 * n_ ** 1.5): return True                    # le bas arraché en pointes
            return math.hypot(u - 0.22, (v - 0.16) * 1.3) < 0.035 * (0.7 + 0.6 * n_)   # un trou de dent
        for i in range(nu):
            for j in range(nv):
                if torn_c(i, j): continue
                fc = bm.faces.new((grid[i, j], grid[i + 1, j], grid[i + 1, j + 1], grid[i, j + 1]))
                for lp, (a_, b_) in zip(fc.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                    lp[uvl].uv = (CW * a_ / nu, CD * b_ / nv)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        me = bpy.data.meshes.new('chemise'); bm.to_mesh(me); bm.free()
        cloth = lib.link(bpy.data.objects.new('chemise', me))
        cloth.vertex_groups.new(name='pin').add([v.index for v in me.vertices if min((v.co - pc).length for pc in pins) < 1e-5], 1.0, 'REPLACE')
        print('CHEMISE', len(me.vertices), 'sommets,', len(pins), 'épingles, accrochée en', tuple(round(c, 3) for c in Pp))
        colliders = [body, tdown]
        for o in colliders:
            o.modifiers.new('collision', 'COLLISION'); o.collision.thickness_outer = 0.004; o.collision.cloth_friction = 10.0
        cm = cloth.modifiers.new('toile', 'CLOTH'); cs = cm.settings
        cs.quality = 8; cs.mass = 0.15; cs.air_damping = 2.0
        cs.tension_stiffness = cs.compression_stiffness = 20.0; cs.shear_stiffness = 8.0; cs.bending_stiffness = 0.15
        cs.vertex_group_mass = 'pin'
        cm.collision_settings.distance_min = 0.004; cm.collision_settings.use_self_collision = True; cm.collision_settings.self_distance_min = 0.003
        sc = bpy.context.scene; NF = int(f('chem_frames', '70'))
        sc.frame_start, sc.frame_end = 1, NF; cm.point_cache.frame_start, cm.point_cache.frame_end = 1, NF
        for fr in range(1, NF + 1): sc.frame_set(fr)
        me2 = bpy.data.meshes.new_from_object(cloth.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        cloth.modifiers.remove(cm); old = cloth.data; cloth.data = me2; bpy.data.meshes.remove(old)
        for o in colliders:
            for m_ in [m_ for m_ in o.modifiers if m_.type == 'COLLISION']: o.modifiers.remove(m_)
        sc.frame_set(1); bpy.context.view_layer.update()
        cloth.modifiers.new('epaisseur', 'SOLIDIFY').thickness = 0.003
        for pl in cloth.data.polygons: pl.use_smooth = True
        stripe = lib.principled('mariniere', srgb('#e9e4d6'), 0.0, 0.9, **{'Sheen Weight': 0.3})
        Nn, Ll = stripe.node_tree.nodes, stripe.node_tree.links; spb = next(n for n in Nn if n.type == 'BSDF_PRINCIPLED')
        uvn = Nn.new('ShaderNodeUVMap'); uvn.uv_map = 'UVMap'; sp = Nn.new('ShaderNodeSeparateXYZ'); Ll.new(uvn.outputs['UV'], sp.inputs[0])
        md = Nn.new('ShaderNodeMath'); md.operation = 'MODULO'; md.inputs[1].default_value = f('raie', '0.05'); Ll.new(sp.outputs['Y'], md.inputs[0])
        stp = Nn.new('ShaderNodeMath'); stp.operation = 'LESS_THAN'; stp.inputs[1].default_value = f('raie', '0.05') * 0.45; Ll.new(md.outputs[0], stp.inputs[0])
        mxs = Nn.new('ShaderNodeMix'); mxs.data_type = 'RGBA'; ins = {s_.identifier: s_ for s_ in mxs.inputs}
        Ll.new(stp.outputs[0], ins['Factor_Float']); ins['A_Color'].default_value = hexc('#e9e4d6'); ins['B_Color'].default_value = hexc('#1d2a4a')
        Ll.new(next(s_ for s_ in mxs.outputs if s_.identifier == 'Result_Color'), spb.inputs['Base Color'])
        cloth.data.materials.append(stripe)
        lo_c, hi_c = vbox([cloth]); print('CHEMISE z', round(lo_c.z, 3), 'à', round(hi_c.z, 3))
        garni.append(cloth); chemise = [cloth]
if wl_foam:
    ecume_garni = blobs_mesh('ecume_garni', wl_foam, foam, res=0.004); SEA_OBJS.append(ecume_garni)
print('GARNI', [o.name for o in garni])

# ---------- studio et rendu ----------
bg = lib.studio('studio_small_09', f('env', '0.22'), rot=40)
c = Vector((0, 0, 1.1))
studio_lights = [lib.area('key', (-2.4, -4.6, 4.4), c, f('key', '760'), 1.0, (1.0, 0.93, 0.84)),
                 lib.area('rim', (3.4, 3.2, 3.8), c, f('rim', '760'), 1.5, (0.9, 0.95, 1.0)),
                 lib.area('fill', (4.0, -2.6, 1.4), c, f('fill', '180'), 2.5)]
catcher = lib.shadow_catcher(16)
dev = lib.cycles(W, H, SAMPLES, exposure=f('exposure', '0'))
print('DEVICE', dev)
cam = lib.camera(f('lens', '50'))
piece = parts + SEA_OBJS + garni
allc = np.concatenate([world_co(o) for o in piece if o.type == 'MESH' and len(o.data.vertices)])
TOP = float(allc[:, 2].max())
print('HAUT', round(TOP * 1000), 'pour', round(TOPMAX * 1000), 'TROP HAUT' if TOP > TOPMAX + 0.0005 else 'ok', '| EMPRISE',
      [round(float(v) * 1000) for v in np.ptp(allc, 0)], '| sol', round(float(allc[:, 2].min()) * 1000))
if A.get('measure'): raise SystemExit(0)
if CLAY or PREVIEW:
    tag = A.get('tag', 'essai')
    for az, el, nm in ((0, 4, 'face'), (-35, 12, '34'), (35, 10, '34b')):
        lib.frame(cam, piece, az=az, el=el, margin=0.04)
        lib.render(os.path.join(OUT, f'{tag}-{nm}.png'))
    if A.get('zoom'):                                                        # gros plans : la gueule, le pied de la gerbe, le garni
        for nm, tgt, off in (('gueule', Vector(snout) - DF * 0.35, Vector((-0.6, -1.4, 0.2))),
                             ('gerbe', Vector((CX, CY, SEA0 + 0.15)), Vector((-0.4, -1.9, 0.6))),
                             ('garni', Vector((*at_polar(-90, 0.6), SEA0)), Vector((-0.3, -1.6, 0.7)))):
            cam.data.shift_x = cam.data.shift_y = 0; cam.location = tgt + off; lib.look_at(cam, tgt)
            lib.render(os.path.join(OUT, f'{tag}-z-{nm}.png'))
    raise SystemExit(0)

# ---------- le rendu de jour, vu à hauteur d'yeux d'un visiteur ; puis la nuit sous lumière noire ----------
if not A.get('lines-only') and 'nuit_seule' not in A:
    for tag, az, el in (('hero', f('az', '-35'), f('el', '8')), ('face', 0, f('el_face', '3'))):
        lib.frame(cam, piece, az=az, el=el, margin=0.04)
        lib.render(os.path.join(OUT, f'{tag}.png'), white=True)


def glow(m, color, strength, mask=None):
    """Ajoute à une matière l'émission de sa peinture UV : couleur, force, et un masque (socket) qui dit où elle s'allume."""
    N, Lk = m.node_tree.nodes, m.node_tree.links; pb_ = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    pb_.inputs['Emission Color'].default_value = color
    if mask is None: pb_.inputs['Emission Strength'].default_value = strength; return
    k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; Lk.new(mask, k.inputs[0]); k.inputs[1].default_value = strength
    Lk.new(k.outputs[0], pb_.inputs['Emission Strength'])


if 'nuit' in A and not A.get('lines-only'):
    # la salle éteinte, la lumière noire allumée : le blanc fluo de l'écume, des dents et du ventre, le rose de la gueule et
    # le turquoise des crêtes s'allument, le dos gris et le bleu nuit disparaissent
    for o in parts:
        for sl in o.material_slots:
            m = sl.material
            if not m or m.get('nuit') or not m.get('couleur'): continue
            m['nuit'] = True; N, Lk = m.node_tree.nodes, m.node_tree.links
            sep = N.new('ShaderNodeSeparateColor'); Lk.new(N[m['couleur']].outputs['Color'], sep.inputs[0])
            lum = N.new('ShaderNodeMapRange'); lum.inputs['From Min'].default_value = 0.62; lum.inputs['From Max'].default_value = 0.85
            Lk.new(sep.outputs['Green'], lum.inputs['Value'])                         # le blanc du ventre et des dents
            pink = N.new('ShaderNodeMath'); pink.operation = 'SUBTRACT'; Lk.new(sep.outputs['Red'], pink.inputs[0]); Lk.new(sep.outputs['Green'], pink.inputs[1])
            pk = N.new('ShaderNodeMapRange'); pk.inputs['From Min'].default_value = 0.10; pk.inputs['From Max'].default_value = 0.25
            Lk.new(pink.outputs[0], pk.inputs['Value'])                               # le rose de la gueule
            ec = N.new('ShaderNodeMix'); ec.data_type = 'RGBA'; ins = {s_.identifier: s_ for s_ in ec.inputs}
            Lk.new(pk.outputs['Result'], ins['Factor_Float']); ins['A_Color'].default_value = (0.75, 0.85, 1.0, 1); ins['B_Color'].default_value = (1.0, 0.25, 0.55, 1)
            pb_ = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
            Lk.new(next(s_ for s_ in ec.outputs if s_.identifier == 'Result_Color'), pb_.inputs['Emission Color'])
            mx_ = N.new('ShaderNodeMath'); mx_.operation = 'MAXIMUM'; Lk.new(lum.outputs['Result'], mx_.inputs[0]); Lk.new(pk.outputs['Result'], mx_.inputs[1])
            k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; Lk.new(mx_.outputs[0], k.inputs[0]); k.inputs[1].default_value = f('glow_requin', '1.3')
            Lk.new(k.outputs[0], pb_.inputs['Emission Strength'])
    glow(foam, (0.80, 0.90, 1.0, 1), f('glow_ecume', '2.6'))
    mar = bpy.data.materials.get('mariniere')
    if mar:                                                                    # les rayures claires de la marinière, en blanc fluo
        lt = next(n for n in mar.node_tree.nodes if n.type == 'MATH' and n.operation == 'LESS_THAN')
        inv = mar.node_tree.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
        mar.node_tree.links.new(lt.outputs[0], inv.inputs[1])
        glow(mar, (0.80, 0.90, 1.0, 1), f('glow_raies', '1.6'), inv.outputs[0])
    fl_ = mer.node_tree.nodes.new('ShaderNodeAttribute'); fl_.attribute_name = 'flow'
    cm = mer.node_tree.nodes.new('ShaderNodeMapRange'); cm.inputs['From Min'].default_value = 0.0; cm.inputs['From Max'].default_value = 0.35
    cm.inputs['To Min'].default_value = 1.0; cm.inputs['To Max'].default_value = 0.0; mer.node_tree.links.new(fl_.outputs['Fac'], cm.inputs['Value'])
    glow(mer, (0.15, 0.85, 1.0, 1), f('glow_mer', '1.1'), cm.outputs['Result'])
    bg.inputs['Strength'].default_value = f('env_nuit', '0.004')
    for o in studio_lights: o.data.energy *= f('nuit_k', '0.03')
    uv = [lib.area('uv1', (-2.2, -3.4, 3.6), c, f('uv', '38'), 1.2, (0.42, 0.22, 1.0)), lib.area('uv2', (2.6, -2.2, 3.2), c, f('uv', '38') * 0.6, 1.2, (0.42, 0.22, 1.0))]
    sol = lib.box('sol', (-5, -5, -0.02), (5, 5, 0.0), lib.principled('sol', (0.03, 0.03, 0.035), 0.0, 0.8))
    catcher.hide_render = True
    sc_ = bpy.context.scene; sc_.render.film_transparent = False
    lib.frame(cam, piece, az=f('az', '-35'), el=f('el', '8'), margin=0.06)
    lib.render(os.path.join(OUT, 'nuit.png'))
    for o in uv + [sol]: o.hide_render = True
    catcher.hide_render = False

# ---------- les vues au trait : la mer, la gerbe et l'écume au contour seul, allégées ----------
if not A.get('nolines'):
    def box_mm(cc): return [round(v * 1000, 1) for v in (*cc.min(0), *cc.max(0))]
    bc_ = world_co(body)
    marks = lib.marks_mm(requin=[body], mer=[sea], gerbe=[gerbe], tricorne=hat or [sea], sabre=sabre or [sea], chemise=chemise or [sea], gueule=[p_ for p_ in parts if 'teeth' in p_.name],
                         niveau=SEA0, niveau_loin=SEAF, longueur=LEN, haut=TOP, gerbe_h=float(world_co(gerbe)[:, 2].max()))
    marks.update(requin=box_mm(bc_), caudale=box_mm(bc_[(bc_[:, 0] - CX) * math.cos(AX) + (bc_[:, 1] - CY) * math.sin(AX) < -0.6]))
    E.decimated([sea], f('allege_mer', '0.08')); E.decimated([gerbe, ecume] + ([ecume_garni] if wl_foam else []), f('allege_ecume', '0.10'))
    lib.line_views(OUT, piece, views=tuple(A.get('views', 'front,left,top').split(',')), marks=marks,
                   outline_only=[sea, gerbe, ecume] + ([ecume_garni] if wl_foam else []) + hat)
    mf = os.path.join(OUT, 'meta.json')                                            # la boîte de la pièce reprise à ses sommets
    import json
    with open(mf) as fh: meta = json.load(fh)
    meta['bbox_mm'] = [round(v * 1000, 1) for v in (*allc.min(0), *allc.max(0))]
    with open(mf, 'w') as fh: json.dump(meta, fh, indent=1)
print('OK', OUT)
