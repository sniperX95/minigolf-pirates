# La carte au trésor clouée sur la chaloupe (pièce 13) : parchemin taché, bords brûlés, une île, un chemin en
# pointillés, la croix rouge, une rose des vents. Aucun texte hors le N : la carte renvoie à l'île au trésor (12).
#   python -I tools/assets/carte_tresor.py
import math, os, random
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OUT = os.path.join(ROOT, 'assets', 'derived', 'carte-tresor.png')
W, H = 1400, 1000
rnd = random.Random(12)


def blotches(img, n, rmin, rmax, col, alpha):
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for _ in range(n):
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(rmin, rmax)
        d.ellipse((x - r, y - r * rnd.uniform(0.6, 1.0), x + r, y + r), fill=(*col, alpha))
    return Image.alpha_composite(img, lay.filter(ImageFilter.GaussianBlur(rmax / 3)))


img = Image.new('RGBA', (W, H), (224, 203, 158, 255))
img = blotches(img, 90, 20, 90, (190, 160, 110), 60)
img = blotches(img, 40, 10, 40, (150, 115, 70), 45)
# bords brûlés : un masque irrégulier qui assombrit puis découpe
edge = Image.new('L', (W, H), 0); de = ImageDraw.Draw(edge)
pts = []
for i in range(220):
    t = 2 * math.pi * i / 220
    ex, ey = W / 2 * 0.94, H / 2 * 0.92
    k = 1 + 0.025 * math.sin(7 * t + 1) + 0.02 * math.sin(13 * t + 2) + 0.012 * rnd.uniform(-1, 1)
    c, s = math.cos(t), math.sin(t)
    r = 1 / max(abs(c) ** 6 + abs(s) ** 6, 1e-9) ** (1 / 6)         # un rectangle aux coins arrondis
    pts.append((W / 2 + ex * r * c * k, H / 2 + ey * r * s * k))
de.polygon(pts, fill=255)
inner = edge.filter(ImageFilter.GaussianBlur(26))
burn = Image.new('RGBA', (W, H), (70, 40, 18, 255))
img = Image.composite(img, burn, inner.point(lambda v: min(255, v * 1.6)))
d = ImageDraw.Draw(img)
INK = (62, 38, 20, 255)

# la mer : de petites vagues
for _ in range(70):
    x, y = rnd.uniform(90, W - 90), rnd.uniform(90, H - 90)
    if (x - 760) ** 2 / 380 ** 2 + (y - 520) ** 2 / 300 ** 2 < 1.1: continue
    d.arc((x - 18, y - 8, x + 2, y + 8), 200, 340, fill=INK, width=3); d.arc((x + 2, y - 8, x + 22, y + 8), 200, 340, fill=INK, width=3)
# l'île
isl = []
for i in range(160):
    t = 2 * math.pi * i / 160
    r = 1 + 0.16 * math.sin(3 * t + 0.7) + 0.09 * math.sin(5 * t + 2.1) + 0.05 * math.sin(11 * t)
    isl.append((760 + 330 * r * math.cos(t), 520 + 240 * r * math.sin(t)))
d.polygon(isl, fill=(214, 186, 128, 255))
d.line(isl + [isl[0]], fill=INK, width=6, joint='curve')
# des montagnes
for mx, my in ((640, 430), (700, 410), (860, 600)):
    d.line([(mx - 40, my + 30), (mx, my - 30), (mx + 40, my + 30)], fill=INK, width=5)
# le chemin, en pointillés, de la côte à la croix
path = [(160, 820), (300, 760), (430, 700), (560, 650), (640, 560), (720, 520), (800, 500), (880, 470), (960, 520)]
for (x0, y0), (x1, y1) in zip(path, path[1:]):
    n = int(math.hypot(x1 - x0, y1 - y0) / 26)
    for k in range(n):
        if k % 2: continue
        a, b = k / n, (k + 1) / n
        d.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], fill=INK, width=6)
# la croix rouge
X0, Y0 = 990, 540
for s in (1, -1):
    d.line([(X0 - 45, Y0 - 45 * s), (X0 + 45, Y0 + 45 * s)], fill=(168, 22, 18, 255), width=20)
# la rose des vents
cx, cy, R = 240, 290, 110
for k in range(8):
    a = math.pi / 4 * k - math.pi / 2; r = R if k % 2 == 0 else R * 0.55
    tip = (cx + r * math.cos(a), cy + r * math.sin(a))
    l = (cx + 0.16 * R * math.cos(a - math.pi / 2), cy + 0.16 * R * math.sin(a - math.pi / 2))
    rr = (cx + 0.16 * R * math.cos(a + math.pi / 2), cy + 0.16 * R * math.sin(a + math.pi / 2))
    d.polygon([l, tip, (cx, cy)], fill=INK); d.polygon([rr, tip, (cx, cy)], fill=(224, 203, 158, 255), outline=INK)
d.ellipse((cx - 0.75 * R, cy - 0.75 * R, cx + 0.75 * R, cy + 0.75 * R), outline=INK, width=4)
d.line([(cx - 14, cy - R - 18), (cx - 14, cy - R - 58), (cx + 14, cy - R - 18), (cx + 14, cy - R - 58)], fill=INK, width=6)
# découpe des bords brûlés, puis un léger flou d'encre bue par le papier
alpha = edge.filter(ImageFilter.GaussianBlur(2))
img.putalpha(alpha)
img = img.filter(ImageFilter.GaussianBlur(0.8))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
img.save(OUT)
print('OK', OUT, img.size)
