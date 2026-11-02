# Outils communs des scènes de décor : charger un modèle de bibliothèque, le mettre à nos cotes,
# l'éclairer en studio (HDRI Poly Haven), cadrer, rendre une vue 3/4 et les vues au trait du plan.
# Blender en mètres, Z vers le haut, la face de la pièce regarde -Y.
import bpy, os, sys, math, json
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
DL = os.path.join(ROOT, 'assets', 'downloads')


def args():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out, i = {}, 0
    while i < len(argv):
        if argv[i].startswith('--'):
            k = argv[i][2:]
            if i + 1 < len(argv) and not argv[i + 1].startswith('--'): out[k] = argv[i + 1]; i += 2
            else: out[k] = True; i += 1
        else: i += 1
    return out


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def ph(asset_id):
    """Chemin du fichier principal d'un asset Poly Haven téléchargé par tools/assets/polyhaven.js."""
    d = os.path.join(DL, 'polyhaven', asset_id)
    for f in sorted(os.listdir(d)):
        if f.endswith(('.gltf', '.glb', '.hdr', '.exr')): return os.path.join(d, f)
    raise FileNotFoundError(asset_id)


def link(o, coll=None):
    (coll or bpy.context.scene.collection).objects.link(o)
    return o


def bbox(objs):
    lo = Vector((1e9, 1e9, 1e9)); hi = Vector((-1e9, -1e9, -1e9))
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        if o.type != 'MESH': continue
        oe = o.evaluated_get(dg)
        for c in oe.bound_box:
            p = oe.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, p)); hi = Vector(map(max, hi, p))
    return lo, hi


class Piece:
    """Un modèle importé, accroché à une racine vide qu'on oriente, met à l'échelle et pose."""
    def __init__(self, root, objs):
        self.root, self.objs = root, objs

    @property
    def meshes(self): return [o for o in self.objs if o.type == 'MESH']

    def part(self, name):
        return next(o for o in self.objs if o.name == name or o.name.startswith(name))

    def bbox(self):
        bpy.context.view_layer.update()
        return bbox(self.meshes)

    def rotz(self, deg):
        self.root.rotation_euler.z += math.radians(deg); bpy.context.view_layer.update(); return self

    def fit(self, axis, mm):
        lo, hi = self.bbox(); i = 'LWH'.index(axis)
        self.root.scale = self.root.scale * ((mm / 1000.0) / (hi[i] - lo[i]))
        bpy.context.view_layer.update(); return self

    def scale(self, k):
        self.root.scale = self.root.scale * k; bpy.context.view_layer.update(); return self

    def ground(self, x=0.0, y=0.0, z=0.0):
        """Centre la boîte en plan sur (x, y) et pose son point bas à z."""
        lo, hi = self.bbox()
        self.root.location += Vector((x - (lo.x + hi.x) / 2, y - (lo.y + hi.y) / 2, z - lo.z))
        bpy.context.view_layer.update(); return self

    def at(self, loc, rot=(0, 0, 0)):
        self.root.location = loc; self.root.rotation_euler = [math.radians(a) for a in rot]
        bpy.context.view_layer.update(); return self


def load(path, name):
    before = set(bpy.data.objects)
    ext = os.path.splitext(path)[1].lower()
    if ext in ('.glb', '.gltf'): bpy.ops.import_scene.gltf(filepath=path)
    elif ext == '.fbx': bpy.ops.import_scene.fbx(filepath=path)
    elif ext == '.obj': bpy.ops.wm.obj_import(filepath=path)
    elif ext == '.stl': bpy.ops.wm.stl_import(filepath=path)
    elif ext == '.ply': bpy.ops.wm.ply_import(filepath=path)
    else: raise SystemExit('format non pris en charge : ' + ext)
    new = [o for o in bpy.data.objects if o not in before]
    root = link(bpy.data.objects.new(name, None))
    for o in new:
        if o.parent is None: o.parent = root
    bpy.context.view_layer.update()
    return Piece(root, new)


def rotate_about(obj, pivot, axis, deg):
    """Tourne un objet autour d'un axe du monde passant par pivot (charnière, gond)."""
    R = Matrix.Rotation(math.radians(deg), 4, axis)
    obj.matrix_world = Matrix.Translation(pivot) @ R @ Matrix.Translation(-pivot) @ obj.matrix_world
    bpy.context.view_layer.update()


def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


# ---------- studio ----------
def studio(hdri='studio_small_09', strength=1.0, rot=0.0):
    w = bpy.data.worlds.new('studio'); bpy.context.scene.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    co = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(rot))
    tx = nt.nodes.new('ShaderNodeTexEnvironment'); tx.image = bpy.data.images.load(ph(hdri))
    bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = strength
    out = nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(co.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], tx.inputs['Vector'])
    nt.links.new(tx.outputs['Color'], bg.inputs['Color']); nt.links.new(bg.outputs['Background'], out.inputs['Surface'])
    return bg


def area(name, loc, target, power, size, color=(1, 1, 1)):
    L = bpy.data.lights.new(name, 'AREA'); L.energy = power; L.size = size; L.color = color
    o = link(bpy.data.objects.new(name, L)); o.location = loc; look_at(o, target)
    return o


def shadow_catcher(size=12.0, z=0.0):
    me = bpy.data.meshes.new('floor')
    s = size / 2
    me.from_pydata([(-s, -s, z), (s, -s, z), (s, s, z), (-s, s, z)], [], [(0, 1, 2, 3)])
    o = link(bpy.data.objects.new('floor', me)); o.is_shadow_catcher = True
    return o


def gpu():
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX', 'CUDA'):
        try:
            prefs.compute_device_type = t; prefs.get_devices()
            if any(d.type == t for d in prefs.devices):
                for d in prefs.devices: d.use = d.type == t
                bpy.context.scene.cycles.device = 'GPU'
                return t
        except Exception: pass
    return 'CPU'


def cycles(w, h, samples=256, transparent=True, threshold=0.01, view='Khronos PBR Neutral', exposure=0.0):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; dev = gpu()
    sc.cycles.samples = samples; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = threshold
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 16; sc.cycles.glossy_bounces = 8; sc.cycles.transmission_bounces = 16
    sc.render.film_transparent = transparent
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    sc.view_settings.view_transform = view; sc.view_settings.exposure = exposure
    return dev


def camera(lens=60):
    cd = bpy.data.cameras.new('cam'); cd.lens = lens
    cam = link(bpy.data.objects.new('cam', cd)); bpy.context.scene.camera = cam
    return cam


def frame(cam, objs, az, el, margin=0.05, extra=()):
    """Place la caméra en azimut / élévation (degrés, 0 = de face) et la recule juste assez pour cadrer
    la boîte des objets (plus des points en plus), centrée par décentrement d'objectif."""
    sc = bpy.context.scene
    lo, hi = bbox(objs)
    pts = [Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)] + [Vector(p) for p in extra]
    c = sum(pts, Vector()) / len(pts)
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    R = max((p - c).length for p in pts)
    dist = R / math.tan(cam.data.angle / 2) * 1.2
    cam.data.shift_x = cam.data.shift_y = 0
    for _ in range(6):
        cam.location = c + d * dist; look_at(cam, c); bpy.context.view_layer.update()
        q = [world_to_camera_view(sc, cam, p) for p in pts]
        x0, x1 = min(p.x for p in q), max(p.x for p in q); y0, y1 = min(p.y for p in q), max(p.y for p in q)
        k = max((x1 - x0) / (1 - 2 * margin), (y1 - y0) / (1 - 2 * margin))
        W, H = sc.render.resolution_x, sc.render.resolution_y; m = max(W, H)
        cam.data.shift_x += ((x0 + x1) / 2 - 0.5) * W / m
        cam.data.shift_y += ((y0 + y1) / 2 - 0.5) * H / m
        dist *= k
    return cam


def render(path, white=False):
    """Rend l'image ; white : écrit aussi <nom>-blanc.png, le rendu posé sur fond blanc comme dans le dossier."""
    sc = bpy.context.scene
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    if white:
        import numpy as np
        im = bpy.data.images.load(path, check_existing=False); w, h = im.size
        px = np.empty(w * h * 4, dtype=np.float32); im.pixels.foreach_get(px); px = px.reshape(-1, 4)
        a = px[:, 3:4]; px[:, :3] = px[:, :3] * a + (1 - a); px[:, 3] = 1
        out = bpy.data.images.new('blanc', w, h, alpha=False); out.pixels.foreach_set(px.ravel())
        out.filepath_raw = path[:-4] + '-blanc.png'; out.file_format = 'PNG'; out.save()


def sock(sockets, name, kind=None):
    """Le socket de ce nom (et de ce type) : plusieurs nœuds ont un jeu de sockets par type de donnée."""
    for s in sockets:
        if s.name == name and (kind is None or s.type == kind) and s.enabled: return s
    for s in sockets:
        if s.name == name and (kind is None or s.type == kind): return s
    raise KeyError(name)


def detach(o):
    """Sort une pièce de son modèle sans la déplacer ; rotations en Euler (le glTF importe en quaternions)."""
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw; o.rotation_mode = 'XYZ'
    return o


def tint_wood(mat, tint):
    """Assombrit et réchauffe le bois d'un matériau glTF sans toucher au métal (masque : la carte metallic)."""
    nt = mat.node_tree; N, Lk = nt.nodes, nt.links
    p = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); bc = p.inputs['Base Color']
    if not bc.is_linked:
        bc.default_value = (*[a * b for a, b in zip(bc.default_value[:3], tint)], 1); return
    src = bc.links[0].from_socket
    mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    Lk.new(src, sock(mul.inputs, 'A', 'RGBA')); sock(mul.inputs, 'B', 'RGBA').default_value = (*tint, 1)
    out = sock(mul.outputs, 'Result', 'RGBA')
    met = p.inputs['Metallic']
    if met.is_linked:
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'
        Lk.new(met.links[0].from_socket, mx.inputs['Factor'])
        Lk.new(out, sock(mx.inputs, 'A', 'RGBA')); Lk.new(src, sock(mx.inputs, 'B', 'RGBA'))
        out = sock(mx.outputs, 'Result', 'RGBA')
    Lk.new(out, bc)


def pbr(name, asset, size_m=1.0, rot_deg=0.0, tint=None):
    """Matériau tiré d'une texture Poly Haven (diffuse, normale, arm ou rugosité), projetée en boîte
    à l'échelle réelle : size_m = côté couvert par une répétition de l'image."""
    d = os.path.join(DL, 'polyhaven', asset)
    f = {k: next((os.path.join(d, x) for x in sorted(os.listdir(d)) if k in x), None) for k in ('_diff_', '_nor_gl_', '_arm_', '_rough_')}
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N, Lk = nt.nodes, nt.links
    p = N.get('Principled BSDF')
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1 / size_m,) * 3; mp.inputs['Rotation'].default_value = (0, 0, math.radians(rot_deg))
    Lk.new(tc.outputs['Object'], mp.inputs['Vector'])
    def tex(path, color=True):
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True)
        if not color: t.image.colorspace_settings.name = 'Non-Color'
        t.projection = 'BOX'; t.projection_blend = 0.2
        Lk.new(mp.outputs['Vector'], t.inputs['Vector']); return t
    col = tex(f['_diff_']).outputs['Color']
    if tint:
        mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
        Lk.new(col, sock(mul.inputs, 'A', 'RGBA')); sock(mul.inputs, 'B', 'RGBA').default_value = (*tint, 1)
        col = sock(mul.outputs, 'Result', 'RGBA')
    Lk.new(col, p.inputs['Base Color'])
    if f['_arm_']:
        sep = N.new('ShaderNodeSeparateColor'); Lk.new(tex(f['_arm_'], False).outputs['Color'], sep.inputs['Color'])
        Lk.new(sep.outputs['Green'], p.inputs['Roughness']); Lk.new(sep.outputs['Blue'], p.inputs['Metallic'])
    elif f['_rough_']:
        Lk.new(tex(f['_rough_'], False).outputs['Color'], p.inputs['Roughness'])
    if f['_nor_gl_']:
        nm = N.new('ShaderNodeNormalMap'); Lk.new(tex(f['_nor_gl_'], False).outputs['Color'], nm.inputs['Color'])
        Lk.new(nm.outputs['Normal'], p.inputs['Normal'])
    return m


def box(name, lo, hi, mat=None, bevel_mm=0.0):
    """Un pavé de lo à hi (mètres), chanfreiné si demandé."""
    x0, y0, z0 = lo; x1, y1, z1 = hi
    me = bpy.data.meshes.new(name)
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    me.from_pydata(v, [], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    o = link(bpy.data.objects.new(name, me))
    if mat: me.materials.append(mat)
    if bevel_mm:
        b = o.modifiers.new('chanfrein', 'BEVEL'); b.width = bevel_mm / 1000; b.segments = 2
    return o


# ---------- matériaux simples ----------
def principled(name, color, metallic=0.0, rough=0.5, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*color, 1); p.inputs['Metallic'].default_value = metallic
    p.inputs['Roughness'].default_value = rough
    for k, v in kw.items(): p.inputs[k].default_value = v
    return m


# ---------- vues au trait du plan ----------
# nom : (direction de regard, axe monde de l'horizontale image, son signe, axe de la verticale image)
# Premier dièdre : la vue de gauche regarde depuis -X, l'avant de la pièce (-Y) y tombe à droite.
VIEWS = {'front': ((0, 1, 0), 0, 1, 2), 'left': ((1, 0, 0), 1, -1, 2), 'top': ((0, 0, -1), 0, 1, 1)}


def marks_mm(**named):
    """Repères nommés pour les cotes du plan : la boîte monde (mm) de chaque groupe d'objets, ou un nombre en m."""
    out = {}
    for k, v in named.items():
        if isinstance(v, (int, float)): out[k] = round(v * 1000, 1); continue
        lo, hi = bbox(v if isinstance(v, (list, tuple)) else [v])
        out[k] = [round(c * 1000, 1) for c in (*lo, *hi)]
    return out


def line_views(out, objs, pxmm=1.0, views=('front', 'left', 'top'), hide=(), outw=None, detw=None, crease=140, marks=None,
               outline_only=()):
    """Vues orthographiques au trait (Freestyle), 1 px = 1/pxmm mm. Écrit <vue>.png et renvoie les repères
    (boîte monde en mm de chaque image) pour poser les cotes par-dessus ; marks : repères nommés (marks_mm).
    outline_only : objets tracés au contour seul (rocher scanné : ses milliers d'arêtes vives font un gribouillis)."""
    sc = bpy.context.scene
    for o in hide: o.hide_render = True
    for o in sc.objects:
        if o.type == 'LIGHT' or getattr(o, 'is_shadow_catcher', False): o.hide_render = True
    lo, hi = bbox(objs); size = hi - lo; center = (lo + hi) / 2
    sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
    sc.render.film_transparent = False
    w = bpy.data.worlds.new('blanc'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = 1.0
    white = bpy.data.materials.new('white'); white.use_nodes = True
    nt = white.node_tree; nt.nodes.clear()
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (1, 1, 1, 1)
    on = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], on.inputs[0])
    bpy.context.view_layer.material_override = white
    sc.view_settings.view_transform = 'Standard'
    sc.render.use_freestyle = True; sc.render.line_thickness_mode = 'ABSOLUTE'
    fs = bpy.context.view_layer.freestyle_settings; fs.crease_angle = math.radians(crease)
    OUTW = outw or 0.35 * 10 * pxmm; DETW = detw or 0.18 * 10 * pxmm   # 0,35 et 0,18 mm papier à 1:10
    for l in list(fs.linesets): fs.linesets.remove(l)
    def lineset(name, sil, crease_, wd, exclude=None):
        l = fs.linesets.new(name)
        l.select_by_visibility = True; l.visibility = 'VISIBLE'; l.select_by_edge_types = True
        l.select_silhouette = sil; l.select_border = sil; l.select_crease = crease_
        l.select_contour = sil; l.select_external_contour = sil
        if exclude is not None:
            l.select_by_collection = True; l.collection = exclude; l.collection_negation = 'EXCLUSIVE'
        if l.linestyle is None: l.linestyle = bpy.data.linestyles.new(name)
        l.linestyle.color = (0.07, 0.07, 0.07); l.linestyle.thickness = wd
    ex = None
    if outline_only:
        ex = bpy.data.collections.new('trait_contour'); sc.collection.children.link(ex)
        for o in outline_only:
            if o.name not in ex.objects: ex.objects.link(o)
    lineset('crease', False, True, DETW, ex); lineset('outline', True, False, OUTW)
    cam = sc.camera; cam.data.type = 'ORTHO'; cam.data.shift_x = cam.data.shift_y = 0
    meta = {'bbox_mm': [round(v * 1000, 1) for v in (*lo, *hi)], 'marks': marks or {}, 'views': {}}
    old = os.path.join(out, 'meta.json')
    if len(views) < 3 and os.path.exists(old):          # une vue refaite seule garde les autres
        with open(old) as f: meta['views'] = json.load(f).get('views', {})
    for name in views:
        dirv, ah, sh, av = VIEWS[name]
        wm, hm = size[ah], size[av]; pad = 0.04 * max(wm, hm)
        W, H = wm + 2 * pad, hm + 2 * pad
        pw, ph_ = max(8, round(W * 1000 * pxmm)), max(8, round(H * 1000 * pxmm))
        cam.data.ortho_scale = max(W, H)
        sc.render.resolution_x, sc.render.resolution_y = pw, ph_
        dv = Vector(dirv)
        cam.location = center - dv * (max(size) * 3)
        # repère caméra explicite : l'image monte selon Z (face, gauche) ou Y (dessus), elle regarde selon dv
        zc = -dv; yc = Vector((0, 1, 0)) if name == 'top' else Vector((0, 0, 1)); xc = yc.cross(zc)
        cam.rotation_euler = Matrix((xc, yc, zc)).transposed().to_euler()
        cam.data.clip_end = max(size) * 10
        render(os.path.join(out, name + '.png'))
        ch = center[ah] * sh
        meta['views'][name] = {'px': [pw, ph_], 'mm_per_px': round(1 / pxmm, 4), 'h_axis': 'XYZ'[ah], 'h_sign': sh,
                               'world_mm': [round((ch - W / 2) * 1000, 1), round((center[av] - H / 2) * 1000, 1),
                                            round((ch + W / 2) * 1000, 1), round((center[av] + H / 2) * 1000, 1)]}
    with open(os.path.join(out, 'meta.json'), 'w') as f: json.dump(meta, f, indent=1)
    return meta


# ---------- ce qu'aucune bibliothèque n'a : fers forgés, cordages, ponts de planches ----------
def verts_world(objs):
    dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in objs:
        if o.type != 'MESH': continue
        oe = o.evaluated_get(dg); M = oe.matrix_world
        out += [M @ v.co for v in oe.data.vertices]
    return out


def smooth_path(ctrl, step=0.01):
    """Catmull-Rom par les points de contrôle, échantillonné tous les step mètres environ."""
    P = [Vector(p) for p in ctrl]
    if len(P) < 3: P = [P[0], P[0].lerp(P[-1], 0.5), P[-1]]
    ext = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        n = max(2, int((p2 - p1).length / step))
        for j in range(n):
            t = j / n; t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-1])
    return out


def frames(pts, up=None):
    """Repère transporté le long d'un chemin (tangente, normale, binormale) sans retournement."""
    T = [(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(len(pts))]
    ref = Vector(up) if up else (Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0)))
    N = [(ref - T[0] * ref.dot(T[0])).normalized()]
    for i in range(1, len(pts)):
        n = N[-1] - T[i] * N[-1].dot(T[i])
        N.append(n.normalized() if n.length > 1e-6 else N[-1])
    return T, N, [t.cross(n) for t, n in zip(T, N)]


def sweep(name, pts, w, h, mat=None, up=None, closed=False):
    """Barre de section w x h (m) le long d'un chemin : fer plat, bande, jante. w suit la normale du repère."""
    T, N, B = frames(pts, up)
    me = bpy.data.meshes.new(name); V, F = [], []
    for p, n, b in zip(pts, N, B):
        for sn, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            V.append(p + n * (sn * w / 2) + b * (sb * h / 2))
    m = len(pts)
    for i in range(m - 1 + (1 if closed else 0)):
        a, c = i * 4, ((i + 1) % m) * 4
        for k in range(4): F.append((a + k, a + (k + 1) % 4, c + (k + 1) % 4, c + k))
    if not closed: F += [(3, 2, 1, 0), ((m - 1) * 4, (m - 1) * 4 + 1, (m - 1) * 4 + 2, (m - 1) * 4 + 3)]
    me.from_pydata(V, [], F); me.update()
    o = link(bpy.data.objects.new(name, me))
    if mat: me.materials.append(mat)
    bv = o.modifiers.new('arrondi', 'BEVEL'); bv.width = min(w, h) * 0.18; bv.segments = 2
    for poly in me.polygons: poly.use_smooth = True
    return o


def to_mesh(o):
    """Une courbe devient un maillage : sinon bbox, les repères du plan et marks_mm ne la voient pas."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    m = link(bpy.data.objects.new(o.name, me)); m.matrix_world = o.matrix_world.copy()
    bpy.data.objects.remove(o)
    return m


def tube(name, pts, r, mat=None, res=4):
    """Rond le long d'un chemin (tige, queue, hauban), rendu en maillage."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    cu.bevel_depth = r; cu.bevel_resolution = res; cu.use_fill_caps = True
    o = link(bpy.data.objects.new(name, cu))
    if mat: cu.materials.append(mat)
    return to_mesh(o)


def rope(name, pts, r, mat=None, strands=3, lay=3.2, seed=0):
    """Cordage commis à trois torons (chanvre, aussières) le long d'un chemin lissé : chaque toron tourne
    autour de l'axe, un tour tous les lay diamètres."""
    T, N, B = frames(pts)
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    s, acc = [0.0], 0.0
    for i in range(1, len(pts)): acc += (pts[i] - pts[i - 1]).length; s.append(acc)
    pitch = lay * 2 * r; rs = r * 0.52
    for k in range(strands):
        sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            a = 2 * math.pi * (s[i] / pitch + k / strands) + seed
            q = p + (N[i] * math.cos(a) + B[i] * math.sin(a)) * rs
            sp.points[i].co = (*q, 1)
    cu.bevel_depth = r * 0.56; cu.bevel_resolution = 3; cu.use_fill_caps = True
    o = link(bpy.data.objects.new(name, cu))
    if mat: cu.materials.append(mat)
    return to_mesh(o)


def cyl(name, p0, p1, r, mat=None, verts=32, bevel_mm=0.0):
    """Cylindre entre deux points (axe, broche, plateau, bouton)."""
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(p0 + p1) / 2)
    o = bpy.context.active_object; o.name = name
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    if mat: o.data.materials.append(mat)
    if bevel_mm:
        b = o.modifiers.new('chanfrein', 'BEVEL'); b.width = bevel_mm / 1000; b.segments = 2; b.limit_method = 'ANGLE'
    return o


def matte(mat, rough=0.85, metal=0.0):
    """Force rugosité et métal d'un matériau : une carte ARM trop lisse fait briller le bois comme du laiton
    sous la lampe principale, et un métal nu renvoie le studio en or."""
    p = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    for k, v in (('Roughness', rough), ('Metallic', metal)):
        for l in list(p.inputs[k].links): mat.node_tree.links.remove(l)
        p.inputs[k].default_value = v
    return mat


def lit(mat, rough=0.8):
    """Rend la lumière à un scan « sans ombrage » (glTF KHR_materials_unlit : émission et chemin de lumière) :
    il ne réagit pas aux lampes et sort plat, gris pierre. Sa texture devient la couleur d'un BSDF mat."""
    nt = mat.node_tree; N, Lk = nt.nodes, nt.links
    if any(n.type == 'BSDF_PRINCIPLED' for n in N): return mat
    tex = next(n for n in N if n.type == 'TEX_IMAGE'); out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
    for n in [n for n in N if n.type in ('EMISSION', 'LIGHT_PATH', 'BSDF_TRANSPARENT', 'MIX_SHADER')]: N.remove(n)
    p = N.new('ShaderNodeBsdfPrincipled'); p.inputs['Roughness'].default_value = rough
    Lk.new(tex.outputs['Color'], p.inputs['Base Color']); Lk.new(p.outputs['BSDF'], out.inputs['Surface'])
    return mat


def cut_below(o, z=0.0):
    """Coupe un maillage au plan horizontal z et jette ce qui est dessous (rocher enfoncé dans le sol).
    Un booléen sur un scan ouvert laisse un plan géant au sol : on coupe le maillage lui-même."""
    import bmesh
    detach(o); o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
    bm = bmesh.new(); bm.from_mesh(o.data)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z), plane_no=(0, 0, 1), clear_inner=True)
    bm.to_mesh(o.data); bm.free(); o.data.update()
    return o


def deck(name, x0, x1, y0, y1, z0, t, plank_w, mat, gap=0.006, ragged=0.03, seed=3, caulk=None, nails=None):
    """Fragment de pont : bordages le long de X, joints calfatés (bande sombre dessous), bouts irréguliers."""
    import random
    rnd = random.Random(seed); out = []
    n = max(1, round((y1 - y0) / plank_w)); pw = (y1 - y0) / n
    for i in range(n):
        a = x0 + rnd.uniform(0, ragged); b = x1 - rnd.uniform(0, ragged)
        yy0 = y0 + i * pw + gap / 2; yy1 = y0 + (i + 1) * pw - gap / 2
        o = box(f'{name}_{i}', (a, yy0, z0 + t * 0.12), (b, yy1, z0 + t), mat, bevel_mm=4)
        out.append(o)
        if nails:
            for xn in (a + 0.04, b - 0.04):
                for yn in (yy0 + pw * 0.28, yy1 - pw * 0.28):
                    out.append(cyl(f'{name}_clou', (xn, yn, z0 + t - 0.001), (xn, yn, z0 + t + 0.0025), 0.008, nails, verts=8))
    if caulk:
        out.append(box(name + '_calfat', (x0 + ragged, y0 + 0.002, z0), (x1 - ragged, y1 - 0.002, z0 + t * 0.85), caulk))
    return out
