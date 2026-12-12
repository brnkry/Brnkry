"""Map-collage style test (20 s, 16:9): Helgoland 1890-1947.
Engraved paper map, mustard yellow highlights (no orange), typewriter caption card, ransom-note numbers,
marker notes, dashed routes, gliding camera. Pure cairo + shapely, one process per CPU.
Run: karte.py GEO_DIR OUT_DIR"""
import json, math, os, random, sys, subprocess
import numpy as np, cairo
from multiprocessing import Pool
from shapely.geometry import shape, box, Point, Polygon, MultiPolygon, LineString
from shapely.ops import unary_union

GEO, OUT = sys.argv[1], sys.argv[2]
W, H, FPS, DUR = 1920, 1080, 30, 20.0
PAPER = (0.945, 0.930, 0.895); INK = (0.10, 0.09, 0.08); YEL = (0.910, 0.765, 0.180); YEL_D = (0.62, 0.50, 0.08)
SERIF, TYPE, MARK = 'EB Garamond', 'Courier Prime', 'Permanent Marker'

# ---------- geography (Mercator, degrees) ----------
def merc(lon, lat): return lon, math.degrees(math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))
def proj_geom(g):
    from shapely.ops import transform
    return transform(lambda x, y, z=None: (np.asarray(x), np.degrees(np.log(np.tan(np.pi / 4 + np.radians(np.asarray(y)) / 2)))), g)
def load():
    d = json.load(open(f'{GEO}/ne_10m_land.geojson')); B = box(-70, -55, 120, 80)
    parts = [shape(f['geometry']).intersection(B) for f in d['features'] if shape(f['geometry']).intersects(B)]
    land = unary_union(parts)
    far = land.simplify(0.05).difference(box(5, 52.5, 10, 56))        # coarse everywhere ...
    near = land.intersection(box(5, 52.5, 10, 56)).simplify(0.002)    # ... fine around the German Bight
    land = unary_union([far, near])
    rip = [proj_geom(land.buffer(r).boundary) for r in (0.10, 0.22, 0.38)]
    helgo = land.intersection(box(7.85, 54.17, 7.95, 54.20))
    hrip = [proj_geom(helgo.buffer(r).boundary) for r in (0.006, 0.013, 0.022, 0.033)]
    zan = land.intersection(box(39.1, -6.6, 39.7, -5.6))
    return proj_geom(land), rip, proj_geom(helgo), hrip, proj_geom(zan)
LAND, RIP, HELGO, HRIP, ZAN = load()
HC = merc(7.89, 54.183); ZC = merc(39.35, -6.1)

# ---------- camera ----------
def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def ease3(t): t = min(1, max(0, t)); return 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2
# (time, lon, mercY, zoom px/deg)
KEY = [(0.0, 7.75, 54.6, 260), (5.0, 7.80, 54.45, 320), (6.8, 24.0, 30.0, 17), (7.6, 24.5, 28.0, 17),
       (9.4, 39.25, -5.9, 230), (10.0, 39.25, -5.95, 245), (10.9, 22.0, 30.0, 17), (12.0, 7.875, 54.186, 9000),
       (15.0, 7.877, 54.186, 9800), (20.0, 7.879, 54.186, 11000)]
def cam(t):
    for a, b in zip(KEY, KEY[1:]):
        if t <= b[0]:
            u = ease3((t - a[0]) / (b[0] - a[0]))
            z = math.exp(math.log(a[3]) + (math.log(b[3]) - math.log(a[3])) * u)   # zoom interpolated in log space
            if abs(a[3] - b[3]) > 1: u = (1 / z - 1 / a[3]) / (1 / b[3] - 1 / a[3])   # centre follows zoom: target never leaves frame
            lon = a[1] + (b[1] - a[1]) * u; y = merc(0, a[2])[1] + (merc(0, b[2])[1] - merc(0, a[2])[1]) * u
            return lon, y, z
    k = KEY[-1]; return k[1], merc(0, k[2])[1], k[3]

# ---------- paper texture (screen space, once) ----------
rng = np.random.default_rng(7)
def paper_surface():
    n = rng.normal(0, 1, (H // 4, W // 4)).astype(np.float32)
    from numpy.fft import fft2, ifft2
    big = np.real(ifft2(fft2(n) * np.exp(-((np.fft.fftfreq(H // 4)[:, None] ** 2 + np.fft.fftfreq(W // 4)[None] ** 2) * 900))))
    big = (big - big.mean()) / big.std()
    big = np.kron(big, np.ones((4, 4), np.float32))[:H, :W]
    fine = rng.normal(0, 1, (H, W)).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]; vig = 1 - 0.10 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    base = np.array(PAPER, np.float32)
    img = base[None, None] * (1 + 0.010 * big[..., None] + 0.010 * fine[..., None]) * vig[..., None]
    img = np.clip(img * 255, 0, 255).astype(np.uint8)
    a = np.zeros((H, W, 4), np.uint8); a[..., 0] = img[..., 2]; a[..., 1] = img[..., 1]; a[..., 2] = img[..., 0]; a[..., 3] = 255
    return cairo.ImageSurface.create_for_data(bytearray(a.tobytes()), cairo.FORMAT_ARGB32, W, H, W * 4)
PAPER_S = paper_surface()

# ---------- drawing helpers ----------
def path_geom(c, g):
    if g.is_empty: return
    if g.geom_type in ('Polygon',):
        for ring in [g.exterior, *g.interiors]:
            pts = list(ring.coords); c.move_to(*pts[0])
            for p in pts[1:]: c.line_to(*p)
            c.close_path()
    elif g.geom_type in ('LineString', 'LinearRing'):
        pts = list(g.coords); c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
    else:
        for s in g.geoms: path_geom(c, s)

def set_world(c, lon, y, z):
    c.identity_matrix(); c.translate(W / 2, H / 2); c.scale(z, -z); c.translate(-lon, -y)

def hatch(c, ang, step, lw, col, alpha=1.0):
    """screen-space parallel lines over the current clip"""
    c.save(); c.identity_matrix(); c.set_source_rgba(*col, alpha); c.set_line_width(lw)
    d = W + H; ca, sa = math.cos(ang), math.sin(ang); k = -d
    while k < d:
        cx, cy = W / 2 + -sa * k, H / 2 + ca * k
        c.move_to(cx - ca * d, cy - sa * d); c.line_to(cx + ca * d, cy + sa * d); k += step
    c.stroke(); c.restore()

def font(c, fam, size, bold=False, italic=False):
    c.select_font_face(fam, cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)

def spaced(c, txt, x, y, size, track, fam=SERIF, col=INK, alpha=1, center=True):
    font(c, fam, size); ws = [c.text_extents(ch).x_advance for ch in txt]; tot = sum(ws) + track * (len(txt) - 1)
    x0 = x - tot / 2 if center else x
    c.set_source_rgba(*col, alpha)
    for ch, w in zip(txt, ws): c.move_to(x0, y); c.show_text(ch); x0 += w + track

def torn_rect(c, x, y, w, h, seed, jag=3.0):
    r = random.Random(seed); pts = []
    for i in range(41): pts.append((x + w * i / 40, y + r.uniform(-jag, jag)))
    for i in range(1, 21): pts.append((x + w + r.uniform(-jag, jag), y + h * i / 20))
    for i in range(1, 41): pts.append((x + w - w * i / 40, y + h + r.uniform(-jag, jag)))
    for i in range(1, 20): pts.append((x + r.uniform(-jag, jag), y + h - h * i / 20))
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path()

def card(c, x, y, w, h, seed, fill=(0.95, 0.94, 0.91), shadow=0.22):
    c.save(); c.translate(6, 8); torn_rect(c, x, y, w, h, seed); c.set_source_rgba(0, 0, 0, shadow * 0.6); c.fill(); c.restore()
    torn_rect(c, x, y, w, h, seed); c.set_source_rgb(*fill); c.fill_preserve()
    c.save(); c.clip(); c.set_source_surface(PAPER_S, 0, 0); c.paint_with_alpha(0.35); c.restore()

def ytag(c, txt, x, y, size=26, a=1.0):
    font(c, TYPE, size, bold=True); e = c.text_extents(txt)
    c.set_source_rgba(*YEL, a); c.rectangle(x - 8, y - size * 0.95, e.x_advance + 16, size * 1.3); c.fill()
    spaced(c, txt, x, y, size, 2.5, TYPE, INK, a, center=False)

# ---------- ransom-note letters ----------
STYLES = [('blk', 'Abril Fatface'), ('yel', 'Anton'), ('pap', 'Old Standard TT'), ('blk2', 'Courier Prime'),
          ('pap2', 'Abril Fatface'), ('blkY', 'Anton'), ('pap3', 'EB Garamond')]
def ransom(c, txt, cx, cy, size, t0, t, seed, per=0.11, uline=True):
    r = random.Random(seed); tiles = []; x = 0
    for i, ch in enumerate(txt):
        st, fam = STYLES[r.randrange(len(STYLES))] if ch != ' ' else (None, None)
        w = size * (0.38 if ch in ' .,' else 0.72) * r.uniform(0.92, 1.1)
        tiles.append((ch, st, fam, x, w, r.uniform(-7, 7), r.uniform(-0.07, 0.07), r.uniform(0.9, 1.08), r.random())); x += w + size * 0.06
    tot = x; x0 = cx - tot / 2
    if uline and t > t0 + per * len(txt):
        u = ease((t - t0 - per * len(txt)) / 0.35)
        c.set_source_rgba(*YEL, 0.85); c.set_line_width(size * 0.13); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x0, cy + size * 0.62); c.curve_to(x0 + tot * 0.3 * u, cy + size * 0.66, x0 + tot * 0.7 * u, cy + size * 0.58, x0 + tot * u, cy + size * 0.63); c.stroke()
    for i, (ch, st, fam, x, w, dy, rot, sc, rr) in enumerate(tiles):
        ti = t - t0 - per * i
        if ti < 0 or st is None: continue
        pop = 1 + 0.35 * math.exp(-ti * 9) * math.cos(ti * 18) if ti < 0.6 else 1
        c.save(); c.translate(x0 + x + w / 2, cy + dy); c.rotate(rot); c.scale(sc * pop, sc * pop)
        bg = {'blk': INK, 'blk2': INK, 'blkY': INK, 'yel': YEL, 'pap': (0.96, 0.95, 0.92), 'pap2': (0.96, 0.95, 0.92), 'pap3': (0.96, 0.95, 0.92)}[st]
        fg = {'blk': (0.96, 0.95, 0.92), 'blk2': (0.96, 0.95, 0.92), 'blkY': YEL, 'yel': INK, 'pap': INK, 'pap2': INK, 'pap3': INK}[st]
        hh = size * 1.12
        c.save(); c.translate(4, 6); torn_rect(c, -w / 2, -hh / 2, w, hh, seed * 31 + i, 2.2); c.set_source_rgba(0, 0, 0, 0.25); c.fill(); c.restore()
        torn_rect(c, -w / 2, -hh / 2, w, hh, seed * 31 + i, 2.2); c.set_source_rgb(*bg); c.fill()
        font(c, fam, size * (0.80 if fam == 'Anton' else 0.74), bold=fam in ('Courier Prime', 'Old Standard TT'))
        e = c.text_extents(ch); c.move_to(-e.x_bearing - e.width / 2, e.height / 2 - (e.height + e.y_bearing)); c.set_source_rgb(*fg); c.show_text(ch)
        c.restore()

def marker(c, txt, x, y, size, t0, t, dur=0.45, rot=-0.04, col=INK):
    if t < t0: return
    u = ease((t - t0) / dur); font(c, MARK, size); e = c.text_extents(txt)
    c.save(); c.translate(x, y); c.rotate(rot); c.rectangle(-10, -size * 1.2, (e.x_advance + 20) * u, size * 1.8); c.clip()
    c.set_source_rgb(*col); c.move_to(0, 0); c.show_text(txt); c.restore()

def caption(c, t, fig, line1, line2, t0, t1=None, mark2=False):
    """top-left typewriter card; line1 serif, line2 serif or marker, word by word"""
    if t < t0 or (t1 and t > t1): return
    x, y, w, h = 48, 44, 560, 250
    card(c, x, y, w, h, hash(fig) % 999)
    ytag(c, fig, x + 10, y + 26, 22)
    c.set_source_rgb(*INK)
    def words(s, yy, ts, fam=SERIF, size=74):
        font(c, fam, size); xx = x + 34
        for i, wd in enumerate(s.split()):
            if t >= ts + 0.10 * i:
                c.move_to(xx, yy); c.show_text(wd)
            xx += c.text_extents(wd + ' ').x_advance
    words(line1, y + 118, t0 + 0.05)
    if line2:
        if mark2: marker(c, line2, x + 34, y + 210, 60, t0 + 0.6, t, 0.4, -0.02)
        else: words(line2, y + 205, t0 + 0.45)

def bomb(c, x, y, s, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.set_source_rgb(*INK); c.save(); c.scale(1, 2.2); c.arc(0, 0, 10, 0, 2 * math.pi); c.restore(); c.fill()
    c.move_to(-9, -24); c.line_to(9, -24); c.line_to(5, -36); c.line_to(-5, -36); c.close_path(); c.fill()
    c.set_source_rgb(*PAPER); c.set_line_width(1.4); c.move_to(-4, -8); c.line_to(-4, 10); c.stroke(); c.restore()

# ---------- one frame ----------
def frame(i):
    t = i / FPS; s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    lon, my, z = cam(t)
    shake = 0
    if 15.9 < t < 17.2: shake = 14 * math.exp(-(t - 15.9) * 3.2)
    c.set_source_surface(PAPER_S, 0, 0); c.paint()
    if shake: c.translate(math.sin(t * 91) * shake, math.cos(t * 77) * shake)
    base = c.get_matrix()
    def W2S(lo, ya):
        return (lo - lon) * z + W / 2 + base[4], -(ya - my) * z + H / 2 + base[5]
    def world():
        c.set_matrix(base); c.translate(W / 2, H / 2); c.scale(z, -z); c.translate(-lon, -my)
    # ocean lines (screen space)
    hatch(c, 0, 10, 1.3, INK, 0.42)
    # ripples
    world(); lw = 1.3 / z
    rips = RIP if z < 1500 else []
    for k, g in enumerate(rips):
        path_geom(c, g); c.set_source_rgba(*INK, 0.85 - k * 0.2); c.set_line_width(lw * 1.4); c.stroke()
    if z > 120:
        for k, g in enumerate(HRIP):
            path_geom(c, g); c.set_source_rgba(*INK, 0.85 - k * 0.15); c.set_line_width(lw * 1.6); c.stroke()
    # land: paper fill, diagonal hatch, coast
    world(); path_geom(c, LAND); c.save(); c.clip(); c.set_matrix(base); c.set_source_surface(PAPER_S, 0, 0); c.paint()
    hatch(c, -1.05, 8, 1.2, INK, 0.55); c.restore()
    # highlights
    hel_on = ease((t - 0.5) / 0.6)
    for g, on in ((HELGO, hel_on), (ZAN, ease((t - 7.4) / 0.6))):
        if on <= 0: continue
        world(); path_geom(c, g); c.save(); c.clip(); c.set_matrix(base)
        c.set_source_rgba(*YEL, on); c.paint(); hatch(c, 0.8, 6, 0.8, YEL_D, 0.55 * on); hatch(c, -0.8, 6, 0.8, YEL_D, 0.55 * on); c.restore()
    world(); path_geom(c, LAND); c.set_source_rgb(*INK); c.set_line_width(2.2 / z); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    # tiny islands vanish at wide zoom: mark them with a ring
    for (lo, ya), t0, t1 in ((HC, 0.5, 11.9), (ZC, 7.3, 10.2)):
        if t0 < t < t1 + 99:
            sx, sy = W2S(lo, ya); c.set_matrix(base); c.identity_matrix()
            rr = 30 + 6 * math.sin(t * 5) if z < 600 else 0
            if rr and t < t1:
                c.arc(sx, sy, 15, 0, 2 * math.pi); c.set_source_rgb(*YEL); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(2.5); c.stroke()
                c.arc(sx, sy, rr, 0, 2 * math.pi); c.set_source_rgba(*INK, 0.85); c.set_line_width(3); c.stroke()
    # graticule (dashed)
    c.set_matrix(base); c.identity_matrix(); c.set_source_rgba(*INK, 0.45); c.set_line_width(1.2); c.set_dash([14, 10])
    step = 10 if z < 40 else (1 if z < 600 else 0.05)
    l0 = math.floor((lon - W / 2 / z) / step) * step; lo = l0
    while lo < lon + W / 2 / z + step:
        x = (lo - lon) * z + W / 2; c.move_to(x, 0); c.line_to(x, H); lo += step
    yy = math.floor((my - H / 2 / z) / step) * step
    while yy < my + H / 2 / z + step:
        y = -(yy - my) * z + H / 2; c.move_to(0, y); c.line_to(W, y); yy += step
    c.stroke(); c.set_dash([])
    # sea and land names
    c.set_matrix(base)
    def wlabel(txt, lo, la, size, track, a=1, ital=False):
        sx, sy = W2S(*merc(lo, la)); c.save(); c.identity_matrix()
        if ital: c.translate(sx, sy); c.transform(cairo.Matrix(1, 0, -0.2, 1, 0, 0)); sx, sy = 0, 0
        spaced(c, txt, sx, sy, size, track, SERIF, INK, a); c.restore()
    if z < 600:
        wlabel('NORDSEE', 4.6, 55.4, 46 if z > 100 else 22, 12 if z > 100 else 5, 0.9, True)
    if z < 100:
        wlabel('E U R O P A', 18, 50, 34, 8, 0.8); wlabel('A F R I K A', 22, 8, 40, 10, 0.8)
        wlabel('INDISCHER OZEAN', 62, -8, 26, 6, 0.8, True); wlabel('MITTELMEER', 17, 35.5, 22, 5, 0.8, True)
    if 100 < z < 600 and t > 8:
        wlabel('INDISCHER OZEAN', 41.2, -7.6, 34, 9, 0.85, True); wlabel('AFRIKA', 37.6, -4.2, 52, 18, 0.8)
    # route Helgoland -> Sansibar
    if 5.6 < t < 10.4:
        u = ease((t - 5.6) / 1.6); c.save(); c.identity_matrix()
        a = W2S(*HC); b = W2S(*ZC); m = ((a[0] + b[0]) / 2 + (b[1] - a[1]) * 0.25, (a[1] + b[1]) / 2 - (b[0] - a[0]) * 0.35)
        n = 80; pts = []
        for k in range(int(n * u) + 1):
            q = k / n; pts.append(((1 - q) ** 2 * a[0] + 2 * (1 - q) * q * m[0] + q * q * b[0], (1 - q) ** 2 * a[1] + 2 * (1 - q) * q * m[1] + q * q * b[1]))
        if len(pts) > 1:
            c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.set_source_rgb(*INK); c.set_line_width(4); c.set_dash([18, 12]); c.stroke(); c.set_dash([])
        c.restore()
    # bombs (scene C)
    c.set_matrix(base); c.identity_matrix()
    if 12.0 < t < 15.4:
        sx, sy = W2S(*HC); r = random.Random(3)
        for k in range(9):
            t0 = 12.1 + k * 0.28; dx = r.uniform(-330, 330); dy = r.uniform(-140, 160)
            if t > t0:
                f = ease((t - t0) / 0.55)
                if f < 1: bomb(c, sx + dx, sy + dy - 420 * (1 - f), 1.8, 0.1)
                else:
                    c.set_source_rgb(*INK); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND)
                    for q in (1, -1): c.move_to(sx + dx - 16, sy + dy - 16 * q); c.line_to(sx + dx + 16, sy + dy + 16 * q)
                    c.stroke()
    # blast rings (scene D)
    if t > 15.9:
        sx, sy = W2S(*HC)
        for k in range(4):
            tk = t - 15.9 - k * 0.22
            if tk > 0:
                rr = 60 + tk * 520; c.arc(sx, sy, rr, 0, 2 * math.pi); c.set_source_rgba(*INK, max(0, 0.75 - tk * 0.35)); c.set_line_width(6 - k); c.stroke()
    if z > 3000:
        sx, sy = W2S(*merc(7.835, 54.215)); c.save(); c.translate(sx, sy); c.set_source_rgba(*INK, 0.8); c.set_line_width(2)
        for k in range(16):
            a = k * math.pi / 8; L = 120 if k % 4 == 0 else (70 if k % 2 == 0 else 45)
            c.move_to(0, 0); c.line_to(L * math.sin(a), -L * math.cos(a)); c.stroke()
        for r0 in (28, 52, 56): c.arc(0, 0, r0, 0, 2 * math.pi); c.stroke()
        c.move_to(0, -120); c.line_to(10, -60); c.line_to(0, -52); c.line_to(-10, -60); c.close_path(); c.fill()
        spaced(c, 'N', 0, -132, 30, 0, SERIF, INK, 0.85); c.restore()
        wlabel('N O R D S E E', 7.96, 54.225, 64, 14, 0.75, True)
    # place tags
    if 1.2 < t < 5.6: sx, sy = W2S(*HC); ytag(c, 'HELGOLAND', sx + 46, sy + 8, 28, ease((t - 1.2) / 0.3))
    if 7.6 < t < 10.3: sx, sy = W2S(*ZC); ytag(c, 'SANSIBAR', sx + 44, sy + 10, 28, ease((t - 7.6) / 0.3))
    if 12.0 < t: sx, sy = W2S(*HC); ytag(c, 'HELGOLAND', sx - 110, sy + 190, 28, ease((t - 12.0) / 0.3))
    # captions
    caption(c, t, 'FIG. 01', '1890:', 'Deutschland tauscht.', 0.25, 5.2)
    caption(c, t, 'FIG. 02', 'Der Preis:', 'Sansibar.', 5.2, 10.2)
    caption(c, t, 'FIG. 03', 'Dann:', 'Festung.', 10.2, 15.6)
    caption(c, t, 'FIG. 04', '1947:', 'BIG BANG.', 15.6, None, mark2=True)
    # ransom numbers and marker notes
    if t < 5.4: ransom(c, '1890', 1180, 900, 150, 1.6, t, 11)
    if 1.0 < t < 5.4:
        sx, sy = W2S(*HC); marker(c, 'WINZIG.', sx + 150, sy - 120, 58, 3.0, t, rot=-0.06)
        if t > 3.0:
            c.set_source_rgb(*INK); c.set_line_width(4); c.move_to(sx + 140, sy - 110); c.curve_to(sx + 110, sy - 80, sx + 80, sy - 50, sx + 40, sy - 26); c.stroke()
    if 8.4 < t < 10.3: sx, sy = W2S(*ZC); marker(c, 'GETAUSCHT!', sx - 470, sy - 120, 64, 8.6, t, rot=-0.05)
    if 10.6 < t < 15.6: ransom(c, '18.04.1945', 960, 940, 110, 12.0, t, 23, per=0.08)
    if 13.6 < t < 15.6: marker(c, 'BOMBEN.', 1350, 300, 70, 13.6, t, rot=0.04)
    if t > 16.3: ransom(c, '6.700 TONNEN', 960, 940, 108, 16.4, t, 37, per=0.07)
    if t > 17.8: marker(c, 'BUMM.', 1380, 300, 96, 17.8, t, rot=-0.07)
    # grain + slight flicker
    c.set_matrix(cairo.Matrix()); n = np.random.default_rng(i).integers(0, 255, (H // 3, W // 3), dtype=np.uint8)
    s.flush(); arr = np.ndarray((H, W, 4), np.uint8, s.get_data())
    g = np.kron(n, np.ones((3, 3), np.uint8))[:H, :W].astype(np.int16) - 128
    fl = 1 + 0.012 * math.sin(i * 1.7) * math.cos(i * 0.61)
    rgb = np.clip(arr[..., :3].astype(np.int16) * fl + g[..., None] * 0.045, 0, 255).astype(np.uint8)
    if OUT.endswith('.mp4'): return rgb[..., ::-1].tobytes()
    open(f'{OUT}/f{i:04d}.rgb', 'wb').write(rgb[..., ::-1].tobytes())
    return i

if __name__ == '__main__':
    N = int(DUR * FPS)
    if OUT.endswith('.mp4'):   # stream frames in order straight into the encoder (no 3.7 GB of raw files)
        import subprocess
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
        with Pool(os.cpu_count()) as p:
            for k, buf in enumerate(p.imap(frame, range(N), chunksize=2)):
                enc.stdin.write(buf)
                if k % 60 == 0: print(k, '/', N, flush=True)
        enc.stdin.close(); enc.wait(); sys.exit(0)
    os.makedirs(OUT, exist_ok=True); todo = [int(a) for a in sys.argv[3:]] or list(range(N))
    with Pool(os.cpu_count()) as p:
        for k, _ in enumerate(p.imap_unordered(frame, todo, chunksize=4)):
            if k % 60 == 0: print(k, '/', len(todo), flush=True)
