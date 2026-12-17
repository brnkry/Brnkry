# Thumbnail v7, Folge 1: Julien Bryan, Warschau (Praga), September 1939, der neunjährige Ryszard Pajewski in den Trümmern.
# Nur das Kind farbig, der Rest schwarzweiß. Maske: GrabCut + größte Zusammenhangskomponente (mask1.png).
# python3 make_thumbs7.py FOTO.jpg MASKE.png QB.otf OUT_DIR   (MASKE '-' = Foto ist schon nur beim Kind farbig)
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
SRC, MASK, QB, OUT = sys.argv[1:5]
W, H = 1280, 720
IVORY = (238, 231, 214); RED = (176, 18, 32)
im = cv2.cvtColor(cv2.imread(SRC), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
m = (cv2.imread(MASK, 0).astype(np.float32) / 255) if MASK != '-' else np.zeros(im.shape[:2], np.float32)
m = cv2.GaussianBlur(m, (0, 0), 2.2)[..., None]
lum = (im * np.array([0.30, 0.59, 0.11])).sum(axis=2, keepdims=True)
bw = np.clip((lum - 0.5) * 1.18 + 0.47, 0, 1) * np.array([1.0, 0.985, 0.95])
h, w = lum.shape[:2]
y, x = np.mgrid[0:h, 0:w].astype(np.float32)
dark = 1 - 0.42 * np.clip(1 - x / (w * 0.42), 0, 1) ** 1.5                              # links abdunkeln für den Text
vig = 1 - 0.5 * np.clip(np.sqrt(((x - w * 0.54) / w) ** 2 + ((y - h * 0.6) / h) ** 2) - 0.32, 0, 1)
bw = bw * (dark * vig)[..., None]
kid = np.clip(im * 1.06, 0, 1)
out = bw * (1 - m) + kid * m
out = out + np.random.default_rng(2).normal(0, 0.016, (h, w))[..., None] * (1 - m)
if MASK == '-':   # Bild ist schon fertig (Kind farbig, Rest SW): nur links abdunkeln
    out = im * (dark ** 0.8)[..., None]
base = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)
def qb(n): return ImageFont.truetype(QB, n)
def tl(s, font, track=0):
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    wid = int(sum(d.textlength(c, font=font) for c in s) + track * (len(s) - 1))
    a, de = font.getmetrics(); L = Image.new('L', (wid + 40, a + de + 40), 0); dd = ImageDraw.Draw(L); xx = 20
    for c in s: dd.text((xx, 20), c, font=font, fill=255); xx += dd.textlength(c, font=font) + track
    return L.crop(L.getbbox())
def put(can, L, xy, col, shadow=200, blur=12):
    x0, y0 = int(xy[0]), int(xy[1])
    mm = Image.new('L', can.size, 0); mm.paste(L, (x0 + 4, y0 + 6))
    sh = Image.new('RGBA', can.size, (0, 0, 0, 0)); sh.putalpha(mm.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v * shadow // 255))
    can.alpha_composite(sh)
    t = Image.new('RGBA', can.size, col + (0,)); mm = Image.new('L', can.size, 0); mm.paste(L, (x0, y0)); t.putalpha(mm); can.alpha_composite(t)
def plate(can, s, size, x, ybot):
    t = tl(s, qb(size), 3); y0 = ybot - t.height - 24
    o = Image.new('RGBA', can.size, (0, 0, 0, 0)); ImageDraw.Draw(o).rectangle((x, y0, x + t.width + 30, ybot), fill=RED + (255,))
    can.alpha_composite(o); put(can, t, (x + 15, y0 + 12), IVORY, shadow=0)
VAR = {
    'A_Es_begann_in_Polen': [('ES BEGANN', 112), ('IN POLEN', 112)],
    'B_September_1939': [('SEPTEMBER', 104), ('1939', 150)],
}
for name, lines in VAR.items():
    can = base.convert('RGBA'); yy = 44
    for s, sz in lines:
        L = tl(s, qb(sz), 4); put(can, L, (44, yy), IVORY); yy += L.height + 22
    if name.startswith('A'): plate(can, 'WARSCHAU, SEPTEMBER 1939', 32, 44, H - 40)
    can.convert('RGB').save(f'{OUT}/Woche1_v7_{name}_1280.jpg', quality=93)
    print(name)
