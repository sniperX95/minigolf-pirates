# Aides des pièces 11 à 15 (tentacules, kraken, chaloupe, proue, rocher) : souder un modèle importé en un seul
# maillage, le poser le long d'une courbe (pose d'un bras), lire la hauteur d'un sol, teinter une peau,
# alléger un maillage pour les vues au trait. Complète lib.py sans le modifier.
import bpy, bmesh, math
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree
import lib


def weld(objs, name):
    """Un seul objet maillage, transformations monde appliquées, à partir des maillages d'un modèle importé."""
    meshes = [o for o in objs if o.type == 'MESH']
    bm = bmesh.new()
    mats = []
    for o in meshes:
        me = o.data.copy(); me.transform(o.matrix_world)
        base = len(mats)
        for m in me.materials:
            mats.append(m)
        for p in me.polygons: p.material_index += base
        bm.from_mesh(me); bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    out = lib.link(bpy.data.objects.new(name, me))
    for o in objs:
        if o.name in bpy.data.objects: bpy.data.objects.remove(o)
    for p in out.data.polygons: p.use_smooth = True
    return out


def merge(obj, dist=0.0005):
    """Recoud les sommets dédoublés (un glTF de scan arrive en triangles séparés aux coutures de texture)."""
    bm = bmesh.new(); bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    bm.to_mesh(obj.data); bm.free()
    for p in obj.data.polygons: p.use_smooth = True
    return obj


def unify_materials(obj):
    """Fusionne les emplacements de matériau identiques (un modèle soudé garde un slot par morceau)."""
    seen, remap = [], {}
    for i, m in enumerate(obj.data.materials):
        if m in seen: remap[i] = seen.index(m)
        else: remap[i] = len(seen); seen.append(m)
    for p in obj.data.polygons: p.material_index = remap[p.material_index]
    obj.data.materials.clear()
    for m in seen: obj.data.materials.append(m)


def origin_to_base(obj):
    """Ramène le point bas du maillage, centré en plan, à l'origine de l'objet (et l'objet à l'origine)."""
    me = obj.data
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; zs = [v.co.z for v in me.vertices]
    c = Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(zs)))
    me.transform(Matrix.Translation(-c)); obj.location = (0, 0, 0)
    return max(zs) - min(zs)


def curl_path(L, s0, total_deg, lean_deg=0.0, sway=0.0, n=240, power=2.2):
    """Chemin d'un bras qui monte puis s'enroule en crosse vers -Y (face des ventouses à l'intérieur).
    L : longueur du bras (m) ; s0 : part droite (fraction) ; total_deg : enroulement à la pointe ;
    lean_deg : inclinaison de départ ; sway : ondulation latérale (m). Renvoie les points (x, y, z)."""
    pts, x, y, z = [], 0.0, 0.0, 0.0
    ds = L * 1.04 / n
    for i in range(n + 1):
        s = i * ds
        u = max(0.0, (s / L - s0) / (1 - s0))
        th = math.radians(lean_deg) + math.radians(total_deg) * min(u, 1.04) ** power
        pts.append(Vector((x + sway * math.sin(math.pi * min(s / L, 1.0)), y, z)))
        y -= math.sin(th) * ds; z += math.cos(th) * ds
    return pts


def poly_curve(name, pts):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.twist_mode = 'MINIMUM'
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, v in zip(sp.points, pts): p.co = (v.x, v.y, v.z, 1)
    return lib.link(bpy.data.objects.new(name, cu))


def bend_along(obj, curve):
    """Pose le maillage (axe +Z, base à l'origine) le long de la courbe."""
    m = obj.modifiers.new('pose', 'CURVE'); m.object = curve; m.deform_axis = 'POS_Z'
    return m


def apply_modifiers(obj):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(obj.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    old = obj.data; obj.modifiers.clear(); obj.data = me
    if old.users == 0: bpy.data.meshes.remove(old)
    return obj


def surface_z(objs, x, y, default=0.0):
    """Hauteur du dessus d'un sol (maillages) au point (x, y), par un rayon vertical."""
    best = None
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        oe = o.evaluated_get(dg)
        inv = oe.matrix_world.inverted()
        org = inv @ Vector((x, y, 50.0)); d = (inv.to_3x3() @ Vector((0, 0, -1))).normalized()
        ok, loc, nor, idx = oe.ray_cast(org, d)
        if ok:
            z = (oe.matrix_world @ loc).z
            best = z if best is None else max(best, z)
    return default if best is None else best


def ray_hit(objs, origin, direction):
    """Premier point touché (monde) par un rayon, maillages évalués (modificateurs compris), ou None."""
    dg = bpy.context.evaluated_depsgraph_get()
    best, bd = None, 1e9
    for o in objs:
        oe = o.evaluated_get(dg)
        inv = oe.matrix_world.inverted()
        org = inv @ Vector(origin); d = (inv.to_3x3() @ Vector(direction)).normalized()
        ok, loc, nor, idx = oe.ray_cast(org, d)
        if ok:
            w = oe.matrix_world @ loc; dist = (w - Vector(origin)).length
            if dist < bd: best, bd = w, dist
    return best


def deepest(objs, x0, x1, z0, z1, step=0.02, y_from=-8.0):
    """Le point le plus enfoncé (y le plus grand) d'une zone vue de face : fond d'orbite, bouche."""
    best = None
    x = x0
    while x <= x1:
        z = z0
        while z <= z1:
            h = ray_hit(objs, (x, y_from, z), (0, 1, 0))
            if h is not None and (best is None or h.y > best.y): best = h
            z += step
        x += step
    return best


def opening_center(objs, x0, x1, z0, z1, y_through, step=0.02, y_from=-8.0):
    """Centre (x, z) d'une ouverture vue de face (orbite, bouche) : la moyenne des rayons qui passent au-delà
    de y_through (ils traversent l'ouverture au lieu de toucher la face). None si rien ne passe."""
    xs, zs = [], []
    x = x0
    while x <= x1:
        z = z0
        while z <= z1:
            h = ray_hit(objs, (x, y_from, z), (0, 1, 0))
            if h is None or h.y > y_through: xs.append(x); zs.append(z)
            z += step
        x += step
    if not xs: return None
    return Vector((sum(xs) / len(xs), 0.0, sum(zs) / len(zs))), len(xs)


def emitter(name, loc, radius, color, strength):
    """Petite source lumineuse visible (LED derrière un diffuseur) : une sphère émissive."""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc, segments=24, ring_count=12)
    o = bpy.context.active_object; o.name = name
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*color, 1); em.inputs[1].default_value = strength
    out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], out.inputs[0])
    o.data.materials.append(m)
    return o


def tint_skin(mat, hue=0.5, sat=1.0, val=1.0, rough_add=0.0, sss=0.0):
    """Décale la teinte de la couleur de base d'un matériau glTF (peau d'un animal), un peu de diffusion sous la surface."""
    nt = mat.node_tree; N, Lk = nt.nodes, nt.links
    p = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); bc = p.inputs['Base Color']
    hs = N.new('ShaderNodeHueSaturation')
    hs.inputs['Hue'].default_value = hue; hs.inputs['Saturation'].default_value = sat; hs.inputs['Value'].default_value = val
    if bc.is_linked:
        Lk.new(bc.links[0].from_socket, hs.inputs['Color'])
    else:
        hs.inputs['Color'].default_value = bc.default_value
    Lk.new(hs.outputs['Color'], bc)
    if rough_add:
        r = p.inputs['Roughness']
        if r.is_linked:
            add = N.new('ShaderNodeMath'); add.operation = 'ADD'; add.use_clamp = True
            Lk.new(r.links[0].from_socket, add.inputs[0]); add.inputs[1].default_value = rough_add; Lk.new(add.outputs[0], r)
        else:
            r.default_value = min(1.0, r.default_value + rough_add)
    if sss:
        p.inputs['Subsurface Weight'].default_value = sss
        p.inputs['Subsurface Radius'].default_value = (0.6, 0.2, 0.2)
        p.inputs['Subsurface Scale'].default_value = 0.05
    if hasattr(mat, 'blend_method'): mat.blend_method = 'OPAQUE'
    return hs


def skin_bump(mat, scale=180.0, strength=0.25, distance=0.003):
    """Grain de peau (papilles) : un bruit fin en relief, ajouté à la carte de normales du modèle."""
    nt = mat.node_tree; N, Lk = nt.nodes, nt.links
    p = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); nor = p.inputs['Normal']
    tc = N.new('ShaderNodeTexCoord')
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 6
    Lk.new(tc.outputs['Object'], nz.inputs['Vector'])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = strength; bump.inputs['Distance'].default_value = distance
    Lk.new(nz.outputs['Fac'], bump.inputs['Height'])
    if nor.is_linked: Lk.new(nor.links[0].from_socket, bump.inputs['Normal'])
    Lk.new(bump.outputs['Normal'], nor)
    return bump


def mound(name, x, y, z, radius, height, mat, seed=0, rings=40, segs=96, rough=0.25):
    """Bourrelet de sable soulevé autour d'un point (là où un bras sort du sol) : un disque bombé, bruité,
    qui retombe à zéro au bord. Le socle qu'aucune bibliothèque ne fournit à la bonne place."""
    import random
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(6)]
    verts, faces = [(x, y, z + height)], []
    for i in range(1, rings + 1):
        r = radius * i / rings
        for j in range(segs):
            a = 2 * math.pi * j / segs
            w = 1 + rough * (0.5 * math.sin(3 * a + ph[0]) + 0.3 * math.sin(5 * a + ph[1]) + 0.2 * math.sin(9 * a + ph[2]))
            t = min(1.0, r / (radius * w))
            hz = height * (1 - t ** 2) ** 1.6 * (1 + 0.18 * math.sin(7 * a + ph[3]) * t)
            verts.append((x + r * math.cos(a), y + r * math.sin(a), z + hz))
    for j in range(segs): faces.append((0, 1 + j, 1 + (j + 1) % segs))
    for i in range(rings - 1):
        b0, b1 = 1 + i * segs, 1 + (i + 1) * segs
        for j in range(segs):
            faces.append((b0 + j, b1 + j, b1 + (j + 1) % segs, b0 + (j + 1) % segs))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces)
    for p in me.polygons: p.use_smooth = True
    o = lib.link(bpy.data.objects.new(name, me)); me.materials.append(mat)
    tex = bpy.data.textures.new(name + '_grain', 'CLOUDS'); tex.noise_scale = 0.06; tex.noise_depth = 3
    d = o.modifiers.new('grain', 'DISPLACE'); d.texture = tex; d.strength = height * 0.18; d.mid_level = 0.5
    return o


def sand_patch(name, L, W, height, mat, seed=0, res=0.03, edge=0.35, smooth_edge=0):
    """Plage de sable : une grille bosselée, épaisse au centre, qui retombe à zéro au bord (bord irrégulier).
    smooth_edge : passes de lissage du contour, qui suit sinon les carreaux de la grille (des dents de scie au sol)."""
    import random
    rnd = random.Random(seed); off = Vector((rnd.uniform(0, 50), rnd.uniform(0, 50), 0))
    nx, ny = int(L / res), int(W / res)
    verts, faces = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = -L / 2 + i * res; y = -W / 2 + j * res
            r = math.hypot(x / (L / 2), y / (W / 2))
            wob = 1 + 0.12 * noise.noise(Vector((x * 1.4, y * 1.4, 0)) + off)
            t = max(0.0, min(1.0, (wob - r) / edge))
            z = height * (t ** 0.8) * (0.75 + 0.25 * noise.noise(Vector((x * 2.5, y * 2.5, 1.0)) + off))
            z += 0.012 * noise.noise(Vector((x * 9, y * 9, 2.0)) + off) * t
            verts.append((x, y, max(0.0, z)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            q = (a, a + 1, a + nx + 2, a + nx + 1)
            if any(verts[k][2] > 0.0005 for k in q): faces.append(q)      # le sable s'arrête où il retombe à zéro
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    for _ in range(smooth_edge):
        rim = [v for v in bm.verts if v.is_boundary]
        moved = {}
        for v in rim:
            nb = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
            if len(nb) == 2: moved[v] = (v.co.xy + nb[0].co.xy + nb[1].co.xy) / 3
        for v, xy in moved.items(): v.co.x, v.co.y = xy.x, xy.y
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = lib.link(bpy.data.objects.new(name, me)); me.materials.append(mat)
    return o


def jagged_cutter(name, x, size, amp, seed=0, res=0.025):
    """Pavé qui couvre tout ce qui est au-delà de x (côté +X), à face de coupe déchiquetée : planches cassées net."""
    import random
    rnd = random.Random(seed); off = Vector((rnd.uniform(0, 50), rnd.uniform(0, 50), 0))
    S = size
    n = int(2 * S / res)
    verts, faces = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            y = -S + i * res; z = -S + j * res
            dx = amp * (noise.noise(Vector((y * 3.0, z * 3.0, 0)) + off) + 0.6 * noise.noise(Vector((y * 11.0, z * 2.0, 3.0)) + off))
            verts.append((x + dx, y, z))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            faces.append((a, a + n + 1, a + n + 2, a + 1))
    base = len(verts)
    verts += [(x + S * 4, -S, -S), (x + S * 4, S, -S), (x + S * 4, S, S), (x + S * 4, -S, S)]
    c00, c10, c11, c01 = 0, n, (n + 1) * (n + 1) - 1, n * (n + 1)
    faces.append((base, base + 3, base + 2, base + 1))
    edge_b = [j * (n + 1) for j in range(n + 1)]; edge_t = [j * (n + 1) + n for j in range(n + 1)]
    edge_l = list(range(n + 1)); edge_r = [n * (n + 1) + i for i in range(n + 1)]
    faces.append(tuple(edge_l[::-1]) + (base, base + 1))            # bas (z = -S)
    faces.append(tuple(edge_r) + (base + 2, base + 3))              # haut (z = S)
    faces.append(tuple(edge_b) + (base + 3, base))                  # côté y = -S
    faces.append(tuple(edge_t[::-1]) + (base + 1, base + 2))        # côté y = S
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.validate()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = lib.link(bpy.data.objects.new(name, me)); o.hide_render = True
    return o


def boolean(obj, cutter, op='DIFFERENCE', solver='EXACT'):
    """Coupe booléenne ; les faces de coupe prennent le matériau du coupoir (bois cassé, roche fraîche)."""
    m = obj.modifiers.new('bool_' + cutter.name, 'BOOLEAN'); m.operation = op; m.object = cutter; m.solver = solver
    if solver == 'EXACT':
        m.use_hole_tolerant = True                  # pièces de modèle ouvertes : sans ça le coupoir remplit le vide en dalles
        if cutter.data.materials: m.material_mode = 'TRANSFER'
    return m


def bisect_floor(obj, z=0.0):
    """Tranche un maillage dense au niveau du sol et jette le dessous (plus rapide qu'un booléen sur un scan)."""
    bm = bmesh.new(); bm.from_mesh(obj.data); bm.transform(obj.matrix_world)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1), clear_inner=True)
    bm.transform(obj.matrix_world.inverted()); bm.to_mesh(obj.data); bm.free()
    return obj


def above_floor(objs, size=20.0):
    """Coupe tout ce qui passe sous le sol (z < 0) : une pièce enfouie ne se dessine pas sous la ligne de sol."""
    cut = lib.box('sol_coupe', (-size, -size, 0.0), (size, size, size))
    for o in objs:
        boolean(o, cut, 'INTERSECT'); apply_modifiers(o)
    bpy.data.objects.remove(cut)
    return [o for o in objs if len(o.data.polygons)]


def decimated(objs, ratio):
    """Ajoute un allègement (vues au trait seulement) ; renvoie les modificateurs pour les retirer ensuite."""
    mods = []
    for o in objs:
        if o.type != 'MESH': continue
        m = o.modifiers.new('allege', 'DECIMATE'); m.ratio = ratio; mods.append((o, m))
    return mods


def crop_box(obj, lo, hi):
    """Garde la partie d'un maillage comprise dans la boîte [lo, hi] (monde), par une intersection booléenne."""
    cut = lib.box(obj.name + '_boite', lo, hi)
    m = obj.modifiers.new('decoupe', 'BOOLEAN'); m.operation = 'INTERSECT'; m.object = cut; m.solver = 'EXACT'
    cut.hide_render = True; cut.hide_viewport = True
    return cut


def dark_wet(mat, darken=0.7, rough_mul=0.6):
    """Bois ou roche mouillés : plus sombres et plus brillants (multiplie la couleur et la rugosité)."""
    nt = mat.node_tree; N, Lk = nt.nodes, nt.links
    p = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    for sock, k in ((p.inputs['Base Color'], darken), (p.inputs['Roughness'], rough_mul)):
        if sock.is_linked:
            src = sock.links[0].from_socket
            mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
            Lk.new(src, lib.sock(mul.inputs, 'A', 'RGBA')); lib.sock(mul.inputs, 'B', 'RGBA').default_value = (k, k, k, 1)
            Lk.new(lib.sock(mul.outputs, 'Result', 'RGBA'), sock)
        else:
            dv = sock.default_value
            sock.default_value = (dv[0] * k, dv[1] * k, dv[2] * k, 1) if hasattr(dv, '__len__') else dv * k


def islands(bm):
    """Les îlots d'un bmesh (pièces qu'aucune arête ne relie) : une liste de sommets par îlot."""
    bm.verts.ensure_lookup_table()
    seen, out = set(), []
    for v in bm.verts:
        if v.index in seen: continue
        stack, comp = [v], []; seen.add(v.index)
        while stack:
            a = stack.pop(); comp.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in seen: seen.add(b.index); stack.append(b)
        out.append(comp)
    return out


def drop_islands(obj, test):
    """Retire d'un maillage les îlots dont la boîte monde vérifie test(lo, hi) : la figure de proue d'origine,
    les cordages d'un gréement. Renvoie les boîtes (lo, hi) des îlots retirés."""
    mw = obj.matrix_world
    bm = bmesh.new(); bm.from_mesh(obj.data)
    gone, boxes = [], []
    for comp in islands(bm):
        ps = [mw @ v.co for v in comp]
        lo = Vector((min(p.x for p in ps), min(p.y for p in ps), min(p.z for p in ps)))
        hi = Vector((max(p.x for p in ps), max(p.y for p in ps), max(p.z for p in ps)))
        if test(lo, hi): gone.extend(comp); boxes.append((lo, hi))
    bmesh.ops.delete(bm, geom=gone, context='VERTS')
    bm.to_mesh(obj.data); bm.free()
    return boxes


def break_along(obj, p, axis, size=0.5, amp=0.05, seed=0, res=0.012, mat=None):
    """Casse un espar (beaupré, mât) : ce qui dépasse le point p dans le sens axis disparaît, la cassure est
    déchiquetée. Le coupoir ne touche que ce qui est à moins de size de l'axe."""
    p, axis = Vector(p), Vector(axis).normalized()
    cut = jagged_cutter(obj.name + '_brise', 0.0, size, amp, seed, res)
    cut.matrix_world = Matrix.Translation(p) @ Vector((1, 0, 0)).rotation_difference(axis).to_matrix().to_4x4()
    if mat: cut.data.materials.append(mat)
    boolean(obj, cut, 'DIFFERENCE'); apply_modifiers(obj)
    bpy.data.objects.remove(cut)
    # le bout d'espar plus long que le coupoir reste en l'air, détaché : il tombe aussi
    def beyond(lo, hi):
        c = (lo + hi) / 2; d = c - p
        return all((Vector((x, y, z)) - p).dot(axis) > 0 for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)) \
            and (d - axis * d.dot(axis)).length < 3 * size
    drop_islands(obj, beyond)
    return obj


def frame_tight(cam, objs, az, el, margin=0.05):
    """Comme lib.frame, mais cadré sur l'enveloppe convexe des sommets et non sur la boîte englobante : une pièce
    basse et étalée (une plage, un banc de sable) ne laisse plus une bande vide sous elle."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    for o in objs:
        if o.type != 'MESH': continue
        oe = o.evaluated_get(dg); me = oe.to_mesh()
        for v in me.vertices: bm.verts.new(o.matrix_world @ v.co)
        oe.to_mesh_clear()
    hull = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    pts = [v.co.copy() for v in hull['geom'] if isinstance(v, bmesh.types.BMVert)]
    bm.free()
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c = (lo + hi) / 2
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    dist = max((p - c).length for p in pts) / math.tan(cam.data.angle / 2) * 1.2
    cam.data.shift_x = cam.data.shift_y = 0
    for _ in range(8):
        cam.location = c + d * dist; lib.look_at(cam, c); bpy.context.view_layer.update()
        q = [world_to_camera_view(sc, cam, p) for p in pts]
        x0, x1 = min(p.x for p in q), max(p.x for p in q); y0, y1 = min(p.y for p in q), max(p.y for p in q)
        k = max((x1 - x0) / (1 - 2 * margin), (y1 - y0) / (1 - 2 * margin))
        Wr, Hr = sc.render.resolution_x, sc.render.resolution_y; m = max(Wr, Hr)
        cam.data.shift_x += ((x0 + x1) / 2 - 0.5) * Wr / m
        cam.data.shift_y += ((y0 + y1) / 2 - 0.5) * Hr / m
        dist *= k
    return cam


def sand_bank(name, L, W, height, mat, seed=0, rings=48, segs=240, shoulder=0.25, wob=0.10, bumps=0.25):
    """Banc de sable fermé, le socle d'une pièce : contour organique (ellipse bruitée), dessus bosselé, bord en
    talus arrondi qui descend jusqu'au sol. Pas un drap au bord déchiré : son dessous ne se voit jamais."""
    import random
    rnd = random.Random(seed); off = Vector((rnd.uniform(0, 50), rnd.uniform(0, 50), 0))
    a0, b0 = L / 2, W / 2
    def rim(a):
        u = Vector((math.cos(a), math.sin(a), 0))
        return 1 + wob * (noise.noise(u * 1.2 + off) + 0.5 * noise.noise(u * 3.1 + off + Vector((0, 0, 7))))
    def zt(x, y, de):
        t = max(0.0, min(1.0, de / shoulder))
        prof = math.sin(t * math.pi / 2) ** 0.6                 # quart arrondi : raide au pied, à plat sur le dessus
        return height * prof * (1 + bumps * noise.noise(Vector((x * 0.9, y * 0.9, 2.0)) + off)), t
    verts, wts, faces = [(0.0, 0.0, zt(0, 0, 9.0)[0])], [1.0], []
    for i in range(1, rings + 1):
        s = math.sin(math.pi / 2 * i / rings)                  # anneaux serrés vers le bord : talus lisse
        for j in range(segs):
            a = 2 * math.pi * j / segs; r = rim(a)
            ex, ey = a0 * r * math.cos(a), b0 * r * math.sin(a)
            z, t = zt(ex * s, ey * s, (1 - s) * math.hypot(ex, ey))
            verts.append((ex * s, ey * s, z)); wts.append(t)
    for j in range(segs): faces.append((0, 1 + j, 1 + (j + 1) % segs))
    for i in range(rings - 1):
        r0, r1 = 1 + i * segs, 1 + (i + 1) * segs
        for j in range(segs):
            faces.append((r0 + j, r1 + j, r1 + (j + 1) % segs, r0 + (j + 1) % segs))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces)
    for p in me.polygons: p.use_smooth = True
    o = lib.link(bpy.data.objects.new(name, me)); me.materials.append(mat)
    vg = o.vertex_groups.new(name='grain')
    for k, w in enumerate(wts): vg.add([k], w, 'REPLACE')
    tex = bpy.data.textures.new(name + '_grain', 'CLOUDS'); tex.noise_scale = 0.08; tex.noise_depth = 3
    d = o.modifiers.new('grain', 'DISPLACE'); d.texture = tex; d.strength = height * 0.10; d.mid_level = 0.5; d.vertex_group = 'grain'
    return o


def boundary_loops(bm):
    """Les contours d'un bmesh ouvert, chacun en liste ordonnée d'indices de sommets."""
    bm.verts.ensure_lookup_table()
    nxt = {}
    for e in bm.edges:
        if not e.is_boundary: continue
        a, b = e.verts[0].index, e.verts[1].index
        nxt.setdefault(a, []).append(b); nxt.setdefault(b, []).append(a)
    seen, loops = set(), []
    for v0 in nxt:
        if v0 in seen: continue
        loop, prev, cur = [v0], None, v0; seen.add(v0)
        while True:
            cand = [w for w in nxt[cur] if w != prev and w not in seen]
            if not cand: break
            prev, cur = cur, cand[0]; loop.append(cur); seen.add(cur)
        loops.append(loop)
    return loops


def talus_skirt(objs, mat, width=0.12, rings=8, seed=0, name='talus'):
    """Ferme le bord d'un sol en drap (scan de sable) : du contour extérieur part un talus arrondi qui descend
    jusqu'au sol en quart d'ellipse. Le dessous sombre du drap ne se voit plus ; le socle a une épaisseur."""
    import random
    rnd = random.Random(seed); off = Vector((rnd.uniform(0, 50), rnd.uniform(0, 50), 0))
    bm = bmesh.new()
    for o in objs:
        if o.type != 'MESH': continue
        me = o.data.copy(); me.transform(o.matrix_world); bm.from_mesh(me); bpy.data.meshes.remove(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    loops = boundary_loops(bm)
    bm.verts.ensure_lookup_table()
    def area(l):
        xs = [bm.verts[i].co.x for i in l]; ys = [bm.verts[i].co.y for i in l]
        return (max(xs) - min(xs)) * (max(ys) - min(ys))
    P = [bm.verts[i].co.copy() for i in max(loops, key=area)]   # le contour extérieur, pas les trous
    bm.free()
    n = len(P); c = sum(P, Vector()) / n
    N = []
    for i in range(n):
        t = P[(i + 3) % n] - P[(i - 3) % n]
        v = Vector((t.y, -t.x, 0)); out = Vector((P[i].x - c.x, P[i].y - c.y, 0))
        v = v.normalized() if v.length > 1e-9 else out.normalized()
        N.append(v if v.dot(out) >= 0 else -v)
    for _ in range(4):                                         # le contour d'un scan est en dents de scie
        N = [(N[(i - 1) % n] + 2 * N[i] + N[(i + 1) % n]).normalized() for i in range(n)]
    verts, faces = [], []
    for i in range(n):
        w = width * (1 + 0.3 * noise.noise(Vector((P[i].x * 2.0, P[i].y * 2.0, 0)) + off))
        for k in range(rings + 1):
            th = math.pi / 2 * k / rings
            p = P[i] + N[i] * w * math.sin(th)
            verts.append((p.x, p.y, max(P[i].z * math.cos(th), 0.0008)))   # le pied reste à un poil du sol : pas de scintillement
    R = rings + 1
    for i in range(n):
        j = (i + 1) % n
        for k in range(rings):
            faces.append((i * R + k, j * R + k, j * R + k + 1, i * R + k + 1))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces)
    for p in me.polygons: p.use_smooth = True
    o = lib.link(bpy.data.objects.new(name, me)); me.materials.append(mat)
    return o
