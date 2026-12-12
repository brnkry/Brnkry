"""Map-collage style test v2 (20 s, 16:9): Helgoland 1890-1947.
Engraved paper map in cool blue tones (no yellow, no orange, no channel colours), CDM type (Anton + Bebas Neue),
caption card sized to its text, clean numbers that roll in or count up, callouts with leader lines,
real coastlines (OSM land polygons, Helgoland from OSM detail incl. buildings, piers, cliffs and bomb craters).
Run: karte.py OSM_DIR OUT(.mp4 | dir) [frame indices for stills]
OSM_DIR holds simplified-land-polygons-complete-3857/ (osmdata.openstreetmap.de) and helgo.osm (OSM API map call)."""
import math, os, pickle, random, sys
import numpy as np, cairo
from multiprocessing import Pool
from shapely.geometry import shape, box, Polygon, LineString
from shapely.ops import unary_union, linemerge, polygonize

GEO, OUT = sys.argv[1], sys.argv[2]
W, H, FPS, DUR = 1920, 1080, 30, 20.0
# palette: cool paper, navy ink, steel blue accents
PAPER = (0.930, 0.937, 0.940); INK = (0.11, 0.16, 0.25); SEA = (0.40, 0.52, 0.62)
STEEL = (0.24, 0.42, 0.60); PALE = (0.70, 0.79, 0.87); SLATE = (0.44, 0.50, 0.56); CARD = (0.972, 0.976, 0.978)
ANTON, BEBAS, SERIF = 'Anton', 'Bebas Neue', 'EB Garamond'

# ---------- geography (Mercator in degrees: x = lon, y = mercator latitude) ----------
def merc(lon, lat): return lon, math.degrees(math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))
def proj(g):
    from shapely import transform
    return transform(g, lambda a: np.column_stack([a[:, 0], np.degrees(np.log(np.tan(np.pi / 4 + np.radians(a[:, 1]) / 2)))]))

def build_geo():
    import shapefile, xml.etree.ElementTree as ET
    from shapely import transform
    k = 180 / (math.pi * 6378137)              # EPSG:3857 metres -> mercator degrees
    r = shapefile.Reader(f'{GEO}/simplified-land-polygons-complete-3857/simplified_land_polygons')
    B = (-40 / k * 1, merc(0, -40)[1] / k, 90 / k, merc(0, 75)[1] / k)
    polys = []
    for sh in r.iterShapes():
        b = sh.bbox
        if b[2] < B[0] or b[0] > B[2] or b[3] < B[1] or b[1] > B[3]: continue
        polys.append(transform(shape(sh.__geo_interface__), lambda a: a * k))
    land = unary_union(polys).buffer(0)
    hbox = box(*merc(7.80, 54.15), *merc(7.97, 54.21))
    fine_boxes = unary_union([box(*merc(3, 51.5), *merc(12, 57.5)), box(*merc(37.5, -8.5), *merc(41.5, -3.5))])
    far = land.difference(fine_boxes).simplify(0.03)
    near = land.intersection(fine_boxes).difference(hbox).simplify(0.0015)
    # Helgoland in OSM detail
    root = ET.parse(f'{GEO}/helgo.osm').getroot()
    N = {n.get('id'): (float(n.get('lon')), float(n.get('lat'))) for n in root.iter('node')}
    coast, bld, pier, cliff, road, crater = [], [], [], [], [], []
    for w in root.iter('way'):
        tg = {x.get('k'): x.get('v') for x in w.iter('tag')}
        pts = [N[n.get('ref')] for n in w.iter('nd') if n.get('ref') in N]
        if len(pts) < 2: continue
        if tg.get('natural') == 'coastline': coast.append(LineString(pts))
        elif 'building' in tg and len(pts) > 3: bld.append(Polygon(pts))
        elif tg.get('man_made') in ('breakwater', 'pier', 'groyne'): pier.append(LineString(pts))
        elif tg.get('natural') == 'cliff': cliff.append(LineString(pts))
        elif tg.get('highway') in ('service', 'pedestrian', 'residential', 'unclassified', 'footway', 'steps'): road.append(LineString(pts))
        elif tg.get('man_made') == 'crater' and len(pts) > 3:
            p = Polygon(pts); crater.append((p.centroid.x, p.centroid.y, math.sqrt(max(p.area, 1e-10) / math.pi)))
    isl = unary_union([p for p in polygonize(linemerge(coast)) if p.area > 2e-6])
    hel = proj(isl)
    g = dict(land=unary_union([far, near, hel]), helgo=hel, bld=[proj(b) for b in bld if b.is_valid],
             pier=proj(unary_union(pier)), cliff=proj(unary_union(cliff)), road=proj(unary_union(road)), crater=crater)
    L = g['land']
    g['rip'] = [L.intersection(box(-10, 30, 30, 80)).buffer(d).boundary.simplify(d / 8) for d in (0.12, 0.26, 0.44)]
    g['zrip'] = [L.intersection(box(*merc(37, -9), *merc(42, -3))).buffer(d).boundary.simplify(d / 8) for d in (0.06, 0.14, 0.24)]
    g['hrip'] = [g['helgo'].buffer(d).boundary.simplify(d / 10) for d in (0.004, 0.009, 0.016, 0.026, 0.040)]
    g['zan'] = L.intersection(box(*merc(39.1, -6.6), *merc(39.7, -5.6)))
    return g

CACHE = f'{GEO}/karte_geo.pkl'
if os.path.exists(CACHE): G = pickle.load(open(CACHE, 'rb'))
else: G = build_geo(); pickle.dump(G, open(CACHE, 'wb'))
HC = merc(7.886, 54.183); ZC = merc(39.35, -6.1); BLAST = merc(7.887, 54.1775); BUNKER = merc(7.8920, 54.1758); MITTEL = merc(7.8851, 54.1786)
def _hits():
    # real OSM crater positions plus seeded hits spread over the main island (it was cratered all over), radius in degrees
    from shapely.geometry import Point
    r = random.Random(11); out = [(*merc(x, y), max(rad * 2.2, 0.00026)) for x, y, rad in G['crater']]
    main = max(getattr(G['helgo'], 'geoms', [G['helgo']]), key=lambda p: p.area); b = main.bounds
    while len(out) < 46:
        x, y = r.uniform(b[0], b[2]), r.uniform(b[1], b[3])
        if main.contains(Point(x, y)): out.append((x, y, r.uniform(0.00024, 0.00042)))
    r.shuffle(out); return out
HITS = _hits()

# ---------- camera: (time, lon, lat, zoom px/deg) ----------
def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def ease3(t): t = min(1, max(0, t)); return 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2
def eout(t): t = min(1, max(0, t)); return 1 - (1 - t) ** 3
KEY = [(0.0, 7.2, 54.55, 230), (5.0, 7.45, 54.40, 300), (6.8, 24.0, 30.0, 17), (7.6, 24.5, 28.0, 17),
       (9.4, 39.30, -5.95, 230), (10.0, 39.30, -5.97, 250), (10.9, 22.0, 30.0, 17), (12.2, 7.879, 54.1815, 15500),
       (15.8, 7.881, 54.181, 17000), (20.0, 7.883, 54.1805, 18500)]
def cam(t):
    for a, b in zip(KEY, KEY[1:]):
        if t <= b[0]:
            u = ease3((t - a[0]) / (b[0] - a[0]))
            z = math.exp(math.log(a[3]) + (math.log(b[3]) - math.log(a[3])) * u)
            if abs(a[3] - b[3]) > 1: u = (1 / z - 1 / a[3]) / (1 / b[3] - 1 / a[3])   # centre follows zoom
            return a[1] + (b[1] - a[1]) * u, merc(0, a[2])[1] + (merc(0, b[2])[1] - merc(0, a[2])[1]) * u, z
    k = KEY[-1]; return k[1], merc(0, k[2])[1], k[3]

# ---------- paper ----------
def paper_surface():
    rng = np.random.default_rng(7)
    fine = rng.normal(0, 1, (H, W)).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]; vig = 1 - 0.09 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    img = np.array(PAPER, np.float32)[None, None] * (1 + 0.008 * fine[..., None]) * vig[..., None]
    img = np.clip(img * 255, 0, 255).astype(np.uint8)
    a = np.zeros((H, W, 4), np.uint8); a[..., 0] = img[..., 2]; a[..., 1] = img[..., 1]; a[..., 2] = img[..., 0]; a[..., 3] = 255
    return cairo.ImageSurface.create_for_data(bytearray(a.tobytes()), cairo.FORMAT_ARGB32, W, H, W * 4)
PAPER_S = paper_surface()

# ---------- helpers ----------
def path_geom(c, g):
    if g is None or g.is_empty: return
    if g.geom_type == 'Polygon':
        for ring in [g.exterior, *g.interiors]:
            pts = list(ring.coords); c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path()
    elif g.geom_type in ('LineString', 'LinearRing'):
        pts = list(g.coords); c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]
    else:
        for s in g.geoms: path_geom(c, s)

def hatch(c, ang, step, lw, col, alpha=1.0):
    c.save(); c.identity_matrix(); c.set_source_rgba(*col, alpha); c.set_line_width(lw)
    d = W + H; ca, sa = math.cos(ang), math.sin(ang); k = -d
    while k < d:
        cx, cy = W / 2 - sa * k, H / 2 + ca * k
        c.move_to(cx - ca * d, cy - sa * d); c.line_to(cx + ca * d, cy + sa * d); k += step
    c.stroke(); c.restore()

def font(c, fam, size, italic=False):
    c.select_font_face(fam, cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)

def tw(c, txt, fam, size, track=0):
    font(c, fam, size); return sum(c.text_extents(ch).x_advance for ch in txt) + track * max(0, len(txt) - 1)

def spaced(c, txt, x, y, size, track, fam=BEBAS, col=INK, alpha=1, center=True):
    font(c, fam, size); ws = [c.text_extents(ch).x_advance for ch in txt]; tot = sum(ws) + track * (len(txt) - 1)
    x0 = x - tot / 2 if center else x; c.set_source_rgba(*col, alpha)
    for ch, w in zip(txt, ws): c.move_to(x0, y); c.show_text(ch); x0 += w + track
    return tot

def roll(c, txt, x, y, size, t0, t, fam=ANTON, col=INK, per=0.07, dur=0.45, track=4):
    """each glyph slides up into place inside its own slot (clean, no bounce)"""
    font(c, fam, size); x0 = x
    for i, ch in enumerate(txt):
        w = c.text_extents(ch).x_advance; u = eout((t - t0 - per * i) / dur)
        if u > 0:
            c.save(); c.rectangle(x0 - 4, y - size * 1.05, w + 8, size * 1.25); c.clip()
            c.set_source_rgba(*col, 1); c.move_to(x0, y + (1 - u) * size * 1.1); c.show_text(ch); c.restore()
        x0 += w + track
    return x0 - x

def de_num(v): return f'{v:,}'.replace(',', '.')

def stat(c, t, t0, x, y, label, value, unit='', count=None, sub=None):
    """lower-third number block: thin rule draws in, Bebas label, Anton number (rolls in or counts up), unit, italic note"""
    if t < t0: return
    a = eout((t - t0) / 0.5)
    c.save(); c.translate(0, (1 - a) * 30)
    torn_rect(c, x - 34, y - 190, 560, 290, 77); c.set_source_rgba(*CARD, 0.94 * ease((t - t0) / 0.3)); c.fill()
    c.set_source_rgba(*STEEL, 1); c.rectangle(x, y - 150, 470 * a, 3); c.fill()
    spaced(c, label, x, y - 118, 34, 3, BEBAS, STEEL, ease((t - t0 - 0.1) / 0.3), center=False)
    if count:
        uu = eout((t - t0 - 0.2) / 1.1); v = count if uu >= 1 else int(round(count * uu / 10) * 10)
        font(c, ANTON, 132); c.set_source_rgba(*INK, ease((t - t0 - 0.15) / 0.25)); c.move_to(x, y + 8); c.show_text(value.replace('#', de_num(v)))
        wv = c.text_extents(value.replace('#', de_num(count))).x_advance
    else:
        wv = roll(c, value, x, y + 8, 132, t0 + 0.15, t)
    if unit: spaced(c, unit, x + wv + 18, y + 8, 54, 2, BEBAS, INK, ease((t - t0 - 0.6) / 0.3), center=False)
    if sub:
        font(c, SERIF, 30, True); c.set_source_rgba(*SLATE, ease((t - t0 - 0.9) / 0.4)); c.move_to(x + 2, y + 58); c.show_text(sub)
    c.restore()

def torn_rect(c, x, y, w, h, seed, jag=2.2):
    r = random.Random(seed); pts = []
    for i in range(41): pts.append((x + w * i / 40, y + r.uniform(-jag, jag)))
    for i in range(1, 21): pts.append((x + w + r.uniform(-jag, jag), y + h * i / 20))
    for i in range(1, 41): pts.append((x + w - w * i / 40, y + h + r.uniform(-jag, jag)))
    for i in range(1, 20): pts.append((x + r.uniform(-jag, jag), y + h - h * i / 20))
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path()

def caption(c, t, fig, line1, line2, t0, t1):
    """top-left card, sized to its text; slides in, words appear one by one, slides out"""
    if t < t0 or t > t1 + 0.35: return
    s1, s2 = 78, 78; pad = 40
    w = max(tw(c, line1 + ' ', BEBAS, s1, 1.5), tw(c, line2 + ' ', BEBAS, s2, 1.5)) + 2 * pad
    h = 250; x, y = 56, 48
    slide = (1 - eout((t - t0) / 0.4)) * -(w + 80) + (ease((t - t1) / 0.35) * -(w + 80) if t > t1 else 0)
    c.save(); c.translate(slide, 0)
    c.save(); c.translate(5, 7); torn_rect(c, x, y, w, h, hash(fig) % 997); c.set_source_rgba(0.05, 0.1, 0.2, 0.16); c.fill(); c.restore()
    torn_rect(c, x, y, w, h, hash(fig) % 997); c.set_source_rgb(*CARD); c.fill()
    c.set_source_rgb(*INK); tg = tw(c, fig, BEBAS, 26, 3); c.rectangle(x + pad - 10, y + 18, tg + 20, 34); c.fill()
    spaced(c, fig, x + pad, y + 45, 26, 3, BEBAS, CARD, 1, center=False)
    def words(s, yy, ts, size, col):
        font(c, BEBAS, size); xx = x + pad
        for i, wd in enumerate(s.split()):
            u = eout((t - ts - 0.09 * i) / 0.25)
            if u > 0:
                c.save(); c.rectangle(xx - 3, yy - size, 2000, size * 1.15); c.clip()
                spaced(c, wd, xx, yy + (1 - u) * size * 0.6, size, 1.5, BEBAS, col, u, center=False); c.restore()
            xx += tw(c, wd + ' ', BEBAS, size, 1.5)
    words(line1, y + 140, t0 + 0.15, s1, INK); words(line2, y + 222, t0 + 0.45, s2, STEEL)
    c.restore()

def tag(c, txt, x, y, size=30, a=1.0, inv=True):
    w = tw(c, txt, BEBAS, size, 3)
    c.set_source_rgba(*(INK if inv else CARD), a); c.rectangle(x - 10, y - size * 0.9, w + 20, size * 1.15); c.fill()
    spaced(c, txt, x, y, size, 3, BEBAS, CARD if inv else INK, a, center=False)

def callout(c, t, t0, px, py, lx, ly, txt, sub=None, side=1):
    """leader line from a map point to a label, drawn in"""
    if t < t0: return
    u = eout((t - t0) / 0.45)
    c.set_source_rgb(*INK); c.arc(px, py, 6 * ease((t - t0) / 0.15), 0, 2 * math.pi); c.fill()
    c.set_line_width(2.2); c.move_to(px, py); c.line_to(px + (lx - px) * u, py + (ly - py) * u)
    if u >= 1:
        e = eout((t - t0 - 0.45) / 0.3); c.line_to(lx + side * 160 * e, ly)
    c.stroke()
    a = ease((t - t0 - 0.55) / 0.3)
    if a > 0:
        tx = lx + (8 if side > 0 else -8 - tw(c, txt, BEBAS, 44, 2))
        spaced(c, txt, tx, ly - 12, 44, 2, BEBAS, INK, a, center=False)
        if sub:
            font(c, SERIF, 28, True); c.set_source_rgba(*SLATE, a); sx = lx + (10 if side > 0 else -10 - c.text_extents(sub).x_advance)
            c.move_to(sx, ly + 36); c.show_text(sub)

# ---------- one frame ----------
def frame(i):
    t = i / FPS; s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    lon, my, z = cam(t)
    c.set_source_surface(PAPER_S, 0, 0); c.paint()
    shake = 11 * math.exp(-(t - 16.2) * 3.0) if 16.2 < t < 17.6 else 0
    if shake: c.translate(math.sin(t * 91) * shake, math.cos(t * 77) * shake)
    base = c.get_matrix()
    def W2S(lo, ya): return (lo - lon) * z + W / 2 + base[4], -(ya - my) * z + H / 2 + base[5]
    def world(): c.set_matrix(base); c.translate(W / 2, H / 2); c.scale(z, -z); c.translate(-lon, -my)
    def scr(): c.set_matrix(base)
    close = z > 3000
    # sea: pale wash + horizontal engraving lines
    scr(); c.set_source_rgba(*PALE, 0.28); c.paint(); hatch(c, 0, 9, 1.1, SEA, 0.50)
    # coastline ripples
    world(); lw = 1 / z
    rset = G['hrip'] if close else (G['zrip'] if 120 < z and 3 < t < 11 else []) + (G['rip'] if z < 1500 else [])
    for k, g in enumerate(rset if not close else []):
        path_geom(c, g); c.set_source_rgba(*SEA, 0.75); c.set_line_width(lw * 1.3); c.stroke()
    if close:
        for k, g in enumerate(G['hrip']):
            path_geom(c, g); c.set_source_rgba(*SEA, 0.9 - k * 0.12); c.set_line_width(lw * 1.5); c.stroke()
    elif z > 120 and t < 6:
        for k, g in enumerate(G['hrip'][2:]):
            path_geom(c, g); c.set_source_rgba(*SEA, 0.8); c.set_line_width(lw * 1.3); c.stroke()
    # land: paper, fine diagonal hatch
    world(); path_geom(c, G['land']); c.save(); c.clip(); scr(); c.set_source_surface(PAPER_S, 0, 0); c.paint()
    hatch(c, -1.05, 7, 1.0, SLATE, 0.45); c.restore()
    # highlighted islands: steel-blue wash + crosshatch
    for g, on in ((G['helgo'], ease((t - 0.6) / 0.6)), (G['zan'], ease((t - 7.4) / 0.6))):
        if on <= 0: continue
        world(); path_geom(c, g); c.save(); c.clip(); scr()
        c.set_source_rgba(*PALE, on); c.paint(); hatch(c, 0.8, 7 if close else 5, 1.0, STEEL, 0.55 * on); c.restore()
    # Helgoland detail layers in close-up
    bomb_t = 13.7; blast_t = 16.2
    if close:
        rv = ease((t - 12.0) / 0.9)
        world(); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        path_geom(c, G['road']); c.set_source_rgba(*SLATE, 0.55 * rv); c.set_line_width(1.6 / z); c.stroke()
        path_geom(c, G['pier']); c.set_source_rgba(*INK, rv); c.set_line_width(4.5 / z); c.stroke()
        path_geom(c, G['cliff']); c.set_source_rgba(*INK, 0.8 * rv); c.set_line_width(3.2 / z); c.stroke()
        # buildings appear in a wave from west to east (the fortress years), bombed ones go hollow
        r = random.Random(5)
        for b in G['bld']:
            bx = b.centroid.x; appear = 12.2 + (bx - 7.865) / 0.05 * 1.2 + r.uniform(0, 0.3)
            a = ease((t - appear) / 0.3)
            if a <= 0: continue
            dead = t > bomb_t + 0.3 + (b.centroid.x - 7.86) * 30 and r.random() < 0.55
            path_geom(c, b)
            if dead and t < blast_t: c.set_source_rgba(*SLATE, 0.6 * a); c.set_line_width(1.2 / z); c.stroke()
            elif t >= blast_t: c.set_source_rgba(*SLATE, max(0, 0.6 - (t - blast_t) * 0.5) * a); c.set_line_width(1.2 / z); c.stroke()
            else: c.set_source_rgba(*INK, 0.85 * a); c.fill()
        # bomb craters (real OSM positions) open one after another
        for k, (cx, cy, rad) in enumerate(HITS):
            tk = bomb_t + 0.15 + k * (1.9 / len(HITS))
            if t < tk: continue
            u = eout((t - tk) / 0.35); rr = rad * u
            c.arc(cx, cy, rr, 0, 2 * math.pi); c.set_source_rgba(*CARD, 0.9); c.fill_preserve(); c.set_source_rgba(*INK, 0.95); c.set_line_width(2.6 / z); c.stroke()
            if t - tk < 0.6:
                c.arc(cx, cy, rr * (1 + (t - tk) * 6), 0, 2 * math.pi); c.set_source_rgba(*STEEL, 0.8 * (1 - (t - tk) / 0.6)); c.set_line_width(2 / z); c.stroke()
    world(); path_geom(c, G['land']); c.set_source_rgb(*INK); c.set_line_width((2.0 if not close else 3.0) / z); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    if close or z > 120:
        path_geom(c, G['helgo']); c.set_line_width((3.0 if close else 2.0) / z); c.stroke()
    # tiny islands at wide zoom: marker rings
    scr()
    for (lo, ya), t0, t1 in ((HC, 0.6, 5.9), (ZC, 7.3, 10.3)):
        if t0 < t < t1 and z < 600:
            sx, sy = W2S(lo, ya); a = ease((t - t0) / 0.3)
            for k in range(2):
                ph = ((t - t0) * 0.8 + k * 0.5) % 1
                c.arc(sx, sy, 14 + ph * 46, 0, 2 * math.pi); c.set_source_rgba(*STEEL, a * (1 - ph)); c.set_line_width(2.5); c.stroke()
            c.arc(sx, sy, 9, 0, 2 * math.pi); c.set_source_rgba(*INK, a); c.fill()
    # graticule with degree labels on the frame edge
    c.set_source_rgba(*INK, 0.35); c.set_line_width(1.1); c.set_dash([10, 8])
    step = 10 if z < 25 else (5 if z < 80 else (1 if z < 600 else 1 / 60))
    lines = []
    lo = math.floor((lon - W / 2 / z) / step) * step
    while lo < lon + W / 2 / z + step:
        x = (lo - lon) * z + W / 2; c.move_to(x, 0); c.line_to(x, H); lines.append(('x', x, lo)); lo += step
    yy = math.floor((my - H / 2 / z) / step) * step
    while yy < my + H / 2 / z + step:
        y = -(yy - my) * z + H / 2; c.move_to(0, y); c.line_to(W, y); lines.append(('y', y, yy)); yy += step
    c.stroke(); c.set_dash([])
    for kind, p, v in lines:
        if kind == 'x':
            lab = (f'{abs(v):.0f}°' if step >= 1 else f"{round(v * 60) // 60}°{round(v * 60) % 60:02d}'") + ('O' if v >= 0 else 'W')
            if 60 < p < W - 60: spaced(c, lab, p + 6, H - 14, 24, 1.5, BEBAS, INK, 0.55, center=False)
        else:
            la = math.degrees(math.atan(math.sinh(math.radians(v))))
            lab = (f'{abs(la):.0f}°' if step >= 1 else f"{round(la * 60) // 60}°{round(la * 60) % 60:02d}'") + ('N' if la >= 0 else 'S')
            if 330 < p < H - 40: spaced(c, lab, W - 14 - tw(c, lab, BEBAS, 24, 1.5), p - 6, 24, 1.5, BEBAS, INK, 0.55, center=False)
    # region names (spaced Bebas, slate)
    def wlabel(txt, lo, la, size, track, a=0.8):
        sx, sy = W2S(*merc(lo, la)); spaced(c, txt, sx, sy, size, track, BEBAS, SLATE, a)
    if z < 600 and not close:
        if z > 100: wlabel('NORDSEE', 5.3, 55.15, 56, 22, 0.8); wlabel('DEUTSCHLAND', 9.6, 53.55, 44, 16, 0.75); wlabel('DÄNEMARK', 9.4, 55.9, 40, 14, 0.7)
        else: wlabel('NORDSEE', 3.5, 56, 26, 8, 0.8)
    if z < 100:
        wlabel('EUROPA', 18, 50, 40, 18); wlabel('AFRIKA', 22, 8, 48, 22); wlabel('INDISCHER OZEAN', 62, -8, 30, 10)
        wlabel('MITTELMEER', 18, 34.6, 26, 10); wlabel('ATLANTIK', -22, 25, 30, 12)
    if 100 < z < 600 and 7 < t < 11:
        wlabel('INDISCHER OZEAN', 41.0, -7.7, 40, 14); wlabel('TANSANIA', 37.9, -5.0, 40, 16, 0.6)
    if close: wlabel('NORDSEE', 7.917, 54.193, 60, 26, 0.6)
    # route Helgoland -> Sansibar with a travelling dot
    if 5.6 < t < 10.4:
        u = ease((t - 5.6) / 1.7); a = W2S(*HC); b = W2S(*ZC)
        m = ((a[0] + b[0]) / 2 + (b[1] - a[1]) * 0.22, (a[1] + b[1]) / 2 - (b[0] - a[0]) * 0.30)
        def q(p): return ((1 - p) ** 2 * a[0] + 2 * (1 - p) * p * m[0] + p * p * b[0], (1 - p) ** 2 * a[1] + 2 * (1 - p) * p * m[1] + p * p * b[1])
        pts = [q(k / 120) for k in range(int(120 * u) + 1)]
        if len(pts) > 1:
            c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.set_source_rgba(*INK, 0.9); c.set_line_width(3); c.set_dash([14, 10]); c.stroke(); c.set_dash([])
            hx, hy = pts[-1]; c.arc(hx, hy, 8, 0, 2 * math.pi); c.set_source_rgb(*STEEL); c.fill()
    # scale bar in close-up (true length: 500 m at this latitude)
    if close:
        a = ease((t - 12.3) / 0.4); px500 = 500 / (6378137 * math.cos(math.radians(54.18))) * 180 / math.pi * z / math.cos(math.radians(54.18)) * math.cos(math.radians(54.18))
        px500 = 500 / 111320 / math.cos(math.radians(54.18)) * z   # degrees of longitude for 500 m, times zoom
        x0, y0 = 90, 1010
        c.set_source_rgba(*INK, a); c.rectangle(x0, y0, px500 * a, 8); c.set_line_width(2); c.stroke()
        c.rectangle(x0, y0, px500 * a / 2, 8); c.fill()
        spaced(c, '0', x0, y0 - 12, 26, 1, BEBAS, INK, a); spaced(c, '500 M', x0 + px500 * a, y0 - 12, 26, 1, BEBAS, INK, a)
    # big bang: shock rings and a pale flash
    if t > blast_t:
        sx, sy = W2S(*BLAST); tt = t - blast_t
        c.arc(sx, sy, 40 + tt * 900, 0, 2 * math.pi); c.set_source_rgba(*PALE, max(0, 0.55 - tt * 0.5)); c.fill()
        for k in range(5):
            tk = tt - k * 0.18
            if tk > 0:
                c.arc(sx, sy, 30 + tk * 620, 0, 2 * math.pi); c.set_source_rgba(*(INK if k % 2 == 0 else STEEL), max(0, 0.8 - tk * 0.32)); c.set_line_width(4.5 - k * 0.6); c.stroke()
    # labels and callouts
    if 1.2 < t < 5.8:
        sx, sy = W2S(*HC); tag(c, 'HELGOLAND', sx + 30, sy - 22, 32, ease((t - 1.2) / 0.3))
        callout(c, t, 2.6, sx - 4, sy - 8, sx - 140, sy - 170, '1,7 KM²', 'zwei Inseln, kaum Platz', side=-1)
    if 7.6 < t < 10.3:
        sx, sy = W2S(*ZC); tag(c, 'SANSIBAR', sx + 34, sy - 20, 32, ease((t - 7.6) / 0.3))
        callout(c, t, 8.3, sx - 6, sy + 10, sx - 160, sy + 170, 'BRITISCH', 'Protektorat ab 1890', side=-1)
    if close and t < blast_t + 0.2:
        sx, sy = W2S(*BUNKER); callout(c, t, 12.9, sx, sy, sx - 300, sy + 170, 'U-BOOT-BUNKER', 'Südhafen', side=-1)
    if close and t > blast_t + 1.2:
        sx, sy = W2S(*MITTEL); callout(c, t, blast_t + 1.3, sx, sy, sx - 300, sy + 170, 'MITTELLAND', 'entsteht durch die Sprengung', side=-1)
    # caption cards
    caption(c, t, 'ABB. 01', 'Helgoland, 1890.', 'Ein Tausch.', 0.25, 5.3)
    caption(c, t, 'ABB. 02', 'Der Preis:', 'Sansibar.', 5.6, 10.3)
    caption(c, t, 'ABB. 03', 'Die Insel wird', 'zur Festung.', 10.6, 13.5)
    caption(c, t, 'ABB. 04', '18. April 1945:', 'Bombenangriff.', 13.7, 16.0)
    caption(c, t, 'ABB. 05', '18. April 1947:', 'Big Bang.', 16.3, 99)
    # number blocks (bottom right, away from the subject)
    if t < 5.5: stat(c, t, 1.6, 1330, 900, 'VERTRAG', '1890', sub='Helgoland-Sansibar-Vertrag')
    if 13.9 < t < 16.0: stat(c, t, 13.9, 1330, 900, 'FLUGZEUGE', '#', count=969, sub='Lancaster, Halifax, Mosquito')
    if t > 16.8: stat(c, t, 16.8, 1330, 900, 'SPRENGSTOFF', '#', 'TONNEN', count=6700, sub='eine der größten Sprengungen')
    # grain + flicker
    c.set_matrix(cairo.Matrix()); n = np.random.default_rng(i).integers(0, 255, (H // 3, W // 3), dtype=np.uint8)
    s.flush(); arr = np.ndarray((H, W, 4), np.uint8, s.get_data())
    g = np.kron(n, np.ones((3, 3), np.uint8))[:H, :W].astype(np.int16) - 128
    fl = 1 + 0.008 * math.sin(i * 1.7) * math.cos(i * 0.61)
    rgb = np.clip(arr[..., :3].astype(np.int16) * fl + g[..., None] * 0.035, 0, 255).astype(np.uint8)
    out = rgb[..., ::-1].tobytes()
    if OUT.endswith('.mp4'): return out
    open(f'{OUT}/f{i:04d}.rgb', 'wb').write(out); return i

if __name__ == '__main__':
    N = int(DUR * FPS)
    if OUT.endswith('.mp4'):   # stream frames in order straight into the encoder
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
        for k, _ in enumerate(p.imap_unordered(frame, todo, chunksize=1)):
            pass
