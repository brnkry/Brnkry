# Texturen: Erde (NASA Blue Marble, GIBS), Flaggenschicht Europa 1939
import sys, os, json, math, numpy as np, cv2
from PIL import Image, ImageDraw
from shapely.geometry import box
sys.path.insert(0, os.path.dirname(__file__))
from borders1939 import borders
Image.MAX_IMAGE_PIXELS = None
WK, DL = sys.argv[1], sys.argv[2]
def grade(a):
    a = a.astype(np.float32)/255
    r, g, b = a[...,0], a[...,1], a[...,2]
    ocean = np.clip((b - np.maximum(r, g)*1.15)*6, 0, 1)[..., None]
    deep = a*np.array([0.35, 0.45, 0.62]) * 0.75
    land = np.clip((a - 0.02)*1.08, 0, 1)**1.08
    out = land*(1-ocean) + deep*ocean
    return (np.clip(out, 0, 1)*255).astype(np.uint8)
for src, dst in [('earth_l4.jpg', 'earth_g.jpg'), ('eu_l6.jpg', 'eu_g.jpg')]:
    a = np.array(Image.open(f'{WK}/{src}'))
    Image.fromarray(grade(a)).save(f'{WK}/{dst}', quality=94)
# EU Raster: lon -18..45, lat 72..31.5, res 0.0087890625
RES = 0.0087890625; LON0, LAT0 = -18.0, 72.0
EW, EH = 14*512, 9*512
def px(lon, lat): return ((lon-LON0)/RES, (LAT0-lat)/RES)
R = borders(DL)
CLIP = box(-18, 31.5, 45, 72)
FLAG = {'DE':'Flag_of_Germany_(1935–1945)','PL':'Flag_of_Poland','DZ':'Flag_of_the_Free_City_of_Danzig','SK':'Flag_of_Slovakia_(1939–1945)',
 'HU':'Flag_of_Hungary_(1915–1918,_1919–1946)','LT':'Flag_of_Lithuania_(1918–1940)','LV':'Flag_of_Latvia','EE':'Flag_of_Estonia',
 'FR':'Flag_of_France','GB':'Flag_of_the_United_Kingdom','IE':'Flag_of_Ireland','SU':'Flag_of_the_Soviet_Union_(1936–1955)',
 'IT':'Flag_of_Italy_(1861–1946)','AL':'Flag_of_Albania_(1939–1943)','RO':'Flag_of_Romania','FI':'Flag_of_Finland','SE':'Flag_of_Sweden',
 'NO':'Flag_of_Norway','DK':'Flag_of_Denmark','NL':'Flag_of_the_Netherlands','BE':'Flag_of_Belgium','LU':'Flag_of_Luxembourg',
 'CH':'Flag_of_Switzerland','ES':'Flag_of_Spain_(1938–1945)','PT':'Flag_of_Portugal','YU':'Flag_of_the_Kingdom_of_Yugoslavia',
 'BG':'Flag_of_Bulgaria','GR':'Flag_of_Greece_(1822-1978)','TR':'Flag_of_Turkey'}
# Bounding-Box für die Flaggenplatzierung (Kernland, nicht Inseln/Kolonien)
CORE = {'SU': box(27, 44, 45, 62), 'FR': box(-5, 42.3, 8.3, 51.2), 'GB': box(-6, 50, 2, 58.7), 'NO': box(4.5, 57.9, 31, 71.2),
        'IT': box(6.6, 36.6, 18.6, 47.1), 'TR': box(26, 36, 45, 42.2), 'ES': box(-9.4, 36, 3.4, 43.8), 'DK': box(8, 54.5, 12.7, 57.8),
        'GR': box(19.8, 35, 26.6, 41.8), 'SE': box(11, 55.3, 24.2, 69.1), 'FI': box(20.5, 59.8, 31.6, 70.1)}
ids = np.zeros((EH, EW), np.uint8); flags = np.zeros((EH, EW, 3), np.uint8)
codes = list(FLAG)
meta = {}
for i, c in enumerate(codes, 1):
    g = R[c].intersection(CLIP)
    if g.is_empty: continue
    m = Image.new('L', (EW, EH), 0); d = ImageDraw.Draw(m)
    for p in getattr(g, 'geoms', [g]):
        if p.geom_type != 'Polygon': continue
        d.polygon([px(*q) for q in p.exterior.coords], fill=255)
        for r in p.interiors: d.polygon([px(*q) for q in r.coords], fill=0)
    m = np.array(m) > 127
    ids[m] = i
    bb = (CORE.get(c) or g.envelope).bounds  # lon0, lat0, lon1, lat1
    latc = (bb[1]+bb[3])/2
    # Flagge im lokalen Maßstab: Breite in Grad * cos(lat)
    fw_deg = (bb[2]-bb[0]); fh_deg = (bb[3]-bb[1])
    fl = Image.open(f'{WK}/flagpng/{FLAG[c]}.png').convert('RGB')
    ar = fl.width/fl.height
    loc_w, loc_h = fw_deg*math.cos(math.radians(latc)), fh_deg
    # "cover": Flagge deckt die Box vollständig
    if loc_w/loc_h > ar: w_loc, h_loc = loc_w, loc_w/ar
    else: w_loc, h_loc = loc_h*ar, loc_h
    w_deg = w_loc/math.cos(math.radians(latc)); h_deg = h_loc
    cx, cy = (bb[0]+bb[2])/2, latc
    x0, y0 = px(cx-w_deg/2, cy+h_deg/2); x1, y1 = px(cx+w_deg/2, cy-h_deg/2)
    W_, H_ = int(round(x1-x0)), int(round(y1-y0))
    big = np.array(fl.resize((W_, H_), Image.LANCZOS))
    # in das Raster einsetzen (mit Rand-Fortsetzung)
    ys, xs = np.nonzero(m)
    fx = np.clip((xs - x0).astype(int), 0, W_-1); fy = np.clip((ys - y0).astype(int), 0, H_-1)
    flags[ys, xs] = big[fy, fx]
    cen = g.representative_point() if c not in CORE else CORE[c].centroid
    meta[c] = {'id': i, 'center': [cen.x, cen.y], 'bounds': list(g.bounds)}
Image.fromarray(flags).save(f'{WK}/eu_flags.png')
Image.fromarray(ids).save(f'{WK}/eu_ids.png')
# Grenzlinien (Kanten der ID-Karte)
e = (cv2.Canny(ids, 0, 1) > 0).astype(np.uint8)*255
Image.fromarray(e).save(f'{WK}/eu_edges.png')
json.dump({'codes': codes, 'meta': meta, 'res': RES, 'lon0': LON0, 'lat0': LAT0}, open(f'{WK}/eu_meta.json', 'w'), indent=1)
print('ok', len(meta))
