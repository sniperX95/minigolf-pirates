# Pièce 09, le capitaine squelette. « Skeleton Pirate The Captin » de ShadowCoffee (Sketchfab, CC BY), rigué, reposé
# assis sur une caisse de bord : le bassin porte sur la caisse, les deux pieds à plat sur le pont, les mains sur les
# genoux, le sabre planté dans le pont à côté de lui. Rien en équilibre, et la caisse est assez longue pour qu'un enfant
# s'asseye à côté du capitaine. La pose d'origine (il charge, un pied en l'air) a été refusée le 2026-10-27 :
# « il flotte, y a rien pour le tenir ».
#   blender -b -Y --factory-startup -P tools/blender/scenes/squelette.py -- [--out dir] [--size 2000x1500] [--samples 256]
#       [--nolines] [--lines-only] [--preview]
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy, bmesh, math
from mathutils import Vector, Matrix
import lib

A = lib.args()
OUT = os.path.abspath(A.get('out', os.path.join(lib.ROOT, 'out', 'blender', 'squelette')))
os.makedirs(OUT, exist_ok=True)
PREVIEW = bool(A.get('preview'))
W, H = [int(v) for v in A.get('size', '900x675' if PREVIEW else '2000x1500').split('x')]
SAMPLES = int(A.get('samples', '24' if PREVIEW else '256'))
UID = '65cbe69004924bbc940cd74276ba90fb'       # Skeleton Pirate "The Captin", ShadowCoffee, CC BY 4.0
SKULL_STAND = 1.75                             # taille d'homme : le crâne serait à 1,75 m debout
DECK_T = 0.06
lib.reset()

cap = lib.load(os.path.join(lib.DL, 'sketchfab', UID, 'model.glb'), 'capitaine')
for o in list(cap.objs):
    if o.type == 'MESH' and o.name.startswith('Icosphere'):
        cap.objs.remove(o); bpy.data.objects.remove(o)
arm = next(o for o in cap.objs if o.type == 'ARMATURE')
body = next(o for o in cap.meshes if any(m and m.name == 'Skeleton' for m in o.data.materials))
gear = next(o for o in cap.meshes if o is not body)

# ---------- on part de la pose du jeu (la charge) : la pose de repos du rig est couchée ----------
# L'action se détache pour que la pose reste modifiable ; les os gardent leur dernière valeur.
if arm.animation_data: arm.animation_data.action = None
bpy.context.view_layer.update()
lo, hi = cap.bbox()
cap.scale(SKULL_STAND / ((arm.matrix_world @ arm.pose.bones['headtop_end_056'].head).z - lo.z))

# ---------- le sabre quitte la main : il sera planté dans le pont ----------
def take_group(src, group, name):
    """Copie en objet rigide les faces de src pesées sur l'os group, dans leur position de repos, et les retire de src."""
    gi = src.vertex_groups[group].index
    keep = {v.index for v in src.data.vertices if any(g.group == gi and g.weight > 0.5 for g in v.groups)}
    dup = src.copy(); dup.data = src.data.copy(); dup.name = name; lib.link(dup)
    for m in list(dup.modifiers): dup.modifiers.remove(m)
    dup.vertex_groups.clear()
    for ob, inside in ((dup, False), (src, True)):
        bm = bmesh.new(); bm.from_mesh(ob.data)
        bm.verts.ensure_lookup_table()
        drop = [f for f in bm.faces if all(v.index in keep for v in f.verts) == inside]
        bmesh.ops.delete(bm, geom=drop, context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        bm.to_mesh(ob.data); bm.free()
    mw = dup.matrix_world.copy(); dup.parent = None; dup.matrix_world = mw
    return dup

bpy.context.view_layer.update()
sabre = take_group(gear, 'HandleBone_019', 'sabre')

# ---------- la pose assise : chaque os visé dans une direction du monde (avant = -Y, gauche = +X, haut = +Z) ----------
def wdir(pb):
    M = arm.matrix_world
    return ((M @ pb.tail) - (M @ pb.head)).normalized()

def aim(name, left, fwd, up):
    pb = arm.pose.bones[name]
    inv = arm.matrix_world.to_3x3().inverted()
    a = (inv @ wdir(pb)).normalized(); b = (inv @ Vector((left, -fwd, up))).normalized()
    m = pb.matrix.copy(); h = m.to_translation()
    pb.matrix = Matrix.Translation(h) @ a.rotation_difference(b).to_matrix().to_4x4() @ Matrix.Translation(-h) @ m
    bpy.context.view_layer.update()

spine = []
pb = arm.pose.bones['neck_06'].parent
while pb and pb.name != 'Pelvis_02': spine.insert(0, pb.name); pb = pb.parent
print('COLONNE', spine)
for n in spine: aim(n, 0, 0.10, 1)
aim('neck_06', 0, 0.30, 1)
aim('Headbase_07', 0, 0.14, 1)
for leg, knee, foot, side in (('R_leg_053', 'R_Knee_054', 'R_foot_055', -1), ('L_leg_050', 'L_knee_051', 'L_foot_052', 1)):
    aim(leg, 0.16 * side, 1.0, -0.06)
    aim(knee, 0.04 * side, 0.10, -1)
    aim(foot, 0.12 * side, 0.92, -0.38)        # de la cheville à la plante : pied à plat
aim('R_shoulder_014', -0.30, 0.34, -0.89)
aim('R_forarm_015', 0.06, 0.95, -0.30)
aim('L_shoulder_032', 0.30, 0.34, -0.89)
aim('L_forarm_033', -0.06, 0.95, -0.30)

# ---------- assise et pieds : la caisse se taille sur les jambes du capitaine ----------
def evaluated(objs):
    dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in objs:
        oe = o.evaluated_get(dg); M = oe.matrix_world
        out += [M @ v.co for v in oe.data.vertices]
    return out

def measure():
    bpy.context.view_layer.update()
    P = evaluated([body, gear])
    pel = arm.matrix_world @ arm.pose.bones['Pelvis_02'].head
    seat_z = min(p.z for p in P if abs(p.x - pel.x) < 0.20 and abs(p.y - pel.y) < 0.16 and p.z < pel.z)
    skull = (arm.matrix_world @ arm.pose.bones['headtop_end_056'].head).z
    return P, pel, seat_z, min(p.z for p in P), skull

# taille d'homme : du siège au haut du crâne, 0,91 m, la hauteur assise d'un homme de 1,75 m
P, pel, seat_z, feet_z, skull = measure()
cap.scale(0.91 / (skull - seat_z))
P, pel, seat_z, feet_z, skull = measure()
knee_y = min((arm.matrix_world @ arm.pose.bones[k].head).y for k in ('L_knee_051', 'R_Knee_054'))
toe_y = min(p.y for p in P if p.z < feet_z + 0.12)
print(f'ASSISE {(seat_z - feet_z) * 1000:.0f} au-dessus des pieds ; genou y {knee_y:.3f}, bassin y {pel.y:.3f}')
cap.root.location += Vector((0, 0, DECK_T - feet_z)); bpy.context.view_layer.update()
seat_h = seat_z - feet_z                       # hauteur d'assise au-dessus du pont
pel = arm.matrix_world @ arm.pose.bones['Pelvis_02'].head

crate = lib.load(lib.ph('wooden_crate_02'), 'caisse')
clo, chi = crate.bbox()
if (chi.x - clo.x) < (chi.y - clo.y): crate.rotz(90); clo, chi = crate.bbox()
crate.root.scale = Vector((crate.root.scale.x, crate.root.scale.y, crate.root.scale.z * seat_h / (chi.z - clo.z)))
bpy.context.view_layer.update(); clo, chi = crate.bbox()
CL, CD = chi.x - clo.x, chi.y - clo.y
front = knee_y + 0.13                          # le bord avant de la caisse sous le pli des genoux
cx = pel.x + CL / 2 - 0.34                     # le capitaine sur la moitié droite : la gauche reste libre pour un enfant
crate.root.location += Vector((cx - (clo.x + chi.x) / 2, front + CD / 2 - (clo.y + chi.y) / 2, DECK_T - clo.z))
bpy.context.view_layer.update(); clo, chi = crate.bbox()
print(f'CAISSE {CL*1000:.0f} × {CD*1000:.0f} × {(chi.z-clo.z)*1000:.0f}')

# ---------- le sabre, 850 de long, planté dans le pont au bout de la caisse, à droite du capitaine ----------
def sabre_axis():
    S = evaluated([sabre]); c = sum(S, Vector()) / len(S)
    tip = max(S, key=lambda p: (p - c).length)
    return c, tip, max(S, key=lambda p: (p - tip).length)

c, tip, pommel = sabre_axis()
sabre.scale = sabre.scale * (0.85 / (pommel - tip).length); bpy.context.view_layer.update()
c, tip, pommel = sabre_axis()
R = (pommel - tip).normalized().rotation_difference(Vector((-0.10, -0.04, 1)).normalized()).to_matrix().to_4x4()
sabre.matrix_world = Matrix.Translation(c) @ R @ Matrix.Translation(-c) @ sabre.matrix_world
bpy.context.view_layer.update()
tip = min(evaluated([sabre]), key=lambda p: p.z)
sabre.location += Vector((clo.x - 0.09 - tip.x, pel.y - 0.04 - tip.y, DECK_T - 0.05 - tip.z))
bpy.context.view_layer.update()

# ---------- les os : dorés dans le jeu, os vieillis ici (désaturés, mats) ----------
for o in (body, gear):
    for s in o.material_slots:
        m = s.material
        if not m or 'Gear' in m.name: continue
        nt = m.node_tree; N, Lk = nt.nodes, nt.links
        p = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); bc = p.inputs['Base Color']
        if bc.is_linked:
            hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 0.28; hs.inputs['Value'].default_value = 1.25
            Lk.new(bc.links[0].from_socket, hs.inputs['Color'])
            mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
            Lk.new(hs.outputs['Color'], lib.sock(mul.inputs, 'A', 'RGBA')); lib.sock(mul.inputs, 'B', 'RGBA').default_value = (0.95, 0.88, 0.74, 1)
            Lk.new(lib.sock(mul.outputs, 'Result', 'RGBA'), bc)
        lib.matte(m, 0.62, 0.0)

# ---------- le pont, sous la caisse et les pieds ----------
planks = lib.pbr('bordages_sq', 'rough_wood', 1.1, tint=(0.62, 0.55, 0.48))
tar = lib.principled('brai', (0.035, 0.028, 0.022), 0.0, 0.55)
iron = lib.matte(lib.pbr('clous_sq', 'rusty_metal_02', 0.3, tint=(0.11, 0.105, 0.10)), 0.6, 0.2)
x0, x1 = min(clo.x, min(p.x for p in evaluated([sabre]))) - 0.12, chi.x + 0.10
y0, y1 = min(toe_y, min(p.y for p in evaluated([sabre]))) - 0.16, chi.y + 0.10
deckp = lib.deck('pont', x0, x1, y0, y1, 0, DECK_T, 0.17, planks, gap=0.008, ragged=0.04, seed=11, caulk=tar, nails=iron)

skull = (arm.matrix_world @ arm.pose.bones['headtop_end_056'].head).z
lo, hi = cap.bbox()
print(f'CAPITAINE assis : haut {hi.z*1000:.0f}, crâne {skull*1000:.0f}, assise {(DECK_T + seat_h)*1000:.0f}')

# ---------- studio et rendu ----------
lib.studio('studio_small_09', float(A.get('env', '0.22')), rot=40)
c = Vector((0, 0, 0.8))
lib.area('key', (-1.2, -2.8, 3.0), c, 440, 0.6, (1.0, 0.93, 0.84))
lib.area('rim', (2.0, 2.0, 2.6), c, 380, 1.0, (0.9, 0.95, 1.0))
lib.area('fill', (2.6, -1.8, 1.2), c, 70, 2.0)
lib.shadow_catcher(14)
dev = lib.cycles(W, H, SAMPLES, exposure=float(A.get('exposure', '0')))
print('DEVICE', dev)
cam = lib.camera(float(A.get('lens', '55')))
piece = cap.meshes + [sabre] + crate.meshes + deckp
if PREVIEW:
    for az, nm in ((-30, 'apercu-34'), (90, 'apercu-profil'), (0, 'apercu-face')):
        lib.frame(cam, piece, az=az, el=8, margin=0.05)
        lib.render(os.path.join(OUT, nm + '.png'), white=True)
    raise SystemExit(0)
lib.frame(cam, piece, az=float(A.get('az', '-30')), el=float(A.get('el', '8')), margin=0.05)
if not A.get('lines-only'):
    lib.render(os.path.join(OUT, 'hero.png'), white=True)
if not A.get('nolines'):
    lib.line_views(OUT, piece, views=tuple(A.get('views', 'front,left,top').split(',')), marks=lib.marks_mm(
        capitaine=cap.meshes, sabre=[sabre], caisse=crate.meshes, pont=deckp, crane=skull, assise=DECK_T + seat_h))
print('OK', OUT)
