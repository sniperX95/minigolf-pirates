# Pièce 09, le capitaine squelette (v2, 2026-10-27). Le squelette est « Skeleton » de Diego Luján García (diegoluga,
# Sketchfab, CC BY) : un squelette d'anatomie complet, chaque os à part. Il n'a pas de rig : le code le pose os par os,
# chaque os tourné autour de son articulation (bassin et tronc d'un bloc, cuisses, jambes, pieds, bras, avant-bras,
# mains, chaque phalange, la tête, la mâchoire). Le capitaine est assis sur une caisse de bord, le coude droit sur un
# tonnelet, la main droite autour d'une bouteille de rhum ; la main gauche à plat sur la caisse à côté de sa hanche, la
# lanterne juste après ; il tourne la tête vers elle et rit. Le code l'habille (veste ouverte sur les côtes, culotte
# déchirée au genou, ceinture à boucle), le coiffe du tricorne d'Aartee (Sketchfab, CC BY) bordé d'un galon, et pose à
# ses pieds un coffre ouvert plein d'or (Poly Haven, CC0). La v1 (le capitaine de jeu de ShadowCoffee, rigué) a été
# refusée par Movsar le 2026-10-27 : « super buggée, mal faite, moche, j'aime pas la DA » ; elle est dans
# scenes-retirees/. Le même jour, sur la v2 : la caisse raccourcie (« trop d'espace vide sur son banc »), le pistolet de
# la ceinture et le sabre couché sur l'or retirés.
#   blender -b -Y --factory-startup -P tools/blender/scenes/squelette.py -- [--out dir] [--size 2000x1500] [--samples 256]
#       [--nolines] [--lines-only] [--preview] [--close] [--nude] [--az 18] [--el 8]
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, noise
import lib, lib_epaves as E, treasure as T

A = lib.args()
f = lambda k, d: float(A.get(k, d))
OUT = os.path.abspath(A.get('out', os.path.join(lib.ROOT, 'out', 'blender', 'squelette')))
os.makedirs(OUT, exist_ok=True)
PREVIEW = bool(A.get('preview'))
W, H = [int(v) for v in A.get('size', '1100x825' if PREVIEW else '2000x1500').split('x')]
SAMPLES = int(A.get('samples', '32' if PREVIEW else '256'))
SF = lambda uid: os.path.join(lib.DL, 'sketchfab', uid, 'model.glb')
SKELETON = SF('4de7b96a351a4a35b1b6e5415277ff07')     # « Skeleton », Diego Luján García (diegoluga), CC BY 4.0
HAT = SF('ac0ecde570ba49c9adecd0b6820a84c0')          # « Tricorn hat lowpoly », Aartee, CC BY 4.0
COINS = [(os.path.join(lib.DL, 'commons', 'coins', 'Spain_1687_8_Escudo.jpg'), 38.0),
         (os.path.join(lib.DL, 'commons', 'coins', 'Portugal_1729_8_Escudos.jpg'), 35.0)]
STAND = 1.75                                          # le squelette debout, du talon au crâne : un homme de 1,78 m
DECK_T = 0.06
NUDE = bool(A.get('nude'))
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
rnd = random.Random(9)
lib.reset()


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def rot(p, axis, deg):
    return Matrix.Translation(p) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-p)


def frame3(e1, e2):
    e1 = e1.normalized(); e2 = (e2 - e1 * e2.dot(e1)).normalized()
    return Matrix((e1, e2, e1.cross(e2))).transposed()


def align(p0, d0, h0, p1, d1, h1):
    """Transformation rigide qui amène un os de son repos (articulation p0, direction d0, charnière h0) à sa pose."""
    R = frame3(d1, h1) @ frame3(d0, h0).transposed()
    return Matrix.Translation(p1) @ R.to_4x4() @ Matrix.Translation(-p0)


def ik(S, Wt, L1, L2, pole):
    """Coude (ou genou) d'une chaîne de deux os de S vers Wt, plié du côté de pole."""
    d = Wt - S; D = min(d.length, (L1 + L2) * 0.995); u = d.normalized()
    a = (L1 * L1 - L2 * L2 + D * D) / (2 * D); h = math.sqrt(max(L1 * L1 - a * a, 0.0))
    v = (pole - u * pole.dot(u)).normalized()
    return S + u * a + v * h


def centroid(P): return sum(P, Vector()) / len(P)


def circumcenter(a, b, c):
    """Centre et rayon du cercle passant par trois points."""
    ab, ac = b - a, c - a; n = ab.cross(ac)
    o = a + (n.cross(ab) * ac.length_squared + ac.cross(n) * ab.length_squared) / (2 * n.length_squared)
    return o, (o - a).length


# ---------- le squelette, os par os ----------
sk = lib.load(SKELETON, 'squelette')
lo, hi = sk.bbox(); sk.scale(STAND / (hi.z - lo.z)); sk.ground()
bpy.context.view_layer.update()
REGION = {'Object_13': 'cuisse', 'Object_7': 'jambe', 'Object_21': 'jambe', 'Object_20': 'jambe', 'Object_8': 'pied',
          'Object_9': 'bras', 'Object_10': 'avbras', 'Object_18': 'avbras', 'Object_17': 'main',
          'Object_11': 'crane', 'Object_3': 'crane', 'Object_15': 'crane'}


def components(o):
    """Les morceaux séparés d'un maillage : (indices des sommets, positions monde)."""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); M = o.matrix_world
    seen, out = set(), []
    for v in bm.verts:
        if v.index in seen: continue
        st, comp = [v], []
        while st:
            x = st.pop()
            if x.index in seen: continue
            seen.add(x.index); comp.append(x.index)
            st += [e.other_vert(x) for e in x.link_edges if e.other_vert(x).index not in seen]
        out.append((comp, [M @ bm.verts[i].co for i in comp]))
    bm.free()
    return out


def extract(src, keep, name):
    """Un objet fait des seuls sommets keep de src, à la même place."""
    me = src.data.copy(); me.name = name
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); ks = set(keep)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in ks], context='VERTS')
    bm.to_mesh(me); bm.free()
    o = lib.link(bpy.data.objects.new(name, me)); o.matrix_world = src.matrix_world.copy()
    return o


groups, pts, src_pts = {}, {}, {}


def add(key, src, comp, P):
    groups.setdefault(key, {}).setdefault(src.name, (src, []))[1].extend(comp)
    pts.setdefault(key, []).extend(P)


for o in list(sk.meshes):
    region = REGION.get(o.name.split('.')[0], 'tronc')
    comps = components(o); src_pts[o.name] = [p for _, P in comps for p in P]
    if o.name.startswith('Object_11'):
        # la mâchoire et ses dents tournent à part : les dents du bas sont la moitié basse des dents
        big = sorted(comps, key=lambda c: -len(c[0]))
        cranium, mandible = big[0], big[1]
        teeth = [c for c in big[2:] if len(c[0]) >= 20]
        zt = sorted(centroid(P).z for _, P in teeth)
        zmid = (zt[len(zt) // 2 - 1] + zt[len(zt) // 2]) / 2
        cc, cm = centroid(cranium[1]), centroid(mandible[1])
        for comp, P in comps:
            c = centroid(P)
            if comp is mandible[0]: jaw = True
            elif comp is cranium[0]: jaw = False
            elif len(comp) >= 20: jaw = c.z < zmid
            else: jaw = (c - cm).length < (c - cc).length
            add('machoire' if jaw else 'crane', o, comp, P)
        continue
    for k, (comp, P) in enumerate(comps):
        c = centroid(P); s = 'G' if c.x > 0 else 'D'
        if region == 'main':
            j = k if len(comp) >= 20 else min((i for i in range(len(comps)) if len(comps[i][0]) >= 20),
                                              key=lambda i: (centroid(comps[i][1]) - c).length)
            key = f'main_{s}_{j}'
        else:
            key = region if region in ('tronc', 'crane') else f'{region}_{s}'
        add(key, o, comp, P)

bones = {key: [extract(src, comp, f'{key}_{src.name}') for src, comp in per_src.values()] for key, per_src in groups.items()}
for o in list(sk.objs): bpy.data.objects.remove(o)
bpy.data.objects.remove(sk.root)


# ---------- les articulations, au repos (debout, de face, -Y devant, +X sa gauche) ----------
def sphere_fit(P):
    M_ = np.array([[2 * p.x, 2 * p.y, 2 * p.z, 1.0] for p in P]); b = np.array([p.dot(p) for p in P])
    return Vector(np.linalg.lstsq(M_, b, rcond=None)[0][:3])


def head_of(P, depth=0.035, width=0.035):
    """Centre de la tête sphérique d'un os long (fémur, humérus) : le haut de l'os, côté du corps."""
    zt = max(p.z for p in P); Q = [p for p in P if p.z > zt - depth]
    xi = min(abs(p.x) for p in Q)
    return sphere_fit([p for p in Q if abs(p.x) < xi + width])


def end_of(P, top, band, up):
    """Une articulation au bout d'un os : le centre des sommets du bout, relevé de up."""
    z0 = max(p.z for p in P) if top else min(p.z for p in P)
    c = centroid([p for p in P if abs(p.z - z0) < band])
    return Vector((c.x, c.y, z0 + up))


J = {}
for s in 'GD':
    J['hanche', s] = head_of(pts['cuisse_' + s])
    J['genou', s] = end_of(pts['cuisse_' + s], False, 0.035, 0.022)
    J['cheville', s] = end_of(pts['jambe_' + s], False, 0.02, 0.016)
    J['epaule', s] = head_of(pts['bras_' + s], 0.035, 0.03)
    J['coude', s] = end_of(pts['bras_' + s], False, 0.025, 0.012)
    J['poignet', s] = end_of(pts['avbras_' + s], False, 0.012, 0.004)
J['tete'] = end_of(src_pts[next(n for n in src_pts if n.startswith('Object_5'))], True, 0.012, -0.006)
jp = pts['machoire']; zj = max(p.z for p in jp); Q = [p for p in jp if p.z > zj - 0.014]
yq = sorted(p.y for p in Q)[len(Q) // 2]
J['atm'] = centroid([p for p in Q if p.y >= yq]) - Vector((0, 0, 0.004))     # les condyles de la mâchoire

# ---------- la pose ----------
HC = (J['hanche', 'G'] + J['hanche', 'D']) / 2
MT0 = rot(HC, Z, f('twist', '5')) @ rot(HC, Y, -f('tilt', '3')) @ rot(HC, X, -f('lean', '6'))
pose = {}


def legs(MT):
    out = {}
    for s, k in (('G', 1), ('D', -1)):
        H0, K0, A0 = J['hanche', s], J['genou', s], J['cheville', s]
        H1 = MT @ H0
        ab, pi = math.radians(f('abd', '10')), math.radians(f('pitch', '4'))
        dth = Vector((k * math.sin(ab), -math.cos(ab) * math.cos(pi), -math.sin(pi))).normalized()
        fw, ou = math.radians(f('shin', '10' if s == 'G' else '16')), math.radians(f('shin_out', '4'))
        dsh = Vector((k * math.sin(ou), -math.sin(fw), -math.cos(fw))).normalized()
        K1 = H1 + dth * (K0 - H0).length; A1 = K1 + dsh * (A0 - K0).length
        n = dth.cross(dsh).normalized()
        out['cuisse_' + s] = align(H0, K0 - H0, X, H1, dth, n)
        out['jambe_' + s] = align(K0, A0 - K0, X, K1, dsh, n)
        out['pied_' + s] = Matrix.Translation(A1) @ Matrix.Rotation(math.radians(k * f('toe', '12')), 4, 'Z') @ Matrix.Translation(-A0)
        out['K', s], out['A', s], out['H', s], out['dth', s], out['dsh', s] = K1, A1, H1, dth, dsh
    return out


L0 = legs(MT0)
G = Matrix.Translation((0, 0, DECK_T - min(L0['A', s].z - J['cheville', s].z for s in 'GD')))   # plantes à plat sur le pont
MT = G @ MT0
MTi, RT = MT.inverted(), MT.to_3x3()
LG = legs(MT)
pose.update({k: v for k, v in LG.items() if isinstance(k, str)})
pose['tronc'] = MT
KG, KD, AG, AD = LG['K', 'G'], LG['K', 'D'], LG['A', 'G'], LG['A', 'D']

# l'assise : les ischions, au point bas du bassin posé ; la caisse s'arrête là
pel_posed = [MT @ p for p in src_pts[next(n for n in src_pts if n.startswith('Object_12'))][::3]]
SEAT = min(p.z for p in pel_posed)
PXMIN, PXMAX = min(p.x for p in pel_posed), max(p.x for p in pel_posed)
HCY = (MT @ HC).y
# la main gauche à plat sur la caisse, à côté de sa hanche
PAT = Vector((PXMAX + f('pat_dx', '0.09'), HCY + f('pat_dy', '-0.06'), SEAT))


def hand_frame(s, fdir, palm):
    """Rotation de la main au repos (doigts vers le bas, paume vers le corps) vers doigts fdir, paume palm."""
    f0 = (centroid([p for k in pts if k.startswith(f'main_{s}_') for p in pts[k]]) - J['poignet', s]).normalized()
    p0 = Vector((-1, 0, 0)) if s == 'G' else Vector((1, 0, 0))
    return f0, p0, frame3(fdir, palm) @ frame3(f0, p0).transposed()


chains = {}
for s, k in (('G', 1), ('D', -1)):
    S0, E0, W0 = J['epaule', s], J['coude', s], J['poignet', s]
    S1 = MT @ S0; Lu, Lf = (E0 - S0).length, (W0 - E0).length
    if s == 'D':
        # le coude sur le tonnelet, l'avant-bras vers l'avant, la main droite autour de la bouteille
        au, bk = math.radians(f('r_abd', '34')), math.radians(f('r_back', '2'))
        dup = Vector((-math.sin(au), math.sin(bk), -math.cos(au))).normalized()
        fi, fu = math.radians(f('r_in', '-12')), math.radians(f('r_up', '12'))
        dfo = Vector((math.sin(fi), -math.cos(fi) * math.cos(fu), math.sin(fu))).normalized()
        E1 = S1 + dup * Lu; W1 = E1 + dfo * Lf
        fdir, palm = dfo, Vector((1, 0, 0))
    else:
        # la main à plat sur la caisse, doigts vers l'avant et un peu en dehors
        fdir = Vector((f('pat_out', '0.30'), -1, -0.06)).normalized(); palm = Vector((0, 0, -1))
        Wt = PAT - fdir * 0.050 - frame3(fdir, palm).col[1] * f('pat_up', '0.020')
        E1 = ik(S1, Wt, Lu, Lf, Vector((0.6, 0.6, -0.2)))
        dup = (E1 - S1).normalized(); W1 = E1 + (Wt - E1).normalized() * Lf; dfo = (W1 - E1).normalized()
    n = dup.cross(dfo).normalized()
    pose['bras_' + s] = align(S0, E0 - S0, -X, S1, dup, n)
    pose['avbras_' + s] = align(E0, W0 - E0, -X, E1, dfo, n)
    f0, p0, R = hand_frame(s, fdir, palm)
    MHAND = Matrix.Translation(W1) @ R.to_4x4() @ Matrix.Translation(-W0)
    J['S1', s], J['E1', s], J['W1', s], J['MHAND', s], J['palm', s] = S1, E1, W1, MHAND, frame3(fdir, palm).col[1]
    # les doigts : chaque phalange part du bout de l'os d'avant ; elles se plient autour de l'axe paume x doigts
    keys = [kk for kk in pts if kk.startswith(f'main_{s}_')]
    ends = {}
    for kk in keys:
        P = pts[kk]; z0_, z1_ = min(p.z for p in P), max(p.z for p in P); d_ = (z1_ - z0_) * 0.2
        ends[kk] = (centroid(P), centroid([p for p in P if p.z > z1_ - d_]), centroid([p for p in P if p.z < z0_ + d_]))
    ztop = max(e[0].z for e in ends.values())
    carp = {kk for kk in keys if ends[kk][0].z > ztop - 0.025}
    parent = {}
    for kk in keys:
        if kk in carp: continue
        cands = [j for j in keys if j != kk and ends[j][0].z > ends[kk][0].z]
        j = min(cands, key=lambda j: (ends[kk][1] - ends[j][2]).length)
        parent[kk] = None if j in carp else j
    kids = {}
    for kk, j in parent.items(): kids.setdefault(j, []).append(kk)
    axis = f0.cross(p0).normalized()
    grip = [float(v) for v in A.get('grip_' + s, '32,40,25' if s == 'D' else '14,22,12').split(',')]
    thumb = (16, 24) if s == 'D' else (6, 8)
    for kk in keys: pose[kk] = MHAND
    chains[s] = []
    for m in kids.get(None, []):
        ch = [m]
        while kids.get(ch[-1]): ch.append(kids[ch[-1]][0])
        acc = Matrix.Identity(4)
        for b, a in zip(ch[1:], thumb if len(ch) == 3 else grip):
            acc = acc @ rot(ends[b][1], axis, a)
            pose[b] = MHAND @ acc
        chains[s].append((ch, ends))

# la tête tournée vers la place libre, un peu penchée ; la mâchoire ouverte : il rit
MH = rot(J['tete'], Z, f('yaw', '22')) @ rot(J['tete'], X, -f('chin', '3')) @ rot(J['tete'], Y, f('roll', '7'))
pose['crane'] = MT @ MH
pose['machoire'] = MT @ MH @ rot(J['atm'], X, f('jaw', '17'))

for key, objs in bones.items():
    for o in objs: o.matrix_world = pose[key] @ o.matrix_world
bpy.context.view_layer.update()
skeleton = [o for objs in bones.values() for o in objs]
POSED = lambda key, p: pose[key] @ p


# ---------- matières ----------
def ramp(n, a, b, ca, cb):
    n.color_ramp.elements[0].position = a; n.color_ramp.elements[1].position = b
    n.color_ramp.elements[0].color = (*ca, 1); n.color_ramp.elements[1].color = (*cb, 1)


def bone_material():
    """L'os vieilli : ivoire, crasse dans les creux (occlusion), taches, pores."""
    m = bpy.data.materials.new('os'); m.use_nodes = True
    nt = m.node_tree; N, Lk = nt.nodes, nt.links
    p = N.get('Principled BSDF'); geo = N.new('ShaderNodeNewGeometry')
    ao = N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.03; ao.samples = 8
    aor = N.new('ShaderNodeValToRGB'); ramp(aor, 0.30, 0.95, (0, 0, 0), (1, 1, 1)); Lk.new(ao.outputs['AO'], aor.inputs['Fac'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9.0; nz.inputs['Detail'].default_value = 8.0
    Lk.new(geo.outputs['Position'], nz.inputs['Vector'])
    nzr = N.new('ShaderNodeValToRGB'); ramp(nzr, 0.40, 0.72, srgb('#9c8460'), srgb('#e0d6bf')); Lk.new(nz.outputs['Fac'], nzr.inputs['Fac'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    lib.sock(mx.inputs, 'A', 'RGBA').default_value = (*srgb('#3f3020'), 1)
    Lk.new(aor.outputs['Color'], mx.inputs['Factor']); Lk.new(nzr.outputs['Color'], lib.sock(mx.inputs, 'B', 'RGBA'))
    Lk.new(lib.sock(mx.outputs, 'Result', 'RGBA'), p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.6
    pn = N.new('ShaderNodeTexNoise'); pn.inputs['Scale'].default_value = 420.0; Lk.new(geo.outputs['Position'], pn.inputs['Vector'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.18; bp.inputs['Distance'].default_value = 0.0004
    Lk.new(pn.outputs['Fac'], bp.inputs['Height']); Lk.new(bp.outputs['Normal'], p.inputs['Normal'])
    return m


def fabric(name, hexc, rough=0.9, sheen=0.5, wear=0.35):
    """Drap de laine ou toile : grain fin en relief, usure en taches plus claires et plus sombres."""
    m = lib.principled(name, srgb(hexc), 0.0, rough, **{'Sheen Weight': sheen})
    nt = m.node_tree; N, Lk = nt.nodes, nt.links; p = N.get('Principled BSDF'); geo = N.new('ShaderNodeNewGeometry')
    wv = N.new('ShaderNodeTexNoise'); wv.inputs['Scale'].default_value = 900.0; Lk.new(geo.outputs['Position'], wv.inputs['Vector'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.3; bp.inputs['Distance'].default_value = 0.0005
    Lk.new(wv.outputs['Fac'], bp.inputs['Height']); Lk.new(bp.outputs['Normal'], p.inputs['Normal'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 6.0; nz.inputs['Detail'].default_value = 6.0
    Lk.new(geo.outputs['Position'], nz.inputs['Vector'])
    c0 = srgb(hexc); r = N.new('ShaderNodeValToRGB')
    ramp(r, 0.5 - wear / 2, 0.5 + wear / 2, [x * 0.55 for x in c0], [min(1.0, x * 1.5) for x in c0])
    Lk.new(nz.outputs['Fac'], r.inputs['Fac']); Lk.new(r.outputs['Color'], p.inputs['Base Color'])
    return m


bone = bone_material()
for o in skeleton:
    o.data.materials.clear(); o.data.materials.append(bone)
gold = lib.principled('or_galon', srgb('#b08a35'), 1.0, 0.38)
leather = fabric('cuir', '#3a2414', 0.6, 0.1, 0.5)
black_leather = fabric('cuir_noir', '#141210', 0.55, 0.05, 0.3)

pelvis = [o for o in bones['tronc'] if 'Object_12' in o.name]
plo, phi = lib.bbox(pelvis)
print(f'ASSISE {SEAT * 1000:.0f} ; genoux y {KG.y:.3f} {KD.y:.3f}')


# ---------- les habits, sculptés autour des os posés : métaballes fondues, découpées, épaissies ----------
def blob(name, elems, res=0.0075):
    """Une masse lisse faite de boules, de gélules et d'ellipsoïdes fondus (métaballes), rendue en maillage. Une boule
    de rayon r a une surface à 0,575 r (raideur 2, seuil 0,6) : les tailles données sont celles de la surface."""
    mb = bpy.data.metaballs.new(name); mb.resolution = res; mb.render_resolution = res; mb.threshold = 0.6
    o = lib.link(bpy.data.objects.new(name, mb)); K = 1 / 0.575
    for e in elems:
        el = mb.elements.new(type=e[0]); el.stiffness = 2.0
        if e[0] == 'BALL': el.co = e[1]; el.radius = e[2] * K
        elif e[0] == 'CAPSULE':
            a, b = e[1]; el.co = (a + b) / 2; el.radius = e[2] * K; el.size_x = (b - a).length / 2
            el.rotation = X.rotation_difference(b - a)
        else:
            el.co = e[1]; el.radius = K; el.size_x, el.size_y, el.size_z = e[2]; el.rotation = RT.to_quaternion()
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    return lib.link(bpy.data.objects.new(name + '_drap', me))


def cut(o, drop, keep_min=60):
    """Retire les faces dont le centre (monde) vérifie drop(p), puis les lambeaux isolés."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[fc for fc in bm.faces if drop(fc.calc_center_median())], context='FACES')
    bm.faces.ensure_lookup_table(); seen = set()
    for fc in list(bm.faces):
        if fc.index in seen or not fc.is_valid: continue
        st, isl = [fc], []
        while st:
            x = st.pop()
            if x.index in seen: continue
            seen.add(x.index); isl.append(x)
            st += [g for e in x.edges for g in e.link_faces if g.index not in seen]
        if len(isl) < keep_min: bmesh.ops.delete(bm, geom=isl, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(o.data); bm.free()


def finish(o, mat, thick=0.004, folds=0.006, scale=0.06):
    for pl in o.data.polygons: pl.use_smooth = True
    o.data.materials.clear(); o.data.materials.append(mat)
    tx = bpy.data.textures.new(o.name + '_plis', 'CLOUDS'); tx.noise_scale = scale; tx.noise_depth = 2
    d = o.modifiers.new('plis', 'DISPLACE'); d.texture = tx; d.texture_coords = 'GLOBAL'; d.strength = folds
    sl = o.modifiers.new('epaisseur', 'SOLIDIFY'); sl.thickness = thick; sl.offset = -1
    return o


nz = lambda p, fq, s=0: noise.noise(p * fq + Vector((s, 2 * s, 3 * s)))
q_ = lambda p: MTi @ p                                    # un point posé, ramené dans le tronc au repos
clothes, trims, galons = [], [], []


def hole(p, c, r, s):
    return (p - c).length < r * (1 + 0.35 * nz(p, 60, s))


def sleeve_end(p, s, reach):
    E1, W1 = J['E1', s], J['W1', s]; d = (W1 - E1).normalized(); t = (p - E1).dot(d)
    return t > reach + 0.018 * nz(p, 45, 3) + 0.010 * nz(p, 120, 4) and (p - E1 - d * t).length < 0.10


def opening(q):
    """Demi-largeur de l'ouverture du devant de la veste à la hauteur q.z (tronc au repos) : étroite au col, large en bas."""
    return 0.040 + 0.080 * min(1, max(0, (1.45 - q.z) / 0.42))


def folds(o, fn):
    """Déplace chaque sommet le long de sa normale de fn(p) mètres : les plis sculptés du drap."""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
    for v in bm.verts: v.co += v.normal * fn(v.co)
    bm.to_mesh(o.data); bm.free()


def coat_folds(p):
    q = q_(p); u = math.atan2(q.y - 0.03, q.x) * 0.14
    k = min(1, max(0, (1.36 - q.z) / 0.26))
    d = 0.0045 * k * math.sin(2 * math.pi * u / 0.055 + 1.3 * nz(q, 8, 12))
    for s in 'GD':
        E1 = J['E1', s]; r = (p - E1).length
        if r < 0.12:
            up_ = (J['S1', s] - E1).normalized()
            d += 0.0032 * math.exp(-(r / 0.06) ** 2) * math.sin(2 * math.pi * (p - E1).dot(up_) / 0.026)
    return d


def coat(mat):
    """La veste : ouverte devant sur les côtes, bords nets galonnés d'or, manches au coude et bas en lambeaux."""
    C = lambda v: MT @ Vector(v)
    el = [('ELLIPSOID', C((0, 0.008, 1.33)), (0.155, 0.119, 0.200)),
          ('ELLIPSOID', C((0, 0.030, 1.425)), (0.186, 0.086, 0.060)),
          ('ELLIPSOID', C((0, 0.036, 1.12)), (0.138, 0.100, 0.115)),
          ('ELLIPSOID', C((0, 0.040, 1.015)), (0.163, 0.122, 0.060))]
    for s in 'GD':
        S1, E1, W1 = J['S1', s], J['E1', s], J['W1', s]; d = (W1 - E1).normalized()
        el += [('BALL', S1, 0.049), ('CAPSULE', (S1, E1), 0.044), ('CAPSULE', (E1, E1 + d * 0.11), 0.041),
               ('BALL', E1 + d * 0.10, 0.046)]
    o = blob('veste', el)
    holes = [(C((0.14, 0.02, 1.24)), 0.030, 1), (C((-0.12, 0.10, 1.38)), 0.024, 2), (C((0.10, 0.12, 1.12)), 0.028, 5)]

    def drop(p):
        q = q_(p)
        if q.z > 1.50 or (q.z > 1.446 + 0.004 * nz(q, 30) and q.x * q.x + ((q.y - 0.045) / 1.15) ** 2 < 0.080 ** 2): return True
        if q.y < 0.02 and abs(q.x) < opening(q) + 0.002 * nz(q, 25, 1): return True
        if q.z < f('coat_hem', '0.975') + 0.030 * nz(q, 9, 2) + 0.014 * nz(q, 26, 6): return True
        if sleeve_end(p, 'G', 0.090) or sleeve_end(p, 'D', 0.090): return True
        return any(hole(p, c, r, s) for c, r, s in holes)
    cut(o, drop)
    # le galon d'or du devant : les sommets du bord de l'ouverture, de chaque côté, du col au bas
    bm = bmesh.new(); bm.from_mesh(o.data)
    edge = [v for v in bm.verts if v.is_boundary]
    for sgn in (1, -1):
        side_pts = []
        for v in edge:
            q = q_(v.co)
            if q.y < 0 and 1.02 < q.z < 1.44 and sgn * q.x > 0 and abs(abs(q.x) - opening(q)) < 0.012:
                side_pts.append((q.z, v.co.copy(), v.normal.copy()))
        side_pts.sort(key=lambda t: -t[0])
        if len(side_pts) < 8: continue
        lat = (RT @ Vector((sgn, 0, 0))).normalized(); path = []
        for i in range(0, len(side_pts), 2):
            win = side_pts[max(0, i - 3): i + 4]
            path.append(centroid([c for _, c, _ in win]) + centroid([nn for _, _, nn in win]).normalized() * 0.004 + lat * 0.009)
        trims.append(lib.sweep(f'galon_veste_{sgn}', lib.smooth_path(path, 0.008), 0.004, 0.017, gold, up=RT @ Vector((0, -1, 0))))
        galons.append((sgn, path, [centroid([nn for _, _, nn in side_pts[max(0, i - 3): i + 4]]).normalized() for i in range(0, len(side_pts), 2)]))
    bm.free()
    folds(o, coat_folds)
    finish(o, mat, 0.004, 0.005, 0.05)
    return o


def breeches(mat):
    """La culotte : du bassin à sous le genou, bas en lambeaux, un accroc sur la cuisse gauche et au genou droit."""
    el = [('ELLIPSOID', MT @ Vector((0, 0.035, 0.945)), (0.166, 0.120, 0.118))]
    for s in 'GD':
        H1, K1, dsh = LG['H', s], LG['K', s], LG['dsh', s]; M_ = H1 + (K1 - H1) * 0.6
        el += [('CAPSULE', (H1, M_), 0.066), ('CAPSULE', (M_, K1), 0.055), ('BALL', K1, 0.052), ('CAPSULE', (K1, K1 + dsh * 0.10), 0.049)]
    o = blob('culotte', el)
    holes = [(LG['H', 'G'] + (KG - LG['H', 'G']) * 0.62 + Vector((0.055, 0, 0.045)), 0.034, 7),
             (KD + Vector((0, -0.05, 0.03)), 0.028, 8)]

    def drop(p):
        q = q_(p)
        if q.z > 1.035 + 0.006 * nz(q, 30, 9): return True
        for s in 'GD':
            K1, dsh = LG['K', s], LG['dsh', s]; t = (p - K1).dot(dsh)
            if t > 0.072 + 0.022 * nz(p, 40, 10) + 0.010 * nz(p, 110, 11) and (p - K1 - dsh * t).length < 0.11: return True
        if p.z < SEAT - 0.004 and clo.x < p.x < chi.x and clo.y < p.y < chi.y: return True
        return any(hole(p, c, r, s) for c, r, s in holes)
    cut(o, drop)
    finish(o, mat, 0.004, 0.011, 0.035)
    return o


# la caisse d'abord : la culotte s'arrête sur son dessus
crate = lib.load(lib.ph('wooden_crate_02'), 'caisse')
CRATE_TEX = os.path.join(lib.ROOT, 'assets', 'derived', 'wooden_crate_02_diff_2k_sans_marque.jpg')   # le marquage « W E C » repeint en planches
for m in {s_.material for o in crate.meshes for s_ in o.material_slots if s_.material}:
    for n_ in m.node_tree.nodes:
        if n_.type == 'TEX_IMAGE' and n_.image and n_.image.name.endswith('_diff'): n_.image = bpy.data.images.load(CRATE_TEX)
clo, chi = crate.bbox()
if (chi.x - clo.x) < (chi.y - clo.y): crate.rotz(90); clo, chi = crate.bbox()
crate.root.scale = Vector((crate.root.scale.x, crate.root.scale.y, crate.root.scale.z * (SEAT - DECK_T) / (chi.z - clo.z)))
bpy.context.view_layer.update(); clo, chi = crate.bbox()
if A.get('crate_flip'): crate.rotz(180)
clo, chi = crate.bbox()
crate.root.location += Vector((PXMIN - f('crate_edge', '0.012') - clo.x, max(KG.y, KD.y) + 0.10 - clo.y, DECK_T - clo.z))
bpy.context.view_layer.update(); clo, chi = crate.bbox()
# raccourcie à crate_l : les deux bouts gardent leurs coins de laiton, leurs queues d'aronde et leurs poignées de corde,
# seul le milieu se resserre, dans le fil des planches. Mise à l'échelle entière, les coins carrés s'écrasaient.
CRATE_L, CRATE_END = f('crate_l', '0.76'), 0.15
for o in crate.meshes:
    if o.data.users > 1: o.data = o.data.copy()
    M_ = o.matrix_world.copy(); o.parent = None; o.data.transform(M_); o.matrix_world = Matrix.Identity(4)
xa, xb = clo.x + CRATE_END, chi.x - CRATE_END; kx = (CRATE_L - 2 * CRATE_END) / (xb - xa)
for o in crate.meshes:
    co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3); x_ = co[:, 0].copy()
    co[:, 0] = np.where(x_ < xa, x_, np.where(x_ > xb, x_ - (xb - xa) * (1 - kx), xa + (x_ - xa) * kx))
    o.data.vertices.foreach_set('co', co.ravel()); o.data.update()
bpy.context.view_layer.update(); clo, chi = crate.bbox()
print(f'CAISSE {(chi.x - clo.x) * 1000:.0f} x {(chi.y - clo.y) * 1000:.0f} x {(chi.z - clo.z) * 1000:.0f}, milieu resserré à {kx:.2f}')

if not NUDE:
    jacket = coat(fabric('veste', A.get('coat_color', '#4a1016'), 0.85, 0.15))
    pants = breeches(fabric('culotte', A.get('pants_color', '#1b1d26'), 0.95, 0.05, 0.5))
    clothes += [jacket, pants]
    # la ceinture : une bande posée sur la culotte, tout autour, à la taille
    cb = MT @ Vector((0, 0.035, 1.012)); belt_pts = []
    for i in range(64):
        t = 2 * math.pi * i / 64; d = (RT @ Vector((math.cos(t), math.sin(t), 0))).normalized()
        h = E.ray_hit([pants], cb + d * 0.5, -d)
        belt_pts.append((h if h is not None else cb + d * 0.17) + d * 0.005)
    belt = lib.sweep('ceinture', belt_pts, 0.046, 0.008, leather, up=RT @ Z, closed=True)
    fr = belt_pts[48]; fn = (RT @ Vector((0, -1, 0))).normalized(); up_ = (RT @ Z).normalized(); side = up_.cross(fn)
    bw, bh = 0.034, 0.030
    rect = [fr + fn * 0.006 + side * a + up_ * b for a, b in ((-bw, -bh), (bw, -bh), (bw, bh), (-bw, bh))]
    buckle = lib.sweep('boucle', rect, 0.010, 0.007, gold, up=fn, closed=True)
    trims += [belt, buckle]

# le tricorne, posé sur le crâne au repos puis tourné avec la tête ; un galon d'or au bord des ailes
hat = lib.load(HAT, 'tricorne')
hlo, hhi = hat.bbox(); hat.scale(f('hat_w', '0.40') / (hhi.x - hlo.x))
crane_top = max(p.z for p in pts['crane'])
ctop = centroid([p for p in pts['crane'] if p.z > crane_top - 0.03])
hlo, hhi = hat.bbox()
hat.root.location += Vector((ctop.x - (hlo.x + hhi.x) / 2, ctop.y + f('hat_dy', '0.012') - (hlo.y + hhi.y) / 2, 0))
bpy.context.view_layer.update()
# descendu jusqu'à toucher le crâne : un rayon vers le haut depuis chaque sommet du dessus du crâne
top_pts = [p for p in pts['crane'] if p.z > crane_top - 0.05][::7]
hat.root.location.z += crane_top + 0.10 - hlo.z; bpy.context.view_layer.update()
gaps = [d for d in ((E.ray_hit(hat.meshes, p_, Z) - p_).length if E.ray_hit(hat.meshes, p_, Z) is not None else None for p_ in top_pts) if d is not None]
hat.root.location.z -= (min(gaps) - 0.004 if gaps else 0.0) + f('hat_drop', '0.010')
bpy.context.view_layer.update()
hat_rest = hat.root.matrix_world.copy()
hat.root.matrix_world = pose['crane'] @ rot(ctop, X, f('hat_tilt', '10')) @ rot(ctop, Y, f('hat_roll', '-5')) @ hat_rest
bpy.context.view_layer.update()
print(f'TRICORNE posé : jeu mini {min(gaps) * 1000 if gaps else -1:.0f} mm sur {len(gaps)} rayons')
for o in hat.meshes:
    for pl in o.data.polygons: pl.use_smooth = True
    o.modifiers.new('epaisseur', 'SOLIDIFY').thickness = 0.004
brim = max(hat.meshes, key=lambda o: len(o.data.vertices))
bm = bmesh.new(); bm.from_mesh(brim.data)
edge_loops, used = [], set()
bnd = [e for e in bm.edges if len(e.link_faces) == 1]
adj = {}
for e in bnd:
    for v in e.verts: adj.setdefault(v.index, []).append(e)
for e in bnd:
    if e.index in used: continue
    loop, v, cur = [], e.verts[0], e
    while cur is not None and cur.index not in used:
        used.add(cur.index); loop.append(brim.matrix_world @ v.co.copy())
        v = cur.other_vert(v); cur = next((g for g in adj[v.index] if g.index not in used), None)
    if len(loop) > 8: edge_loops.append(loop)
bm.free()
for i, loop in enumerate(sorted(edge_loops, key=lambda L: -max(p.z for p in L))[:1]):
    trims.append(lib.sweep(f'galon_tricorne_{i}', loop, 0.012, 0.003, gold, up=(pose['crane'].to_3x3() @ Z), closed=True))
print('TRICORNE bords', [len(L) for L in edge_loops])

# ---------- les boutons d'or sur les galons de la veste ----------
for sgn, path, nrm in galons:
    for k, zb in enumerate((1.37, 1.31, 1.25, 1.19, 1.13)):
        i = min(range(len(path)), key=lambda i: abs(q_(path[i]).z - zb))
        trims.append(lib.cyl(f'bouton_{sgn}_{k}', path[i] + nrm[i] * 0.001, path[i] + nrm[i] * 0.0065, 0.0085, gold, verts=20, bevel_mm=1.6))

# ---------- le bandeau sur l'œil gauche : une coque de cuir sur l'orbite, une lanière tout autour du crâne ----------
HM = pose['crane']; HMi = HM.inverted(); HR = HM.to_3x3()
hits = []
for i in range(13):
    for j in range(20):
        xr, zr = 0.010 + 0.0035 * i, 1.625 + 0.004 * j
        h = E.ray_hit(bones['crane'], HM @ Vector((xr, -0.30, zr)), HR @ Y)
        if h is not None: hits.append((xr, zr, (HMi @ h).y))
face_y = sorted(y_ for _, _, y_ in hits)[len(hits) // 6]
deep = [(x_, z_) for x_, z_, y_ in hits if y_ > face_y + f('orbit_depth', '0.035')]
if deep: print('ORBITE fond x', min(x_ for x_, _ in deep), max(x_ for x_, _ in deep), 'z', min(z_ for _, z_ in deep), max(z_ for _, z_ in deep))
oc = Vector((sum(x_ for x_, _ in deep) / len(deep), 0, sum(z_ for _, z_ in deep) / len(deep))) if deep else Vector((0.033, 0, 1.665))
print(f'ORBITE gauche {oc.x:.3f} {oc.z:.3f}, face à y {face_y:.3f}, {len(deep)} rayons au fond')
rx, rz, dome = 0.026, 0.022, 0.007
V_, F_ = [Vector((oc.x, face_y - 0.004 - dome, oc.z))], []
for r_i in range(1, 9):
    rr = r_i / 8
    for t_i in range(32):
        t = 2 * math.pi * t_i / 32
        V_.append(Vector((oc.x + rx * rr * math.cos(t), face_y - 0.004 - dome * (1 - rr * rr), oc.z + rz * rr * math.sin(t))))
for t_i in range(32): F_.append((0, 1 + t_i, 1 + (t_i + 1) % 32))
for r_i in range(7):
    a0, a1 = 1 + r_i * 32, 1 + (r_i + 1) * 32
    for t_i in range(32): F_.append((a0 + t_i, a1 + t_i, a1 + (t_i + 1) % 32, a0 + (t_i + 1) % 32))
patch_me = bpy.data.meshes.new('bandeau'); patch_me.from_pydata([tuple(HM @ v) for v in V_], [], F_); patch_me.update()
patch = lib.link(bpy.data.objects.new('bandeau', patch_me)); patch_me.materials.append(black_leather)
for pl in patch_me.polygons: pl.use_smooth = True
patch.modifiers.new('epaisseur', 'SOLIDIFY').thickness = 0.003
trims.append(patch)
phi0 = math.degrees(math.atan2(face_y, oc.x + rx))
KEYS = [(phi0, oc.z), (360, oc.z + 0.006), (450, oc.z + 0.014), (540, oc.z + 0.022), (610, oc.z + 0.034), (630, oc.z + 0.028),
        (360 + math.degrees(math.atan2(face_y, oc.x - rx * 0.6)), oc.z + rz * 0.75)]
strap = []
for k in range(120):
    ph_ = KEYS[0][0] + (KEYS[-1][0] - KEYS[0][0]) * k / 119
    i = max(i for i in range(len(KEYS) - 1) if KEYS[i][0] <= ph_ or i == 0)
    t = (ph_ - KEYS[i][0]) / max(1e-6, KEYS[i + 1][0] - KEYS[i][0]); zz = KEYS[i][1] + (KEYS[i + 1][1] - KEYS[i][1]) * min(1, max(0, t))
    d = Vector((math.cos(math.radians(ph_)), math.sin(math.radians(ph_)), 0))
    o_ = Vector((0, 0.0, zz))
    h = E.ray_hit(bones['crane'], HM @ (o_ + d * 0.3), HR @ -d)
    if h is not None: strap.append(h + (HR @ d) * 0.0022)
if len(strap) > 20:
    trims.append(lib.sweep('laniere', lib.smooth_path(strap[::3], 0.006), 0.008, 0.0022, black_leather, up=HR @ Z))
print('LANIERE', len(strap), 'points')

# ---------- la bouteille de rhum, tournée (aucune marque), dans la main droite ----------
glass = lib.principled('verre', srgb('#16301d'), 0.0, 0.12, **{'Transmission Weight': 0.55, 'IOR': 1.5})
paper = lib.principled('etiquette', srgb('#c9b48a'), 0.0, 0.8)
corkm = lib.principled('bouchon', srgb('#7a5a3a'), 0.0, 0.85)


def lathe(name, prof, mat, seg=48):
    bm = bmesh.new()
    vs = [bm.verts.new((r, 0, z)) for r, z in prof]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=seg, use_merge=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for fc in bm.faces: fc.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    return lib.link(bpy.data.objects.new(name, me))


# l'axe de la bouteille au centre du cercle des articulations du majeur fermé (le plus long des doigts)
ch, ends = max((c for c in chains['D'] if len(c[0]) == 4), key=lambda c: sum((c[1][b][1] - c[1][b][2]).length for b in c[0]))
pa = POSED(ch[1], ends[ch[1]][1]); pb = POSED(ch[2], ends[ch[2]][1]); pc = POSED(ch[3], ends[ch[3]][2])
gc, gr = circumcenter(pa, pb, pc)
BR = max(0.030, min(0.05, gr - 0.011))

# ---------- le tonnelet sous le coude droit et sous la bouteille ----------
E1, W1 = J['E1', 'D'], J['W1', 'D']
elbow_low = min(p_.z for p_ in lib.verts_world(bones['avbras_D'] + ([] if NUDE else [jacket])) if (p_ - E1).length < 0.08)
keg = lib.load(lib.ph('wine_barrel_01'), 'tonnelet')
klo, khi = keg.bbox(); kk_ = (elbow_low - 0.003 - DECK_T) / (khi.z - klo.z)
KS = f('keg_wide', '1.10')
keg.root.scale = Vector((kk_ * KS, kk_ * KS, kk_)); bpy.context.view_layer.update()
KR, KL = 0.371 * kk_ * KS, 0.289 * kk_ * KS             # rayon au bouge, rayon du fond du dessus
keg.rotz(f('keg_yaw', '-35'))
# le centre sur la ligne du coude à la bouteille : le coude au bord arrière du fond, la bouteille dedans, devant
e2, b2 = Vector((E1.x, E1.y, 0)), Vector((gc.x, gc.y, 0)); Deb = (b2 - e2).length; u_ = (b2 - e2).normalized()
a_ = ((Deb - (KL - BR - 0.015)) + (KL - 0.045)) / 2
kc = e2 + u_ * a_
kc.x = min(kc.x, clo.x - 0.012 - KR)
keg.ground(kc.x, kc.y, DECK_T)
LID = DECK_T + 0.837 * kk_
de, db = (e2 - kc).length, (b2 - kc).length
print(f'TONNELET {(elbow_low - DECK_T) * 1000:.0f} haut, rayon {KR * 1000:.0f}, fond {KL * 1000:.0f} ; coude à {de * 1000:.0f}, '
      f'bouteille à {db * 1000:.0f} du centre{"" if de < KL - 0.02 and db < KL - BR - 0.005 else " : HORS DU FOND"}')

BH = f('bottle_h', '0.29')
bottle = [lathe('bouteille', [(0.0, 0.0), (BR * 0.9, 0.0), (BR, 0.008), (BR, 0.56 * BH), (BR * 0.93, 0.62 * BH), (BR * 0.55, 0.70 * BH),
                              (BR * 0.34, 0.76 * BH), (BR * 0.32, 0.93 * BH), (BR * 0.40, 0.945 * BH), (BR * 0.40, 0.965 * BH), (0.0, 0.965 * BH)], glass),
          lathe('etiquette', [(BR + 0.0012, 0.17 * BH), (BR + 0.0012, 0.43 * BH)], paper),
          lathe('bouchon', [(0.0, 0.95 * BH), (BR * 0.30, 0.95 * BH), (BR * 0.30, 1.02 * BH), (BR * 0.26, 1.04 * BH), (0.0, 1.04 * BH)], corkm)]
for o in bottle: o.location = (gc.x, gc.y, LID)
bpy.context.view_layer.update()
print(f'BOUTEILLE rayon {BR * 1000:.0f} (cercle {gr * 1000:.0f}), poigne à {pa.z - LID:.3f} au-dessus du fond')

# ---------- le coffre ouvert à ses pieds, devant le tonnelet, plein d'or ----------
chest = lib.load(lib.ph('treasure_chest'), 'coffre').fit('L', f('chest_l', '520'))
cbody, clid = chest.part('treasure_chest_bottom'), chest.part('treasure_chest_lid')
blo, bhi = lib.bbox([cbody]); llo, lhi = lib.bbox([clid])
RIM_LOCAL, AXB, BYB = bhi.z, (bhi.x - blo.x) / 2 - 0.018, (bhi.y - blo.y) / 2 - 0.016
lib.rotate_about(clid, Vector((0, lhi.y, llo.z + 0.002)), 'X', -f('chest_open', '102'))
coins = T.coin_set(COINS)
gold_mass = lib.principled('masse_or', (0.30, 0.19, 0.06), 1.0, 0.55)
heap = T.heightfield('tas', -AXB, AXB, -BYB, BYB, 0.010,
                     lambda x, y: RIM_LOCAL + 0.004 + 0.075 * max(0.0, 1 - (x / (AXB * 1.05)) ** 2 - (y / (BYB * 1.15)) ** 2) ** 0.8, mat=gold_mass)
heap.parent = chest.root; heap.matrix_parent_inverse = chest.root.matrix_world.inverted()
T.scatter(heap, coins, 0.019, layers=((-0.006, 0, 0.55), (0.0, 1, 0.32)), seed=2)
chest.objs.append(heap)
chest.rotz(f('chest_yaw', '24'))
cl, ch2 = chest.bbox()
chest.ground(kc.x + f('chest_dx', '-0.06'), kc.y - KR - (ch2.y - cl.y) / 2 - f('chest_gap', '0.02'), DECK_T)
cl, ch2 = chest.bbox()
for m in {s_.material for o in chest.meshes + crate.meshes for s_ in o.material_slots if s_.material and s_.material.name != 'masse_or'}:
    lib.tint_wood(m, (0.66, 0.52, 0.40))
# des pièces tombées devant le coffre, sur le pont
spill_c = Vector(((cl.x + ch2.x) / 2 + 0.10, cl.y - 0.08, 0))
fl = T.heightfield('pieces_pont', spill_c.x - 0.36, spill_c.x + 0.30, spill_c.y - 0.20, cl.y + 0.03, 0.03, lambda x, y: DECK_T + 0.0013)
vg = fl.vertex_groups.new(name='dens')
for v in fl.data.vertices:
    d = math.hypot((v.co.x - spill_c.x) / 1.4, v.co.y - spill_c.y - 0.06)
    vg.add([v.index], 0.03 + 0.95 * math.exp(-(d / 0.15) ** 2), 'REPLACE')
T.scatter(fl, coins, 0.032, tilt=0.10, keep_surface=False, seed=4, density='dens')
stacks = T.stack(coins, Vector((spill_c.x + 0.20, spill_c.y - 0.02, DECK_T)), 7, seed=1) + \
    T.stack(coins, Vector((spill_c.x + 0.25, spill_c.y + 0.05, DECK_T)), 4, seed=2)

# ---------- la lanterne au bout de la caisse, du côté de la place libre ----------
lan = lib.load(lib.ph('wooden_lantern_01'), 'lanterne').fit('H', 420)
lan.rotz(25).ground(chi.x - 0.15, (clo.y + chi.y) / 2 + 0.07, chi.z)
llo, lhi = lan.bbox(); lc = (llo + lhi) / 2
wax = lib.principled('cire', srgb('#e8dcc0'), 0.0, 0.5, **{'Subsurface Weight': 0.4})
flame_m = bpy.data.materials.new('flamme'); flame_m.use_nodes = True
fn_ = flame_m.node_tree.nodes; fn_.remove(fn_.get('Principled BSDF'))
em = fn_.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (1.0, 0.62, 0.25, 1); em.inputs['Strength'].default_value = 25
flame_m.node_tree.links.new(em.outputs[0], fn_.get('Material Output').inputs[0])
candle = lib.cyl('bougie', (lc.x, lc.y, llo.z + 0.03), (lc.x, lc.y, llo.z + 0.11), 0.017, wax, verts=24, bevel_mm=2)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.008, location=(lc.x, lc.y, llo.z + 0.128)); flame = bpy.context.active_object
flame.name = 'flamme'; flame.scale = (1, 1, 2.1); flame.data.materials.append(flame_m)

# ---------- le pont ----------
props = crate.meshes + keg.meshes + bottle + chest.meshes + lan.meshes + [candle, flame]
plo2, phi2 = lib.bbox(props + skeleton + [fl])
planks = lib.pbr('bordages_sq', 'rough_wood', 1.1, tint=(0.62, 0.55, 0.48))
tar = lib.principled('brai', (0.035, 0.028, 0.022), 0.0, 0.55)
iron = lib.matte(lib.pbr('clous_sq', 'rusty_metal_02', 0.3, tint=(0.11, 0.105, 0.10)), 0.6, 0.2)
deckp = lib.deck('pont', plo2.x - 0.10, phi2.x + 0.10, plo2.y - 0.10, phi2.y + 0.10, 0, DECK_T, 0.17, planks, gap=0.008,
                 ragged=0.04, seed=11, caulk=tar, nails=iron)
lo, hi = lib.bbox(skeleton + hat.meshes)
print(f'CAPITAINE assis : haut {hi.z * 1000:.0f}, assise {SEAT * 1000:.0f} ; pont {(phi2.x - plo2.x + 0.2) * 1000:.0f} x {(phi2.y - plo2.y + 0.2) * 1000:.0f}')

# ---------- studio et rendu ----------
lib.studio('studio_small_09', f('env', '0.22'), rot=40)
c = Vector((0, 0, 0.8))
lib.area('key', (1.4, -2.8, 3.0), c, 440, 0.6, (1.0, 0.93, 0.84))
lib.area('rim', (-2.0, 2.0, 2.6), c, 380, 1.0, (0.9, 0.95, 1.0))
lib.area('fill', (-2.6, -1.8, 1.2), c, 70, 2.0)
lib.shadow_catcher(14)
dev = lib.cycles(W, H, SAMPLES, exposure=f('exposure', '0'))
print('DEVICE', dev)
cam = lib.camera(f('lens', '55'))
piece = skeleton + props + deckp + clothes + trims + hat.meshes
if PREVIEW:
    views = [(f('az', '18'), f('el', '8'), 'apercu-34')] if A.get('one') else \
        [(f('az', '18'), f('el', '8'), 'apercu-34'), (90, 6, 'apercu-profil'), (0, 4, 'apercu-face')]
    for az, el, nm in views:
        lib.frame(cam, piece, az=az, el=el, margin=0.04)
        lib.render(os.path.join(OUT, nm + '.png'), white=True)
    if A.get('close'):
        lib.frame(cam, bones['crane'] + bones['machoire'] + hat.meshes + bones['main_D_0'] + bottle, az=f('az', '18'), el=6, margin=0.04)
        lib.render(os.path.join(OUT, 'apercu-haut.png'), white=True)
        lib.frame(cam, [o for k in bones if k.startswith('main_') for o in bones[k]] + bottle, az=f('az', '18') - 10, el=22, margin=0.06,
                  extra=[PAT + Vector((0.08, 0, 0.0)), Vector((kc.x - KR, kc.y, LID))])
        lib.render(os.path.join(OUT, 'apercu-main.png'), white=True)
    raise SystemExit(0)
lib.frame(cam, piece, az=f('az', '18'), el=f('el', '8'), margin=0.04)
if not A.get('lines-only'):
    lib.render(os.path.join(OUT, 'hero.png'), white=True)
if not A.get('nolines'):
    # au plan : les pièces éparses et les piles du pont sont des moulages à part, collés au sol
    hand_g = [o for k in bones if k.startswith('main_G') for o in bones[k]]
    captain = skeleton + clothes + trims + hat.meshes
    lib.line_views(OUT, piece, hide=[fl] + stacks + [flame], views=tuple(A.get('views', 'front,left,top').split(',')),
                   outline_only=captain + [heap], marks=lib.marks_mm(
                       capitaine=captain, caisse=crate.meshes, tonnelet=keg.meshes, coffre=chest.meshes, bouteille=bottle,
                       lanterne=lan.meshes, pont=deckp, tricorne=hat.meshes, main_g=hand_g,
                       crane=max(p_.z for p_ in lib.verts_world(bones['crane'])), assise=SEAT))
print('OK', OUT)
