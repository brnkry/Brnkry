# Camp Ritchie map plate (dark archive style): python3 harita_ritchie.py GEO_DIR OUT.png
import sys,json,math
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
G=sys.argv[1]; OUT=sys.argv[2]
W,H=3840,2160
LON0,LON1=-92.0,-64.0
LAT_C=39.5; k=math.cos(math.radians(LAT_C))
span_x=(LON1-LON0)*k; LAT1=LAT_C+span_x*H/W/2; LAT0=LAT_C-span_x*H/W/2
def P(lon,lat): return ((lon-LON0)*k/span_x*W, (LAT1-lat)/(LAT1-LAT0)*H)
img=Image.new('RGB',(W,H),(24,23,22)); d=ImageDraw.Draw(img)
def rings(geom):
    t=geom['type']; c=geom['coordinates']
    polys=[c] if t=='Polygon' else c
    for p in polys:
        for r in p: yield r
land=json.load(open(G+'/ne_10m_land.geojson'))
for f in land['features']:
    for r in rings(f['geometry']):
        xs=[q[0] for q in r]; ys=[q[1] for q in r]
        if max(xs)<LON0-5 or min(xs)>LON1+5 or max(ys)<LAT0-5 or min(ys)>LAT1+5: continue
        d.polygon([P(*q) for q in r],fill=(70,64,55))
cty=json.load(open(G+'/ne_50m_admin_0_countries.geojson'))
for f in cty['features']:
    for r in rings(f['geometry']):
        xs=[q[0] for q in r]
        if max(xs)<LON0-5 or min(xs)>LON1+5: continue
        d.line([P(*q) for q in r],fill=(112,102,88),width=3)
# paper grain
a=np.asarray(img).astype(float)
a+=np.random.default_rng(3).normal(0,5,(H,W,1))
img=Image.fromarray(np.clip(a,0,255).astype(np.uint8))
img.save(OUT)
json.dump({'W':W,'H':H,'ritchie':P(-77.49,39.70),'washington':P(-77.04,38.90),'newyork':P(-74.0,40.71)},open(OUT+'.json','w'))
print(P(-77.49,39.70))
