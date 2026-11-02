# Pièce 11, la pieuvre géante. « Tinkle the Blue Ring Octopus » (joshpurple, Sketchfab, CC BY 4.0) : une pieuvre à
# anneaux bleus entière, manteau, yeux et huit bras de 20 à 24 os, mise à nos cotes et assise sur un gros rocher
# (« Namaqualand Boulder 04 », Poly Haven, CC0) posé dans un banc de sable. Six bras coulent sur la roche jusqu'au sable
# et s'enroulent au bout, deux se lèvent en crosse. La pose se fait os par os : chaque os, depuis le corps, tourne vers le
# bas jusqu'à toucher la roche ou le sable, comme un bras qui retombe sous son poids. Le nom peint sur le manteau du modèle
# est effacé de sa texture. Rien n'est sculpté en code.
# (Le premier modèle retenu, « Tide Pool Kraken », est le scan d'une sculpture de Thomas Studios : une œuvre protégée,
# écartée ; sa scène est archivée dans tools/blender/scenes-retirees/.)
#   blender -b -Y --factory-startup -P tools/blender/scenes/pieuvre.py -- [--out dir] [--size 2000x1500] [--samples 256] [--nolines] [--lines-only] [--measure]
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import lib, lib_epaves as E

A = lib.args()
OUT = os.path.abspath(A.get('out', os.path.join(lib.ROOT, 'out', 'blender', 'pieuvre')))
os.makedirs(OUT, exist_ok=True)
W, H = [int(v) for v in A.get('size', '2000x1500').split('x')]
SAMPLES = int(A.get('samples', '256'))
f = lambda k, d: float(A.get(k, d))
SRC = os.path.join(lib.DL, 'sketchfab', '7e93da2a6a6d45c9aa1b7d342375d5ca', 'model.glb')   # Tinkle the Blue Ring Octopus, joshpurple, CC BY 4.0
Z = Vector((0, 0, 1))
lib.reset()


def desaturate(objs, sat, val=1.0):
    """Roche plus grise : le lichen orange du scan se battrait avec le violet de la pieuvre."""
    for o in objs:
        for s in o.material_slots:
            m = s.material
            if not m or not m.use_nodes or m.get('gris'): continue
            p = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            bc = p and p.inputs['Base Color']
            if not bc or not bc.links: continue
            hs = m.node_tree.nodes.new('ShaderNodeHueSaturation')
            hs.inputs['Saturation'].default_value = sat; hs.inputs['Value'].default_value = val
            m.node_tree.links.new(bc.links[0].from_socket, hs.inputs['Color']); m.node_tree.links.new(hs.outputs['Color'], bc)
            m['gris'] = 1


# ---------- le socle : un banc de sable, le gros rocher, une dalle de roche basse devant ----------
SL, SW, SH = f('sl', '3.50'), f('sw', '3.00'), f('sh', '0.12')
sable = lib.pbr('sable', 'coast_sand_02', 1.2, tint=(0.93, 0.86, 0.74))
bank = E.sand_bank('sable', SL, SW, SH, sable, seed=int(f('seed', '9')), shoulder=0.30, wob=0.06, bumps=0.15)
bpy.context.view_layer.update()


def sz(x, y):
    return E.surface_z([bank], x, y)


RX, RY = f('rx', '0.0'), f('ry', '0.12')
rock = lib.load(lib.ph('namaqualand_boulder_04'), 'rocher').rotz(f('ryaw', '200')).fit('L', f('rl', '1900'))
rock.root.scale.z *= f('rflat', '0.62')                     # un dôme large et bas : les bras y restent couchés au lieu de tomber à pic
bpy.context.view_layer.update()
rl, rh = rock.bbox()
rock.root.location += Vector((RX - (rl.x + rh.x) / 2, RY - (rl.y + rh.y) / 2, sz(RX, RY) - rl.z - f('rsink', '0.12')))
DX, DY = f('dx', '-1.30'), f('dy', '-0.72')
slab = lib.load(lib.ph('namaqualand_boulder_02'), 'dalle').rotz(f('dyaw', '35')).fit('L', f('dl', '850'))
dl_, dh_ = slab.bbox()
slab.root.location += Vector((DX - (dl_.x + dh_.x) / 2, DY - (dl_.y + dh_.y) / 2, sz(DX, DY) - dl_.z - f('dsink', '0.06')))
bpy.context.view_layer.update()
desaturate(rock.meshes + slab.meshes, f('rsat', '0.45'), f('rval', '0.95'))
ground = [bank] + rock.meshes + slab.meshes


def bvh_of(objs):
    dg = bpy.context.evaluated_depsgraph_get(); V, F = [], []
    for o in objs:
        oe = o.evaluated_get(dg); me = oe.to_mesh(); M = oe.matrix_world; b = len(V)
        V += [M @ v.co for v in me.vertices]; F += [[b + i for i in p.vertices] for p in me.polygons]
        oe.to_mesh_clear()
    return BVHTree.FromPolygons(V, F)


GB = bvh_of(ground)


def top(x, y):
    hit = GB.ray_cast(Vector((x, y, 10.0)), Vector((0, 0, -1)))
    return hit[0].z if hit[0] else 0.0


# ---------- la pieuvre : sans ses bulles, en pose de repos, à l'échelle de son plus long bras ----------
oc = lib.load(SRC, 'pieuvre')
for o in list(oc.objs):
    if o.name.startswith(('Icosphere', 'Sphere')):
        oc.objs.remove(o); bpy.data.objects.remove(o)
arm = next(o for o in oc.objs if o.type == 'ARMATURE')
skin = [o for o in oc.objs if o.type == 'MESH']
OC_EMPTIES = [o.name for o in oc.objs if o.type == 'EMPTY'] + [oc.root.name]
arm.animation_data_clear()
for pb in arm.pose.bones: pb.matrix_basis = Matrix()
bpy.context.view_layer.update()
COM = arm.pose.bones['Bone008_COM_07']
HEADB = 'Bone002_Head_00'


def chain(name):
    pb = arm.pose.bones[name]; out = [pb]
    while pb.children: pb = pb.children[0]; out.append(pb)
    return out


ARMS = [c.name for c in COM.children if c.name != HEADB]
MW = lambda: arm.matrix_world
wpt = lambda v: MW() @ v
# Les os de ce rig (export 3ds Max) sont couchés en travers du bras, têtes non reliées : la direction d'un segment de
# bras est celle d'une tête à la suivante. Chaque os garde, dans son propre repère, le vecteur vers la tête suivante
# (le dernier, 0,7 fois le segment d'avant) : viser un os, c'est tourner ce vecteur.
SEG = {}
for a in ARMS + [HEADB]:
    c = chain(a)
    for i, pb in enumerate(c):
        v = (c[i + 1].head - pb.head) if i + 1 < len(c) else (pb.head - c[i - 1].head) * 0.7
        SEG[pb.name] = pb.matrix.to_3x3().inverted() @ v
segw = lambda pb: MW().to_3x3() @ (pb.matrix.to_3x3() @ SEG[pb.name])
length = lambda c: sum(segw(b).length for b in c)
k0 = f('arm', '2.30') / max(length(chain(a)) for a in ARMS)
oc.scale(k0)
oc.rotz(f('oyaw', '0'))

# os dominant de chaque sommet : rayon des bras os par os, puis repères du plan (manteau, bras levés)
BONES = [b.name for b in arm.data.bones]
dom = {}
for o in skin:
    gi = {g.index: g.name for g in o.vertex_groups}
    d = np.full(len(o.data.vertices), -1, dtype=np.int32)
    for v in o.data.vertices:
        if v.groups:
            g = max(v.groups, key=lambda g: g.weight)
            if g.group in gi and gi[g.group] in arm.data.bones: d[v.index] = BONES.index(gi[g.group])
    dom[o.name] = d


def rest_world(o):
    a = np.empty(len(o.data.vertices) * 3, dtype=np.float32); o.data.vertices.foreach_get('co', a)
    M = np.array(o.matrix_world); a = a.reshape(-1, 3).astype(np.float64)
    return a @ M[:3, :3].T + M[:3, 3]


bpy.context.view_layer.update()
REST = {o.name: rest_world(o) for o in skin}
radius = {}
for a in ARMS:
    for b in chain(a):
        bi = BONES.index(b.name); h0 = np.array(wpt(b.head)); ax = np.array(segw(b))
        ds = []
        for o in skin:
            P = REST[o.name][dom[o.name] == bi]
            if len(P):
                s = np.clip((P - h0) @ ax / (ax @ ax), 0, 1)
                ds.append(np.linalg.norm(P - (h0 + s[:, None] * ax), axis=1))
        radius[b.name] = float(np.percentile(np.concatenate(ds), 70)) if ds else 0.01
print('RAYONS base', {a: round(radius[a] * 1000) for a in ARMS})

# le corps sur le dôme du rocher : le centre des racines des bras à un rayon de bras au-dessus de la roche
c0 = wpt(COM.head)
root_r = max(radius[a] for a in ARMS)
ring = [wpt(arm.pose.bones[a].head) for a in ARMS]
low = min(p.z for p in ring)
BX, BY = f('bx', '0.0'), f('by', '0.06')
oc.root.location += Vector((BX - c0.x, BY - c0.y, 0))
bpy.context.view_layer.update()
zt = max(top(BX + dx, BY + dy) for dx in (-0.12, 0, 0.12) for dy in (-0.12, 0, 0.12))
oc.root.location.z += zt + root_r * f('seat', '0.20') - low
bpy.context.view_layer.update()
print('CORPS dessus du rocher', round(zt * 1000), 'racines des bras', round(min(wpt(arm.pose.bones[a].head).z for a in ARMS) * 1000))

# ---------- la pose, os par os ----------
for o in skin:
    for md in o.modifiers:
        if md.type == 'ARMATURE': md.show_viewport = False      # la pose s'évalue sans déformer 700 000 faces à chaque os


def aim(pb, d):
    inv = MW().to_3x3().inverted()
    a = (pb.matrix.to_3x3() @ SEG[pb.name]).normalized(); b = (inv @ d).normalized()
    m = pb.matrix.copy(); h = m.to_translation()
    pb.matrix = Matrix.Translation(h) @ a.rotation_difference(b).to_matrix().to_4x4() @ Matrix.Translation(-h) @ m
    bpy.context.view_layer.update()


def rot(v, axis, deg):
    return Matrix.Rotation(math.radians(deg), 3, axis.normalized()) @ v


def drape(c, out_dir, meander, phase, ncurl, curl, tilt, lift=None, bend=22):
    """Pose une chaîne de bras : chaque os part de la queue du précédent ; drapé, il descend jusqu'à toucher la roche
    ou le sable, sans plier de plus de bend degrés par os (un bras a de la tenue : passé le bord du rocher, il s'arrondit
    vers le sable au lieu de tomber à pic) ; levé (lift : angles d'élévation par os), il suit le profil donné ; le bout
    s'enroule (curl degrés par os autour d'un axe fixe, horizontal et perpendiculaire au bras, incliné de tilt pour que la
    crosse parte un peu de côté)."""
    n = len(c); prev = None; cax = None; pe = 20
    for k, pb in enumerate(c):
        h = wpt(pb.head); L = segw(pb).length; r = radius[pb.name]
        hd = rot(out_dir, Z, meander * math.sin(2 * math.pi * k / n * 1.3 + phase))
        hd.z = 0; hd.normalize()
        if k >= n - ncurl and prev is not None:
            if cax is None:                                    # l'axe se fixe au premier os de la crosse : elle tourne toujours dans le même sens
                flat = Vector((prev.x, prev.y, 0))
                cax = rot((flat if flat.length > 1e-4 else hd).normalized().cross(Z), prev, tilt).normalized()
            d = rot(prev, cax, curl)
        elif lift is not None and lift[k] is not None:
            e = math.radians(lift[k]); d = hd * math.cos(e) + Z * math.sin(e)
        else:
            d = None
            e0, e1 = (30, -70) if k == 0 else (int(min(30, pe + 12)), int(max(-89, pe - bend)))
            for e in range(e0, e1 - 1, -1):                    # du haut vers le bas, jusqu'au contact ou jusqu'au pli permis
                cand = hd * math.cos(math.radians(e)) + Z * math.sin(math.radians(e))
                t = h + cand * L
                if t.z <= top(t.x, t.y) + r * 0.92: d = cand; break
            if d is None: d = hd * math.cos(math.radians(e1)) + Z * math.sin(math.radians(e1))
        t = h + d * L
        for _ in range(12):                                    # rien ne rentre dans la roche ni dans le sable
            if t.z >= top(t.x, t.y) + r * 0.85: break
            d = (d + Z * 0.25).normalized(); t = h + d * L
        aim(pb, d); prev = d.normalized()
        pe = math.degrees(math.asin(max(-1.0, min(1.0, prev.z))))


def raised(n, start, up, back, curl_from):
    """Profil d'élévation d'un bras levé : posé sur la roche jusqu'à start, se dresse jusqu'à up, penche en arrière jusqu'à back."""
    out = []
    for k in range(n):
        if k < start: out.append(None); continue
        s = min(1.0, (k - start) / max(1, curl_from - start))
        out.append(up * math.sin(s * math.pi / 2) + (back - up) * max(0.0, s - 0.6) / 0.4 * (s > 0.6))
    return out


ctr = wpt(COM.head)
LIFT = {a for a in A.get('lift', 'Bone057_055,Bone168_0163').split(',') if a}
spec = []
for i, a in enumerate(sorted(ARMS)):
    c = chain(a)
    tip0 = wpt(c[-1].head) + segw(c[-1]); out_dir = Vector((tip0.x - ctr.x, tip0.y - ctr.y, 0)).normalized()
    if a in LIFT:
        prof = raised(len(c), 3, f('up', '58'), f('back', '100'), len(c) - 6)
        drape(c, out_dir, 6, i * 1.7, 6, f('lcurl', '46'), 25 if i % 2 else -25, lift=prof)
    else:
        drape(c, out_dir, f('meander', '14'), i * 1.9, int(f('ncurl', '7')), f('curl', '44'), (-35, 20, 50, -55, 30, -20, 45, -40)[i % 8], bend=f('bend', '22'))
    spec.append(a)
for o in skin:
    for md in o.modifiers:
        if md.type == 'ARMATURE': md.show_viewport = True
bpy.context.view_layer.update()
print('BRAS bouts', {a: [round(v * 1000) for v in wpt(chain(a)[-1].head) + segw(chain(a)[-1])] for a in ARMS})
ARM_MAX = max(length(chain(a)) for a in ARMS)
ARM_MIN = min(length(chain(a)) for a in ARMS)
MANTLE_IDS = [BONES.index(b.name) for b in chain(HEADB)] + [BONES.index(COM.name)]
LIFT_IDS = [BONES.index(b.name) for a in LIFT for b in chain(a)]

# ---------- la peau : la pose figée, les morceaux recousus ----------
dg = bpy.context.evaluated_depsgraph_get()
parts, OV, DOM = [], [], []
for o in skin:
    oe = o.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(oe, depsgraph=dg)
    me.transform(oe.matrix_world)
    a_ = np.empty(len(me.vertices) * 3, dtype=np.float32); me.vertices.foreach_get('co', a_)
    OV.append(a_.reshape(-1, 3).astype(np.float64)); DOM.append(dom[o.name])
    parts.append(lib.link(bpy.data.objects.new(o.name + '_fige', me)))
OV, DOM = np.concatenate(OV), np.concatenate(DOM)
print('PEAU sommets', len(OV), 'groupes', len(DOM))


def part_box(ids):
    P = OV[np.isin(DOM, ids)]; return [round(v * 1000, 1) for v in (*P.min(0), *P.max(0))]


MANTLE_BOX, LIFT_BOX = part_box(MANTLE_IDS), part_box(LIFT_IDS)
for o in skin + [arm]: bpy.data.objects.remove(o)
octo = E.merge(E.weld(parts, 'pieuvre_peau'), f('weld', '0.0002'))     # les six morceaux du glTF (65 535 sommets chacun) recousus
for n in OC_EMPTIES:
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
bpy.context.view_layer.update()


# ---------- la matière : la texture du modèle sans le nom peint, anneaux turquoise à peine lumineux ----------
def erase_name(img, a=(601.0, 893.0), b=(640.0, 946.0), half=15.0):
    """Efface le nom écrit en blanc cerné de noir sur le manteau : les pixels du trait, dans une bande le long du mot,
    sont refaits par diffusion depuis la peau autour."""
    w_, h_ = img.size
    px = np.empty(w_ * h_ * 4, dtype=np.float32); img.pixels.foreach_get(px); px = px.reshape(h_, w_, 4)
    yy, xx = np.mgrid[0:h_, 0:w_]; yd = h_ - 1 - yy                       # pixels Blender : la première rangée est en bas
    a_, b_ = np.array(a), np.array(b); ab = b_ - a_
    t = np.clip(((xx - a_[0]) * ab[0] + (yd - a_[1]) * ab[1]) / (ab @ ab), 0, 1)
    band = np.hypot(xx - (a_[0] + t * ab[0]), yd - (a_[1] + t * ab[1])) < half
    rgb = px[..., :3]; lum = rgb.mean(-1); sat = rgb.max(-1) - rgb.min(-1)
    hole = band & (((lum > 0.60) & (sat < 0.30)) | (lum < 0.24))
    for _ in range(2):                                                      # le trait, un peu élargi
        hole = hole | (np.roll(hole, 1, 0) | np.roll(hole, -1, 0) | np.roll(hole, 1, 1) | np.roll(hole, -1, 1)) & band
    out = rgb.copy(); out[hole] = np.nan
    for _ in range(400):
        nb = np.stack([np.roll(out, s, ax) for s in (1, -1) for ax in (0, 1)])
        m = np.nanmean(nb, axis=0)
        fill = hole & np.isnan(out[..., 0]) & ~np.isnan(m[..., 0])
        out[fill] = m[fill]
        if not np.isnan(out[hole]).any(): break
    for _ in range(3):                                                      # lissage du raccord, sur le trou seulement
        nb = np.mean(np.stack([np.roll(out, s, ax) for s in (1, -1) for ax in (0, 1)] + [out]), axis=0)
        out[hole] = nb[hole]
    px[..., :3] = np.nan_to_num(out)
    img.pixels.foreach_set(px.ravel()); img.update()
    return int(hole.sum())


mat = octo.data.materials[0]
nt = mat.node_tree
pr = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
for n in nt.nodes:
    if n.type == 'TEX_IMAGE': print('TEXTURE', n.image.name, [(l.to_node.type, l.to_socket.name) for l in n.outputs['Color'].links])
base_img = next(n.image for n in nt.nodes if n.type == 'TEX_IMAGE' and any(l.to_node.type == 'MIX' for l in n.outputs['Color'].links))
print('NOM EFFACÉ pixels', erase_name(base_img))
if A.get('dumptex'): base_img.filepath_raw = os.path.join(OUT, 'texture-sans-nom.png'); base_img.file_format = 'PNG'; base_img.save()
bc = pr.inputs['Base Color']
if bc.links:                                                            # un violet plus franc que le lavande du modèle
    hs = nt.nodes.new('ShaderNodeHueSaturation')
    hs.inputs['Saturation'].default_value = f('psat', '1.25'); hs.inputs['Value'].default_value = f('pval', '0.82')
    nt.links.new(bc.links[0].from_socket, hs.inputs['Color']); nt.links.new(hs.outputs['Color'], bc)
pr.inputs['Emission Strength'].default_value = f('glow', '0.35')
pr.inputs['Roughness'].default_value = f('rough', '0.38')
for p in octo.data.polygons: p.use_smooth = True

# ---------- mesure ----------
piece = ground + [octo]
lo, hi = lib.bbox(piece)
print('EMPRISE', [round(v * 1000) for v in (hi - lo)], [round(v * 1000) for v in (*lo, *hi)])
olo, ohi = lib.bbox([octo]); print('PIEUVRE', [round(v * 1000) for v in (ohi - olo)], 'bras', round(ARM_MIN * 1000), 'à', round(ARM_MAX * 1000))
print('MANTEAU', MANTLE_BOX, 'BRAS LEVÉS', LIFT_BOX)
if A.get('measure'): sys.exit(0)

# ---------- studio et rendu ----------
lib.studio('studio_small_09', f('env', '0.22'), rot=40)
c = Vector((0, 0, 1.0))
lib.area('key', (2.6, -5.0, 4.4), c, 1800, 1.2, (1.0, 0.93, 0.84))
lib.area('rim', (-3.8, 4.0, 3.6), c, 1200, 1.8, (0.88, 0.94, 1.0))
lib.area('fill', (-5.0, -3.0, 1.4), c, 260, 3.5)
lib.shadow_catcher(40)
dev = lib.cycles(W, H, SAMPLES, exposure=f('exposure', '0'))
print('DEVICE', dev)
cam = lib.camera(f('lens', '55'))
E.frame_tight(cam, piece, az=f('az', '-30'), el=f('el', '16'), margin=0.04)
if not A.get('lines-only'):
    lib.render(os.path.join(OUT, 'hero.png'), white=True)
    if A.get('close'):
        E.frame_tight(cam, [octo], az=f('caz', '-20'), el=f('cel', '22'), margin=0.08)
        lib.render(os.path.join(OUT, 'gros-plan.png'), white=True)

# ---------- les vues au trait : la pieuvre allégée, rochers au contour seul ----------
if not A.get('nolines'):
    E.decimated([octo], f('dec', '0.30'))
    for o in rock.meshes + slab.meshes:
        E.merge(o, 0.0004 / max(o.matrix_world.to_scale()))
    E.decimated(rock.meshes + slab.meshes, 0.25)
    marks = lib.marks_mm(pieuvre=octo, rocher=rock.meshes, dalle=slab.meshes, sable=bank, bras_long=ARM_MAX, bras_court=ARM_MIN, bras_d=2 * root_r)
    marks['manteau'] = MANTLE_BOX; marks['bras_leves'] = LIFT_BOX
    lib.line_views(OUT, piece, views=tuple(A.get('views', 'front,left,top').split(',')), marks=marks, outline_only=rock.meshes + slab.meshes)
print('OK', OUT)
