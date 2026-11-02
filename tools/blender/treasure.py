# Le trésor : pièces d'or tirées de photos de vraies pièces (Smithsonian, domaine public), tas de pièces
# semées par Geometry Nodes sur une surface, gemmes taillées, colliers de perles.
import bpy, bmesh, math, os, random
import numpy as np
from mathutils import Vector, Matrix
import lib

GOLD = (1.0, 0.766, 0.336)          # réflectance de l'or, linéaire


_sock = lib.sock


def coin_faces(img):
    """Cercle de chaque face (gauche, droite) d'une photo de pièce sur fond noir : (cu, cv, ru, rv) en UV."""
    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32); img.pixels.foreach_get(px)
    lum = px.reshape(h, w, 4)[..., :3].mean(axis=2)
    out = []
    for x0, x1 in ((0, w // 2), (w // 2, w)):
        ys, xs = np.nonzero(lum[:, x0:x1] > 0.06)
        xa, xb = np.percentile(xs, [0.3, 99.7]); ya, yb = np.percentile(ys, [0.3, 99.7])
        out.append(((x0 + (xa + xb) / 2) / w, (ya + yb) / 2 / h, (xb - xa) / 2 / w, (yb - ya) / 2 / h))
    return out


def coin_material(name, img):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N.get('Principled BSDF')
    tx = N.new('ShaderNodeTexImage'); tx.image = img; tx.interpolation = 'Cubic'
    bw = N.new('ShaderNodeRGBToBW'); L.new(tx.outputs['Color'], bw.inputs['Color'])
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs['Factor'].default_value = 0.45
    L.new(tx.outputs['Color'], _sock(mix.inputs, 'A', 'RGBA')); _sock(mix.inputs, 'B', 'RGBA').default_value = (*GOLD, 1)
    L.new(_sock(mix.outputs, 'Result', 'RGBA'), p.inputs['Base Color'])
    p.inputs['Metallic'].default_value = 1.0
    # creux plus mats (crasse, patine), reliefs polis par les doigts
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.1; mr.inputs['From Max'].default_value = 0.7
    mr.inputs['To Min'].default_value = 0.30; mr.inputs['To Max'].default_value = 0.10
    L.new(bw.outputs['Val'], mr.inputs['Value']); L.new(mr.outputs['Result'], p.inputs['Roughness'])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 1.0; bump.inputs['Distance'].default_value = 0.0005
    L.new(bw.outputs['Val'], bump.inputs['Height']); L.new(bump.outputs['Normal'], p.inputs['Normal'])
    return m


def coin(name, photo, d_mm, t_mm=2.4, seg=72, edge_mat=None):
    """Une pièce : disque à listel chanfreiné, l'avers et le revers mappés sur les deux faces de la photo."""
    img = bpy.data.images.load(photo, check_existing=True)
    front, back = coin_faces(img)
    me = bpy.data.meshes.new(name); bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
    R = d_mm / 2000; t = t_mm / 2000; rb = R * 0.955; ch = 0.00035
    ang = [2 * math.pi * i / seg for i in range(seg)]
    ring = lambda r, z: [bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for a in ang]
    ct, cb = bm.verts.new((0, 0, t)), bm.verts.new((0, 0, -t))
    t1, t2, b2, b1 = ring(rb, t), ring(R, t - ch), ring(R, -t + ch), ring(rb, -t)
    def uv(face, circ, mirror):
        cu, cv, ru, rv = circ
        for lp in face.loops:
            x, y = lp.vert.co.x / R, lp.vert.co.y / R
            lp[uvl].uv = (cu + (-x if mirror else x) * ru, cv + y * rv)
    for i in range(seg):
        j = (i + 1) % seg
        f = bm.faces.new((ct, t1[i], t1[j])); f.material_index = 0; uv(f, front, False)
        f = bm.faces.new((t1[i], t2[i], t2[j], t1[j])); f.material_index = 0; uv(f, front, False); f.smooth = True
        f = bm.faces.new((t2[i], b2[i], b2[j], t2[j])); f.material_index = 1; f.smooth = True
        f = bm.faces.new((b2[i], b1[i], b1[j], b2[j])); f.material_index = 0; uv(f, back, True); f.smooth = True
        f = bm.faces.new((cb, b1[j], b1[i])); f.material_index = 0; uv(f, back, True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    me.materials.append(coin_material(name + '_faces', img))
    me.materials.append(edge_mat or lib.principled('or_tranche', GOLD, 1.0, 0.3))
    return bpy.data.objects.new(name, me)


def coin_set(photos, coll_name='pieces'):
    """Collection de modèles de pièces, posée loin sous le sol (elle ne sert que de source aux instances)."""
    coll = bpy.data.collections.new(coll_name); bpy.context.scene.collection.children.link(coll)
    for k, (path, d) in enumerate(photos):
        o = coin(f'piece_{k}', path, d)
        coll.objects.link(o); o.location = (k * 0.1, 0, -20)
    return coll


def heightfield(name, x0, x1, y0, y1, step, fz, keep=None, mat=None):
    """Surface z = fz(x, y) en mètres sur un quadrillage ; keep(x, y) faux supprime la facette (découpe)."""
    nx, ny = max(2, round((x1 - x0) / step)), max(2, round((y1 - y0) / step))
    bm = bmesh.new()
    V = [[bm.verts.new((x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, 0)) for i in range(nx + 1)] for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx):
            q = (V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i])
            c = sum((v.co for v in q), Vector()) / 4
            if keep is None or keep(c.x, c.y): bm.faces.new(q)
    for v in list(bm.verts):
        if not v.link_faces: bm.verts.remove(v)
    for v in bm.verts: v.co.z = fz(v.co.x, v.co.y)
    for f in bm.faces: f.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = lib.link(bpy.data.objects.new(name, me))
    if mat: me.materials.append(mat)
    return o


def scatter(obj, coll, spacing, layers=((0.0, 0),), tilt=0.55, scale=(0.94, 1.06), keep_surface=True, seed=1, density=None):
    """Sème les pièces de la collection sur la surface : Poisson à espacement mini, alignées sur la normale,
    inclinées au hasard, en plusieurs couches décalées le long de la normale (offset m, graine).
    density : nom d'un groupe de sommets qui module la densité (1 = plein, 0 = rien)."""
    ng = bpy.data.node_groups.new('semis_' + obj.name, 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N, L = ng.nodes, ng.links
    gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput')
    join = N.new('GeometryNodeJoinGeometry')
    if keep_surface: L.new(gi.outputs[0], join.inputs[0])
    ci = N.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = coll
    ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
    n_models = len(coll.objects)
    for k, layer in enumerate(layers):
        off, s2 = layer[0], layer[1]; tl = layer[2] if len(layer) > 2 else tilt
        d = N.new('GeometryNodeDistributePointsOnFaces'); d.distribute_method = 'POISSON'
        d.inputs['Distance Min'].default_value = spacing; d.inputs['Density Max'].default_value = 4.0 / (spacing * spacing)
        d.inputs['Seed'].default_value = seed * 10 + k + s2
        L.new(gi.outputs[0], d.inputs['Mesh'])
        if density:
            na = N.new('GeometryNodeInputNamedAttribute'); na.data_type = 'FLOAT'; na.inputs['Name'].default_value = density
            L.new(_sock(na.outputs, 'Attribute', 'VALUE'), d.inputs['Density Factor'])
        sp = N.new('GeometryNodeSetPosition'); L.new(d.outputs['Points'], sp.inputs['Geometry'])
        vm = N.new('ShaderNodeVectorMath'); vm.operation = 'SCALE'
        L.new(d.outputs['Normal'], vm.inputs[0]); _sock(vm.inputs, 'Scale', 'VALUE').default_value = off
        L.new(vm.outputs['Vector'], sp.inputs['Offset'])
        rv = N.new('FunctionNodeRandomValue'); rv.data_type = 'FLOAT_VECTOR'
        _sock(rv.inputs, 'Min', 'VECTOR').default_value = (-tl, -tl, 0)
        _sock(rv.inputs, 'Max', 'VECTOR').default_value = (tl, tl, 2 * math.pi)
        _sock(rv.inputs, 'Seed', 'INT').default_value = seed * 100 + k
        er = N.new('FunctionNodeEulerToRotation'); L.new(_sock(rv.outputs, 'Value', 'VECTOR'), er.inputs[0])
        rr = N.new('FunctionNodeRotateRotation'); rr.rotation_space = 'LOCAL'
        L.new(d.outputs['Rotation'], rr.inputs['Rotation']); L.new(er.outputs[0], rr.inputs['Rotate By'])
        ii = N.new('FunctionNodeRandomValue'); ii.data_type = 'INT'
        _sock(ii.inputs, 'Min', 'INT').default_value = 0; _sock(ii.inputs, 'Max', 'INT').default_value = n_models - 1
        _sock(ii.inputs, 'Seed', 'INT').default_value = seed * 1000 + k
        rs = N.new('FunctionNodeRandomValue'); rs.data_type = 'FLOAT'
        _sock(rs.inputs, 'Min', 'VALUE').default_value = scale[0]; _sock(rs.inputs, 'Max', 'VALUE').default_value = scale[1]
        _sock(rs.inputs, 'Seed', 'INT').default_value = seed * 10000 + k
        inst = N.new('GeometryNodeInstanceOnPoints')
        L.new(sp.outputs['Geometry'], inst.inputs['Points']); L.new(ci.outputs[0], inst.inputs['Instance'])
        inst.inputs['Pick Instance'].default_value = True
        L.new(_sock(ii.outputs, 'Value', 'INT'), inst.inputs['Instance Index'])
        L.new(rr.outputs[0], inst.inputs['Rotation']); L.new(_sock(rs.outputs, 'Value', 'VALUE'), inst.inputs['Scale'])
        L.new(inst.outputs['Instances'], join.inputs[0])
    L.new(join.outputs[0], go.inputs[0])
    mod = obj.modifiers.new('semis', 'NODES'); mod.node_group = ng
    return mod


def stack(coll, base, n, seed=0, lean=0.0):
    """Une pile de n pièces posées l'une sur l'autre, un peu décalées."""
    rnd = random.Random(seed); objs = []
    src = list(coll.objects)
    z = base.z
    for i in range(n):
        s = rnd.choice(src)
        o = lib.link(bpy.data.objects.new(f'pile_{seed}_{i}', s.data))
        t = s.dimensions.z
        o.location = (base.x + rnd.uniform(-0.002, 0.002) + lean * i * t, base.y + rnd.uniform(-0.002, 0.002), z + t / 2)
        o.rotation_euler = (rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03), rnd.uniform(0, 6.283))
        z += t * 0.98; objs.append(o)
    return objs


def gem(name, r_mm, color, ior=1.76, facets=8, seed=0):
    """Gemme taille ancienne : table, couronne, rondiste, pavillon à colette."""
    R = r_mm / 1000
    # (rayon, hauteur, décalage angulaire en demi-pas) : table, couronne, rondiste haut et bas
    prof = [(0.56 * R, 0.62 * R, 0), (0.86 * R, 0.40 * R, 1), (R, 0.06 * R, 0), (R, -0.02 * R, 0)]
    bm = bmesh.new()
    rings = [[bm.verts.new((r * math.cos(math.pi / facets * o + 2 * math.pi * i / facets), r * math.sin(math.pi / facets * o + 2 * math.pi * i / facets), z)) for i in range(facets)] for r, z, o in prof]
    culet = bm.verts.new((0, 0, -0.78 * R))
    bm.faces.new(rings[0])
    for a, b in zip(rings[:-1], rings[1:]):
        for i in range(facets):
            j = (i + 1) % facets
            bm.faces.new((a[i], b[i], b[j], a[j]))
    for i in range(facets):
        bm.faces.new((rings[-1][i], culet, rings[-1][(i + 1) % facets]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    m = bpy.data.materials.new(name + '_m'); m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*color, 1); p.inputs['Transmission Weight'].default_value = 1.0
    p.inputs['IOR'].default_value = ior; p.inputs['Roughness'].default_value = 0.0
    me.materials.append(m)
    return lib.link(bpy.data.objects.new(name, me))


def pearls(name, pts, d_mm=9, color=(0.92, 0.89, 0.84)):
    """Collier : des perles enfilées le long d'une polyligne (points en mètres)."""
    P = [Vector(p) for p in pts]
    seg = [(P[i], P[i + 1]) for i in range(len(P) - 1)]
    total = sum((b - a).length for a, b in seg); n = int(total / (d_mm / 1000 * 1.02))
    m = lib.principled(name + '_m', color, 0.0, 0.18, **{'Coat Weight': 1.0, 'Coat Roughness': 0.08,
                                                       'Thin Film Thickness': 380.0, 'Sheen Weight': 0.3})
    bm = bmesh.new()
    for k in range(n):
        s = total * (k + 0.5) / n
        for a, b in seg:
            l = (b - a).length
            if s <= l:
                c = a + (b - a) * (s / l); break
            s -= l
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=d_mm / 2000 * 0.97, matrix=Matrix.Translation(c))
    for f in bm.faces: f.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    return lib.link(bpy.data.objects.new(name, me))
