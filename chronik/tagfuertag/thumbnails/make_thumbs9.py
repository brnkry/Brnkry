# Thumbnail v9, Folge 1: wie v8, ohne Hintergrundunschärfe, Titel weiß, POLEN in Flaggenfarben (oben weiß, unten rot).
# Basis v8: wie v7 (Julien Bryan, Warschau, September 1939; Boran's Fassung, nur das Kind farbig),
# näher am Kind, filmischer Look, Titel zentriert in lesbarer Farbe.
# python3 make_thumbs8.py FOTO.jpg KINDMASKE.png QB.otf OUT_DIR
# KINDMASKE: Sättigung von Borans Fassung (nur das Kind ist farbig) innerhalb der erweiterten GrabCut-Maske
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
SRC, MASK, QB, OUT = sys.argv[1:5]
W, H = 1280, 720
im = cv2.cvtColor(cv2.imread(SRC), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
kid = cv2.GaussianBlur(cv2.imread(MASK, 0).astype(np.float32) / 255, (0, 0), 1.6)
X0, Y0, CH = 364, 300, 1149                                   # Ausschnitt um das Kind
CW = CH * 16 // 9
im = im[Y0:Y0 + CH, X0:X0 + CW]; kid = kid[Y0:Y0 + CH, X0:X0 + CW]
im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA); kid = cv2.resize(kid, (W, H))[..., None]
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
lum = (im * np.array([0.30, 0.59, 0.11])).sum(axis=2, keepdims=True)
# Umgebung: schwarzweiß, flacher, dunkler, kühle Schatten; ohne Unschärfe
bg = np.clip((lum - 0.5) * 0.95 + 0.40, 0, 1)
bg = bg * (np.array([0.93, 0.98, 1.05]) * (1 - bg) + np.array([1.02, 1.0, 0.97]) * bg)
# Kind: Farbe nur dort, wo das Bild farbig ist (Sättigung), leicht wärmer
k = np.clip(im * np.array([1.04, 1.0, 0.95]) * 1.03, 0, 1)
out = bg * (1 - kid) + k * kid
vig = 1 - 0.85 * np.clip(np.sqrt(((x - W * 0.5) / W) ** 2 * 1.1 + ((y - H * 0.55) / H) ** 2 * 1.5) - 0.18, 0, 1) ** 1.2
top = 1 - 0.55 * np.clip(1 - y / 200, 0, 1) ** 1.6
bot = 1 - 0.30 * np.clip((y - (H - 90)) / 90, 0, 1) ** 1.6
out = out * (vig * top * bot)[..., None]
bl = cv2.GaussianBlur(np.clip(out - 0.55, 0, 1), (0, 0), 16)
out = out + bl * 0.3
out = out + np.random.default_rng(3).normal(0, 0.018, (H, W))[..., None]
can = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
def qb(n): return ImageFont.truetype(QB, n)
def tl(s, font, track=0):
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    wid = int(sum(d.textlength(c, font=font) for c in s) + track * (len(s) - 1))
    a, de = font.getmetrics(); T = Image.new('L', (wid + 40, a + de + 40), 0); dd = ImageDraw.Draw(T); xx = 20
    for c in s: dd.text((xx, 20), c, font=font, fill=255); xx += dd.textlength(c, font=font) + track
    return T.crop(T.getbbox())
def put(c, T, xy, col, shadow=220, blur=10):
    x0, y0 = int(xy[0]), int(xy[1])
    mm = Image.new('L', c.size, 0); mm.paste(T, (x0 + 3, y0 + 5))
    sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); sh.putalpha(mm.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v * shadow // 255)); c.alpha_composite(sh)
    t = Image.new('RGBA', c.size, col + (0,)); mm = Image.new('L', c.size, 0); mm.paste(T, (x0, y0)); t.putalpha(mm); c.alpha_composite(t)
WHITE, RED = (246, 244, 238), (220, 20, 60)
c = can.copy()
f = qb(96); A = tl('ES BEGANN IN', f, 5); P = tl('POLEN', f, 5)
gap = int(ImageDraw.Draw(Image.new('L', (1, 1))).textlength(' ', font=f)) + 5
x0 = (W - (A.width + gap + P.width)) / 2
ya = 26; yp = ya + (A.height - P.height)                      # gleiche Grundlinie (Großbuchstaben)
put(c, A, (x0, ya), WHITE)
xp = x0 + A.width + gap; put(c, P, (xp, yp), WHITE)
half = P.copy(); hm = Image.new('L', P.size, 0); ImageDraw.Draw(hm).rectangle([0, P.height // 2, P.width, P.height], fill=255)
half = Image.composite(P, Image.new('L', P.size, 0), hm)
t = Image.new('RGBA', c.size, RED + (0,)); mm = Image.new('L', c.size, 0); mm.paste(half, (int(xp), int(yp))); t.putalpha(mm); c.alpha_composite(t)
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from serie import serie
c0 = c.copy()
S = tl('WARSCHAU, SEPTEMBER 1939', qb(30), 4); put(c, S, (40, H - 34 - S.height), (236, 232, 222), shadow=240)
c.convert('RGB').save(f'{OUT}/Woche1_v9_Polen_Flagge_1280.jpg', quality=93)
# v10: wie v9, statt Ortsangabe die Serienkennung (DER ZWEITE WELTKRIEG / WOCHE 1)
c = c0; serie(c, 1, qb, tl, put); c.convert('RGB').save(f'{OUT}/Woche1_v10_Serie_1280.jpg', quality=93); print('ok')
