# Thumbnails Woche 2 (8. bis 14. September 1939), zehn Varianten für "Testen und vergleichen".
# Bilder: Julien Bryan, "Siege" (Warschau, September 1939, archive.org 34444SiegePoland), freigestellte Porträts
# aus dem Repo (Chamberlain, Hitler, Rydz-Smigly), Karte mit den Grenzen von 1939 (../kod/borders1939.py).
# Stil wie Woche 1 v9: Quarterback, Titel weiß, Schlüsselwort halb weiß halb rot (Polen) bzw. blau-weiß-rot (Frankreich).
# python3 make_thumbs_w2.py SIEGE.mov QB.otf GEO_DIR OUT_DIR [NAMEN...]
import sys, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
SRC, QB, GEO, OUT = sys.argv[1:5]
ONLY = set(sys.argv[5:])
HERE = os.path.dirname(os.path.abspath(__file__))
CHRONIK = os.path.dirname(os.path.dirname(HERE))
W, H = 1280, 720
WHITE, RED, IVORY, GREY = (246, 244, 238), (220, 20, 60), (236, 232, 222), (170, 172, 178)
BLUE = (0, 85, 164)
MONO = '/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf'
RNG = np.random.default_rng(7)

# ---------- Bild ----------
def frame(t):
    """4:3-Bild aus dem 960x540-Film (Pillarbox entfernt), Graustufen 0..1; Wasserzeichen bei y > 445"""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', SRC, '-frames:v', '1', '-vf', 'crop=720:540:120:0',
                          '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(540, 720).astype(np.float32) / 255
def crop(g, x0, y0, cw):
    ch = cw * 9 // 16
    assert y0 + ch <= 445, 'Wasserzeichen im Ausschnitt'
    g = g[y0:y0 + ch, x0:x0 + cw]
    g = cv2.fastNlMeansDenoising((g * 255).astype(np.uint8), None, 5, 7, 21).astype(np.float32) / 255
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC)
    return np.clip(g + (g - cv2.GaussianBlur(g, (0, 0), 2.0)) * 0.8, 0, 1)
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
def finish(g, contrast=1.12, lift=0.47, top=0.6, vig=0.75, cx=0.5):
    """Graustufen -> kühles Schwarzweiß mit Vignette, dunklem Titelband, Korn"""
    g = np.clip((g - 0.5) * contrast + lift, 0, 1)
    v = 1 - vig * np.clip(np.sqrt(((XX - W * cx) / W) ** 2 * 1.1 + ((YY - H * 0.55) / H) ** 2 * 1.5) - 0.2, 0, 1) ** 1.2
    tb = 1 - top * np.clip(1 - YY / 190, 0, 1) ** 1.5
    bb = 1 - 0.35 * np.clip((YY - (H - 100)) / 100, 0, 1) ** 1.5
    g = g * v * tb * bb
    rgb = g[..., None] * (np.array([0.95, 0.98, 1.04]) * (1 - g[..., None]) + np.array([1.03, 1.0, 0.96]) * g[..., None])
    return rgb
def to_img(rgb, grain=0.02):
    rgb = rgb + RNG.normal(0, grain, (H, W))[..., None]
    return Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
def bryan(t, x0, y0, cw, **kw): return to_img(finish(crop(frame(t), x0, y0, cw), **kw))

# ---------- Schrift ----------
def qb(n): return ImageFont.truetype(QB, n)
def tl(s, font, track=0):
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    wid = int(sum(d.textlength(c, font=font) for c in s) + track * (len(s) - 1))
    a, de = font.getmetrics(); T = Image.new('L', (wid + 40, a + de + 40), 0); dd = ImageDraw.Draw(T); xx = 20
    for c in s: dd.text((xx, 20), c, font=font, fill=255); xx += dd.textlength(c, font=font) + track
    return T.crop(T.getbbox())
def put(c, T, xy, col, shadow=220, blur=10):
    x0, y0 = int(xy[0]), int(xy[1])
    if shadow:
        mm = Image.new('L', c.size, 0); mm.paste(T, (x0 + 3, y0 + 5))
        sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); sh.putalpha(mm.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v * shadow // 255)); c.alpha_composite(sh)
    t = Image.new('RGBA', c.size, col + (0,)); mm = Image.new('L', c.size, 0); mm.paste(T, (x0, y0)); t.putalpha(mm); c.alpha_composite(t)
def stripes(c, T, xy, cols, vertical=False):
    """Schlüsselwort in Flaggenfarben: waagrecht (Polen: weiß/rot) oder senkrecht (Frankreich: blau/weiß/rot)"""
    put(c, T, xy, cols[0])
    n = len(cols)
    for i in range(1, n):
        hm = Image.new('L', T.size, 0); d = ImageDraw.Draw(hm)
        if vertical: d.rectangle([T.width * i // n, 0, T.width, T.height], fill=255)
        else: d.rectangle([0, T.height * i // n, T.width, T.height], fill=255)
        part = Image.composite(T, Image.new('L', T.size, 0), hm)
        t = Image.new('RGBA', c.size, cols[i] + (0,)); mm = Image.new('L', c.size, 0); mm.paste(part, (int(xy[0]), int(xy[1]))); t.putalpha(mm); c.alpha_composite(t)
PL = (WHITE, RED); FR = (BLUE, WHITE, RED)
def title(c, parts, size=96, y=26, x=None, track=5):
    """parts: Liste (Text, Farben oder None, senkrecht?); auf gemeinsamer Grundlinie, zentriert oder ab x"""
    f = qb(size); sp = int(ImageDraw.Draw(Image.new('L', (1, 1))).textlength(' ', font=f)) + track
    Ts = [tl(s, f, track) for s, *_ in parts]
    tw = sum(T.width for T in Ts) + sp * (len(Ts) - 1); hh = max(T.height for T in Ts)
    xx = (W - tw) / 2 if x is None else x
    for T, (s, cols, *v) in zip(Ts, parts):
        yy = y + hh - T.height
        if cols: stripes(c, T, (xx, yy), cols, bool(v and v[0]))
        else: put(c, T, (xx, yy), WHITE)
        xx += T.width + sp
    return y + hh
def plate(c, s, x=40, size=30, col=IVORY):
    S = tl(s, qb(size), 4); put(c, S, (x, H - 34 - S.height), col, shadow=240)
def cutout(path, height, gray=False):
    im = Image.open(os.path.join(CHRONIK, path)).convert('RGBA')
    bb = im.getchannel('A').getbbox(); im = im.crop(bb)
    im = im.resize((int(im.width * height / im.height), height), Image.LANCZOS)
    if gray:
        a = im.getchannel('A'); g = im.convert('L').convert('RGB'); im = g.convert('RGBA'); im.putalpha(a)
    return im
def paste_shadowed(c, im, xy, shadow=200):
    a = im.getchannel('A')
    sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); m = Image.new('L', c.size, 0); m.paste(a, (xy[0] + 10, xy[1] + 10))
    sh.putalpha(m.filter(ImageFilter.GaussianBlur(18)).point(lambda v: v * shadow // 255)); c.alpha_composite(sh)
    c.alpha_composite(im, xy)
def darken(c, amount, side=None):
    a = np.full((H, W), amount, np.float32)
    if side == 'left': a = amount * np.clip(1 - XX / (W * 0.55), 0, 1) ** 1.3
    if side == 'top': a = amount * np.clip(1 - YY / (H * 0.4), 0, 1) ** 1.3
    o = Image.new('RGBA', c.size, (0, 0, 0, 0)); o.putalpha(Image.fromarray((a * 255).astype(np.uint8))); c.alpha_composite(o)

# ---------- Karte ----------
def mapimg(view, lon0, lat0, k, colors, outline=(62, 62, 64)):
    sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'kod'))
    from borders1939 import borders, load
    from shapely.geometry import shape, box
    from shapely.ops import unary_union
    R = borders(GEO); S2 = 2; WW, HH = W * S2, H * S2
    CL = np.cos(np.radians(lat0)); K = k * S2
    def P(lon, lat): return ((lon - lon0) * CL * K + WW / 2, (lat0 - lat) * K + HH / 2)
    vb = box(*view)
    def polys(g):
        g = g.intersection(vb)
        for q in getattr(g, 'geoms', [g]):
            if q.geom_type == 'Polygon' and not q.is_empty: yield q
    def fill(dr, g, col, ol=None, w=0, hole=(14, 20, 30)):
        for q in polys(g):
            dr.polygon([P(*cc) for cc in q.exterior.coords], fill=col)
            for h in q.interiors: dr.polygon([P(*cc) for cc in h.coords], fill=hole)
            if ol: dr.line([P(*cc) for cc in q.exterior.coords], fill=ol, width=w)
    land = unary_union([shape(f['geometry']).buffer(0) for f in load(GEO, 'ne_10m_land') if shape(f['geometry']).intersects(vb)])
    im = Image.new('RGB', (WW, HH), (14, 20, 30)); dr = ImageDraw.Draw(im)
    fill(dr, land, (40, 40, 42))
    for kk, g in R.items():
        if kk not in colors: fill(dr, g, (40, 40, 42), outline, 2 * S2)
    tex = np.array(Image.effect_noise((WW // 4, HH // 4), 40).resize((WW, HH), Image.BICUBIC), np.float32)[..., None] / 255
    a = np.array(im, np.float32)
    for kk, (col, glow) in colors.items():
        m = Image.new('L', (WW, HH), 0); fill(ImageDraw.Draw(m), R[kk], 255, hole=0)
        mm = np.array(m, np.float32)[..., None] / 255
        if glow:
            gl = np.array(m.filter(ImageFilter.GaussianBlur(28 * S2)), np.float32)[..., None] / 255
            a = a + (1 - mm) * gl * np.array(col, np.float32) * glow
        a = a * (1 - mm) + np.array(col, np.float32) * (0.82 + 0.3 * tex) * mm
    a *= (0.92 + 0.12 * tex)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(im)
    for kk in colors:
        for q in polys(R[kk]): dr.line([P(*cc) for cc in q.exterior.coords], fill=(200, 196, 190), width=2 * S2)
    return im, P, S2, R, polys
def arrow_poly(P, S2, pts, w0=26, w1=44, cut=1.0):
    (x0, y0), (x1, y1), (x2, y2) = [P(*q) for q in pts]
    t = np.linspace(0, cut, 60)
    bx = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * x1 + t ** 2 * x2
    by = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * y1 + t ** 2 * y2
    dx, dy = np.gradient(bx), np.gradient(by); n = np.hypot(dx, dy); nx, ny = -dy / n, dx / n
    tt = t / cut; hl = 0.30; body = tt <= 1 - hl
    wv = (w0 * 0.35 + (w0 - w0 * 0.35) * (tt / (1 - hl))) * S2 / 2
    L = [(bx[i] + nx[i] * wv[i], by[i] + ny[i] * wv[i]) for i in range(60) if body[i]]
    Rr = [(bx[i] - nx[i] * wv[i], by[i] - ny[i] * wv[i]) for i in range(60) if body[i]]
    ib = np.where(body)[0][-1]; hw = w1 * S2
    head = [(bx[ib] + nx[ib] * hw, by[ib] + ny[ib] * hw), (bx[-1], by[-1]), (bx[ib] - nx[ib] * hw, by[ib] - ny[ib] * hw)]
    return L + head + Rr[::-1]
def draw_arrows(im, polys_, col, S2):
    WW, HH = im.size; sh = Image.new('L', (WW, HH), 0); ar = Image.new('L', (WW, HH), 0)
    for poly in polys_:
        ImageDraw.Draw(ar).polygon(poly, fill=255)
        ImageDraw.Draw(sh).polygon([(x + 8 * S2, y + 10 * S2) for x, y in poly], fill=255)
    base = im.convert('RGBA')
    o = Image.new('RGBA', (WW, HH), (0, 0, 0, 0)); o.putalpha(sh.filter(ImageFilter.GaussianBlur(10 * S2)).point(lambda v: v * 190 // 255)); base.alpha_composite(o)
    o = Image.new('RGBA', (WW, HH), col + (0,)); o.putalpha(ar); base.alpha_composite(o)
    return base
def map_finish(base):
    a = np.array(base.convert('RGB').resize((W, H), Image.LANCZOS), np.float32) / 255
    v = 1 - 0.75 * np.clip(np.sqrt(((XX - W / 2) / (W / 2)) ** 2 + ((YY - H / 2) / (H / 2)) ** 2) - 0.55, 0, 1) ** 1.4
    return to_img(a * v[..., None], 0.025)
def lab(c, P, S2, s, lon, lat, size, col, track=4):
    L = tl(s, qb(size), track); x, y = P(lon, lat)
    put(c, L, (x / S2 - L.width / 2, y / S2 - L.height / 2), col, shadow=170, blur=6)

# ---------- Varianten ----------
def A():   # Mutter mit verletztem Kind (Bryan 9:43)
    c = bryan(583.4, 40, 60, 680)
    title(c, [('POLEN KÄMPFT', None), ('ALLEIN', PL)]); plate(c, 'WARSCHAU, SEPTEMBER 1939'); return c
def B():   # Warschauer heben Gräben aus (Bryan 1:06)
    c = bryan(66.0, 0, 30, 720)
    title(c, [('WARSCHAU', PL), ('HÄLT STAND', None)]); plate(c, 'WARSCHAU, SEPTEMBER 1939'); return c
def C():   # Karte: Frankreich bleibt stehen, Polen allein, im Osten wartet die Sowjetunion
    red_pl, steel, su = (150, 18, 30), (70, 92, 120), (92, 14, 18)
    im, P, S2, R, polys = mapimg((-25, 30, 60, 72), 17.5, 50.6, 34,
                                 {'DE': ((78, 80, 86), 0), 'DZ': ((78, 80, 86), 0), 'SK': ((66, 68, 74), 0),
                                  'FR': (steel, 0), 'GB': (steel, 0), 'SU': (su, 0), 'PL': (red_pl, 0.9)})
    base = draw_arrows(im, [arrow_poly(P, S2, [(3.6, 48.4), (5.4, 48.9), (6.9, 49.15)], 40, 66)], IVORY, S2)
    dr = ImageDraw.Draw(base)
    x0, y0 = P(7.6, 50.3); x1, y1 = P(7.6, 48.0)                     # Halt-Linie vor dem Westwall
    dr.line([(x0, y0), (x1, y1)], fill=WHITE + (255,), width=9 * S2)
    c = map_finish(base)
    lab(c, P, S2, 'POLEN', 21.0, 51.8, 46, IVORY, 8)
    lab(c, P, S2, 'FRANKREICH', 2.4, 46.9, 26, IVORY, 5)
    lab(c, P, S2, 'DEUTSCHES REICH', 11.8, 50.2, 22, GREY, 5)
    lab(c, P, S2, 'SOWJETUNION', 31.5, 53.6, 26, (210, 160, 160), 5)
    lab(c, P, S2, 'HALT', 7.6, 47.3, 24, WHITE, 4)
    darken(c, 0.55, 'top')
    title(c, [('ALLEIN', PL), ('GELASSEN', None)]); plate(c, '8. BIS 14. SEPTEMBER 1939'); return c
def D():   # Chamberlain (farbig) vor dem brennenden Warschau
    c = bryan(255.0, 0, 20, 720, contrast=1.05, lift=0.40)
    darken(c, 0.55, 'left')
    ch = cutout('serie/thumbs_personen/Teil1_Chamberlain_freigestellt.png', 560)
    paste_shadowed(c, ch, (30, H - ch.height))
    title(c, [('UND', None), ('ENGLAND?', None)], size=100, y=40, x=560)
    t = tl('KRIEGSERKLÄRUNG OHNE HILFE', qb(32), 4); put(c, t, (566, 160), IVORY)
    plate(c, 'WARSCHAU, SEPTEMBER 1939', x=W - 40 - tl('WARSCHAU, SEPTEMBER 1939', qb(30), 4).width); return c
def E():   # Hitler gegen Rydz-Smigly, dazwischen Warschau
    c = bryan(276.0, 0, 30, 720, contrast=1.05, lift=0.42)
    darken(c, 0.25)
    hi = cutout('tagfuertag/thumbnails/hitler_cut.png', 520, gray=True)
    ry = cutout('tagfuertag/thumbnails/rydz_cut.png', 600)
    paste_shadowed(c, hi, (-40, H - hi.height))
    paste_shadowed(c, ry, (W - ry.width + 30, H - ry.height))
    yb = title(c, [('POLEN', PL), ('WEHRT SICH', None)], size=92)
    t = tl('8. BIS 14. SEPTEMBER 1939', qb(30), 4); put(c, t, ((W - t.width) / 2, yb + 16), IVORY, shadow=240); return c
def F():   # Molotows Glückwunsch-Telegramm vor dem nächtlichen Feuer
    c = bryan(312.0, 0, 30, 720, contrast=1.1, lift=0.45, top=0.4)
    pw, ph = 560, 380
    paper = np.full((ph, pw, 3), (232, 226, 210), np.float32)
    paper *= (0.9 + 0.1 * np.array(Image.effect_noise((pw, ph), 30), np.float32)[..., None] / 255)
    P_ = Image.fromarray(paper.astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(P_)
    fm = ImageFont.truetype(MONO, 22); fb = ImageFont.truetype(MONO, 30)
    d.text((34, 26), 'TELEGRAMM', font=fb, fill=(30, 28, 26))
    d.text((34, 66), 'MOSKAU, 9. SEPTEMBER 1939, 0.56 UHR', font=fm, fill=(60, 56, 50))
    d.line([(34, 100), (pw - 34, 100)], fill=(90, 86, 80), width=2)
    for i, s in enumerate(['... ÜBER DEN EINZUG DER DEUTSCHEN', 'TRUPPEN IN WARSCHAU ...', 'MEINE GLÜCKWÜNSCHE UND GRÜSSE.', '                         MOLOTOW']):
        d.text((34, 118 + i * 38), s, font=fm, fill=(30, 28, 26))
    st = Image.new('RGBA', (240, 70), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rectangle([3, 3, 236, 66], outline=RED + (220,), width=5); sd.text((22, 14), 'FALSCH', font=ImageFont.truetype(MONO, 38), fill=RED + (230,))
    st = st.rotate(-12, expand=True, resample=Image.BICUBIC); P_.alpha_composite(st, (pw - 290, ph - 110))
    P_ = P_.rotate(4, expand=True, resample=Image.BICUBIC)
    paste_shadowed(c, P_, (W - P_.width - 60, 200), 230)
    title(c, [('GLÜCKWÜNSCHE', None), ('AUS MOSKAU', None)], size=78, y=40, x=None)
    plate(c, 'WARSCHAU BRENNT, SEPTEMBER 1939'); return c
def G():   # Warschau brennt (Bryan, Nacht)
    c = bryan(289.0, 0, 20, 720, contrast=1.1, lift=0.47, top=0.45)
    title(c, [('WARSCHAU', PL), ('BRENNT', None)], size=120, y=30); plate(c, 'SEPTEMBER 1939'); return c
def Hh():  # Gesicht einer Warschauerin (Bryan 9:32)
    c = bryan(574.5, 0, 40, 720, contrast=1.08, lift=0.47)
    title(c, [('WO BLEIBT DIE', None), ('HILFE?', PL)], size=92); plate(c, 'WARSCHAU, SEPTEMBER 1939'); return c
def I():   # Westfront: Frankreich rückt vor und bleibt stehen
    im, P, S2, R, polys = mapimg((-10, 38, 25, 60), 7.0, 49.2, 120,
                                 {'DE': ((78, 80, 86), 0), 'FR': ((0, 60, 120), 0.5), 'LU': ((60, 62, 66), 0), 'BE': ((60, 62, 66), 0), 'CH': ((60, 62, 66), 0)})
    base = draw_arrows(im, [arrow_poly(P, S2, [(5.9, 48.9), (6.5, 49.05), (7.0, 49.2)], 34, 58),
                            arrow_poly(P, S2, [(6.6, 48.75), (7.1, 48.95), (7.5, 49.1)], 30, 52)], IVORY, S2)
    dr = ImageDraw.Draw(base)
    pts = [P(6.4, 49.6), P(7.3, 49.35), P(7.9, 49.15), P(8.2, 48.95)]           # Westwall-Linie (schematisch)
    dr.line(pts, fill=(200, 196, 190, 255), width=8 * S2)
    c = map_finish(base)
    lab(c, P, S2, 'FRANKREICH', 4.0, 47.6, 40, IVORY, 6)
    lab(c, P, S2, 'DEUTSCHES REICH', 10.6, 50.6, 30, GREY, 6)
    lab(c, P, S2, 'WESTWALL', 9.0, 49.45, 22, IVORY, 4)
    lab(c, P, S2, 'SAARBRÜCKEN', 7.0, 49.55, 16, GREY, 2)
    darken(c, 0.5, 'top')
    yb = title(c, [('FRANKREICH', None), ('BLEIBT STEHEN', None)], size=88)
    f = tl('FRANKREICH', qb(88), 5); x0 = (W - f.width - tl('BLEIBT STEHEN', qb(88), 5).width - int(ImageDraw.Draw(Image.new('L', (1, 1))).textlength(' ', font=qb(88))) - 5) / 2
    d = ImageDraw.Draw(c)
    for i, col in enumerate(FR): d.rectangle([int(x0 + f.width * i / 3), yb + 10, int(x0 + f.width * (i + 1) / 3) - 1, yb + 20], fill=col + (255,))
    plate(c, '12. SEPTEMBER 1939'); return c
def J():   # Zahlen-Haken: Wizna, 700 gegen 40.000 (Bild: polnische Soldaten an einer Warschauer Sperre)
    c = bryan(99.0, 0, 40, 720, contrast=1.1, lift=0.45)
    darken(c, 0.25)
    title(c, [('700 GEGEN', None), ('40.000', PL)], size=118, y=40)
    t = tl('DIE VERTEIDIGER VON WIZNA', qb(36), 4); put(c, t, ((W - t.width) / 2, 180), IVORY)
    plate(c, 'POLNISCHE SOLDATEN, SEPTEMBER 1939'); return c

VAR = [('A_Allein', A), ('B_Warschau_haelt_stand', B), ('C_Karte_Allein_gelassen', C), ('D_Chamberlain_Und_England', D),
       ('E_Hitler_Rydz_Polen_wehrt_sich', E), ('F_Telegramm_Glueckwuensche', F), ('G_Warschau_brennt', G),
       ('H_Wo_bleibt_die_Hilfe', Hh), ('I_Karte_Frankreich_bleibt_stehen', I), ('J_700_gegen_40000', J)]
for name, fn in VAR:
    if ONLY and name[0] not in ONLY: continue
    fn().convert('RGB').save(f'{OUT}/Woche2_{name}_1280.jpg', quality=93); print(name)
