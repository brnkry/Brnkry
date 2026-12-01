# Panther animations: sober cards and charts drawn over a moving, blurred, darkened archive film (Boran: the background keeps running)
import subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1920, 1080, 30
LS = '/usr/share/fonts/truetype/liberation/'
GOLD, CREAM, RED, GREY, DARK = (214, 190, 120), (236, 226, 204), (178, 58, 48), (120, 116, 108), (90, 80, 60)
def F(z, b=True, it=False):
    n = 'LiberationSerif-' + ('BoldItalic' if b and it else 'Bold' if b else 'Italic' if it else 'Regular') + '.ttf'
    return ImageFont.truetype(LS + n, z)
def sp(t): return ' '.join(t)
def ease(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)
def ramp(t, a, d=0.6): return ease((t - a) / d)
def A(c, a): return tuple(c) + (int(255 * max(0, min(1, a))),)
def tank(d, x, y, s, col):
    """Panther side silhouette: hull, sloped glacis, turret, long gun, road wheels; 100 x 50 units"""
    hull = [(0, 26), (12, 18), (88, 18), (100, 24), (96, 38), (6, 38)]
    tur = [(30, 18), (36, 6), (66, 6), (72, 18)]
    d.polygon([(x + px * s, y + py * s) for px, py in hull], fill=col)
    d.polygon([(x + px * s, y + py * s) for px, py in tur], fill=col)
    d.rectangle((x - 24 * s, y + 10 * s, x + 34 * s, y + 13 * s), fill=col)
    for k in range(8):
        cx = x + (12 + k * 10.5) * s; cy = y + 42 * s; r = 5.2 * s
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)

# real Panther (cut out of the colourised photo Bundesarchiv 101I-705-0264-01, background removed)
_P = {}
def photo(w, kind='gold', a=1.0):
    """cut-out Panther scaled to width w; kind gold = original colours, grey = faded, red = tinted red"""
    key = (w, kind, round(a, 1))
    if key not in _P:
        import os
        im = _P.get('src')
        if im is None: im = _P['src'] = Image.open(os.path.dirname(os.path.abspath(__file__)) + '/panther_cut.png').convert('RGBA')
        sm = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
        al = sm.getchannel('A')
        if kind == 'grey':
            g = sm.convert('L').point(lambda v: int(40 + v * 0.6)); sm = Image.merge('RGBA', (g, g, g, al.point(lambda v: int(v * 0.6))))
        elif kind == 'red':
            g = sm.convert('L'); r = g.point(lambda v: int(60 + v * 0.75)); gg = g.point(lambda v: int(v * 0.25)); b = g.point(lambda v: int(v * 0.2))
            sm = Image.merge('RGBA', (r, gg, b, al))
        if a < 1: sm.putalpha(sm.getchannel('A').point(lambda v: int(v * a)))
        _P[key] = sm
    return _P[key]
def put(d, im, x, y): d._image.alpha_composite(im, (int(x), int(y)))
def title(d, txt, a, y=120):
    f = F(54); w = d.textlength(sp(txt), font=f)
    d.text((W / 2, y), sp(txt), font=f, fill=A(CREAM, a), anchor='mm')
    L = (w / 2 + 30) * ease(a); d.line((W / 2 - L, y + 45, W / 2 + L, y + 45), fill=A(GOLD, a), width=2)
def note(d, txt, a, y=980): d.text((W / 2, y), txt, font=F(40, False), fill=A(CREAM, a), anchor='mm')
def num(v): return f'{int(round(v)):,}'.replace(',', '.')

# ---------- animations: f(d, t, D, m) draws on an RGBA layer; t seconds since start, D shot length, m = cue times (s) from the narration ----------
def M(m, i, dflt): return m[i] if m and len(m) > i else dflt
def _big(name, w, grey=0.0, a=1.0):
    """large cut-out Panther; grey 0..1 fades the colour out"""
    import os
    key = ('big', name, w, round(grey, 2), round(a, 1))
    if key not in _P:
        src = _P.get(name)
        if src is None: src = _P[name] = Image.open(os.path.dirname(os.path.abspath(__file__)) + '/' + name).convert('RGBA')
        im = src.resize((w, int(src.height * w / src.width)), Image.LANCZOS)
        if grey > 0:
            g = im.convert('L').convert('RGBA'); g.putalpha(im.getchannel('A'))
            im = Image.blend(im, g, grey)
            im = Image.eval(im.convert('RGB'), lambda v: int(v * (1 - 0.35 * grey))).convert('RGBA'); im.putalpha(src.resize(im.size, Image.LANCZOS).getchannel('A'))
        if a < 1: im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
        _P[key] = im
    return _P[key]
def a_cnt200(d, t, D, m=None):
    """large photo of a Panther, beside it the count of ready Panthers falling from 200 to 10; the tank greys out with the count"""
    title(d, 'KURSK · JULI 1943', ramp(t, 0.1))
    t0 = M(m, 0, 1.6); k = ramp(t, 0.9, max(1.2, t0 + 0.6 - 0.9))
    put(d, _big('panther_cut.png', 1100, round(k * 0.8, 1), ramp(t, 0.2)), 40, 320)
    a = ramp(t, 0.5); n = 200 - 190 * k
    d.text((1450, 520), num(n), font=F(260), fill=A(GOLD if k > 0.99 else CREAM, a), anchor='mm')
    d.text((1450, 700), 'einsatzbereite Panther', font=F(52, False), fill=A(CREAM, a), anchor='mm')
    d.text((1450, 790), '5. Juli' if k < 0.5 else '10. Juli 1943', font=F(44, False, True), fill=A(GOLD, a), anchor='mm')
def a_tons(d, t, D, m=None):
    title(d, 'DAS GEWICHT DES NEUEN PANZERS', ramp(t, 0.1))
    rows = [('Planung seit 1938', 20), ('Neue Vorgabe nach dem T-34', 30), ('Am Ende', 44.8)]
    for i, (n, v) in enumerate(rows):
        t0 = M(m, i, 0.6 + i * 2); y = 330 + i * 200; b = ramp(t, t0, 1.0); L = 1150 * v / 45 * b
        d.text((W / 2 - 520, y - 10), n, font=F(40, False), fill=A(CREAM, ramp(t, t0 - 0.2)), anchor='ls')
        d.rectangle((W / 2 - 520, y + 10, W / 2 - 520 + max(4, L), y + 100), fill=A(RED if i == 2 else GOLD, min(1, b * 3)))
        d.text((W / 2 - 495 + L, y + 55), ('fast 45' if i == 2 else num(v * b)) + ' t', font=F(56), fill=A(CREAM, b), anchor='lm')
def a_card(d, t, D, m=None):
    rows = [('Gewicht', '44,8 t'), ('Besatzung', '5 Mann'), ('Motor', '700 PS'), ('Klasse', 'offiziell mittlerer Panzer')]
    a = ramp(t, 0.1); d.text((160, 150), sp('PANZERKAMPFWAGEN V'), font=F(40), fill=A(GOLD, a)); d.text((160, 205), 'Panther', font=F(96), fill=A(CREAM, a))
    y = 380
    for i, (k, v) in enumerate(rows):
        b = ramp(t, M(m, i, 0.8 + i * 1.5))
        d.text((160 - 30 * (1 - b), y), k, font=F(44, False), fill=A(GOLD, b)); d.text((720 - 30 * (1 - b), y), v, font=F(48), fill=A(CREAM, b))
        d.line((160, y + 68, 160 + 1110 * b, y + 68), fill=A(DARK, b), width=1); y += 92
def a_slope(d, t, D, m=None):
    """80 mm plate leaning back 55 degrees; a horizontal shot has to cross about 140 mm of steel"""
    title(d, 'FRONTPANZERUNG', ramp(t, 0.1))
    a = ramp(t, 0.5); ang = math.radians(55); L = 600; T = 120
    bx, by = 1040, 820                                   # foot of the plate
    ux, uy = math.sin(ang), -math.cos(ang)              # up the plate, leaning back to the right
    nx, ny = math.cos(ang), math.sin(ang)               # plate thickness direction
    p = [(bx, by), (bx + ux * L, by + uy * L), (bx + ux * L + nx * T, by + uy * L + ny * T), (bx + nx * T, by + ny * T)]
    d.polygon(p, fill=A(GREY, a * 0.9)); d.line(p + [p[0]], fill=A(CREAM, a), width=3)
    d.line((bx - 200, by + 2, bx + 520, by + 2), fill=A(DARK, a), width=2)
    d.arc((bx - 150, by - 150, bx + 150, by + 150), 270, 270 + 55, fill=A(GOLD, a), width=3)
    d.text((bx + 40, by - 190), '55°', font=F(44), fill=A(GOLD, a), anchor='lm')
    d.text((bx + 440, by - 430), '80 mm', font=F(60), fill=A(CREAM, a), anchor='lm')
    t1 = M(m, 0, 2.5); b = ramp(t, t1 - 1.2, 1.2); y = by - 250
    x_hit = bx + (by - y) * math.tan(ang)               # where the horizontal path meets the front face
    xe = 300 + (x_hit - 300) * b
    d.line((300, y, xe, y), fill=A(GOLD, b), width=6); d.polygon([(xe, y), (xe - 30, y - 16), (xe - 30, y + 16)], fill=A(GOLD, b))
    c = ramp(t, t1); w = T / math.cos(ang)
    d.line((x_hit, y, x_hit + w, y), fill=A(RED, c), width=10)
    d.text((W / 2, 960), 'wirkt wie fast 140 mm', font=F(76), fill=A(GOLD, c), anchor='mm')
def a_pen(d, t, D, m=None):
    title(d, 'AUF 1000 METER', ramp(t, 0.1))
    rows = [('Die KwK 42 des Panthers durchschlägt', 110, 'mehr als 110 mm', GOLD), ('Frontpanzerung des T-34', 45, '45 mm', RED)]
    for i, (n, v, s, c) in enumerate(rows):
        t0 = M(m, i, 0.8 + i * 2); y = 400 + i * 260; b = ramp(t, t0, 1.2); L = 1100 * v / 120 * b
        d.text((260, y - 50), n, font=F(44, False), fill=A(CREAM, ramp(t, t0 - 0.2)))
        d.rectangle((260, y, 260 + max(4, L), y + 90), fill=A(c, min(1, b * 3))); d.text((290 + L, y + 45), s, font=F(56), fill=A(CREAM, b), anchor='lm')
def a_side(d, t, D, m=None):
    """real Panther (photo Bundesarchiv 101I-476-2051-30A, cut out): front plate gold, hull side red, labels with leader lines"""
    import os
    title(d, 'DIE SCHWACHSTELLE', ramp(t, 0.1))
    if 'front' not in _P: _P['front'] = Image.open(os.path.dirname(os.path.abspath(__file__)) + '/panther_front.png').convert('RGBA')
    a = ramp(t, 0.3); w = 1450; f = w / 2752 * 1.376; x0, y0 = 60, 230
    key = ('front', w, round(a, 1))
    if key not in _P:
        im = _P['front'].resize((w, int(_P['front'].height * w / 1600)), Image.LANCZOS)
        if a < 1: im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
        _P[key] = im
    put(d, _P[key], x0, y0)
    P = lambda pts: [(x0 + x * f, y0 + y * f) for x, y in pts]
    def mark(poly, col, k, lab, sub, lx, ly, anchor, ex, ey):
        if k <= 0: return
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).polygon(poly, fill=A(col, 0.38 * k)); d._image.alpha_composite(lay)
        d.line(poly + [poly[0]], fill=A(col, k), width=4, joint='curve')
        cx = sum(p[0] for p in poly) / len(poly); cy = sum(p[1] for p in poly) / len(poly)
        d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=A(col, k)); d.line((cx, cy, ex, ey), fill=A(col, k), width=3)
        d.text((lx, ly - 8), lab, font=F(60), fill=A(col, k), anchor=anchor + 'b'); d.text((lx, ly + 10), sub, font=F(38, False), fill=A(CREAM, k), anchor=anchor + 't')
    mark(P([(690, 515), (1450, 585), (1185, 655), (1180, 840), (535, 815)]), GOLD, ramp(t, 1.0), 'Front: 80 mm', '55° geneigt', 50, 600, 'l', 390, 600)
    mark(P([(1462, 592), (1990, 605), (1990, 800), (1468, 805)]), RED, ramp(t, M(m, 0, 2.6)), 'Seite: 40 mm', 'die dünnste Stelle', 1560, 560, 'l', 1555, 560)
def a_cal(d, t, D, m=None):
    title(d, 'UNTERNEHMEN ZITADELLE', ramp(t, 0.1))
    items = ['Anfang Mai 1943', 'Juni 1943', 'Juli 1943']
    for i, s in enumerate(items):
        t0 = M(m, i, 0.6 + i * 1.5); y = 380 + i * 170; a = ramp(t, t0)
        d.text((W / 2, y), s, font=F(84), fill=A(GOLD if i == 2 else CREAM, a), anchor='mm')
        if i < 2:
            k = ramp(t, M(m, i + 1, t0 + 1.5) - 0.2, 0.5); w = d.textlength(s, font=F(84))
            d.line((W / 2 - w / 2 - 10, y + 4, W / 2 - w / 2 - 10 + (w + 20) * k, y + 4), fill=A(RED, k), width=7)
    note(d, 'Der Angriff wird immer wieder verschoben', ramp(t, M(m, 2, 3.6) + 0.6), 960)
def a_map(d, t, D, m=None):
    """schematic Kursk salient: front line bulge, Orel in the north, Belgorod in the south, attacks from both"""
    title(d, 'DER FRONTBOGEN VON KURSK', ramp(t, 0.1), 90)
    def P(lon, lat): return (700 + (lon - 34.3) * 280, 980 - (lat - 50.2) * 290)
    a = ramp(t, 0.3, 1.4)
    front = [(38.0, 52.55), (37.2, 52.45), (36.5, 52.35), (35.6, 52.3), (34.7, 52.15), (34.55, 51.7), (34.8, 51.2), (35.3, 50.95), (35.9, 50.8), (36.5, 50.75), (37.1, 50.85), (37.9, 50.75)]
    pts = [P(*p) for p in front]; n = max(2, int(len(pts) * a))
    d.line(pts[:n], fill=A(CREAM, 1), width=5, joint='curve')
    for nm, lon, lat, c in [('Kursk', 36.19, 51.73, GOLD), ('Orel', 36.07, 52.97, CREAM), ('Belgorod', 36.59, 50.6, CREAM)]:
        b = ramp(t, 1.2); x, y = P(lon, lat); d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=A(c, b)); d.text((x + 18, y), nm, font=F(40, nm == 'Kursk'), fill=A(c, b), anchor='lm')
    b = ramp(t, 1.2); x, y = P(35.4, 51.6); d.text((x, y), 'sowjetisch', font=F(34, False, True), fill=A(GREY, b), anchor='mm')
    x, y = P(34.9, 52.75); d.text((x, y), 'deutsch', font=F(34, False, True), fill=A(GREY, b), anchor='mm')
    def arrow(p0, p1, k, c):
        x0, y0 = P(*p0); x1, y1 = P(*p1); x = x0 + (x1 - x0) * k; y = y0 + (y1 - y0) * k
        if k <= 0: return
        d.line((x0, y0, x, y), fill=A(c, min(1, k * 3)), width=14)
        ang = math.atan2(y - y0, x - x0); hx, hy = math.cos(ang), math.sin(ang)
        d.polygon([(x + hx * 34, y + hy * 34), (x - hy * 26, y + hx * 26), (x + hy * 26, y - hx * 26)], fill=A(c, min(1, k * 3)))
    arrow((36.55, 52.85), (36.45, 52.0), ramp(t, 1.8, 1.2), GREY)
    t1 = M(m, 0, 2.5); arrow((36.55, 50.35), (36.4, 51.25), ramp(t, t1, 1.6), GOLD)
    b = ramp(t, M(m, 1, t1 + 1.6)); x, y = 420, 820
    d.text((x, y), 'rund 200 Panther', font=F(46), fill=A(GOLD, b), anchor='mm')
    d.text((x, y + 56), 'Panzerabteilung 51 und 52', font=F(36, False), fill=A(CREAM, b), anchor='mm')
    d.text((x, y + 104), 'mit »Großdeutschland«', font=F(36, False), fill=A(CREAM, ramp(t, M(m, 2, t1 + 2.6))), anchor='mm')
def a_days(d, t, D, m=None):
    title(d, 'EINSATZBEREIT', ramp(t, 0.1))
    rows = [('5. Juli', 184, 'Panther', GOLD), ('7. Juli abends', 20, 'Panther', RED), ('8. Juli mittags', 9, 'Panzer der ganzen Brigade', RED)]
    for i, (n, v, u, c) in enumerate(rows):
        t0 = M(m, i, 0.6 + i * 2); y = 320 + i * 200; b = ramp(t, t0, 1.0); L = 1000 * v / 184 * b
        d.text((470, y + 45), n, font=F(50), fill=A(CREAM, ramp(t, t0 - 0.3)), anchor='rm')
        d.rectangle((520, y, 520 + max(4, L), y + 90), fill=A(c, min(1, b * 3)))
        d.text((545 + L, y + 45), num(v * b) + '  ' + u, font=F(52), fill=A(CREAM, b), anchor='lm')
def a_kdl(d, t, D, m=None):
    a = ramp(t, 0.2); d.text((W / 2, 380), sp('KRIEGSTAGEBUCH'), font=F(50), fill=A(GOLD, a), anchor='mm')
    d.line((W / 2 - 260, 425, W / 2 + 260, 425), fill=A(GOLD, a), width=2)
    d.text((W / 2, 560), '»Die eigenen Verluste sind schwer.«', font=F(84, False, True), fill=A(CREAM, ramp(t, M(m, 0, 1.6))), anchor='mm')
def a_gud(d, t, D, m=None):
    a = ramp(t, 0.1)
    d.text((W / 2, 150), sp('GUDERIANS BILANZ'), font=F(54), fill=A(CREAM, a), anchor='mm'); d.text((W / 2, 215), '10. Juli 1943', font=F(40, False, True), fill=A(GOLD, a), anchor='mm')
    rows = [('10', 'einsatzbereit', GOLD), ('25', 'Totalverluste', RED), ('100', 'in Reparatur', CREAM)]
    for i, (n, s, c) in enumerate(rows):
        x = 420 + i * 540; b = ramp(t, M(m, i, 0.8 + i * 1.5))
        d.text((x, 470), n, font=F(150), fill=A(c, b), anchor='mm'); d.text((x, 590), s, font=F(44, False), fill=A(CREAM, b), anchor='mm')
    b = ramp(t, M(m, 3, 5.0)); c = ramp(t, M(m, 4, 6.5))
    d.text((1500, 700), '56 durch Treffer und Minen', font=F(40), fill=A(CREAM, b), anchor='mm')
    d.text((1500, 760), '44 durch technische Mängel', font=F(40), fill=A(CREAM, c), anchor='mm')
def a_toeppel(d, t, D, m=None):
    a = ramp(t, 0.3); d.text((W / 2, 420), sp('ROMAN TÖPPEL'), font=F(80), fill=A(CREAM, a), anchor='mm')
    d.line((W / 2 - 330, 480, W / 2 + 330, 480), fill=A(GOLD, a), width=2)
    d.text((W / 2, 550), 'Historiker', font=F(46, False, True), fill=A(GOLD, ramp(t, 0.8)), anchor='mm')
    d.text((W / 2, 640), 'Vierteljahrshefte für Zeitgeschichte, 2009', font=F(40, False), fill=A(CREAM, ramp(t, 1.3)), anchor='mm')
def a_gd(d, t, D, m=None):
    title(d, 'REGIMENT GROSSDEUTSCHLAND · 7. JULI', ramp(t, 0.1))
    a = ramp(t, 0.5); x0, y0, L, h = 260, 470, 1400, 110
    d.rectangle((x0, y0, x0 + L, y0 + h), fill=A(GREY, a * 0.8))
    d.text((x0 + L, y0 - 20), '135 Panzer', font=F(46), fill=A(CREAM, a), anchor='rb')
    k = ramp(t, M(m, 0, 2.5), 1.4)
    d.rectangle((x0, y0, x0 + L * 32 / 135 * k, y0 + h), fill=A(GOLD, min(1, k * 3)))
    d.text((W / 2, 780), '32 von 135 einsatzbereit', font=F(80), fill=A(GOLD, k), anchor='mm')
def a_plan(d, t, D, m=None):
    title(d, 'PANTHER PRO MONAT', ramp(t, 0.1))
    rows = [('geplant', 600, GREY, '600'), ('höchstens erreicht (Juli 1944)', 380, GOLD, '380')]
    for i, (n, v, c, s) in enumerate(rows):
        t0 = M(m, i, 0.6 + i * 2); y = 420 + i * 240; b = ramp(t, t0, 1.0); L = 1100 * v / 600 * b
        d.text((300, y - 40), n, font=F(44, False), fill=A(CREAM, ramp(t, t0 - 0.2)), anchor='ls')
        d.rectangle((300, y, 300 + max(4, L), y + 90), fill=A(c, min(1, b * 3))); d.text((325 + L, y + 45), num(v * b), font=F(58), fill=A(CREAM, b), anchor='lm')
def a_prod(d, t, D, m=None):
    title(d, 'PRODUKTION BIS 1945', ramp(t, 0.1))
    bars = [('Panther', 6000, GOLD, 'knapp 6.000'), ('T-34', 57300, RED, 'über 57.000'), ('Sherman', 49234, GREY, 'rund 49.000')]
    for i, (n, v, c, s) in enumerate(bars):
        t0 = M(m, i, 0.6 + i * 2); y = 330 + i * 200; b = ramp(t, t0, 1.2); L = 1200 * v / 57300 * b
        d.text((330, y + 45), n, font=F(52), fill=A(CREAM, ramp(t, t0 - 0.2)), anchor='rm'); d.rectangle((380, y, 380 + max(4, L), y + 90), fill=A(c, min(1, b * 3)))
        d.text((400 + L, y + 45), s, font=F(46), fill=A(CREAM, b), anchor='lm')
    note(d, 'Auf einen Panther kamen etwa neun T-34 und acht Sherman', ramp(t, M(m, 3, 7.0)))
def a_peak(d, t, D, m=None):
    a = ramp(t, 0.2); d.text((W / 2, 300), '1. September 1944', font=F(56, False, True), fill=A(CREAM, a), anchor='mm')
    t0 = M(m, 0, 1.0); b = ramp(t, t0 - 1.4, 1.4); d.text((W / 2, 520), num(2304 * b), font=F(170), fill=A(GOLD, ramp(t, t0 - 1.4)), anchor='mm')
    note(d, 'Panther im Bestand der Wehrmacht', ramp(t, t0 + 0.3), 700)
def a_myth(d, t, D, m=None):
    s = '5 Sherman für einen Panther?'
    a = ramp(t, 0.3); d.text((W / 2, 430), s, font=F(96), fill=A(CREAM, a), anchor='mm')
    t1 = M(m, 0, 4.0); b = ramp(t, t1, 0.5); w = d.textlength(s, font=F(96))
    d.line((W / 2 - w / 2, 435, W / 2 - w / 2 + w * b, 435), fill=A(RED, b), width=8)
    d.text((W / 2, 620), 'In den Akten findet sich dafür keine Grundlage', font=F(50, False), fill=A(GOLD, ramp(t, t1 + 0.4)), anchor='mm')
def a_cnt60(d, t, D, m=None):
    """large photo of a Panther; 60 lost in three months, then 37 of them blown up by their own crews"""
    title(d, 'UKRAINE · ANFANG 1944', ramp(t, 0.1))
    k1 = ramp(t, M(m, 0, 3.0) - 0.3, 1.2)
    put(d, _big('panther_mun.png', 620, round(k1 * 0.8, 1), ramp(t, 0.2)), 260, 300)
    a = ramp(t, 0.5)
    d.text((1460, 400), '60', font=F(200), fill=A(CREAM, a), anchor='mm')
    d.text((1460, 530), 'Panther in drei Monaten verloren', font=F(44, False), fill=A(CREAM, a), anchor='mm')
    d.text((1460, 720), num(37 * k1), font=F(200), fill=A(RED, k1), anchor='mm')
    d.text((1460, 850), 'von der eigenen Besatzung gesprengt', font=F(44, False), fill=A(CREAM, k1), anchor='mm')
def a_ard(d, t, D, m=None):
    title(d, 'PANTHER IM WESTEN', ramp(t, 0.1))
    rows = [('Mitte Dezember 1944', 471, CREAM, 'bereit'), ('einen Monat später', 97, RED, 'einsatzbereit')]
    for i, (s, v, c, u) in enumerate(rows):
        t0 = M(m, i, 0.6 + i * 2.5); x = W / 2 + (-400 if i == 0 else 400); b = ramp(t, t0, 1.2)
        d.text((x, 470), num(v * b), font=F(170), fill=A(c, ramp(t, t0)), anchor='mm'); d.text((x, 610), s, font=F(46, False), fill=A(CREAM, ramp(t, t0)), anchor='mm')
        d.text((x, 670), u, font=F(40, False, True), fill=A(GOLD, ramp(t, t0)), anchor='mm')
def a_left(d, t, D, m=None):
    a = ramp(t, 0.2); d.text((W / 2, 300), sp('HEUTE ERHALTEN'), font=F(50), fill=A(CREAM, a), anchor='mm')
    b = ramp(t, 0.6, 1.4); d.text((W / 2, 500), 'etwa ' + num(28 * b), font=F(170), fill=A(GOLD, ramp(t, 0.6)), anchor='mm')
    note(d, 'Panther weltweit', ramp(t, 1.2), 680)
    c = ramp(t, M(m, 0, 4.0)); d.text((W / 2, 820), '2015: einer im Keller einer Villa in Schleswig-Holstein', font=F(44, False, True), fill=A(CREAM, c), anchor='mm')
ANIM = {k[2:]: v for k, v in globals().items() if k.startswith('a_')}

# ---------- English version: the same drawings with translated words (PANTHER_LANG=en) ----------
import os as _os
LANG = _os.environ.get('PANTHER_LANG', 'de')
TR = {'KURSK · JULI 1943': 'KURSK · JULY 1943', 'einsatzbereite Panther': 'Panthers ready for action', '5. Juli': '5 July', '10. Juli 1943': '10 July 1943',
      'DAS GEWICHT DES NEUEN PANZERS': 'THE WEIGHT OF THE NEW TANK', 'Planung seit 1938': 'Planned since 1938', 'Neue Vorgabe nach dem T-34': 'New requirement after the T-34',
      'Am Ende': 'In the end', 'fast 45 t': 'almost 45 t', 'Gewicht': 'Weight', '44,8 t': '44.8 t', 'Besatzung': 'Crew', '5 Mann': '5 men', 'Motor': 'Engine',
      '700 PS': '700 hp', 'Klasse': 'Class', 'offiziell mittlerer Panzer': 'officially a medium tank', 'FRONTPANZERUNG': 'FRONT ARMOUR',
      'wirkt wie fast 140 mm': 'acts like almost 140 mm', 'AUF 1000 METER': 'AT 1,000 METRES', 'Die KwK 42 des Panthers durchschlägt': "The Panther's KwK 42 penetrates",
      'mehr als 110 mm': 'more than 110 mm', 'Frontpanzerung des T-34': 'Front armour of the T-34', 'DIE SCHWACHSTELLE': 'THE WEAK SPOT',
      '55° geneigt': 'sloped at 55°', 'Seite: 40 mm': 'Side: 40 mm', 'die dünnste Stelle': 'the thinnest point', 'UNTERNEHMEN ZITADELLE': 'OPERATION CITADEL',
      'Anfang Mai 1943': 'Early May 1943', 'Juni 1943': 'June 1943', 'Juli 1943': 'July 1943', 'Der Angriff wird immer wieder verschoben': 'The attack is postponed again and again',
      'DER FRONTBOGEN VON KURSK': 'THE KURSK SALIENT', 'sowjetisch': 'Soviet', 'deutsch': 'German', 'rund 200 Panther': 'about 200 Panthers',
      'Panzerabteilung 51 und 52': 'Panzer Battalions 51 and 52', 'mit »Großdeutschland«': 'with Grossdeutschland', 'EINSATZBEREIT': 'READY FOR ACTION',
      '7. Juli abends': '7 July, evening', '8. Juli mittags': '8 July, midday', 'KRIEGSTAGEBUCH': 'WAR DIARY',
      '»Die eigenen Verluste sind schwer.«': '"Our own losses are heavy."', 'GUDERIANS BILANZ': "GUDERIAN'S TALLY", 'einsatzbereit': 'ready for action',
      'Totalverluste': 'total losses', 'in Reparatur': 'under repair', '56 durch Treffer und Minen': '56 from hits and mines', '44 durch technische Mängel': '44 from technical faults',
      'Historiker': 'Historian', 'REGIMENT GROSSDEUTSCHLAND · 7. JULI': 'GROSSDEUTSCHLAND REGIMENT · 7 JULY', '135 Panzer': '135 tanks',
      '32 von 135 einsatzbereit': '32 of 135 ready for action', 'PANTHER PRO MONAT': 'PANTHERS PER MONTH', 'geplant': 'planned',
      'höchstens erreicht (Juli 1944)': 'most ever reached (July 1944)', 'PRODUKTION BIS 1945': 'PRODUCTION TO 1945', 'knapp 6.000': 'just under 6,000',
      'über 57.000': 'over 57,000', 'rund 49.000': 'about 49,000', 'Auf einen Panther kamen etwa neun T-34 und acht Sherman': 'For every Panther there were about nine T-34s and eight Shermans',
      '1. September 1944': '1 September 1944', 'Panther im Bestand der Wehrmacht': 'Panthers in Wehrmacht service', '5 Sherman für einen Panther?': '5 Shermans for one Panther?',
      'In den Akten findet sich dafür keine Grundlage': 'There is no basis for it in the records', 'UKRAINE · ANFANG 1944': 'UKRAINE · EARLY 1944',
      'Panther in drei Monaten verloren': 'Panthers lost in three months', 'von der eigenen Besatzung gesprengt': 'blown up by their own crews',
      'PANTHER IM WESTEN': 'PANTHERS IN THE WEST', 'Mitte Dezember 1944': 'Mid-December 1944', 'einen Monat später': 'a month later', 'bereit': 'ready',
      'HEUTE ERHALTEN': 'SURVIVING TODAY', 'Panther weltweit': 'Panthers worldwide', '2015: einer im Keller einer Villa in Schleswig-Holstein': '2015: one in the cellar of a villa in Schleswig-Holstein'}
FRAG = [('  Panzer der ganzen Brigade', '  tanks in the whole brigade'), ('  Panther', '  Panthers'), ('etwa ', 'about ')]
def tr(t):
    if LANG != 'en' or not isinstance(t, str): return t
    if t in TR: return TR[t]
    for a, b in FRAG:
        if a in t: return t.replace(a, b)
    return t
class TDraw(ImageDraw.ImageDraw):
    def text(self, xy, text, *a, **k): return super().text(xy, tr(text), *a, **k)
    def textlength(self, text, *a, **k): return super().textlength(tr(text), *a, **k)
if LANG == 'en':
    _sp = sp
    def sp(t): return _sp(tr(t))
    def num(v): return f'{int(round(v)):,}'
def anim_shot(name, bgsrc, bgvf, ss, d, out, kw=None):
    """kw: list of cue times (s, relative to the shot start)"""
    """bg: archive film (crop/scale in bgvf), blurred and darkened, keeps moving; animation drawn on top"""
    n = int(round(d * FPS))
    vf = bgvf + f'scale=960:540,gblur=sigma=2.5,scale={W}:{H}:flags=bilinear,fps={FPS},format=gray,format=rgb24'
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(ss), '-i', bgsrc, '-t', f'{d + 1:.3f}', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    pw = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', out + '.part.mp4'], stdin=subprocess.PIPE)
    tint = np.array([1.0, 0.93, 0.80], np.float32); last = None; fn = ANIM[name]
    for f in range(n):
        b = pr.stdout.read(W * H * 3)
        if len(b) == W * H * 3: last = b
        bg = np.frombuffer(last, np.uint8).reshape(H, W, 3).astype(np.float32) * 0.58 * tint
        im = Image.fromarray(bg.clip(0, 255).astype(np.uint8)).convert('RGBA')
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); fn(TDraw(lay), f / FPS, d, kw)
        pw.stdin.write(Image.alpha_composite(im, lay).convert('RGB').tobytes())
    pr.kill(); pw.stdin.close(); pw.wait()
    import os; os.replace(out + '.part.mp4', out)
