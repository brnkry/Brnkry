# Kartenleinwände für das Intro: Satellitenbasis + Länderfarben + Grenzen + ID-Karte + Sphären
import sys, os, json, math, numpy as np, cv2
from PIL import Image, ImageDraw
from shapely.geometry import box, Polygon, LineString
from shapely.ops import split
sys.path.insert(0, os.path.dirname(__file__))
from globe import Globe
from borders1939 import borders
WK, DL, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
CANV = {
 'C1': dict(cam=dict(lon0=17.0, lat0=51.0, D=2.25), W=5760, H=3240, lw=3.2),
 'C2': dict(cam=dict(lon0=19.5, lat0=52.0, D=1.5), W=3840, H=2160, lw=2.6),
 'C3': dict(cam=dict(lon0=18.75, lat0=54.15, D=1.09), W=3840, H=2160, lw=3.0),
 'C4': dict(cam=dict(lon0=18.7, lat0=49.95, D=1.10), W=3840, H=2160, lw=3.0),
 'C5': dict(cam=dict(lon0=18.72, lat0=54.33, D=1.03), W=3840, H=2160, lw=3.4),
 'C6': dict(cam=dict(lon0=18.72, lat0=49.9, D=1.04), W=3840, H=2160, lw=3.4),
 # Woche 2
 'C7': dict(cam=dict(lon0=20.98, lat0=52.23, D=1.025), W=3840, H=2160, lw=3.4),   # Warschau
 'C8': dict(cam=dict(lon0=20.3, lat0=52.0, D=1.10), W=3840, H=2160, lw=3.0),     # Mittelpolen: Bzura, Warschau, Radom
 'C9': dict(cam=dict(lon0=23.0, lat0=50.8, D=1.12), W=3840, H=2160, lw=3.0),     # Osten: Brest, Lemberg, Przemysl, Frampol
 'C10': dict(cam=dict(lon0=22.3, lat0=53.2, D=1.04), W=3840, H=2160, lw=3.4),    # Wizna am Narew
}
only = sys.argv[4:] or list(CANV)
R = borders(DL)
# Hitler-Stalin-Pakt: Linie Pisa-Narew-Weichsel-San (Geheimes Zusatzprotokoll, 23.8.1939)
LINE = [(21.9, 53.6), (21.88, 53.23), (21.57, 53.08), (21.4, 52.88), (21.08, 52.70), (21.06, 52.51), (20.70, 52.43), (21.03, 52.23),
        (21.2, 51.98), (21.85, 51.56), (21.97, 51.42), (21.85, 50.88), (21.85, 50.8), (22.05, 50.58), (22.14, 50.52), (22.42, 50.26),
        (22.68, 50.02), (22.77, 49.78), (22.2, 49.56), (22.33, 49.47), (22.65, 49.0)]
east = Polygon(LINE + [(35, 49.0), (35, 53.6)])
BESS = Polygon([(26.6, 48.3), (27.5, 48.5), (28.3, 48.3), (29.2, 47.9), (29.6, 47.0), (30.1, 46.4), (29.7, 45.8), (28.9, 45.3), (28.2, 45.4),
                (28.1, 46.0), (28.2, 46.7), (27.3, 47.6)]).intersection(R['RO'])
SPH = {'SU': [R['PL'].intersection(east), R['FI'], R['EE'], R['LV'], BESS], 'DE': [R['PL'].difference(east), R['LT']]}
NEU = (150, 140, 104)
COL = {'DE': (92, 104, 116), 'PL': (168, 58, 70), 'DZ': (128, 128, 132), 'SK': (118, 126, 134), 'SU': (86, 56, 96), 'FR': (70, 98, 140),
       'GB': (62, 88, 128), 'IT': (120, 120, 110), 'AL': (120, 120, 110)}
ALPHA = {'DE': .78, 'PL': .80, 'SU': .70, 'SK': .70, 'DZ': .72, 'FR': .70, 'GB': .70, 'IT': .55, 'AL': .5}
VAR = {'LT': 1.04, 'LV': .96, 'EE': 1.02, 'HU': 1.0, 'RO': .95, 'SE': 1.03, 'NO': .97, 'FI': .99, 'DK': 1.05, 'NL': .96, 'BE': 1.04,
       'LU': .98, 'CH': 1.06, 'YU': 1.02, 'BG': .96, 'GR': 1.04, 'TR': .98, 'ES': 1.0, 'PT': 1.05, 'IE': 1.02}
CODES = list(R)
CLIP = box(-14, 33, 46, 71.8)
CLIP1 = box(-28, 28, 98, 75)
for name in only:
    cf = CANV[name]; W, H, cam = cf['W'], cf['H'], cf['cam']
    g = Globe(WK, W=W, H=H, ss=1.0)
    base = g.render(**cam, flat=0.88, flags=0)
    lum = base.mean(axis=2, keepdims=True)
    base = np.clip((base*0.55 + lum*0.45)*np.array([0.94, 0.98, 1.04])*1.05, 0, 1).astype(np.float32)
    S = 2 if W <= 3840 else 1
    def P(lon, lat):
        p = g.project(lon, lat, **cam, force=True); return (p[0]*S, p[1]*S)
    def poly_mask(geo, Wm, Hm, s):
        m = Image.new('L', (Wm, Hm), 0); d = ImageDraw.Draw(m)
        for p in getattr(geo, 'geoms', [geo]):
            if p.geom_type != 'Polygon' or p.is_empty or p.area < 0.003: continue
            d.polygon([P(*q) for q in p.exterior.coords], fill=255)
            for r in p.interiors: d.polygon([P(*q) for q in r.coords], fill=0)
        return m
    tint = np.zeros((H, W, 3), np.float32); amask = np.zeros((H, W), np.float32)
    ids = np.zeros((H, W), np.uint8)
    edge = Image.new('L', (W*S, H*S), 0); ed = ImageDraw.Draw(edge)
    for i, c in enumerate(CODES, 1):
        geo = R[c].intersection(CLIP1 if name == 'C1' else CLIP)
        if geo.is_empty: continue
        m = poly_mask(geo, W*S, H*S, S)
        for p in getattr(geo, 'geoms', [geo]):
            if p.geom_type == 'Polygon' and p.area >= 0.003:
                pts = [P(*q) for q in p.exterior.coords]; ed.line(pts + [pts[0]], fill=255, width=int(cf['lw']*S))
        m = np.array(m.resize((W, H), Image.LANCZOS) if S > 1 else m).astype(np.float32)/255
        col = np.array(COL.get(c, tuple(min(255, v*VAR.get(c, 1)) for v in NEU)), np.float32)/255
        tint += m[..., None]*col; amask += m*ALPHA.get(c, 0.42)
        ids[m > 0.5] = i
    amask = np.clip(amask, 0, 1)
    lum = base.mean(axis=2, keepdims=True)
    img = base*(1-amask[..., None]) + tint*(0.55 + 1.25*lum)*amask[..., None]
    e = np.array(edge.resize((W, H), Image.LANCZOS) if S > 1 else edge).astype(np.float32)/255
    inner = cv2.GaussianBlur(e, (0, 0), 7*W/1920/1.5)
    img = img*(1 - 0.28*inner[..., None])
    img = img*(1-e[..., None]*0.55) + np.array([0.93, 0.92, 0.88])*e[..., None]*0.55
    cv2.imwrite(f'{OUT}/{name}.png', cv2.cvtColor((np.clip(img, 0, 1)*255).astype(np.uint8), cv2.COLOR_RGB2BGR))
    cv2.imwrite(f'{OUT}/{name}_ids.png', ids)
    cv2.imwrite(f'{OUT}/{name}_edge.png', (e*255).astype(np.uint8))
    for k, geos in SPH.items():
        m = Image.new('L', (W*S, H*S), 0)
        for geo in geos:
            mm = poly_mask(geo.intersection(CLIP), W*S, H*S, S); m.paste(255, mask=mm)
        m = m.resize((W, H), Image.LANCZOS) if S > 1 else m
        cv2.imwrite(f'{OUT}/{name}_sph{k}.png', np.array(m))
    # Paktlinie als Pixelpfad
    json.dump({'cam': cam, 'W': W, 'H': H, 'codes': CODES, 'line': [[p[0]/S, p[1]/S] for p in [P(*q) for q in LINE]]},
              open(f'{OUT}/{name}.json', 'w'))
    print(name, 'ok', flush=True)
