# Pièce 07, l'ancre et son câble. L'ancre à jas de bois « Medieval Anchor » de wolfgar74 (Sketchfab, CC BY), debout,
# le diamant planté dans un rocher Poly Haven (CC0) ; câble de chanvre à trois torons frappé sur l'organeau,
# qui descend en courbe, s'appuie sur un bec et se love sur le rocher : avant 1808, aucune ancre ne tient par une chaîne.
# Le modèle a son jas parallèle aux bras : on le remet perpendiculaire, organeau compris (assemblage, pas déformation).
#   blender -b -Y --factory-startup -P tools/blender/scenes/ancre.py -- [--out dir] [--size 2000x1500] [--samples 256] [--nolines] [--lines-only]
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy, math
from mathutils import Vector, Matrix
import lib

A = lib.args()
OUT = os.path.abspath(A.get('out', os.path.join(lib.ROOT, 'out', 'blender', 'ancre')))
os.makedirs(OUT, exist_ok=True)
W, H = [int(v) for v in A.get('size', '2000x1500').split('x')]
SAMPLES = int(A.get('samples', '256'))
UID = '5896ac54d63e4b84bd32e0b232619dfd'       # Medieval Anchor (Free), wolfgar74, CC BY 4.0
ANCHOR_H = 1.90                                # du diamant au haut de l'organeau
ROCK = 'boulder_01'
lib.reset()

# ---------- le rocher Poly Haven, enfoncé dans le sol : on n'en garde que le dos ----------
# Assez gros pour tenir l'ancre : avec un rocher de 1500 sur 340, l'ancre avait l'air posée en équilibre (2026-10-27).
rock = lib.load(lib.ph(ROCK), 'rocher')
rock.rotz(90).fit('L', float(A.get('rock', '1900'))).ground()
rlo, rhi = rock.bbox()
SINK = (rhi.z - rlo.z) - float(A.get('rockh', '0.58'))
rock.root.location.z -= SINK; bpy.context.view_layer.update()
for o in rock.meshes: lib.cut_below(o, 0.0)
for m in {s.material for o in rock.meshes for s in o.material_slots if s.material}:
    lib.tint_wood(m, (0.60, 0.60, 0.64))                  # roche gris ardoise, pas saumon
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()


def ground_z(x, y):
    """Hauteur du rocher (ou du sol) sous un point, par un rayon tiré d'en haut."""
    hit, loc, *_ = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((x, y, 3)), Vector((0, 0, -1)))
    return loc.z if hit and loc.z > 0 else 0.0


# ---------- l'ancre : jas et organeau remis perpendiculaires aux bras ----------
anc = lib.load(os.path.join(lib.DL, 'sketchfab', UID, 'model.glb'), 'ancre')
ring, stock, iron = anc.part('Object_2'), anc.part('Object_3'), anc.part('Object_4')
slo, shi = lib.bbox([stock]); axis = (slo + shi) / 2
for o in (ring, stock, iron): lib.detach(o)               # plus de parent : les déplacements se font dans le monde
for o in (ring, stock):
    lib.rotate_about(o, Vector((axis.x, axis.y, 0)), 'Z', 90)
anc.objs = [ring, stock, iron]
lo, hi = lib.bbox(anc.objs)
k = ANCHOR_H / (hi.z - lo.z)
for o in anc.objs:
    o.matrix_world = Matrix.Scale(k, 4) @ o.matrix_world
bpy.context.view_layer.update()
lo, hi = lib.bbox(anc.objs); slo, shi = lib.bbox([stock])
cx, cy = (slo.x + shi.x) / 2, (slo.y + shi.y) / 2
z0 = ground_z(cx, cy) - float(A.get('bury', '0.30'))        # le diamant et le bas des bras entrent dans le rocher
for o in anc.objs:
    o.location += Vector((-cx, -cy, z0 - lo.z))
bpy.context.view_layer.update()
lo, hi = lib.bbox(anc.objs)
# pas de subdivision : sur ce fer de 554 sommets elle gonfle les bras en bosses ; on garde les normales du modèle
# le jas est en chêne noirci, cerclé de 4 bandes de fer boulonnées
oakd = lib.matte(lib.pbr('chene_jas', 'rough_wood', 0.7, rot_deg=90, tint=(0.36, 0.30, 0.25)), 0.82)
# la texture se projette en coordonnées d'objet : on remet le maillage en mètres, sinon le bois est répété 100 000 fois
stock.data.transform(stock.matrix_world); stock.matrix_world = Matrix.Identity(4)
stock.data.materials.clear(); stock.data.materials.append(oakd)
bandmat = lib.matte(lib.pbr('fer_bandes', 'rusty_metal_02', 0.3, tint=(0.075, 0.07, 0.068)), 0.65, 0.15)
SP = lib.verts_world([stock]); slo, shi = lib.bbox([stock]); half = (shi.y - slo.y) / 2; sy0 = (shi.y + slo.y) / 2
bands = []
for f in (-0.70, -0.30, 0.30, 0.70):
    yb = sy0 + f * half
    sec = [p for p in SP if abs(p.y - yb) < 0.03] or SP
    x0, x1 = min(p.x for p in sec) - 0.004, max(p.x for p in sec) + 0.004
    z0_, z1_ = min(p.z for p in sec) - 0.004, max(p.z for p in sec) + 0.004
    rc_ = 0.012; corners = [(x1 - rc_, z1_ - rc_, 0), (x0 + rc_, z1_ - rc_, 90), (x0 + rc_, z0_ + rc_, 180), (x1 - rc_, z0_ + rc_, 270)]
    loop = [Vector((cx_ + math.cos(math.radians(a0 + j * 90 / 8)) * rc_, yb, cz_ + math.sin(math.radians(a0 + j * 90 / 8)) * rc_))
            for cx_, cz_, a0 in corners for j in range(9)]
    bands.append(lib.sweep(f'bande_{f}', loop, 0.055, 0.008, bandmat, up=(0, 1, 0), closed=True))
    for zz in ((z0_ + z1_) / 2,):
        bands.append(lib.cyl('boulon', (x1 + 0.002, yb, zz), (x1 + 0.012, yb, zz), 0.012, bandmat, verts=6, bevel_mm=1))
anc.objs += bands
lo, hi = lib.bbox(anc.objs)
rlo_, rhi_ = lib.bbox([ring]); slo, shi = lib.bbox([stock]); ilo, ihi = lib.bbox([iron])
print(f'ANCRE H {(hi.z-lo.z)*1000:.0f}  bras {(ihi.x-ilo.x)*1000:.0f}  jas {(shi.y-slo.y)*1000:.0f}  diamant à {lo.z*1000:.0f}  '
      f'organeau {rlo_.z*1000:.0f}..{rhi_.z*1000:.0f}')

# ---------- le câble de chanvre : passe dans l'organeau, descend, s'appuie sur le bec droit, se love ----------
IP = lib.verts_world([iron])
tip = max(IP, key=lambda p: p.x)                          # bec du bras droit
rr = (rhi_.z - rlo_.z) / 2; rc = Vector(((rlo_.x + rhi_.x) / 2, (rlo_.y + rhi_.y) / 2, (rlo_.z + rhi_.z) / 2))
R = 0.040
# la glène : 2 tours un quart lovés à plat sur le sol, devant le rocher, du grand rayon vers le petit
coil_c = Vector((0.62, -0.50, 0)); coil_r = 0.25
spiral = []
for j in range(0, 811, 12):
    a = math.radians(140 + j); r = coil_r - (2 * R + 0.004) * j / 360
    x, y = coil_c.x + math.cos(a) * r, coil_c.y + math.sin(a) * r
    spiral.append(Vector((x, y, ground_z(x, y) + R * 0.92)))
ctrl = [rc + Vector((0, 0.10, -rr * 0.55)), rc + Vector((0, 0.0, -rr - R * 0.9)), rc + Vector((0.02, -0.11, -rr - 0.05)),
        Vector((0.16, -0.24, rc.z - 0.55)), Vector((tip.x - 0.10, tip.y - 0.13, tip.z + 0.07)), Vector((tip.x + 0.02, tip.y - 0.17, tip.z - 0.02)),
        Vector((tip.x + 0.05, -0.30, tip.z * 0.5)), spiral[0] + Vector((0.0, 0.05, R * 1.6))] + spiral
path = lib.smooth_path(ctrl, 0.008)
hemp = lib.matte(lib.pbr('chanvre', 'hessian_230', 0.06, tint=(0.22, 0.16, 0.10)), 0.9)
cable = lib.rope('cable', path, R, hemp, lay=3.0)
seize = []
for i, d in enumerate((0.12, 0.17, 0.22)):                # 3 amarrages de l'étalingure, juste sous l'organeau
    p = path[min(len(path) - 1, int(len(path) * d * 0.25))]
    seize.append(lib.tube(f'amarrage_{i}', [p + Vector((math.cos(a) * (R + 0.005), math.sin(a) * (R + 0.005), 0.01 * a / (2 * math.pi))) for a in [t * math.pi / 30 for t in range(181)]], 0.004, hemp, res=2))

# ---------- studio et rendu ----------
lib.studio('studio_small_09', float(A.get('env', '0.22')), rot=40)
c = Vector((0, 0, 0.9))
lib.area('key', (-0.9, -2.8, 3.0), c, 420, 0.6, (1.0, 0.93, 0.84))
lib.area('rim', (1.9, 2.0, 2.4), c, 320, 1.0, (0.9, 0.95, 1.0))
lib.area('fill', (2.6, -1.6, 1.0), c, 60, 2.0)
lib.shadow_catcher(14)
dev = lib.cycles(W, H, SAMPLES, exposure=float(A.get('exposure', '0')))
print('DEVICE', dev)
cam = lib.camera(float(A.get('lens', '55')))
piece = anc.objs + [cable] + seize + rock.meshes
lib.frame(cam, piece, az=float(A.get('az', '-28')), el=float(A.get('el', '14')), margin=0.05)
if not A.get('lines-only'):
    lib.render(os.path.join(OUT, 'hero.png'), white=True)
if not A.get('nolines'):
    for o in rock.meshes:                                   # le trait du rocher n'a pas besoin du million de faces du scan
        d = o.modifiers.new('allege', 'DECIMATE'); d.ratio = float(A.get('decimate', '0.08'))
    lib.line_views(OUT, piece, views=tuple(A.get('views', 'front,left,top').split(',')), outline_only=rock.meshes, marks=lib.marks_mm(
        ancre=anc.objs, fer=iron, jas=stock, organeau=ring, cable=[cable] + seize, rocher=rock.meshes,
        diamant=lo.z, bec_x=tip.x, bec_z=tip.z))
print('OK', OUT)
