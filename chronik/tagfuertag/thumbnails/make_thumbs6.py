# Thumbnail v6, Folge 1: Erde aus dem All am 1.9.1939, 4:45 Uhr (03:45 UTC, Sonne über ca. 124° O),
# Polen mit rot glühender Grenze, Feuerpunkte Westerplatte und Wieluń, Sonnenaufgang am Ostrand.
# Globus aus ../kod/globe.py (NASA Blue Marble, siehe DEVIR.md "Veri indirme"), Grenzen aus ../kod/borders1939.py.
# python3 make_thumbs6.py WK GEO QB.otf OUT.jpg
import sys, os, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'kod'))
from globe import Globe
from borders1939 import borders
WK, GEO, QB, OUT = sys.argv[1:5]
RS = 3000                                     # quadratisches Render, danach 16:9-Ausschnitt
LON, LAT, D, FOV, SUN = 20, 36, 2.6, 48, (124, 8)
g = Globe(WK, W=RS, H=RS, ss=1.0)
a = g.render(LON, LAT, D, fov=FOV, sun=SUN)
b = g.render(LON, LAT, D, fov=FOV, sun=SUN, flat=1.0)
night = b * np.array([0.10, 0.13, 0.21])           # Mondlicht, kühl
img = np.maximum(a, night)
def P(lon, lat): return g.project(lon, lat, LON, LAT, D, fov=FOV)
# Polen: rote Grenze mit Glühen, leichte rote Fläche
pl = borders(GEO)['PL']
mask = Image.new('L', (RS, RS), 0); line = Image.new('L', (RS, RS), 0)
dm, dl = ImageDraw.Draw(mask), ImageDraw.Draw(line)
for q in getattr(pl, 'geoms', [pl]):
    pts = [P(x, y) for x, y in q.exterior.coords]
    pts = [p for p in pts if p]
    if len(pts) > 2:
        dm.polygon(pts, fill=255); dl.line(pts + [pts[0]], fill=255, width=5)
m = np.array(mask, np.float32)[..., None] / 255
ln = np.array(line, np.float32)[..., None] / 255
gl1 = np.array(line.filter(ImageFilter.GaussianBlur(10)), np.float32)[..., None] / 255
gl2 = np.array(line.filter(ImageFilter.GaussianBlur(40)), np.float32)[..., None] / 255
RED = np.array([1.0, 0.10, 0.12])
img = img * (1 - m * 0.35) + m * (img * 0.65 + RED * 0.16)
img = img + RED * (gl2 * 0.9 + gl1 * 1.6)
img = img * (1 - ln) + ln * np.array([1.0, 0.55, 0.50])
# Feuerpunkte
yy, xx = np.mgrid[0:RS, 0:RS].astype(np.float32)
for lon, lat, s in [(18.67, 54.41, 1.0), (18.57, 51.22, 0.8)]:
    p = P(lon, lat)
    if not p: continue
    r2 = (xx - p[0]) ** 2 + (yy - p[1]) ** 2
    img = img + (np.exp(-r2 / (2 * 7 ** 2)) * 1.6 * s)[..., None] * np.array([1.0, 0.85, 0.6]) \
              + (np.exp(-r2 / (2 * 30 ** 2)) * 0.7 * s)[..., None] * np.array([1.0, 0.35, 0.1])
# Sonnenaufgang: Licht am Ostrand (Rand der Scheibe auf Sonnenseite), warm
f = (RS / 2) / math.tan(math.radians(FOV / 2)); rad = f / math.sqrt(D * D - 1)      # Scheibenradius in Pixeln
cx = cy = RS / 2
ang = math.radians(-38)                                                              # rechts oben
sx, sy = cx + rad * math.cos(ang), cy + rad * math.sin(ang)
r2 = (xx - sx) ** 2 + (yy - sy) ** 2
img = img + (np.exp(-r2 / (2 * 22 ** 2)) * 2.5)[..., None] * np.array([1.0, 0.95, 0.85])
img = img + (np.exp(-r2 / (2 * 160 ** 2)) * 0.9)[..., None] * np.array([1.0, 0.6, 0.3])
img = img + (np.exp(-r2 / (2 * 600 ** 2)) * 0.25)[..., None] * np.array([1.0, 0.55, 0.3])
# Randbogen warm einfärben nahe der Sonne
rr = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
arc = np.exp(-((rr - rad) / 9) ** 2) * np.exp(-r2 / (2 * 700 ** 2))
img = img + (arc * 1.4)[..., None] * np.array([1.0, 0.7, 0.4])
# Strahlen (horizontal, Anamorph)
streak = np.exp(-((yy - sy) / 4) ** 2) * np.exp(-np.abs(xx - sx) / 380)
img = img + (streak * 0.9)[..., None] * np.array([0.9, 0.75, 0.6])
img = 1 - np.exp(-np.clip(img, 0, None) * 1.15)                                    # Tonemapping
img = img / (1 - math.exp(-1.15))
# Ausschnitt 16:9
X0, Y0, CW = 880, 300, 1800
crop = img[Y0:Y0 + CW * 9 // 16, X0:X0 + CW]
crop = cv2.resize(crop, (1280, 720), interpolation=cv2.INTER_AREA)
# Farblook: Schatten kühl, Lichter warm, Vignette, Korn
lum = crop.mean(axis=2, keepdims=True)
crop = crop + (0.5 - lum) * np.array([-0.02, 0.0, 0.04]) * 0.6
H, W = 720, 1280
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((x - W * 0.55) / W) ** 2 + ((y - H * 0.5) / H) ** 2)
crop = crop * (1 - 0.55 * np.clip(r - 0.35, 0, 1) ** 1.2)[..., None]
crop = crop + np.random.default_rng(1).normal(0, 0.018, (H, W))[..., None]
can = Image.fromarray((np.clip(crop, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
# Text
IVORY = (238, 231, 214); REDC = (176, 18, 32)
def qb(n): return ImageFont.truetype(QB, n)
def tl(s, font, track=0):
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    wid = int(sum(d.textlength(c, font=font) for c in s) + track * (len(s) - 1))
    asc, desc = font.getmetrics(); L = Image.new('L', (wid + 40, asc + desc + 40), 0); dd = ImageDraw.Draw(L); xx_ = 20
    for c in s: dd.text((xx_, 20), c, font=font, fill=255); xx_ += dd.textlength(c, font=font) + track
    return L.crop(L.getbbox())
def put(L, xy, col, shadow=190, blur=12):
    x0, y0 = int(xy[0]), int(xy[1])
    m = Image.new('L', can.size, 0); m.paste(L, (x0 + 4, y0 + 6))
    sh = Image.new('RGBA', can.size, (0, 0, 0, 0)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v * shadow // 255))
    can.alpha_composite(sh)
    t = Image.new('RGBA', can.size, col + (0,)); m = Image.new('L', can.size, 0); m.paste(L, (x0, y0)); t.putalpha(m); can.alpha_composite(t)
# Titel oben über die ganze Breite, darunter TAG FÜR TAG mittig, Datum links unten
M = 40
sz = 200
while True:
    T1 = tl('DER ZWEITE WELTKRIEG', qb(sz), int(sz * 0.08))
    if T1.width <= W - 2 * M: break
    sz -= 2
put(T1, ((W - T1.width) / 2, 34), IVORY)
T2 = tl('TAG FÜR TAG', qb(int(sz * 0.62)), 6)
put(T2, ((W - T2.width) / 2, 34 + T1.height + 26), IVORY)
t3 = tl('1. BIS 7. SEPTEMBER 1939', qb(32), 3)
bx0, by1 = 40, H - 40; by0 = by1 - t3.height - 24
o = Image.new('RGBA', can.size, (0, 0, 0, 0)); ImageDraw.Draw(o).rectangle((bx0, by0, bx0 + t3.width + 30, by1), fill=REDC + (255,))
can.alpha_composite(o); put(t3, (bx0 + 15, by0 + 12), IVORY, shadow=0)
can.convert('RGB').save(OUT, quality=93)
print('ok', OUT)
