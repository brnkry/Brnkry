# Thumbnail v5, Folge 1 (ohne Hitler), drei Varianten für YouTube "Testen und vergleichen".
# A: UFA-Tonwoche 470 (7.9.1939), deutscher Soldat reißt das polnische Hoheitszeichen vom Schlagbaum, Schild rot.
# B: Linienschiff Schleswig-Holstein vor der Westerplatte, "4:45 UHR" schlägt aus der Mündung.
# C: Kalenderblatt September 1939, Tage 1 bis 7 durchgestrichen, dahinter Brand aus der UFA-Tonwoche 470.
# python3 make_thumbs5.py SRC_DIR OUT_DIR   (SRC_DIR: a.jpg, b0.jpg, c_bg.jpg, quarterback.otf)
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont

SRC, OUT = sys.argv[1].rstrip('/') + '/', sys.argv[2].rstrip('/') + '/'
W, H = 1280, 720
IVORY = (238, 231, 214); RED = (176, 18, 32)
QB = SRC + 'quarterback.otf'
def qb(n): return ImageFont.truetype(QB, n)
RNG = np.random.default_rng(3)

def grade_bw(im, contrast=1.25, bright=1.0, tint=(1.0, 0.98, 0.93)):
    g = ImageEnhance.Contrast(im.convert('L')).enhance(contrast)
    g = ImageEnhance.Brightness(g).enhance(bright)
    a = np.array(g, np.float32)[..., None] * np.array(tint, np.float32)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def film(can, grain=10, vig=0.55):
    a = np.array(can, np.float32)
    a += RNG.normal(0, grain, a.shape[:2])[..., None]
    ys, xs = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xs - W / 2) / (W / 2)) ** 2 + ((ys - H / 2) / (H / 2)) ** 2)
    a *= (1 - vig * np.clip(r - 0.55, 0, 1) ** 1.4)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def text_layer(s, font, track=0):
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    wid = int(sum(d.textlength(c, font=font) for c in s) + track * (len(s) - 1))
    asc, desc = font.getmetrics()
    L = Image.new('L', (wid + 40, asc + desc + 40), 0); dd = ImageDraw.Draw(L); x = 20
    for c in s:
        dd.text((x, 20), c, font=font, fill=255); x += dd.textlength(c, font=font) + track
    return L.crop(L.getbbox())

def put(can, L, xy, color, shadow=170, sblur=14, glow=None):
    x, y = int(xy[0]), int(xy[1])
    if shadow:
        sh = Image.new('RGBA', can.size, (0, 0, 0, 0))
        m = Image.new('L', can.size, 0); m.paste(L, (x + 6, y + 8))
        sh.putalpha(m.filter(ImageFilter.GaussianBlur(sblur)).point(lambda v: v * shadow // 255))
        can.alpha_composite(sh)
    if glow:
        col, rad, st = glow
        g = Image.new('RGBA', can.size, col + (0,)); m = Image.new('L', can.size, 0); m.paste(L, (x, y))
        g.putalpha(m.filter(ImageFilter.GaussianBlur(rad)).point(lambda v: min(255, int(v * st))))
        can.alpha_composite(g)
    t = Image.new('RGBA', can.size, color + (0,)); m = Image.new('L', can.size, 0); m.paste(L, (x, y))
    t.putalpha(m); can.alpha_composite(t)

def bar(can, box, color, a=255):
    o = Image.new('RGBA', can.size, (0, 0, 0, 0)); ImageDraw.Draw(o).rectangle(box, fill=color + (a,))
    can.alpha_composite(o)

# ---------------- A: Schlagbaum, polnischer Adler ----------------
def make_a():
    im = Image.open(SRC + 'a.jpg').convert('RGB')            # 720x544
    im = im.crop((0, 40, 720, 445)).resize((W, H), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(3, 60, 2))
    bw = grade_bw(im, 1.3, 1.02)
    # rotes Feld des Hoheitszeichens: dunkle Pixel im Schild (Originalkoordinaten x 272-505, y 108-398)
    s = W / 720
    L = np.array(im.convert('L'), np.float32)
    ys, xs = np.mgrid[0:H, 0:W]
    ox, oy = xs / s, ys / s + 40
    inside = (ox > 272) & (ox < 503) & (oy > 110) & (oy < 396) & ~((ox < 330) & (oy < 215))
    inside = Image.fromarray((inside * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))
    dark = np.clip((150 - L) / 70, 0, 1)
    m = np.array(inside, np.float32) / 255 * dark
    a = np.array(bw, np.float32)
    red = np.array([150, 16, 26], np.float32) * (0.55 + 0.9 * (L / 255))[..., None]
    a = a * (1 - m[..., None]) + red * m[..., None]
    can = film(Image.fromarray(a.astype(np.uint8)), 9, 0.7).convert('RGBA')
    # Text links oben im dunklen Bereich
    bar(can, (0, 0, W, H), (0, 0, 0), 0)
    grad = Image.new('L', (W, H)); gd = np.clip(1 - (np.arange(W) / 640), 0, 1) ** 1.3 * 200
    grad = Image.fromarray(np.tile(gd, (H, 1)).astype(np.uint8))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.putalpha(grad); can.alpha_composite(sh)
    put(can, text_layer('TAG 1', qb(168), 5), (44, 64), IVORY)
    t2 = text_layer('1. SEPTEMBER', qb(46), 3); put(can, t2, (48, 260), IVORY)
    t3 = text_layer('1939', qb(46), 3); put(can, t3, (48, 322), IVORY)
    bar(can, (48, 392, 48 + t2.width, 400), RED)
    return can.convert('RGB')

# ---------------- B: Schleswig-Holstein, Mündungsfeuer ----------------
def make_b():
    im = Image.open(SRC + 'b0.jpg').convert('RGB')           # 1920x1080, Mündung bei (765, 632)
    cx0, cy0, cw = 0, 160, 1520
    im = im.crop((cx0, cy0, cx0 + cw, cy0 + cw * 9 // 16)).resize((W, H), Image.LANCZOS)
    s = W / cw; mx, my = (765 - cx0) * s, (632 - cy0) * s
    bw = grade_bw(im, 1.35, 0.78, (0.92, 0.96, 1.0))
    can = bw.convert('RGBA')
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    # Feuerkegel nach links aus der Mündung
    dx, dy = mx - xs, ys - my
    cone = np.exp(-(dy / (40 + 0.32 * np.clip(dx, 0, None))) ** 2) * np.clip(dx / 40, 0, 1) * np.exp(-np.clip(dx, 0, None) / 700)
    core = np.exp(-((xs - mx + 20) ** 2 + (ys - my) ** 2) / (2 * 34 ** 2))
    halo = np.exp(-((xs - mx + 160) ** 2 / (2 * 330 ** 2) + (ys - my) ** 2 / (2 * 230 ** 2)))
    a = np.array(can.convert('RGB'), np.float32)
    def add(col, k):
        nonlocal a; a = a + np.array(col, np.float32) * k[..., None]
    add((150, 40, 20), halo * 0.9)
    add((255, 170, 90), cone * 1.0)
    add((255, 240, 220), np.clip(cone * 1.6 - 0.6, 0, 1) + core * 1.3)
    a = np.where(a > 200, 200 + 55 * (1 - np.exp(-(a - 200) / 55)), a)   # weiches Abrollen statt hartem Clipping
    can = film(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 8, 0.6).convert('RGBA')
    # 4:45 UHR schlägt aus der Mündung: rechte Kante kurz vor der Mündung, mittig auf der Rohrachse
    L = text_layer('4:45', qb(230), 6)
    tx = mx - 34 - L.width; ty = my - L.height / 2 - 6
    put(can, L, (tx, ty), (255, 246, 232), shadow=120, sblur=18, glow=((255, 120, 40), 30, 1.6))
    U = text_layer('UHR', qb(84), 6)
    put(can, U, (tx + L.width - U.width, ty + L.height + 22), (255, 246, 232), shadow=140, sblur=12, glow=((255, 120, 40), 22, 1.0))
    t2 = text_layer('1. SEPTEMBER 1939  WESTERPLATTE', qb(46), 3)
    bar(can, (0, 612, 70 + t2.width + 34, 676), (10, 10, 12), 215)
    bar(can, (0, 612, 14, 676), RED)
    put(can, t2, (52, 644 - t2.height / 2), IVORY, shadow=0)
    return can.convert('RGB')

# ---------------- C: Kalenderblatt ----------------
def make_c():
    bg = Image.open(SRC + 'c_bg.jpg').convert('RGB').crop((0, 30, 720, 435)).resize((W, H), Image.LANCZOS)
    bg = grade_bw(bg.filter(ImageFilter.GaussianBlur(5)), 1.2, 0.55, (1.0, 0.93, 0.88))
    can = film(bg, 8, 0.8).convert('RGBA')
    PW, PH = 560, 600
    page = Image.new('RGBA', (PW, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(page)
    paper = np.array([232, 222, 198], np.float32) + RNG.normal(0, 5, (PH, PW, 1))
    yy, xx = np.mgrid[0:PH, 0:PW]
    paper *= (1 - 0.18 * (((xx - PW / 2) / PW) ** 2 + ((yy - PH / 2) / PH) ** 2) * 2)[..., None]
    page = Image.fromarray(np.clip(np.dstack([paper, np.full((PH, PW), 255)]), 0, 255).astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(page)
    d.rectangle((0, 0, PW, 110), fill=(150, 18, 28, 255))
    hd = text_layer('SEPTEMBER 1939', qb(52), 3)
    page.paste((240, 232, 214), (int((PW - hd.width) / 2), int(55 - hd.height / 2)), hd)
    days = ['MO', 'DI', 'MI', 'DO', 'FR', 'SA', 'SO']
    cw, x0, y0, rh = 74, 21, 140, 74
    f1, f2 = qb(30), qb(44)
    for i, n in enumerate(days):
        T = text_layer(n, f1); page.paste((70, 60, 50), (int(x0 + i * cw + cw / 2 - T.width / 2), int(y0 - T.height / 2)), T)
    # 1.9.1939 = Freitag
    pos = {}
    for day in range(1, 31):
        k = day + 3; r, c = k // 7, k % 7
        x, y = x0 + c * cw + cw / 2, y0 + 62 + r * rh
        pos[day] = (x, y)
        col = (150, 18, 28) if c == 6 else (40, 34, 30)
        T = text_layer(str(day), f2); page.paste(col, (int(x - T.width / 2), int(y - T.height / 2)), T)
    # Tage 1 bis 7 rot durchgestrichen (Kreuz wie mit Stift)
    st = Image.new('RGBA', (PW, PH), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    for day in range(2, 8):
        x, y = pos[day]; j = RNG.uniform(-3, 3, 4)
        sd.line([(x - 24 + j[0], y - 22), (x + 24, y + 22 + j[1])], fill=(176, 14, 30, 225), width=6)
        sd.line([(x + 24 + j[2], y - 22), (x - 24, y + 22 + j[3])], fill=(176, 14, 30, 225), width=6)
    page.alpha_composite(st)
    # Ring um die 1
    x, y = pos[1]; d.ellipse((x - 40, y - 38, x + 40, y + 38), outline=(176, 14, 30, 255), width=5)
    pg = page.rotate(-5, resample=Image.BICUBIC, expand=True)
    px, py = 700, 40
    sh = Image.new('RGBA', can.size, (0, 0, 0, 0)); m = Image.new('L', can.size, 0)
    m.paste(pg.getchannel('A'), (px + 18, py + 22)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(20)).point(lambda v: v * 200 // 255))
    can.alpha_composite(sh); can.alpha_composite(pg, (px, py))
    # Text links
    put(can, text_layer('DIE ERSTE', qb(112), 4), (56, 150), IVORY)
    put(can, text_layer('WOCHE', qb(184), 6), (52, 290), IVORY)
    t3 = text_layer('TAG FÜR TAG', qb(56), 4)
    bar(can, (56, 540, 56 + t3.width + 36, 540 + t3.height + 30), RED)
    put(can, t3, (74, 555), IVORY, shadow=0)
    return can.convert('RGB')

for name, fn in (('A_Schlagbaum', make_a), ('B_445_Uhr', make_b), ('C_Erste_Woche', make_c)):
    fn().save(OUT + f'Woche1_v5_{name}_1280.jpg', quality=93)
    print(name)
