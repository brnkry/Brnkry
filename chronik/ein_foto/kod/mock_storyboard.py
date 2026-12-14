"""Ein Foto, eine Geschichte: 4 Musterbilder (9:16) + Uebersicht.
Usage: python3 mock_storyboard.py FOTO.jpg FONT.otf OUTDIR"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FOTO, FONT, OUT = sys.argv[1:4]
W, H = 1080, 1920
src = Image.open(FOTO).convert('L'); SW, SH = src.size
g = np.asarray(src).astype(np.float32) / 255.0
# Farb-Simulation (nur fuer die Vorschau; final: Borans eigene Kolorierung)
stops = np.array([0, .25, .55, .8, 1.0])
cols = np.array([[18, 20, 22], [58, 62, 56], [118, 116, 98], [196, 178, 156], [240, 232, 220]], np.float32)
colr = np.stack([np.interp(g, stops, cols[:, k]) for k in range(3)], -1)
grey = np.repeat(g[..., None] * 255, 3, -1)
def font(s): return ImageFont.truetype(FONT, s)
IVORY = (236, 232, 222)
def frame(cx, cy, zoom, colmix, label, sub=None, big=False, rev=None):
    """cx,cy: Mitte im Foto (0..1); zoom: Bildhoehe des Ausschnitts / Fotohoehe"""
    ch = SH * zoom; cw = ch * W / (H - 520)
    x0 = int(np.clip(cx * SW - cw / 2, 0, SW - cw)); y0 = int(np.clip(cy * SH - ch / 2, 0, SH - ch))
    arr = grey * (1 - colmix) + colr * colmix
    crop = Image.fromarray(arr[y0:y0 + int(ch), x0:x0 + int(cw)].astype(np.uint8)).resize((W, H - 520), Image.LANCZOS)
    im = Image.new('RGB', (W, H), (10, 10, 10)); im.paste(crop, (0, 420))
    a = np.asarray(im).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    vig = 1 - 0.45 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - 1110) / 760.0) ** 2).clip(0, 1.6) / 1.6
    a *= vig[..., None]
    fade = np.clip((yy - 420) / 160, 0, 1) * np.clip((H - 100 - yy) / 160, 0, 1)
    a = a * fade[..., None] + 10 * (1 - fade[..., None])
    a += np.random.default_rng(1).normal(0, 6, a.shape[:2])[..., None]
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    f = font(46); t = 'EIN FOTO, EINE GESCHICHTE'; d.text(((W - d.textlength(t, f)) / 2, 150), t, font=f, fill=IVORY)
    d.line((390, 230, 690, 230), fill=(150, 148, 142), width=2)
    f = font(34); t = 'FOLGE 1'; d.text(((W - d.textlength(t, f)) / 2, 255), t, font=f, fill=(150, 148, 142))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    if label:
        s = 120 if big else 78; f = font(s)
        while dl.textlength(label, f) > 760: s -= 4; f = font(s)
        x = (W - dl.textlength(label, f)) / 2; y = 1150
        for o in range(10, 0, -2): dl.text((x, y), label, font=f, fill=(0, 0, 0, 30), stroke_width=o)
        dl.text((x, y), label, font=f, fill=IVORY + (255,))
        if sub:
            f2 = font(40); dl.text(((W - dl.textlength(sub, f2)) / 2, y + s + 18), sub, font=f2, fill=(205, 200, 190, 255), stroke_width=3, stroke_fill=(0, 0, 0, 160))
    if False and rev is not None:  # Farbanteil-Leiste (entfällt, Borans Wunsch)
        dl.rectangle((150, 1790, 930, 1794), fill=(80, 80, 80, 255)); dl.rectangle((150, 1790, 150 + 780 * rev, 1794), fill=IVORY + (255,))
    im.paste(lay, (0, 0), lay)
    return im
F = [frame(.48, .66, .46, 0.0, 'LAUBAN, MÄRZ 1945', 'NIEDERSCHLESIEN', rev=0.0),
     frame(.24, .25, .42, 0.35, 'JOSEPH GOEBBELS', 'REICHSMINISTER FÜR PROPAGANDA', rev=.35),
     frame(.66, .50, .36, 0.7, 'EISERNES KREUZ', '2. KLASSE', rev=.7),
     frame(.64, .40, .78, 1.0, 'ER WAR 16 JAHRE ALT.', None, big=True, rev=1.0)]
for i, f in enumerate(F): f.save(f'{OUT}/frame{i + 1}.jpg', quality=92)
sheet = Image.new('RGB', (4 * 540 + 5 * 20, 960 + 40), (24, 24, 24))
for i, f in enumerate(F): sheet.paste(f.resize((540, 960), Image.LANCZOS), (20 + i * 560, 20))
sheet.save(f'{OUT}/storyboard.jpg', quality=90)
