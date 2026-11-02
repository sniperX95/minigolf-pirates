# Pièce 11, les tentacules. Trois bras du modèle « Octopus Tentacle » (Daniel Gryningstjerna, Sketchfab, CC BY 4.0)
# posés le long d'une courbe qui monte puis s'enroule en crosse, ventouses à l'intérieur, à trois hauteurs ;
# ils sortent d'un banc de sable et de galets (Poly Haven sand_rocks_small_01, CC0) qui fait le socle.
#   blender -b -Y --factory-startup -P tools/blender/scenes/tentacules.py -- [--size 2000x1500] [--samples 256] [--nolines] [--lines-only]
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy, math
from mathutils import Vector, Matrix
import lib, lib_epaves as E

A = lib.args()
OUT = os.path.abspath(A.get('out', os.path.join(lib.ROOT, 'out', 'blender', 'tentacules')))
os.makedirs(OUT, exist_ok=True)
W, H = [int(v) for v in A.get('size', '2000x1500').split('x')]
SAMPLES = int(A.get('samples', '256'))
SRC = os.path.join(lib.DL, 'sketchfab', '3227ddffbf3c4ade8825df70ccc17f2e', 'model.glb')
lib.reset()

# ---------- le socle : un banc de sable et de galets, ramené à 2000 de long ----------
sand = lib.load(lib.ph('sand_rocks_small_01'), 'socle').fit('L', 2000).ground()
ground = sand.meshes

# ---------- les bras : (nom, hauteur visée mm, enroulement °, inclinaison °, x, y, sens de la crosse °) ----------
ARMS = [
    ('bras_1', 1900, 380, 4, 0.02, 0.26, 16),
    ('bras_2', 1400, 330, 10, -0.58, -0.04, -89),
    ('bras_3', 900, 280, 14, 0.46, -0.32, -14),
]
skin = None
arms, bases = [], {}
for name, h_mm, curl, lean, x, y, rz in ARMS:
    m = lib.load(SRC, name)
    o = E.weld(m.objs, name); o.data.name = name
    if m.root.name in bpy.data.objects: bpy.data.objects.remove(m.root)
    E.unify_materials(o)
    L = E.origin_to_base(o)                       # le modèle est droit, axe Z, ventouses vers -Y
    # la courbe tourne la section de +90° au départ : on tourne d'abord de -90° pour que les ventouses
    # finissent à l'intérieur de la crosse, comme sur un vrai bras
    o.data.transform(Matrix.Rotation(math.radians(float(A.get('pre', '-90'))), 4, 'Z'))
    cu = E.poly_curve(name + '_courbe', E.curl_path(L, 0.34, curl, lean, sway=0.03 * L))
    E.bend_along(o, cu); E.apply_modifiers(o); bpy.data.objects.remove(cu)
    # mise à la hauteur visée : un seul facteur, la forme posée ne change pas
    zs = [v.co.z for v in o.data.vertices]; k = (h_mm / 1000.0) / (max(zs) - min(zs))
    o.data.transform(Matrix.Scale(k, 4))
    base_w = max(v.co.x for v in o.data.vertices if v.co.z < 0.05) - min(v.co.x for v in o.data.vertices if v.co.z < 0.05)
    zs0 = E.surface_z(ground, x, y)
    o.matrix_world = Matrix.Translation((x, y, zs0 - 0.10)) @ Matrix.Rotation(math.radians(rz), 4, 'Z')
    bases[name] = base_w
    if skin is None: skin = o.data.materials[0]
    else: o.data.materials[0] = skin            # une seule peau pour les trois bras
    arms.append(o)

# le sable soulevé au pied de chaque bras (texture de sable Poly Haven, à l'échelle réelle)
sable = lib.pbr('sable', 'coast_sand_02', 1.2, tint=tuple(float(v) for v in A.get('sandtint', '1.0,0.95,0.86').split(',')))
mounds = []
for (name, h_mm, curl, lean, x, y, rz), o in zip(ARMS, arms):
    r = bases[name] * 0.85 + 0.06
    mounds.append(E.mound('bourrelet_' + name[-1], x, y, E.surface_z(ground, x, y) - 0.045, r, 0.07 + bases[name] * 0.25, sable, seed=len(mounds) + 3))
ground = ground + mounds

# la peau : du rouge du modèle vers le violet profond, ventouses rosées ; un peu de diffusion sous la surface
E.tint_skin(skin, hue=float(A.get('hue', '0.36')), sat=float(A.get('sat', '0.62')), val=float(A.get('val', '0.52')), rough_add=0.22, sss=0.15)
E.skin_bump(skin, scale=140.0, strength=0.3)
p = next(n for n in skin.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
p.inputs['Specular IOR Level'].default_value = 0.35

# ---------- studio et rendu ----------
lib.studio('studio_small_09', float(A.get('env', '0.22')), rot=40)
c = Vector((0, 0, 0.9))
lib.area('key', (2.0, -4.6, 4.4), c, 1300, 1.0, (1.0, 0.93, 0.84))
lib.area('rim', (-3.0, 3.4, 3.4), c, 900, 1.4, (0.88, 0.94, 1.0))
lib.area('fill', (-4.6, -2.6, 1.4), c, 180, 3.0)
lib.shadow_catcher(30)
dev = lib.cycles(W, H, SAMPLES, exposure=float(A.get('exposure', '0')))
print('DEVICE', dev)
cam = lib.camera(float(A.get('lens', '55')))
objs = arms + ground
lib.frame(cam, objs, az=float(A.get('az', '-34')), el=float(A.get('el', '16')), margin=0.05)
if not A.get('lines-only'):
    lib.render(os.path.join(OUT, 'hero.png'), white=True)
if not A.get('nolines'):
    E.decimated(ground, 0.06)                     # le banc pèse 1,4 M de faces : allégé pour le trait seulement
    marks = lib.marks_mm(socle=ground, bras_1=arms[0], bras_2=arms[1], bras_3=arms[2],
                         base_1=bases['bras_1'], base_2=bases['bras_2'], base_3=bases['bras_3'])
    lib.line_views(OUT, objs, views=tuple(A.get('views', 'front,left,top').split(',')), marks=marks)
print('OK', OUT, {k: round(v * 1000) for k, v in bases.items()})
