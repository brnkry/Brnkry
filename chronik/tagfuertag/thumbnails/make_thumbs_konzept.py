# Neue Thumbnail-Konzepte (Woche 1 und 2): große Schrift, eine klare Idee je Bild.
#  1 Karte  : alte Papierkarte Europas, über Polen brennt ein Loch (wächst jede Woche)
#  2 Kalender: Kalenderblatt September 1939, die Tage der Woche rot durchgestrichen
#  3 Gesicht: Gesicht aus dem Video + ein großes Wort
#  4 Zeitung: Extrablatt mit Schlagzeile
# python3 make_thumbs_konzept.py GEO QB.otf FRAMES_DIR BOY.jpg OUT WOCHE [VARIANTEN]
import sys, os, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'kod')); sys.path.insert(0, HERE)
from borders1939 import borders
from serie import serie
GEO, QB, FR, BOY, OUT, WEEK = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], int(sys.argv[6])
ONLY = set(sys.argv[7:])
W, H = 1280, 720
WHITE, RED, IVORY, INK = (246, 244, 238), (220, 20, 60), (236, 232, 222), (34, 26, 20)
SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
SERIF_R = '/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf'
SERIF_B = '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'
rng = np.random.default_rng(7)

def qb(n): return ImageFont.truetype(QB, n)
def tl(s, font, track=0):
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    wid = int(sum(d.textlength(c, font=font) for c in s) + track*(len(s) - 1))
    a, de = font.getmetrics(); T = Image.new('L', (wid + 40, a + de + 40), 0); dd = ImageDraw.Draw(T); xx = 20
    for c in s: dd.text((xx, 20), c, font=font, fill=255); xx += dd.textlength(c, font=font) + track
    return T.crop(T.getbbox())
def put(c, T, xy, col, shadow=230, blur=12, off=(4, 6)):
    x0, y0 = int(xy[0]), int(xy[1])
    if shadow:
        mm = Image.new('L', c.size, 0); mm.paste(T, (x0 + off[0], y0 + off[1]))
        sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); sh.putalpha(mm.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v*shadow//255)); c.alpha_composite(sh)
    t = Image.new('RGBA', c.size, col + (0,)); mm = Image.new('L', c.size, 0); mm.paste(T, (x0, y0)); t.putalpha(mm); c.alpha_composite(t)
def fit(s, size, maxw, track=6, font=None):
    while True:
        T = tl(s, (font or qb)(size), track)
        if T.width <= maxw or size < 20: return T
        size -= 4
def noise(h, w, scale, seed):
    r = np.random.default_rng(seed).random((h//scale + 2, w//scale + 2)).astype(np.float32)
    return cv2.resize(r, (w, h), interpolation=cv2.INTER_CUBIC)
def fbm(h, w, seed, oct=5, base=128):
    out = np.zeros((h, w), np.float32); a = 1.0; s = base; tot = 0
    for i in range(oct):
        out += a*noise(h, w, max(2, s), seed + i); tot += a; a *= 0.5; s //= 2
    return out/tot
def grain(img, k=0.03):
    a = np.asarray(img).astype(np.float32)/255
    a = a + np.random.default_rng(3).normal(0, k, a.shape[:2])[..., None]
    return Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8))
def vignette(a, k=0.8, cy=0.5):
    h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    v = 1 - k*np.clip(np.sqrt(((x - w/2)/w)**2*1.3 + ((y - h*cy)/h)**2*1.8) - 0.15, 0, 1)**1.4
    return a*v[..., None]
def frame(name):
    return Image.open(os.path.join(FR, name)).convert('RGB')
def cover(im, w, h, cx=0.5, cy=0.5):
    s = max(w/im.width, h/im.height); im = im.resize((int(im.width*s + 1), int(im.height*s + 1)), Image.LANCZOS)
    x = int((im.width - w)*cx); y = int((im.height - h)*cy); return im.crop((x, y, x + w, y + h))
def toned(im, col=(1.0, 0.93, 0.82), con=1.15, bright=1.0):
    a = np.asarray(im.convert('L')).astype(np.float32)/255
    a = np.clip((a - 0.5)*con + 0.5, 0, 1)*bright
    return a[..., None]*np.array(col)

# ---------------------------------------------------------------- 1 Karte mit Brandloch
def paper(h, w, seed=1, base=(0.86, 0.79, 0.64)):
    n = fbm(h, w, seed, 6, 256); f = fbm(h, w, seed + 20, 3, 32)
    a = np.array(base)[None, None]*(0.80 + 0.28*n[..., None]) - 0.06*(f[..., None] > 0.62)
    stains = np.clip((fbm(h, w, seed + 40, 3, 300) - 0.58)*4, 0, 1)
    return a*(1 - 0.18*stains[..., None])
def V1():
    S2 = 2; w, h = 1600*S2, 1000*S2
    lon0, lat0, lon1, lat1 = -4.0, 36.5, 36.0, 60.5
    kx = math.cos(math.radians(52))
    def XY(lon, lat): return ((lon - lon0)*kx/((lon1 - lon0)*kx)*w, (lat1 - lat)/(lat1 - lat0)*h)
    def polys(geom):
        for q in getattr(geom, 'geoms', [geom]):
            yield np.int32([XY(*c) for c in q.exterior.coords])
    B = borders(GEO)
    sea = paper(h, w, 3, (0.70, 0.70, 0.62))
    land = np.zeros((h, w), np.uint8); edge = np.zeros((h, w), np.uint8)
    for k, g in B.items():
        for p in polys(g): cv2.fillPoly(land, [p], 255, cv2.LINE_AA); cv2.polylines(edge, [p], True, 255, 3*S2, cv2.LINE_AA)
    land = land.astype(np.float32)/255; edge = cv2.GaussianBlur(edge.astype(np.float32)/255, (0, 0), 1.0)
    a = sea*(1 - land[..., None]) + paper(h, w, 5)*land[..., None]
    coast = cv2.morphologyEx((land > 0.5).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8)).astype(np.float32)
    a = a*(1 - 0.55*edge[..., None]) + 0.0
    a = a*(1 - 0.5*cv2.GaussianBlur(coast, (0, 0), 3)[..., None])
    # Polen rot schraffiert wie mit Tinte
    pm = np.zeros((h, w), np.uint8)
    for p in polys(B['PL']): cv2.fillPoly(pm, [p], 255, cv2.LINE_AA)
    pm = pm.astype(np.float32)/255
    a = a*(1 - 0.35*pm[..., None]) + pm[..., None]*np.array([0.55, 0.08, 0.08])*0.35
    # Brandloch
    cx, cy = XY(*((18.9, 51.7) if WEEK == 1 else (21.4, 51.9)))
    R = (105 if WEEK == 1 else 215)*S2
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((x - cx)/1.15)**2 + (y - cy)**2)/R
    d = d + (fbm(h, w, 11, 4, 180) - 0.5)*0.6 + (fbm(h, w, 12, 3, 40) - 0.5)*0.25
    hole = (d < 1).astype(np.float32); hole = cv2.GaussianBlur(hole, (0, 0), 1.2)
    char = np.clip(1 - (d - 1)/0.35, 0, 1)*(d >= 1)
    ember = np.exp(-((d - 1)/0.03)**2)
    a = a*(1 - 0.9*char[..., None]**1.5)
    table = np.array([0.05, 0.035, 0.03])*(0.6 + 0.8*fbm(h, w, 30, 3, 200))[..., None]
    a = a*(1 - hole[..., None]) + table*hole[..., None]
    glow = np.array([1.0, 0.42, 0.12])
    a = a + ember[..., None]*glow*1.4*(0.6 + 0.6*fbm(h, w, 13, 3, 20))[..., None]
    a = a + cv2.GaussianBlur(ember, (0, 0), 14*S2)[..., None]*glow*0.9
    # Rauch
    sm = np.clip(fbm(h, w, 50, 5, 160) - 0.35, 0, 1)*np.exp(-np.clip((cy - y), 0, None)/(R*2.2))*(y < cy + R*0.3)*np.exp(-((x - cx)/(R*1.6))**2)
    a = a*(1 - 0.35*sm[..., None]) + sm[..., None]*0.25
    # Schrift auf Karte
    M = Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8))
    dd = ImageDraw.Draw(M); f = ImageFont.truetype(SERIF_R, 30*S2)
    for name, ll in (('DEUTSCHES REICH', (10.2, 51.0)), ('FRANKREICH', (2.3, 47.0)), ('SOWJETUNION', (30.5, 55.5)), ('OSTSEE', (17.0, 56.0))):
        px, py = XY(*ll); dd.text((px, py), name, font=f, fill=(60, 45, 30), anchor='mm')
    global BURN; BURN = (M.copy(), cx, cy, R)
    # Perspektive: Karte liegt auf dem Tisch
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    dst = np.float32([[w*0.10, h*0.02], [w*0.98, h*0.05], [w*1.08, h*1.02], [w*-0.08, h*0.98]])
    Pm = cv2.getPerspectiveTransform(src, dst)
    A = cv2.warpPerspective(np.asarray(M).astype(np.float32)/255, Pm, (w, h), borderValue=(0.03, 0.025, 0.02))
    A = cv2.resize(A, (W, H), interpolation=cv2.INTER_AREA)
    A = vignette(A, 0.9, 0.55)
    c = grain(Image.fromarray((np.clip(A, 0, 1)*255).astype(np.uint8)), 0.025).convert('RGBA')
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([0, 0, 760, H], fill=(0, 0, 0, 150))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(120)))
    t1 = 'DER KRIEG' if WEEK == 1 else 'POLEN'; t2 = 'BEGINNT' if WEEK == 1 else 'BRENNT'
    T = fit(t1, 170, 640); put(c, T, (50, 150), WHITE)
    T2 = fit(t2, 170, 640); put(c, T2, (50, 150 + T.height + 22), WHITE)
    serie(c, WEEK, qb, tl, put); return c

# ---------------------------------------------------------------- 2 Kalenderblatt
def V2():
    bg = cover(frame('s323.png' if WEEK == 2 else 's267.png'), W, H, 0.5, 0.5)
    a = toned(bg, (1.0, 0.9, 0.8), 1.2, 0.75); a = vignette(a, 0.9)
    c = grain(Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)), 0.03).convert('RGBA')
    # Blatt
    pw, ph = 560, 560
    P = Image.fromarray((np.clip(paper(ph, pw, 9, (0.93, 0.90, 0.82)), 0, 1)*255).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(P)
    d.rectangle([0, 0, pw, 118], fill=(150, 18, 32, 255))
    fh = ImageFont.truetype(SERIF_B, 64); d.text((pw/2, 40), 'SEPTEMBER', font=fh, fill=(246, 240, 228), anchor='mm')
    d.text((pw/2, 92), '1939', font=ImageFont.truetype(SERIF_B, 38), fill=(246, 240, 228), anchor='mm')
    fd = ImageFont.truetype(SERIF_B, 26); fn = ImageFont.truetype(SERIF_B, 44)
    cw = pw/7; y0 = 150
    for i, n in enumerate(['MO', 'DI', 'MI', 'DO', 'FR', 'SA', 'SO']):
        d.text((cw*i + cw/2, y0), n, font=fd, fill=(150, 18, 32) if i == 6 else (60, 50, 40), anchor='mm')
    rows = []
    for day in range(1, 31):
        col = (day + 3) % 7                       # 1.9.1939 war ein Freitag (Index 4)
        row = (day + 3)//7
        x = cw*col + cw/2; y = y0 + 58 + row*76
        d.text((x, y), str(day), font=fn, fill=(150, 18, 32) if col == 6 else INK, anchor='mm'); rows.append((day, x, y))
    X = Image.new('RGBA', (pw, ph), (0, 0, 0, 0)); dx = ImageDraw.Draw(X)
    for day, x, y in rows:
        lo, hi = (1, 7) if WEEK == 1 else (8, 14)
        if day <= hi:
            col = (200, 16, 40, 235) if day >= lo else (90, 80, 70, 200)
            j = lambda: rng.normal(0, 2.5)
            dx.line([(x - 26 + j(), y - 26 + j()), (x + 26 + j(), y + 26 + j())], fill=col, width=8)
            dx.line([(x + 26 + j(), y - 26 + j()), (x - 26 + j(), y + 26 + j())], fill=col, width=8)
    P.alpha_composite(X.filter(ImageFilter.GaussianBlur(0.6)))
    P = P.rotate(-5, resample=Image.BICUBIC, expand=True)
    shd = Image.new('RGBA', P.size, (0, 0, 0, 0)); shd.putalpha(P.split()[3].filter(ImageFilter.GaussianBlur(18)).point(lambda v: v*180//255))
    ox, oy = 680, 70
    c.alpha_composite(Image.new('RGBA', c.size, (0, 0, 0, 0)))
    tmp = Image.new('RGBA', c.size, (0, 0, 0, 0)); tmp.paste(shd, (ox + 14, oy + 20), shd); c.alpha_composite(tmp)
    tmp = Image.new('RGBA', c.size, (0, 0, 0, 0)); tmp.paste(P, (ox, oy), P); c.alpha_composite(tmp)
    T0 = tl('DER ZWEITE WELTKRIEG', qb(40), 5); put(c, T0, (54, 190), IVORY)
    T = fit(f'WOCHE {WEEK}', 190, 600, 6); put(c, T, (50, 190 + T0.height + 22), WHITE)
    s = '1. BIS 7. SEPTEMBER' if WEEK == 1 else '8. BIS 14. SEPTEMBER'
    T3 = tl(s, qb(40), 5); put(c, T3, (54, 190 + T0.height + 44 + T.height), IVORY)
    return c

# ---------------------------------------------------------------- 3 Gesicht + großes Wort
def V3():
    if WEEK == 2:
        im = Image.open(os.path.join(HERE, 'quellen', 'Woche2_H_Bryan_0934_farbig_Boran.jpg')).convert('RGB')
        bg = cover(im, W, H, 0.15, 1.0); word, sub = 'ALLEIN', 'WARUM HILFT POLEN NIEMAND?'
    else:
        bg = cover(Image.open(BOY).convert('RGB'), W, H, 0.42, 0.65); word, sub = '4:45 UHR', 'DER MORGEN, DER ALLES VERÄNDERTE'
    a = np.asarray(bg).astype(np.float32)/255
    a = vignette(a, 0.7)
    gx = np.linspace(1, 0, W)[None, :, None]
    side = np.clip((np.linspace(0, 1, W) - 0.45)/0.4, 0, 1)[None, :, None]       # rechts dunkler für Text
    a = a*(1 - 0.72*side)
    c = grain(Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)), 0.02).convert('RGBA')
    T = fit(word, 210, 600, 6); x = W - 50 - T.width; y = 200
    put(c, T, (x, y), WHITE)
    ImageDraw.Draw(c).rectangle([x, y + T.height + 22, x + T.width, y + T.height + 34], fill=RED + (255,))
    S = fit(sub, 40, 600, 4); put(c, S, (W - 50 - S.width, y + T.height + 56), IVORY)
    serie(c, WEEK, qb, tl, put); return c

# ---------------------------------------------------------------- 4 Extrablatt
def V4():
    pw, ph = 1000, 1240
    P = Image.fromarray((np.clip(paper(ph, pw, 21, (0.90, 0.87, 0.78)), 0, 1)*255).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(P)
    d.text((pw/2, 70), 'EXTRABLATT', font=ImageFont.truetype(SERIF_B, 92), fill=INK, anchor='mm')
    date = 'Freitag, den 1. September 1939' if WEEK == 1 else 'Sonnabend, den 9. September 1939'
    d.line([(40, 130), (pw - 40, 130)], fill=INK, width=4); d.line([(40, 172), (pw - 40, 172)], fill=INK, width=2)
    d.text((pw/2, 151), date, font=ImageFont.truetype(SERIF_R, 30), fill=INK, anchor='mm')
    head = 'KRIEG!' if WEEK == 1 else 'WARSCHAU'
    head2 = None if WEEK == 1 else 'WEHRT SICH'
    f = ImageFont.truetype(SERIF_B, 250 if WEEK == 1 else 150)
    d.text((pw/2, 300 if WEEK == 1 else 270), head, font=f, fill=INK, anchor='mm')
    if head2: d.text((pw/2, 420), head2, font=ImageFont.truetype(SERIF_B, 130), fill=INK, anchor='mm')
    sub = 'Deutsche Truppen in Polen einmarschiert' if WEEK == 1 else 'Die Hauptstadt ist von deutschen Truppen bedroht'
    yb = 470 if WEEK == 1 else 560
    d.text((pw/2, yb), sub, font=ImageFont.truetype(SERIF_B, 42), fill=INK, anchor='mm')
    ph_ = cover(frame('s267.png' if WEEK == 1 else 's339.png'), 900, 520, 0.5, 0.4)
    pa = toned(ph_, (0.85, 0.82, 0.75), 1.1, 0.95)
    P.paste(Image.fromarray((np.clip(pa, 0, 1)*255).astype(np.uint8)), (50, yb + 50))
    fcol = ImageFont.truetype(SERIF_R, 22)
    for i in range(14):
        yy = yb + 600 + i*28
        if yy > ph - 20: break
        for cx0 in (50, 520):
            d.line([(cx0, yy), (cx0 + 430 - rng.integers(0, 60), yy)], fill=(80, 70, 60), width=7)
    a = np.asarray(P.convert('RGB')).astype(np.float32)/255
    a = a*(0.85 + 0.15*fbm(ph, pw, 70, 3, 200)[..., None])
    P = Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)).convert('RGBA')
    P = P.rotate(4, resample=Image.BICUBIC, expand=True)
    tab = paper(H, W, 80, (0.20, 0.13, 0.08)); tab = vignette(tab, 0.9)
    c = Image.fromarray((np.clip(tab, 0, 1)*255).astype(np.uint8)).convert('RGBA')
    sc = 0.68; P = P.resize((int(P.width*sc), int(P.height*sc)), Image.LANCZOS)
    ox, oy = 575, -30
    shd = Image.new('RGBA', P.size, (0, 0, 0, 0)); shd.putalpha(P.split()[3].filter(ImageFilter.GaussianBlur(22)).point(lambda v: v*200//255))
    tmp = Image.new('RGBA', c.size, (0, 0, 0, 0)); tmp.paste(shd, (ox + 18, oy + 24), shd); c.alpha_composite(tmp)
    tmp = Image.new('RGBA', c.size, (0, 0, 0, 0)); tmp.paste(P, (ox, oy), P); c.alpha_composite(tmp)
    a = vignette(np.asarray(c.convert('RGB')).astype(np.float32)/255, 0.6, 0.45)
    c = grain(Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)), 0.02).convert('RGBA')
    T0 = tl('DER ZWEITE WELTKRIEG', qb(40), 5); put(c, T0, (54, 200), IVORY)
    T = fit(f'WOCHE {WEEK}', 180, 520, 6); put(c, T, (50, 200 + T0.height + 22), WHITE)
    s = '1. BIS 7. SEPTEMBER 1939' if WEEK == 1 else '8. BIS 14. SEPTEMBER 1939'
    T3 = fit(s, 36, 500, 4); put(c, T3, (54, 200 + T0.height + 44 + T.height), IVORY)
    return c


# ---------------------------------------------------------------- 5/6 Kalender auf dem Foto, Kalenderhintergrund = brennendes Polen
def cal_card(style):
    if 'BURN' not in globals(): V1()
    M, cx, cy, R = BURN
    cw_, ch_ = 500, 600
    # Ausschnitt um Polen (Kartenauflösung 3200x2000)
    bw = 1500; bh = int(bw*ch_/cw_) if style == 'b' else int(bw*0.42)
    x0 = int(cx - bw*0.48); y0 = int(cy - bh*0.5)
    crop = M.crop((x0, y0, x0 + bw, y0 + bh))
    card = Image.new('RGBA', (cw_, ch_), (16, 14, 13, 235))
    if style == 'b':
        img = np.asarray(crop.resize((cw_, ch_), Image.LANCZOS)).astype(np.float32)/255
        img = img*0.55; img[:150] *= 0.7
        card = Image.fromarray((np.clip(img, 0, 1)*255).astype(np.uint8)).convert('RGBA'); top = 0
    else:
        hh = 230; img = np.asarray(crop.resize((cw_, hh), Image.LANCZOS)).astype(np.float32)/255
        g = np.linspace(1, 0.35, hh)[:, None, None]; img = img*np.minimum(1, g + 0.4)
        card.paste(Image.fromarray((np.clip(img, 0, 1)*255).astype(np.uint8)), (0, 0)); top = hh
    d = ImageDraw.Draw(card)
    # Kopf
    T = tl('SEPTEMBER 1939', qb(50), 6)
    hy = 22 if style == 'b' else top - T.height - 18
    put(card, T, ((cw_ - T.width)/2, hy), WHITE, shadow=255, blur=8, off=(0, 3))
    gy = (hy + T.height + 30) if style == 'b' else top + 26
    cw = (cw_ - 40)/7; x0g = 20
    for i, n in enumerate(['MO', 'DI', 'MI', 'DO', 'FR', 'SA', 'SO']):
        t = tl(n, qb(22), 2); put(card, t, (x0g + cw*i + (cw - t.width)/2, gy), IVORY if i < 6 else (235, 90, 100), shadow=200, blur=4, off=(0, 2))
    rh = (ch_ - gy - 50)/5
    lo, hi = (1, 7) if WEEK == 1 else (8, 14)
    X = Image.new('RGBA', card.size, (0, 0, 0, 0)); dx = ImageDraw.Draw(X)
    for day in range(1, 31):
        col = (day + 3) % 7; row = (day + 3)//7
        x = x0g + cw*col + cw/2; y = gy + 40 + row*rh + rh/2
        cur = lo <= day <= hi; past = day < lo
        if cur:
            dx.rounded_rectangle([x - cw/2 + 3, y - rh/2 + 3, x + cw/2 - 3, y + rh/2 - 3], 8, fill=RED + (235,))
        t = tl(str(day), qb(40 if cur else 34), 2)
        fill = WHITE if cur else ((150, 140, 130) if past else IVORY)
        put(card, t, (x - t.width/2, y - t.height/2), fill, shadow=200 if not cur else 0, blur=4, off=(0, 2))
        if past or cur:
            j = lambda: rng.normal(0, 2)
            k = 20 if cur else 17; cc = (255, 255, 255, 230) if cur else (200, 30, 50, 220)
            if past:
                dx.line([(x - k + j(), y - k + j()), (x + k + j(), y + k + j())], fill=cc, width=5)
                dx.line([(x + k + j(), y - k + j()), (x - k + j(), y + k + j())], fill=cc, width=5)
    card.alpha_composite(X)
    card.alpha_composite(X.filter(ImageFilter.GaussianBlur(10)).point(lambda v: v) if False else Image.new('RGBA', card.size, (0, 0, 0, 0)))
    # Rand
    ImageDraw.Draw(card).rectangle([0, 0, cw_ - 1, ch_ - 1], outline=(255, 255, 255, 60), width=2)
    return card
def V5(style='a'):
    if WEEK == 2:
        bg = cover(Image.open(os.path.join(HERE, 'quellen', 'Woche2_H_Bryan_0934_farbig_Boran.jpg')).convert('RGB'), W, H, 0.05, 1.0)
    else:
        bg = cover(Image.open(BOY).convert('RGB'), W, H, 0.85, 0.65)
    a = np.asarray(bg).astype(np.float32)/255
    side = np.clip((np.linspace(0, 1, W) - 0.5)/0.3, 0, 1)[None, :, None]
    a = vignette(a*(1 - 0.7*side), 0.6)
    c = grain(Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)), 0.02).convert('RGBA')
    card = cal_card(style); sc = 0.84; card = card.resize((int(card.width*sc), int(card.height*sc)), Image.LANCZOS)
    T = tl(f'WOCHE {WEEK}', qb(70), 6); pad = 14; L = tl('DER ZWEITE WELTKRIEG', qb(30), 4)
    bh = T.height + 2*pad; tot = L.height + 10 + bh + 12 + card.height
    ox = W - card.width - 56; top = (H - tot)//2
    put(c, L, (ox, top), IVORY)
    by = top + L.height + 10
    ImageDraw.Draw(c).rectangle([ox, by, ox + T.width + 2*pad, by + bh], fill=RED + (255,)); put(c, T, (ox + pad, by + pad), WHITE, shadow=0)
    oy = by + bh + 12
    shd = Image.new('RGBA', c.size, (0, 0, 0, 0)); ImageDraw.Draw(shd).rectangle([ox + 10, oy + 16, ox + card.width + 10, oy + card.height + 16], fill=(0, 0, 0, 200))
    c.alpha_composite(shd.filter(ImageFilter.GaussianBlur(20)))
    gl = Image.new('RGBA', c.size, (0, 0, 0, 0)); ImageDraw.Draw(gl).rectangle([ox, oy, ox + card.width, oy + card.height], outline=RED + (150,), width=6)
    c.alpha_composite(gl.filter(ImageFilter.GaussianBlur(14)))
    c.alpha_composite(card, (ox, oy))
    return c

VARS = {'5': ('KalenderFoto_A', lambda: V5('a')), '6': ('KalenderFoto_B', lambda: V5('b')), '1': ('Brandkarte', V1), '2': ('Kalender', V2), '3': ('Gesicht', V3), '4': ('Extrablatt', V4)}
for k, (name, fn) in VARS.items():
    if ONLY and k not in ONLY: continue
    fn().convert('RGB').save(f'{OUT}/Woche{WEEK}_K{k}_{name}_1280.jpg', quality=93); print(k, name, flush=True)
