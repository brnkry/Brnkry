# 1940s US Army style map plate (paper, lat/lon grid, hachured coast): python3 harita_ordu.py GEO_DIR OUT.png
import sys,json,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
G=sys.argv[1]; OUT=sys.argv[2]
W,H=3840,2160
LON0,LON1=-80.6,-73.4; LAT_C=39.3; k=math.cos(math.radians(LAT_C))
span=(LON1-LON0)*k; LAT1=LAT_C+span*H/W/2; LAT0=LAT_C-span*H/W/2
def P(lon,lat): return ((lon-LON0)*k/span*W,(LAT1-lat)/(LAT1-LAT0)*H)
TYPE='/usr/share/fonts/X11/Type1/c0583bt_.pfb'
PAPER=(226,214,186); LAND=(214,198,164); INK=(70,58,44)
img=Image.new('RGB',(W,H),PAPER)
# land mask
mask=Image.new('L',(W,H),0); md=ImageDraw.Draw(mask)
def rings(g):
    c=g['coordinates']
    for p in ([c] if g['type']=='Polygon' else c):
        for r in p: yield r
for f in json.load(open(G+'/ne_10m_land.geojson'))['features']:
    for r in rings(f['geometry']):
        xs=[q[0] for q in r]; ys=[q[1] for q in r]
        if max(xs)<LON0-3 or min(xs)>LON1+3 or max(ys)<LAT0-3 or min(ys)>LAT1+3: continue
        md.polygon([P(*q) for q in r],fill=255)
m=np.asarray(mask)>0
# water hachure: lines parallel to coast at increasing distance (distance transform)
import cv2
dist=cv2.distanceTransform((~m).astype(np.uint8),cv2.DIST_L2,5)
a=np.asarray(img).astype(float)
a[m]=LAND
water=~m
for dd,al in [(9,0.55),(20,0.42),(33,0.32),(49,0.24),(68,0.17),(92,0.11)]:
    band=water&(np.abs(dist-dd)<1.6)
    a[band]=a[band]*(1-al)+np.array(INK)*al
# coastline
edge=water&(dist<2.6)
a[edge]=np.array(INK)*0.9+a[edge]*0.1
img=Image.fromarray(a.astype(np.uint8)); d=ImageDraw.Draw(img)
# country borders (US/Canada if visible)
for f in json.load(open(G+'/ne_50m_admin_0_countries.geojson'))['features']:
    for r in rings(f['geometry']):
        if max(q[0] for q in r)<LON0-3 or min(q[0] for q in r)>LON1+3: continue
        d.line([P(*q) for q in r],fill=INK,width=3)
# state lines (dashed): Mason-Dixon 39.72N, Delaware west line 75.79W
def dash(p,q,n=60):
    (x0,y0),(x1,y1)=P(*p),P(*q)
    for i in range(n):
        if i%2==0: d.line([(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n),(x0+(x1-x0)*(i+1)/n,y0+(y1-y0)*(i+1)/n)],fill=INK,width=4)
dash((-80.52,39.72),(-75.79,39.72),90); dash((-75.79,39.72),(-75.70,38.45),30)
# grid every 1 degree with labels
F=ImageFont.truetype(TYPE,34); FS=ImageFont.truetype(TYPE,46); FB=ImageFont.truetype(TYPE,62)
for lon in range(math.ceil(LON0),math.floor(LON1)+1):
    x,_=P(lon,0); d.line([(x,0),(x,H)],fill=(120,104,80),width=2); d.text((x+8,H-50),f"{abs(lon)}°W",font=F,fill=INK)
for lat in range(math.ceil(LAT0),math.floor(LAT1)+1):
    _,y=P(0,lat); d.line([(0,y),(W,y)],fill=(120,104,80),width=2); d.text((14,y-42),f"{lat}°N",font=F,fill=INK)
def lab(lon,lat,t,f=FS,sp=6,fill=INK):
    x,y=P(lon,lat); s=(' '*0).join(t)
    tw=sum(d.textlength(c,font=f) for c in t)+sp*(len(t)-1); cx=x-tw/2
    for c in t: d.text((cx,y),c,font=f,fill=fill); cx+=d.textlength(c,font=f)+sp
lab(-77.0,40.55,'PENNSYLVANIA',FB,14); lab(-76.75,39.35,'MARYLAND',FS,10); lab(-78.3,38.25,'VIRGINIA',FB,14)
lab(-74.3,38.2,'ATLANTIC  OCEAN',FB,16,(96,80,60)); lab(-79.6,39.25,'W. VA.',FS,8); lab(-75.45,39.0,'DEL.',FS,6); lab(-74.55,40.25,'N. J.',FS,6)
# border frame
d.rectangle((6,6,W-7,H-7),outline=INK,width=6); d.rectangle((24,24,W-25,H-25),outline=INK,width=2)
# paper aging
a=np.asarray(img).astype(float)
r=np.random.default_rng(5)
blot=cv2.GaussianBlur(r.normal(0,1,(H//8,W//8)).astype(np.float32),(0,0),6); blot=cv2.resize(blot,(W,H))
a*= (1+0.05*blot/np.abs(blot).max())[...,None]
a+=r.normal(0,4,(H,W,1))
img=Image.fromarray(np.clip(a,0,255).astype(np.uint8))
img.save(OUT)
json.dump({'ritchie':P(-77.49,39.70),'washington':P(-77.04,38.90),'baltimore':P(-76.61,39.29)},open(OUT+'.json','w'))
