"""Karten-Daten fuer den Film: python3 bake.py SCRATCH  (braucht dl/dem z7, dl/d4, dl/cl, wk/eu_l6.jpg, wk/earth_l4.jpg)
Projektion: flaechentreu-nahe Azimutalprojektion um 19.6 E / 52 N, 40 Einheiten = 2000 km. Schreibt *.bin neben index.html"""
import sys, json, math, glob, os
import numpy as np, cv2
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates
HERE=os.path.dirname(os.path.abspath(__file__)); S=sys.argv[1]; DL=S+'/sin/dl'; OUT=S+'/sin/data'; os.makedirs(OUT,exist_ok=True)
sys.path.insert(0,HERE+'/../../tagfuertag/kod'); from borders1939 import borders
from shapely.geometry import Polygon, shape, box
R=6371.0; LON0,LAT0=19.6,52.0; KM=2000.0; N=4096
la0=math.radians(LAT0)
def fwd(lon,lat):   # -> Pixel 0..1 (x nach Osten, y nach Sueden)
    l=np.radians(np.asarray(lon,float)-LON0); p=np.radians(np.asarray(lat,float))
    c=np.arccos(np.clip(np.sin(la0)*np.sin(p)+np.cos(la0)*np.cos(p)*np.cos(l),-1,1)); k=np.where(c<1e-9,1,c/np.maximum(np.sin(c),1e-12))
    return .5+R*k*np.cos(p)*np.sin(l)/KM, .5-R*k*(np.cos(la0)*np.sin(p)-np.sin(la0)*np.cos(p)*np.cos(l))/KM
def inv(n):
    a=(np.arange(n,dtype=np.float32)+.5)/n; X,Y=np.meshgrid((a-.5)*KM/R,(.5-a)*KM/R); c=np.hypot(X,Y)+1e-9
    lat=np.arcsin(np.cos(c)*np.sin(la0)+Y*np.sin(c)*np.cos(la0)/c); lon=np.arctan2(X*np.sin(c),c*np.cos(la0)*np.cos(c)-Y*np.sin(la0)*np.sin(c))
    return (np.degrees(lon)+LON0).astype(np.float32),np.degrees(lat).astype(np.float32)
lon,lat=inv(N)
rm=lambda im,x,y,i=cv2.INTER_LINEAR: cv2.remap(im,x.astype(np.float32),y.astype(np.float32),i,borderMode=cv2.BORDER_REPLICATE)
# ---- Hoehe
T=[tuple(map(int,os.path.basename(f)[:-4].split('_'))) for f in glob.glob(DL+'/dem/*.png')]; x0=min(t[0] for t in T); y0=min(t[1] for t in T); x1=max(t[0] for t in T); y1=max(t[1] for t in T)
D=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),np.float32)
dec=lambda f:(lambda a:a[...,0]*256+a[...,1]+a[...,2]/256-32768)(np.asarray(Image.open(f).convert('RGB'),np.float32))
for x,y in T: D[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=dec(f'{DL}/dem/{x}_{y}.png')
n7=128*256; px=(lon+180)/360*n7-x0*256-.5; py=(1-np.arcsinh(np.tan(np.radians(lat)))/np.pi)/2*n7-y0*256-.5
H=rm(D,px,py); del D
# ---- Land / Wasser
def fill(geoms,n=N,val=255):
    m=np.zeros((n,n),np.uint8)
    for g in geoms:
        for p in getattr(g,'geoms',[g]):
            if p.geom_type!='Polygon' or p.is_empty: continue
            r=[]
            for q in [p.exterior,*p.interiors]:
                a=np.array(q.coords)[:,:2]; X,Y=fwd(a[:,0],a[:,1]); r.append(np.round(np.c_[X,Y]*n*16-8).astype(np.int32))
            cv2.fillPoly(m,r,val,cv2.LINE_AA,4)
    return m
BB=box(-12,38,52,68)
gj=lambda f:json.load(open(f))['features']
land=fill([shape(f['geometry']).buffer(0).intersection(BB) for f in gj(S+'/wk/dl/ne_10m_land.geojson')])
lakes=fill([shape(f['geometry']).buffer(0) for f in gj(DL+'/ne_10m_lakes.geojson') if f['geometry'] and shape(f['geometry']).intersects(BB) and not any(w in (f['properties'].get('name') or '') for w in ('Reservoir','Zegrz','Włocław','Wloclaw','Solina'))])
water=np.maximum(255-land,lakes); H=np.where(land>127,np.maximum(H,1),0)
# ---- Fluesse
def lines(m,feats,wf,n=N):
    for f in feats:
        g=shape(f['geometry']).intersection(BB)
        for l in getattr(g,'geoms',[g]):
            if l.geom_type!='LineString': continue
            a=np.array(l.coords)[:,:2]; X,Y=fwd(a[:,0],a[:,1]); w=wf(f)
            if w: cv2.polylines(m,[np.round(np.c_[X,Y]*n*16-8).astype(np.int32)],False,255,w,cv2.LINE_AA,4)
riv=np.zeros((N,N),np.uint8); no=('Canal','canal','Kanal')
ok=lambda f:f['geometry'] and not any(k in (f['properties'].get('featurecla') or '') for k in no)
lines(riv,[f for f in gj(DL+'/ne_10m_rivers_europe.geojson') if ok(f)],lambda f:1)
lines(riv,[f for f in gj(DL+'/ne_10m_rivers_lake_centerlines.geojson') if ok(f)],lambda f:3 if (f['properties'].get('scalerank') or 9)<=5 else 2)
# ---- Grenzen am 1.9.1939
B=borders(S+'/wk/dl'); PL=B['PL']; pl=fill([PL.buffer(.004)])
def edge(gs,w):
    m=np.zeros((N,N),np.uint8)
    for g in gs:
        for p in getattr(g,'geoms',[g]):
            if p.geom_type!='Polygon' or p.area<.01: continue
            a=np.array(p.exterior.coords)[:,:2]; X,Y=fwd(a[:,0],a[:,1]); cv2.polylines(m,[np.round(np.c_[X,Y]*N*16-8).astype(np.int32)],True,255,w,cv2.LINE_AA,4)
    return m
inland=cv2.erode(land,np.ones((5,5),np.uint8))
bpl=np.where(inland>0,edge([PL.buffer(.05).buffer(-.05)],2),0).astype(np.uint8); ball=np.where(inland>0,edge([g for k,g in B.items()],1),0).astype(np.uint8)
# ---- Staedte: Einwohner um 1939 in Tausend
C=dict(Warschau=(21.01,52.23,1290),Lodz=(19.46,51.77,665),Lemberg=(24.03,49.84,318),Posen=(16.93,52.41,272),Krakau=(19.94,50.06,259),Wilna=(25.28,54.68,209),Bromberg=(18.0,53.12,141),Tschenstochau=(19.12,50.81,138),Kattowitz=(19.02,50.26,500),Lublin=(22.57,51.25,122),Gdynia=(18.53,54.52,120),Danzig=(18.65,54.35,260),Bialystok=(23.16,53.13,107),Radom=(21.15,51.4,90),Berlin=(13.4,52.52,4330),Hamburg=(10.0,53.55,1700),Breslau=(17.03,51.11,630),Dresden=(13.74,51.05,630),Leipzig=(12.37,51.34,707),Muenchen=(11.57,48.14,830),Wien=(16.37,48.21,1900),Prag=(14.42,50.09,930),Budapest=(19.05,47.5,1160),Koenigsberg=(20.5,54.71,372),Stettin=(14.55,53.43,383),Nuernberg=(11.08,49.45,420),Stuttgart=(9.18,48.78,458),Frankfurt=(8.68,50.11,550),Ruhr=(7.1,51.48,2800),Koeln=(6.96,50.94,770),Hannover=(9.73,52.37,470),Bremen=(8.8,53.08,420),Magdeburg=(11.63,52.13,336),Chemnitz=(12.92,50.83,337),Kopenhagen=(12.57,55.68,840),Stockholm=(18.07,59.33,570),Goeteborg=(11.97,57.7,280),Oslo=(10.75,59.91,400),Riga=(24.1,56.95,385),Tallinn=(24.75,59.44,146),Kaunas=(23.9,54.9,152),Helsinki=(24.94,60.17,300),Leningrad=(30.33,59.94,3190),Minsk=(27.56,53.9,239),Kiew=(30.52,50.45,846),Bukarest=(26.1,44.43,870),Belgrad=(20.46,44.82,320),Zagreb=(15.98,45.81,200),Pressburg=(17.11,48.15,124),Bruenn=(16.61,49.2,260),Graz=(15.44,47.07,207),Odessa=(30.72,46.48,600),Amsterdam=(4.9,52.37,790),Linz=(14.29,48.3,112),Malmoe=(13.0,55.6,150),Ostrau=(18.28,49.84,130),Kielce=(20.63,50.87,58),Thorn=(18.6,53.01,62),Brest=(23.7,52.1,50),Grodno=(23.83,53.68,60),Rowno=(26.25,50.62,42),Stanislau=(24.71,48.92,60),Tarnopol=(25.6,49.55,36),Przemysl=(22.77,49.78,52),Rzeszow=(22.0,50.04,40),Tarnow=(20.99,50.01,54),Kalisch=(18.09,51.76,68),Kutno=(19.36,52.23,28),Siedlce=(22.28,52.17,40),Plock=(19.7,52.55,33),Graudenz=(18.75,53.48,54))
rng=np.random.default_rng(39); LG=np.zeros((N,N),np.float32)
def dot(x,y,a):
    i,j=int(y),int(x)
    if 0<=i<N and 0<=j<N: LG[i,j]+=a
def town(x,y,k):   # k = Tausend Einwohner
    r=.55*math.sqrt(k)**.92*.62; n=int(6+k*.9); n=min(n,2200)
    ang=rng.random(rng.integers(4,8))*6.283
    for _ in range(n):
        if rng.random()<.45: a=rng.choice(ang)+rng.normal()*.05; q=abs(rng.normal())*r*1.5
        else: a=rng.random()*6.283; q=abs(rng.normal())*r*.62
        dot(x+q*math.cos(a),y+q*math.sin(a),rng.random()**2*1.1+.12)
P=[]
for nme,(lo,la,k) in C.items():
    X,Y=fwd(lo,la); P.append((X*N,Y*N,k))
seen=np.array([(a,b) for a,b,_ in P])
for f in gj(DL+'/ne_10m_populated_places.geojson'):
    lo,la=f['geometry']['coordinates'][:2]
    if not(-5<lo<45 and 40<la<66): continue
    X,Y=fwd(lo,la); X=X*N;Y=Y*N
    if not(0<X<N and 0<Y<N) or np.min(np.hypot(*(seen-(X,Y)).T))<9: continue
    P.append((X,Y,min(80,max(4,(f['properties'].get('POP_MAX') or 10000)/1000*.3))))
A=np.array(P)
# Doerfer: tausende einzelne Lichter, dichter nahe der Staedte
dens=np.zeros((512,512),np.float32)
for x,y,k in P: dens[min(511,int(y/8)),min(511,int(x/8))]+=k**.5
dens=gaussian_filter(dens,9)+gaussian_filter(dens,28)*2; dens*=(cv2.resize(land,(512,512),interpolation=cv2.INTER_AREA)>128); 
dens*=np.clip(1.4-cv2.resize(H.astype(np.float32),(512,512),interpolation=cv2.INTER_AREA)/700,.05,1); p=(dens/dens.sum()).ravel()
for c in rng.choice(512*512,34000,p=p):
    x,y=(c%512+rng.random())*8,(c//512+rng.random())*8; b=rng.random()**4
    dot(x,y,.10+.5*b)
    if b>.4:
        for _ in range(4): dot(x+rng.normal()*1.6,y+rng.normal()*1.6,.22)
for x,y,k in P: town(x,y,k)
# schwache Strassenlinien zwischen Nachbarstaedten
rd=np.zeros((N,N),np.uint8)
for i in range(len(A)):
    d=np.hypot(A[:,0]-A[i,0],A[:,1]-A[i,1])
    for j in np.argsort(d)[1:4]:
        if d[j]<330 and min(A[i,2],A[j,2])>8:
            t=np.linspace(0,1,24); nn=np.array([-(A[j,1]-A[i,1]),A[j,0]-A[i,0]])/d[j]; w=np.sin(t*np.pi)*rng.normal()*d[j]*.05+np.sin(t*2*np.pi)*rng.normal()*d[j]*.03
            q=np.c_[A[i,0]+(A[j,0]-A[i,0])*t+nn[0]*w,A[i,1]+(A[j,1]-A[i,1])*t+nn[1]*w]; cv2.polylines(rd,[np.round(q*16).astype(np.int32)],False,255,1,cv2.LINE_AA,4)
rn=gaussian_filter(rng.random((N,N)).astype(np.float32),1.2); rn=(rn-rn.min())/(rn.max()-rn.min())
LG+=rd/255.*np.clip(rn*3-1.35,0,1)*.38; LG*=land>127
LG=np.clip(gaussian_filter(LG,.6)*1.5+gaussian_filter(LG,2.2)*1.1,0,None); LG=1-np.exp(-LG*1.25)
# ---- Tag, an dem die Front einen Ort erreicht (Sept. 1939, Dezimaltage)
DEU=[(18.65,54.35,1.2),(17.55,53.7,1.4),(19.0,53.9,1.4),(18.75,53.48,3.5),(18.0,53.12,5),(18.6,53.01,7),(20.38,53.11,4),(20.62,52.88,5),(21.08,52.7,6.5),(19.7,52.55,9.5),(19.12,50.81,3),(19.02,50.26,3.6),(19.94,50.06,6),(18.09,51.76,5.5),(18.57,51.22,3),(18.94,51.6,5),(19.7,51.41,5.2),(20.02,51.53,6.4),(20.63,50.87,5.4),(19.46,51.77,8),(20.99,50.01,7),(21.15,51.4,8),(22.0,50.04,8.5),(21.75,50.68,9.3),(20.7,52.0,8.2),(20.98,52.2,9),(16.93,52.41,10),(17.6,52.54,11),(22.07,53.18,10.5),(22.7,50.02,10.6),(22.77,49.78,14),(23.2,49.52,11.5),(22.28,52.17,11.5),(23.16,53.13,15),(23.7,52.1,14),(23.55,51.55,16),(22.57,51.25,17.6),(23.25,50.72,13.5),(23.95,49.84,12.4),(23.85,49.25,13),(18.4,54.7,14),(18.53,54.52,13.5),(19.07,52.65,12.5),(19.36,52.23,16.5),(19.7,52.35,18.5),(20.1,52.35,18),(21.05,52.25,20),(20.7,52.43,19),(20.47,49.62,4),(19.95,49.4,1.8),(22.2,49.56,9.6),(24.7,50.2,16),(24.3,52.3,18),(22.9,54.1,14),(24.2,51.2,18.5),(25.28,54.68,29),(24.3,54.1,24),(23.83,53.68,20),(24.5,53.0,20),(26.0,53.1,28),(27.0,54.6,30),(26.4,52.0,29),(27.0,51.3,30),(25.33,50.75,25),(26.25,50.62,29),(25.6,49.55,27),(24.71,48.92,23),(25.6,48.2,28)]
SOW=[(25.28,54.68,18.9),(25.3,53.9,18.6),(23.83,53.68,21),(26.02,53.13,17.9),(27.0,54.3,17.4),(26.1,52.12,20),(24.7,51.2,20.5),(25.33,50.75,18.3),(26.25,50.62,17.7),(25.6,49.55,17.8),(24.71,48.92,18.9),(24.03,49.84,21.5),(23.85,49.25,21),(23.7,52.1,22),(23.16,53.13,22),(24.36,53.16,20),(23.55,51.5,24),(22.95,53.84,23.5),(22.07,53.18,25),(22.78,49.78,27),(22.6,50.2,26.5),(22.3,52.7,26),(25.7,48.3,18),(24.2,50.5,23)]
nn=512; LO,LA=lon[4::8,4::8],lat[4::8,4::8]
gx,gy=np.meshgrid((np.arange(nn)+.5)/nn,(np.arange(nn)+.5)/nn)
def field(pts,start,near):
    q=[(*fwd(a,b),t) for a,b,t in pts]
    for g in getattr(PL,'geoms',[PL]):
        c=np.array(g.exterior.segmentize(.25).coords)
        for a,b in c:
            if near(a,b): q.append((*fwd(a,b),start))
    q=np.array(q,float); u,i=np.unique(np.round(q[:,:2],4),axis=0,return_index=True); q=q[i]
    f=RBFInterpolator(q[:,:2],q[:,2],kernel='linear',smoothing=1e-4)(np.c_[gx.ravel(),gy.ravel()]).reshape(nn,nn)
    return f.astype(np.float32)
from shapely.geometry import Point
DEs=B['DE'].buffer(.12); SKs=B['SK'].buffer(.08); SUs=B['SU'].buffer(.12)
fD=field(DEU,1.0,lambda a,b:DEs.contains(Point(a,b)) or (SKs.contains(Point(a,b)) and a<21.8)); fS=field(SOW,17.0,lambda a,b:SUs.contains(Point(a,b)))
# Teilungslinie vom 28.9.1939 (Pissa, Narew, Bug, San)
LIN=[(23.5,54.05),(22.95,53.78),(22.75,53.80),(22.4,53.62),(21.9,53.50),(21.88,53.23),(21.58,53.09),(21.95,52.88),(22.32,52.67),(22.66,52.40),(23.2,52.25),(23.64,52.08),(23.62,51.75),(23.55,51.50),(23.8,51.17),(24.1,50.86),(24.12,50.62),(24.2,50.45),(23.7,50.38),(23.3,50.25),(22.65,50.18),(22.72,50.02),(22.85,49.95),(22.78,49.80),(22.4,49.82),(22.23,49.81),(22.18,49.58),(22.33,49.47),(22.6,49.25),(22.87,49.0)]
from shapely.ops import linemerge, substring
from shapely.geometry import LineString, MultiLineString
RV={}
for fn in ('ne_10m_rivers_europe','ne_10m_rivers_lake_centerlines'):
    for f in gj(f'{DL}/{fn}.geojson'):
        nm=f['properties'].get('name') or ''
        if nm in ('Bug','San','Narew','Pisa') and f['geometry'] and shape(f['geometry']).intersects(box(20,48,26,55)): RV.setdefault(nm,[]).append(shape(f['geometry']))
def course(nm):
    m=linemerge([l for g in RV.get(nm,[]) for l in getattr(g,'geoms',[g])]) if RV.get(nm) else None
    return max(getattr(m,'geoms',[m]),key=lambda l:l.length) if m is not None else None
def follow(a,b,nm):
    c=course(nm)
    if c is None: print('fehlt',nm); return [a,b]
    p,q=c.project(Point(a)),c.project(Point(b)); print(nm,round(c.distance(Point(a)),3),round(c.distance(Point(b)),3)); return [tuple(x[:2]) for x in substring(c,p,q).coords]
def rough(a,b,sd):
    r=np.random.default_rng(sd); p=[np.array(a),np.array(b)]
    for k in range(5): p=[x for i in range(len(p)-1) for x in (p[i],(p[i]+p[i+1])/2+np.array([-(p[i+1]-p[i])[1],(p[i+1]-p[i])[0]])*r.normal()*.13)]+[p[-1]]
    return [tuple(x) for x in p]
from shapely.geometry import Point
i0,i1=LIN.index((22.32,52.67)),LIN.index((24.2,50.45)); s0,s1=LIN.index((22.65,50.18)),LIN.index((22.33,49.47)); n0,n1=LIN.index((21.88,53.23)),LIN.index((21.58,53.09))
L2=[]
k=0
while k<len(LIN)-1:
    for a,b,nm in ((n0,n1,'Narew'),(i0,i1,'Bug'),(s0,s1,'San')):
        if k==a:
            c=course(nm)
            while c.distance(Point(LIN[a]))>.12: L2+=rough(LIN[a],LIN[a+1],a); a+=1
            L2+=follow(LIN[a],LIN[b],nm); k=b; break
    else: L2+=rough(LIN[k],LIN[k+1],k); k+=1
LIN=L2
import pickle; pickle.dump(LIN,open(OUT+'/lin.pkl','wb'))
W=Polygon(LIN+[(22.8,45),(10,45),(10,56),(23.5,56)]).buffer(0); west=fill([W],1024); wl=np.zeros((N,N),np.uint8)
a=np.array(LIN); X,Y=fwd(a[:,0],a[:,1]); cv2.polylines(wl,[np.round(np.c_[X,Y]*N*16-8).astype(np.int32)],False,255,3,cv2.LINE_AA,4); wl=np.where(pl>127,wl,0).astype(np.uint8)
from scipy.ndimage import distance_transform_edt
wd=distance_transform_edt(cv2.resize(west,(nn,nn),interpolation=cv2.INTER_AREA)>127)*KM/nn; fS=fS+np.clip(wd/12.,0,40)      # die Sowjets halten an der Teilungslinie
up=lambda f:cv2.resize(f,(1024,1024),interpolation=cv2.INTER_CUBIC)
tf=np.dstack([up(fD),up(fS),cv2.resize(pl,(1024,1024),interpolation=cv2.INTER_AREA)/255.,gaussian_filter(west/255.,1)]).astype(np.float32); tf.tofile(OUT+'/t.bin')
# ---- Relief, Normalen, Schatten
Hs=gaussian_filter(H,.7); hb=cv2.resize(gaussian_filter(H,1.6),(1024,1024),interpolation=cv2.INTER_AREA).astype(np.float32); hb.tofile(OUT+'/h.bin')
VX=9.0/ (KM/N*1000); gyy,gxx=np.gradient(Hs*VX); nz=1/np.sqrt(gxx**2+gyy**2+1); nx=-gxx*nz; nyy=-gyy*nz
ao=np.clip(.5+(Hs-gaussian_filter(Hs,14))/260+(Hs-gaussian_filter(Hs,50))/900,0,1)
def shadow(az,el,n=2048):
    h=cv2.resize(H,(n,n),interpolation=cv2.INTER_AREA).astype(np.float32)/(KM/n*1000)*9; m=np.full_like(h,-1e9); dx,dy=math.sin(math.radians(az)),-math.cos(math.radians(az)); y,x=np.mgrid[0:n,0:n].astype(np.float32)
    for k in range(1,34):
        s=k**1.25; m=np.maximum(m,rm(h,x+dx*s,y+dy*s)-s*math.tan(math.radians(el)))
    return cv2.resize(gaussian_filter(np.clip(1-(m-h)*1.6,0,1),.6),(N,N))
sh=shadow(80,13)
q=lambda a:np.clip(a*255+.5,0,255).astype(np.uint8)
np.dstack([q(nx*.5+.5),q(nyy*.5+.5),q(ao),q(sh)]).tofile(OUT+'/n.bin')
np.dstack([q(LG),np.maximum(riv,0),water,q(gaussian_filter(bpl/255.,.6)*1.05)]).tofile(OUT+'/m.bin')
np.dstack([q(gaussian_filter(ball/255.,.55)*1.6),q(gaussian_filter(wl/255.,.8)*1.3)]).tofile(OUT+'/b.bin')
E6=cv2.imread(S+'/wk/eu_l6.jpg')[...,::-1]; al=rm(E6,(lon+18)/.0087890625-.5,(72-lat)/.0087890625-.5,cv2.INTER_CUBIC); np.dstack([al,np.full((N,N),255,np.uint8)]).tofile(OUT+'/a.bin')
json.dump({k:[float(v) for v in (np.array(fwd(a,b))-.5)*40] for k,(a,b,_) in C.items()},open(OUT+'/ort.json','w'))
np.save(OUT+'/LG.npy',LG)
# Kontrollbild
import colorsys
v=np.zeros((1024,1024,3),np.float32); s=lambda a:cv2.resize(np.asarray(a,np.float32),(1024,1024),interpolation=cv2.INTER_AREA)
v[:]=(s(ao)*.5+s(nx)*.6+.1)[...,None]; v[...,2]+=s(water)/255*.3; day=tf[...,0]; pm=tf[...,2]>.5
for d in range(1,21): v[pm&(np.abs(day-d)<.09)]=(1,.3,.1)
for d in range(17,28): v[pm&(np.abs(tf[...,1]-d)<.09)]=(.9,0,.5)
v+=s(ball)[...,None]/255; v[s(wl)>60]=(0,1,1); v+=s(LG)[...,None]*[.8,.7,.3]; Image.fromarray(q(np.clip(v,0,1))).save(S+'/sin/kontrolle.jpg')
