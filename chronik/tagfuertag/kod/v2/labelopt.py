import sys, json, math, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from borders1939 import borders
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from shapely import affinity
R = borders(sys.argv[1]); LAB = json.load(open(sys.argv[2])); out = {}
CL = box(-14, 33, 46, 71.8)
def fit(G, lon, lat, asp, rot):
    cl = math.cos(math.radians(lat))
    def P(x, y): return ((x-lon)*111.32*cl, (y-lat)*110.57)
    polys = [Polygon([P(*q) for q in p.exterior.coords]) for p in getattr(G, 'geoms', [G]) if p.geom_type == 'Polygon']
    g = unary_union(polys).buffer(0)
    lo, hi = 0, 4000
    for _ in range(30):
        w = (lo+hi)/2; r = affinity.rotate(box(-w/2, -w*asp/2, w/2, w*asp/2), rot, origin=(0, 0))
        if g.contains(r): lo = w
        else: hi = w
    return lo
for k, (txt, lon, lat, asp, rot) in LAB.items():
    G = R[k].intersection(CL)
    w0 = fit(G, lon, lat, asp, rot); best = (w0, lon, lat)
    for st in (1.0, 0.35, 0.12):
        bl, bb = best[1], best[2]
        for i in range(-4, 5):
            for j in range(-4, 5):
                x, y = bl + i*st, bb + j*st
                w = fit(G, x, y, asp, rot)
                if w > best[0]*1.02: best = (w, x, y)
    if best[0] < w0*1.3 and w0 > 120: best = (w0, lon, lat)
    out[k] = [round(best[1], 2), round(best[2], 2), round(best[0], 1)]
    print(k, txt, (lon, lat), w0, '->', out[k], flush=True)
json.dump(out, open(sys.argv[3], 'w'))
