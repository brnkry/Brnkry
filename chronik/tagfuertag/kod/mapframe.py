# Stilbild v2: Karte nach dem Referenzformat, eigene Farben. Tag 1.
import sys, os, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
from globe import Globe
from borders1939 import borders
WK, DL, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
FONT = f'{WK}/fonts/Quarterback.otf'
W, H = 1920, 1080; S = 2
CAM = dict(lon0=17.0, lat0=51.9, D=1.46)
g = Globe(WK, ss=1.0)
base = g.render(**CAM, flat=0.88, flags=0)
# Satellit: leicht entsättigt, kühl
lum = base.mean(axis=2, keepdims=True)
base = base*0.55 + lum*0.45
base = np.clip(base*np.array([0.94, 0.98, 1.04])*1.05, 0, 1)
def P(lon, lat):
    p = g.project(lon, lat, **CAM, force=True); return (p[0]*S, p[1]*S)
R = borders(DL)
from shapely.geometry import box
CLIPBOX = box(0, 42, 40, 62)
# Farben (eigene Palette)
COL = {'DE': (92,104,116), 'PL': (168,58,70), 'DZ': (130,130,130), 'SK': (118,126,134), 'SU': (112,44,40), 'LT': (150,140,104),
       'LV': (150,140,104), 'HU': (150,140,104), 'RO': (150,140,104), 'SE': (150,140,104), 'DK': (150,140,104), 'FR': (70,98,140),
       'IT': (120,120,110), 'YU': (150,140,104), 'CH': (150,140,104), 'NL': (150,140,104), 'BE': (150,140,104), 'EE': (150,140,104), 'LU': (150,140,104)}
ALPHA = {'DE': .78, 'PL': .80, 'SU': .70, 'SK': .70, 'DZ': .7, 'FR': .7, 'IT': .5}
tint = np.zeros((H, W, 3), np.float32); amask = np.zeros((H, W), np.float32)
edge = Image.new('L', (W*S, H*S), 0); ed = ImageDraw.Draw(edge)
for c, col in COL.items():
    geo = R[c].intersection(CLIPBOX)
    if geo.is_empty: continue
    m = Image.new('L', (W*S, H*S), 0); d = ImageDraw.Draw(m)
    for p in getattr(geo, 'geoms', [geo]):
        if p.geom_type != 'Polygon': continue
        pts = [P(*q) for q in p.exterior.coords]
        d.polygon(pts, fill=255); ed.line(pts + [pts[0]], fill=255, width=3)
        for r in p.interiors: d.polygon([P(*q) for q in r.coords], fill=0)
    m = np.array(m.resize((W, H), Image.LANCZOS)).astype(np.float32)/255
    # Innenschatten an der Grenze
    a = ALPHA.get(c, 0.42)
    tint += m[..., None]*np.array(col, np.float32)/255; amask += m*a
amask = np.clip(amask, 0, 1)
lum = base.mean(axis=2, keepdims=True)
tinted = tint*(0.55 + 1.25*lum)
img = base*(1-amask[..., None]) + tinted*amask[..., None]
# Meer etwas dunkler und blauer
e = np.array(edge.resize((W, H), Image.LANCZOS)).astype(np.float32)/255
inner = cv2.GaussianBlur(e, (0, 0), 7)
img = img*(1 - 0.28*inner[..., None]) 
img = img*(1-e[..., None]*0.55) + np.array([0.93, 0.92, 0.88])*e[..., None]*0.55
# Vignette
yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx-W/2)/(W/2))**2 + ((yy-H/2)/(H/2))**2)
img = img*(1-0.45*np.clip(r-0.5, 0, 1)[..., None])
im = Image.fromarray((np.clip(img, 0, 1)*255).astype(np.uint8)).convert('RGBA').resize((W*S, H*S), Image.LANCZOS)
ov = Image.new('RGBA', im.size, (0,0,0,0)); d = ImageDraw.Draw(ov)
WHITE = (240,238,232)
def curved(text, lon0, lat0, lon1, lat1, size, bend=0.06, track=0.35, alpha=235):
    """Text entlang eines Bogens zwischen zwei Weltpunkten"""
    f = ImageFont.truetype(FONT, size*S)
    (x0, y0), (x1, y1) = P(lon0, lat0), P(lon1, lat1)
    L = math.hypot(x1-x0, y1-y0); ang = math.atan2(y1-y0, x1-x0)
    ws = [f.getlength(ch) for ch in text]; tr = size*S*track
    tot = sum(ws) + tr*(len(text)-1)
    if tot > 0.92*L:  # an die Spannweite anpassen
        size = size*0.92*L/tot; f = ImageFont.truetype(FONT, int(size*S))
        ws = [f.getlength(ch) for ch in text]; tr = size*S*track; tot = sum(ws) + tr*(len(text)-1)
    s = (L - tot)/2
    def pos(u):
        off = -4*bend*L*u*(1-u)
        return x0 + (x1-x0)*u - math.sin(ang)*off, y0 + (y1-y0)*u + math.cos(ang)*off
    for ch, w in zip(text, ws):
        u = (s + w/2)/L
        cx, cy = pos(u); ax, ay = pos(u-0.01); bx, by = pos(u+0.01)
        slope = math.atan2(by-ay, bx-ax)
        lay = Image.new('RGBA', (int(size*S*2.2), int(size*S*2.2)), (0,0,0,0)); ld = ImageDraw.Draw(lay)
        c = (lay.width/2, lay.height/2)
        ld.text((c[0]+3*S, c[1]+4*S), ch, font=f, fill=(0,0,0,110), anchor='mm')
        ld.text(c, ch, font=f, fill=WHITE+(alpha,), anchor='mm')
        lay = lay.rotate(-math.degrees(slope), resample=Image.BICUBIC)
        ov.alpha_composite(lay, (int(cx-lay.width/2), int(cy-lay.height/2)))
        s += w + tr
curved('POLEN', 20.2, 51.7, 24.0, 51.1, 62, bend=0.04)
curved('DEUTSCHES REICH', 7.4, 50.2, 15.0, 52.0, 50, bend=0.04)
curved('OSTPREUSSEN', 19.9, 54.15, 22.4, 54.35, 24, bend=0.02, track=0.3)
curved('SLOWAKEI', 18.4, 48.75, 21.6, 48.95, 24, bend=0.03)
curved('SOWJETUNION', 25.6, 55.0, 32.5, 51.6, 44, bend=0.04)
curved('LITAUEN', 23.0, 55.3, 25.2, 55.2, 22, bend=0.01)
curved('UNGARN', 18.0, 47.0, 20.6, 47.2, 24, bend=0.03)
curved('OSTSEE', 16.2, 55.6, 18.6, 55.9, 26, bend=0.02, alpha=150)
def city(lon, lat, name, cap=False, dx=12, dy=0, anchor='lm'):
    x, y = P(lon, lat); r = (7 if cap else 5)*S
    d.rectangle([x-r-2*S, y-r-2*S, x+r+2*S, y+r+2*S], fill=(20,20,22,230))
    d.rectangle([x-r, y-r, x+r, y+r], fill=WHITE+(255,))
    if cap: d.rectangle([x-3*S, y-3*S, x+3*S, y+3*S], fill=(20,20,22,255))
    f = ImageFont.truetype(FONT, (24 if cap else 19)*S)
    d.text((x+dx*S+2*S, y+dy*S+3*S), name, font=f, fill=(0,0,0,120), anchor=anchor)
    d.text((x+dx*S, y+dy*S), name, font=f, fill=WHITE+(255,), anchor=anchor)
city(21.01, 52.23, 'WARSCHAU', True, dy=-26, dx=0, anchor='ms')
city(13.40, 52.52, 'BERLIN', True, dy=-24, dx=0, anchor='ms')
city(18.65, 54.35, 'DANZIG', dx=-22, dy=-4, anchor='rm')
city(19.94, 50.06, 'KRAKAU', dy=22, dx=0, anchor='mt')
city(20.51, 54.71, 'KÖNIGSBERG')
city(17.03, 51.11, 'BRESLAU', dy=22, dx=0, anchor='mt')
city(16.93, 52.41, 'POSEN', dy=-20, dx=0, anchor='ms')
city(18.53, 54.52, '', dx=0)
# Flaggen-Marker (Truppen)
FL = {k: Image.open(f'{WK}/flagpng/{v}.png').convert('RGB') for k, v in
      {'DE': 'Flag_of_Germany_(1935–1945)', 'PL': 'Flag_of_Poland', 'SK': 'Flag_of_Slovakia_(1939–1945)'}.items()}
def pin(lon, lat, k, w=34):
    x, y = P(lon, lat); w *= S; h = int(w*0.62)
    fl = FL[k].resize((w, h), Image.LANCZOS).convert('RGBA')
    sh = Image.new('RGBA', (w+12*S, h+12*S), (0,0,0,0)); sd = ImageDraw.Draw(sh)
    sd.rectangle([6*S, 6*S, w+6*S, h+6*S], fill=(0,0,0,150)); sh = sh.filter(ImageFilter.GaussianBlur(3*S))
    ov.alpha_composite(sh, (int(x-w/2-3*S), int(y-h/2)))
    fr = Image.new('RGBA', (w+4*S, h+4*S), (18,18,20,255)); fr.paste(fl, (2*S, 2*S))
    ov.alpha_composite(fr, (int(x-w/2-2*S), int(y-h/2-2*S)))
for lon, lat in [(15.3, 53.6), (15.6, 53.1), (20.0, 53.75), (21.9, 53.75), (16.4, 51.0), (17.6, 50.5), (18.2, 49.85), (19.6, 49.1)]:
    pin(lon, lat, 'DE')
for lon, lat in [(17.6, 52.95), (17.1, 52.2), (19.6, 52.85), (18.2, 51.7), (19.0, 50.75), (20.7, 49.9)]:
    pin(lon, lat, 'PL')
# Pfeile: geschwungen, verjüngt, weiß
def arrow(pts, w=22):
    Q = [P(*p) for p in pts]; C = []
    for i in range(len(Q)-1):
        p0 = Q[max(i-1, 0)]; p1, p2 = Q[i], Q[i+1]; p3 = Q[min(i+2, len(Q)-1)]
        for k in range(24):
            t = k/24; t2, t3 = t*t, t*t*t
            C.append(tuple(0.5*((2*p1[j])+(-p0[j]+p2[j])*t+(2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t2+(-p0[j]+3*p1[j]-3*p2[j]+p3[j])*t3) for j in range(2)))
    C.append(Q[-1])
    n = len(C); hl = 34*S
    # Länge bis Spitze
    acc = [0]
    for i in range(1, n): acc.append(acc[-1]+math.hypot(C[i][0]-C[i-1][0], C[i][1]-C[i-1][1]))
    end = acc[-1]-hl
    left, right = [], []
    for i in range(n):
        if acc[i] > end: break
        j = min(i+1, n-1); i0 = max(i-1, 0)
        a = math.atan2(C[j][1]-C[i0][1], C[j][0]-C[i0][0])
        ww = (w*0.35 + w*0.65*(acc[i]/end))*S/2
        left.append((C[i][0]-math.sin(a)*ww, C[i][1]+math.cos(a)*ww)); right.append((C[i][0]+math.sin(a)*ww, C[i][1]-math.cos(a)*ww))
    k = len(left)-1; a = math.atan2(C[-1][1]-C[k][1], C[-1][0]-C[k][0]); B = w*1.25*S
    head = [(C[k][0]-math.sin(a)*B, C[k][1]+math.cos(a)*B), C[-1], (C[k][0]+math.sin(a)*B, C[k][1]-math.cos(a)*B)]
    poly = left + head + right[::-1]
    sh = Image.new('RGBA', ov.size, (0,0,0,0)); ImageDraw.Draw(sh).polygon([(x+4*S, y+6*S) for x, y in poly], fill=(0,0,0,140))
    ov.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5*S)))
    d.polygon(poly, fill=WHITE+(245,), outline=(30,30,32,255), width=2*S)
arrow([(15.6, 53.9), (17.0, 53.55), (18.1, 53.2)])
arrow([(20.9, 53.85), (20.8, 53.25), (20.6, 52.75)])
arrow([(16.9, 51.25), (17.9, 51.35), (19.1, 51.55)])
arrow([(18.5, 50.2), (19.2, 50.15), (19.75, 50.1)], w=17)
arrow([(20.3, 49.3), (20.9, 49.65), (21.4, 50.15)], w=17)
# Westerplatte: Einschlag
x, y = P(18.67, 54.41)
gl = Image.new('RGBA', ov.size, (0,0,0,0)); gd = ImageDraw.Draw(gl)
gd.ellipse([x-28*S, y-28*S, x+28*S, y+28*S], fill=(255,236,214,190)); ov.alpha_composite(gl.filter(ImageFilter.GaussianBlur(10*S)))
d.ellipse([x-6*S, y-6*S, x+6*S, y+6*S], fill=(255,255,255,255))
im.alpha_composite(ov)
im = im.resize((W, H), Image.LANCZOS)
# Datum oben rechts
d = ImageDraw.Draw(im)
f = ImageFont.truetype(FONT, 58); f2 = ImageFont.truetype(FONT, 26)
for dx_, dy_, c in [(3, 4, (0,0,0,140)), (0, 0, WHITE+(255,))]:
    d.text((W-56+dx_, 44+dy_), '1. SEPTEMBER 1939', font=f, fill=c, anchor='ra')
    d.text((W-58+dx_, 112+dy_), 'FREITAG', font=f2, fill=c if c[3] < 255 else (200,206,212,255), anchor='ra')
# Korn
a = np.array(im.convert('RGB')).astype(np.float32)
a += np.random.default_rng(1).normal(0, 3.2, a.shape[:2])[..., None]
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(OUT, quality=93)
print('ok', OUT)
