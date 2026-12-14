# Für jedes Länderlabel: größte Breite (km), bei der das Label-Rechteck (gedreht) im Land bleibt
import sys, json, math, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from borders1939 import borders
from shapely.geometry import Polygon
from shapely import affinity
R = borders(sys.argv[1]); LAB = json.load(open(sys.argv[2])); out = {}
for k, (txt, lon, lat, asp, rot) in LAB.items():
    g = R[k]
    # lokale km-Projektion
    cl = math.cos(math.radians(lat))
    def P(x, y): return ((x-lon)*111.32*cl, (y-lat)*110.57)
    polys = [Polygon([P(*q) for q in p.exterior.coords]) for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon']
    from shapely.ops import unary_union
    G = unary_union(polys).buffer(0)
    lo, hi = 5, 4000
    for _ in range(40):
        w = (lo+hi)/2; h = w*asp
        r = Polygon([(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)])
        r = affinity.rotate(r, rot, origin=(0, 0))
        if G.contains(r): lo = w
        else: hi = w
    out[k] = round(lo, 1); print(k, txt, out[k], 'km')
json.dump(out, open(sys.argv[3], 'w'))
