# Thumbnail v5, Folge 1 (ohne Hitler), drei Varianten für YouTube "Testen und vergleichen".
# A: UFA-Tonwoche 470 (7.9.1939), deutscher Soldat reißt das polnische Hoheitszeichen vom Schlagbaum, Schild rot.
# B: Linienschiff Schleswig-Holstein vor der Westerplatte, "4:45 UHR" schlägt aus der Mündung.
# C: Karte 1.9.1939 (Grenzen aus ../kod/borders1939.py), Polen rot, Angriffspfeile aus Pommern, Ostpreußen, Schlesien, Slowakei.
# python3 make_thumbs5.py SRC_DIR OUT_DIR GEO_DIR   (SRC_DIR: a.jpg, b0.jpg, quarterback.otf; GEO_DIR: cshapes, ne_50m_admin_0_countries, ne_10m_land)
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont

SRC, OUT = sys.argv[1].rstrip('/') + '/', sys.argv[2].rstrip('/') + '/'
GEO = sys.argv[3].rstrip('/') if len(sys.argv) > 3 else ''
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

# ---------------- C: Karte, Angriff von drei Seiten ----------------
def make_c():
    sys.path.insert(0, __file__.rsplit('/', 2)[0] + '/kod')
    from borders1939 import borders, load
    from shapely.geometry import shape, box
    from shapely.ops import unary_union
    R = borders(GEO)
    S2 = 2; WW, HH = W * S2, H * S2
    K = 82 * S2; CL = np.cos(np.radians(52)); LON0, X0, LAT0 = 20.6, 905 * S2, 56.2
    def P(lon, lat): return ((lon - LON0) * CL * K + X0, (LAT0 - lat) * K)
    view = box(-2, 45, 34, 58)
    def polys(g):
        g = g.intersection(view)
        for q in getattr(g, 'geoms', [g]):
            if q.geom_type == 'Polygon' and not q.is_empty: yield q
    def fill(dr, g, col, outline=None, w=0, hole=(14, 20, 30)):
        for q in polys(g):
            dr.polygon([P(*c) for c in q.exterior.coords], fill=col)
            for h in q.interiors: dr.polygon([P(*c) for c in h.coords], fill=hole)
            if outline: dr.line([P(*c) for c in q.exterior.coords], fill=outline, width=w)
    land = unary_union([shape(f['geometry']).buffer(0) for f in load(GEO, 'ne_10m_land') if shape(f['geometry']).intersects(view)])
    im = Image.new('RGB', (WW, HH), (14, 20, 30)); dr = ImageDraw.Draw(im)
    fill(dr, land, (40, 40, 42))
    for k, g in R.items():
        if k not in ('DE', 'PL', 'DZ', 'SK'): fill(dr, g, (40, 40, 42), (62, 62, 64), 2 * S2)
    fill(dr, R['DE'], (78, 80, 86), (110, 112, 118), 2 * S2)
    fill(dr, R['DZ'], (78, 80, 86), (110, 112, 118), 2 * S2)
    fill(dr, R['SK'], (66, 68, 74), (110, 112, 118), 2 * S2)
    # Polen mit weichem Leuchten
    pm = Image.new('L', (WW, HH), 0); fill(ImageDraw.Draw(pm), R['PL'], 255, hole=0)
    glow = pm.filter(ImageFilter.GaussianBlur(28 * S2))
    a = np.array(im, np.float32); g = np.array(glow, np.float32)[..., None] / 255; m = np.array(pm, np.float32)[..., None] / 255
    a = a + (1 - m) * g * np.array([120, 10, 18], np.float32) * 0.8
    tex = np.array(Image.effect_noise((WW // 4, HH // 4), 40).resize((WW, HH), Image.BICUBIC), np.float32)[..., None] / 255
    pol = np.array([150, 18, 30], np.float32) * (0.82 + 0.3 * tex)
    a = a * (1 - m) + pol * m
    # Landtextur überall leicht
    a *= (0.92 + 0.12 * tex)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(im)
    for q in polys(R['PL']): dr.line([P(*c) for c in q.exterior.coords], fill=(226, 200, 190), width=3 * S2)
    # Pfeile (Bogen, verjüngt), Angriffsrichtungen 1.9.1939
    def arrow(pts, w0=26, w1=44):
        (x0, y0), (x1, y1), (x2, y2) = [P(*q) for q in pts]
        t = np.linspace(0, 1, 60)
        bx = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * x1 + t ** 2 * x2
        by = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * y1 + t ** 2 * y2
        dx, dy = np.gradient(bx), np.gradient(by); n = np.hypot(dx, dy); nx, ny = -dy / n, dx / n
        hl = 0.30; body = t <= 1 - hl
        wv = (w0 * 0.35 + (w0 - w0 * 0.35) * (t / (1 - hl))) * S2 / 2
        L = [(bx[i] + nx[i] * wv[i], by[i] + ny[i] * wv[i]) for i in range(60) if body[i]]
        Rr = [(bx[i] - nx[i] * wv[i], by[i] - ny[i] * wv[i]) for i in range(60) if body[i]]
        ib = np.where(body)[0][-1]; hw = w1 * S2
        head = [(bx[ib] + nx[ib] * hw, by[ib] + ny[ib] * hw), (bx[-1], by[-1]), (bx[ib] - nx[ib] * hw, by[ib] - ny[ib] * hw)]
        return L + head + Rr[::-1]
    arrows = [[(15.4, 53.9), (17.2, 53.9), (18.6, 53.45)],      # Pommern über den Korridor
              [(20.6, 54.0), (20.8, 53.4), (20.9, 52.75)],      # Ostpreußen nach Süden
              [(16.6, 51.0), (17.9, 51.5), (19.0, 51.35)],      # Schlesien nach Osten
              [(20.3, 49.05), (20.2, 49.6), (20.25, 50.15)]]    # Slowakei nach Norden
    sh = Image.new('L', (WW, HH), 0); ar = Image.new('L', (WW, HH), 0)
    for q in arrows:
        poly = arrow(q); ImageDraw.Draw(ar).polygon(poly, fill=255)
        ImageDraw.Draw(sh).polygon([(x + 8 * S2, y + 10 * S2) for x, y in poly], fill=255)
    base = im.convert('RGBA')
    o = Image.new('RGBA', (WW, HH), (0, 0, 0, 0)); o.putalpha(sh.filter(ImageFilter.GaussianBlur(10 * S2)).point(lambda v: v * 190 // 255)); base.alpha_composite(o)
    o = Image.new('RGBA', (WW, HH), IVORY + (0,)); o.putalpha(ar); base.alpha_composite(o)
    can = film(base.convert('RGB').resize((W, H), Image.LANCZOS), 7, 0.75).convert('RGBA')
    def lab(s, lon, lat, size, col, track=4, a=255):
        L = text_layer(s, qb(size), track); x, y = P(lon, lat)
        put(can, L, (x / S2 - L.width / 2, y / S2 - L.height / 2), col, shadow=150, sblur=6)
    lab('POLEN', 23.2, 51.0, 58, IVORY, 10)
    lab('WARSCHAU', 21.01, 52.5, 20, IVORY, 2)
    x, y = P(21.01, 52.23); ImageDraw.Draw(can).rectangle((x / S2 - 5, y / S2 - 5, x / S2 + 5, y / S2 + 5), fill=IVORY)
    lab('DEUTSCHES REICH', 15.0, 49.75, 22, (170, 172, 178), 6)
    lab('OSTPREUSSEN', 21.3, 54.55, 18, (170, 172, 178), 3)
    lab('SLOWAKEI', 19.1, 48.62, 20, (170, 172, 178), 4)
    # Text links
    grad = np.clip(1 - np.arange(W) / 560, 0, 1) ** 1.4 * 190
    o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); o.putalpha(Image.fromarray(np.tile(grad, (H, 1)).astype(np.uint8))); can.alpha_composite(o)
    put(can, text_layer('VON DREI', qb(104), 4), (52, 168), IVORY)
    put(can, text_layer('SEITEN', qb(150), 5), (48, 290), IVORY)
    t3 = text_layer('1. SEPTEMBER 1939', qb(40), 3)
    bar(can, (52, 470, 52 + t3.width + 32, 470 + t3.height + 28), RED)
    put(can, t3, (68, 484), IVORY, shadow=0)
    return can.convert('RGB')

for name, fn in (('A_Schlagbaum', make_a), ('B_445_Uhr', make_b), ('C_Drei_Seiten', make_c)):
    fn().save(OUT + f'Woche1_v5_{name}_1280.jpg', quality=93)
    print(name)
