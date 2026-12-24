"""Feine Polen-Ebene: 1000 x 1000 km, 8192 px (122 m). Farbe Landsat WELD (GIBS), Relief DEM z9. python3 bake_detail.py SCRATCH (nach bake.py)
Mitte: +2.6 Einheiten Ost, 0 Sued. d_a.bin (8192 RGBA Farbe+Fluss), d_l.bin (8192 RGBA Lichter, Fluss, Grenze, Teilung), d_n.bin (4096 RGBA Normalen, AO, Schatten)"""
import sys,os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'bake.py')).read().split('# ---- Hoehe')[0])
import pickle; from shapely.ops import unary_union; from shapely.geometry import LineString
M=8192; CX,HALF=2.6,10.
def grid(n):
    a=((np.arange(n,dtype=np.float32)+.5)/n*2-1)*HALF*50/R; X,Y=np.meshgrid(a+np.float32(CX*50/R),-a); c=np.hypot(X,Y)+1e-9
    la=np.arcsin(np.cos(c)*np.sin(la0)+Y*np.sin(c)*np.cos(la0)/c); lo=np.arctan2(X*np.sin(c),c*np.cos(la0)*np.cos(c)-Y*np.sin(la0)*np.sin(c)); return (np.degrees(lo)+LON0).astype(np.float32),np.degrees(la).astype(np.float32)
def pix(lo,la,n=M): X,Y=fwd(lo,la); return ((X-.5)*40-CX+HALF)/(2*HALF)*n,((Y-.5)*40+HALF)/(2*HALF)*n
lo,la=grid(M); what=sys.argv[2]
def mosaic(d,ext,ts,conv):
    T=[tuple(map(int,os.path.basename(f).split('.')[0].split('_'))) for f in glob.glob(f'{DL}/{d}/*.{ext}')]; x0=min(t[0] for t in T);y0=min(t[1] for t in T); W=None
    for x,y in T:
        a=conv(f'{DL}/{d}/{x}_{y}.{ext}')
        if W is None: W=np.zeros(((max(t[1] for t in T)-y0+1)*ts,(max(t[0] for t in T)-x0+1)*ts)+a.shape[2:],a.dtype)
        W[(y-y0)*ts:(y-y0)*ts+ts,(x-x0)*ts:(x-x0)*ts+ts]=a
    return W,x0,y0
B_=cv2.BORDER_CONSTANT
if what=='farbe':
    rd_=lambda f:np.asarray(Image.open(f).convert('RGB')); rs=[]
    for d in ('ls0','ls9'):
        W,x0,y0=mosaic(d,'jpg',512,rd_); s=.5625/512; rs.append(cv2.remap(W,(lo+180)/s-x0*512-.5,(90-la)/s-y0*512-.5,cv2.INTER_CUBIC,borderMode=B_)); del W
    a,b=[r.astype(np.float32) for r in rs]; del rs
    sml=lambda z,s=12:cv2.resize(cv2.GaussianBlur(cv2.resize(z,(M//8,M//8),interpolation=cv2.INTER_AREA),(0,0),s/8*4),(M,M))
    la_,lb=sml(a[...,2]),sml(b[...,2]); w=1/(1+np.exp(np.clip((la_-lb)/2.2,-30,30))); L=a*w[...,None]+b*(1-w)[...,None]; ok=(a.sum(2)>6)|(b.sum(2)>6); del a,b     # die dunstfreiere Aufnahme (weniger Blau) gewinnt
    E6=cv2.imread(S+'/wk/eu_l6.jpg')[...,::-1]; bm=cv2.remap(E6,(lo+18)/.0087890625-.5,(72-la)/.0087890625-.5,cv2.INTER_LINEAR).astype(np.float32)
    out=np.empty((M,M,4),np.uint8); lm=(ok&(L[...,1]>L[...,2]*1.12)&(L[...,1]>18)).astype(np.float32); lb_=sml(lm,24)+1e-3; nb=lambda z:sml(z*lm,24)/lb_     # nur Land zaehlt, sonst leuchtet die Kueste
    for c in range(3): out[...,c]=np.clip(nb(bm[...,c])*np.clip((L[...,c]+3)/(nb(L[...,c])+3),.3,1.9),0,255)
    m=ok.astype(np.float32)*np.clip((lb_-.25)/.25,0,1); e=np.minimum(np.minimum(np.arange(M),M-1-np.arange(M))/500.,1); m=cv2.erode(m,np.ones((9,9)))*np.minimum.outer(e,e); out[...,3]=np.clip(cv2.resize(cv2.GaussianBlur(cv2.resize(m,(1024,1024),interpolation=cv2.INTER_AREA),(0,0),4),(M,M))*255,0,255)
    out.tofile(OUT+'/d_a.bin'); Image.fromarray(out[...,:3]).crop((3900,3500,5100,4300)).save(S+'/sin/d_warschau.jpg'); Image.fromarray(out[::8,::8,:3]).save(S+'/sin/d_all.jpg')
if what=='relief':
    n=4096; lo,la=grid(n); W,x0,y0=mosaic('d9','png',256,lambda f:(lambda a:a[...,0]*256+a[...,1]+a[...,2]/256-32768)(np.asarray(Image.open(f).convert('RGB'),np.float32)))
    n9=512*256; H=cv2.remap(W,((lo+180)/360*n9-x0*256-.5).astype(np.float32),((1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*n9-y0*256-.5).astype(np.float32),cv2.INTER_LINEAR); H=np.maximum(H,0); mp=1000000/n
    gy,gx=np.gradient(gaussian_filter(H,.8)*7/mp); nz=1/np.sqrt(gx*gx+gy*gy+1); ao=np.clip(.5+(H-gaussian_filter(H,12))/110+(H-gaussian_filter(H,50))/420,0,1)
    h=H/mp*8; m=np.full_like(h,-1e9); az,el=math.radians(80),math.radians(13); y,x=np.mgrid[0:n,0:n].astype(np.float32)
    for k in range(1,30): s=k**1.35; m=np.maximum(m,cv2.remap(h,x+math.sin(az)*s,y-math.cos(az)*s,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)-s*math.tan(el))
    q=lambda a:np.clip(a*255+.5,0,255).astype(np.uint8); np.dstack([q(-gx*nz*.5+.5),q(-gy*nz*.5+.5),q(ao),q(gaussian_filter(np.clip(1-(m-h)*1.4,0,1),.7))]).tofile(OUT+'/d_n.bin')
if what=='licht':
    src=open(os.path.join(HERE,'bake.py')).read(); gj=lambda f:json.load(open(f))['features']; BB=box(8,45,32,59); B=borders(S+'/wk/dl'); PL=B['PL'].buffer(.05).buffer(-.05)
    exec(src[src.index('C=dict('):src.index('rng=np.random')]); rng=np.random.default_rng(39)
    LIN=pickle.load(open(OUT+'/lin.pkl','rb'))
    def smooth(a,k=3):
        for _ in range(k): a=np.concatenate([a[:1],np.stack([a[:-1]*.75+a[1:]*.25,a[:-1]*.25+a[1:]*.75],1).reshape(-1,2),a[-1:]])
        return a
    def draw(m,a,w,cl=False): X,Y=pix(a[:,0],a[:,1]); cv2.polylines(m,[np.round(np.c_[X,Y]*16-8).astype(np.int32)],cl,255,w,cv2.LINE_AA,4)
    riv,bpl,wl=[np.zeros((M,M),np.uint8) for _ in range(3)]
    for f in gj(DL+'/ne_10m_rivers_europe.geojson')+gj(DL+'/ne_10m_rivers_lake_centerlines.geojson'):
        if not f['geometry'] or 'anal' in (f['properties'].get('featurecla') or ''): continue
        g=shape(f['geometry']).intersection(BB); r=f['properties'].get('scalerank') or 9
        for l in getattr(g,'geoms',[g]):
            if l.geom_type=='LineString': draw(riv,smooth(np.array(l.coords)[:,:2],2),6 if r<=4 else 4 if r<=6 else 2)
    land=unary_union([shape(f['geometry']).buffer(0).intersection(BB) for f in gj(S+'/wk/dl/ne_10m_land.geojson') if shape(f['geometry']).intersects(BB)]).buffer(-.02)
    for p in getattr(PL,'geoms',[PL]):
        a=np.array(p.exterior.coords)[:,:2]; g=LineString(smooth(a,3)).intersection(land)
        for l in getattr(g,'geoms',[g]):
            if l.geom_type=='LineString': draw(bpl,np.array(l.coords),5)
    draw(wl,smooth(np.array(LIN),2),6)
    F=np.zeros((M,M),np.float32); T=[(*[float(v) for v in pix(a,b)],k) for a,b,k in C.values()]; se=np.array([t[:2] for t in T])
    for f in gj(DL+'/ne_10m_populated_places.geojson'):
        a,b=f['geometry']['coordinates'][:2]
        if 11<a<29 and 47<b<57:
            x,y=[float(v) for v in pix(a,b)]
            if np.min(np.hypot(*(se-(x,y)).T))>36: T.append((x,y,min(80,max(4,(f['properties'].get('POP_MAX') or 10000)/1000*.3))))
    def put(x,y,v): i,j=y.astype(int),x.astype(int); m=(i>=0)&(i<M)&(j>=0)&(j<M); np.add.at(F,(i[m],j[m]),v[m])
    for x,y,k in T:
        n=int(20+min(k,3000)**.93*5); r=5+math.sqrt(k)*1.9; arm=rng.random(7)*6.283; s=rng.random(n)<.45; A=np.where(s,arm[rng.integers(0,7,n)]+rng.normal(size=n)*.05,rng.random(n)*6.283); d=np.abs(rng.normal(size=n))*r*np.where(s,1.7,.62); put(x+d*np.cos(A),y+d*np.sin(A),.25+1.5*rng.random(n)**3)
    P=np.array(T); n=70000; c=rng.integers(0,len(P),n); d=np.abs(rng.normal(size=n))*230+12; A=rng.random(n)*6.283; x,y=P[c,0]+d*np.cos(A),P[c,1]+d*np.sin(A)
    lm=np.zeros((M,M),np.uint8)
    for p in getattr(land,'geoms',[land]):
        if p.geom_type=='Polygon': X,Y=pix(*np.array(p.exterior.coords)[:,:2].T); cv2.fillPoly(lm,[np.c_[X,Y].astype(np.int32)],1)
    for q_ in range(3): put(x+rng.normal(size=n)*2.2*q_,y+rng.normal(size=n)*2.2*q_,(.12+.9*rng.random(n)**4)/(1+q_))
    for i in range(len(P)):                      # Landstrassen: lose Lichterketten
        dd=np.hypot(P[:,0]-P[i,0],P[:,1]-P[i,1])
        for j in np.argsort(dd)[1:4]:
            if dd[j]<900 and min(P[i,2],P[j,2])>8:
                m=int(dd[j]/3.2); t=np.sort(rng.random(m)); nn=np.array([-(P[j,1]-P[i,1]),P[j,0]-P[i,0]])/dd[j]; w=(np.sin(t*np.pi)*rng.normal()*.05+np.sin(t*2*np.pi)*rng.normal()*.03+np.sin(t*5*np.pi)*rng.normal()*.008)*dd[j]; put(P[i,0]+(P[j,0]-P[i,0])*t+nn[0]*w,P[i,1]+(P[j,1]-P[i,1])*t+nn[1]*w,.55*rng.random(m)**3)
    F*=lm; F=1-np.exp(-(cv2.GaussianBlur(F,(0,0),.75)*2.6+cv2.GaussianBlur(F,(0,0),3.2)*2.0)); q=lambda a:np.clip(a*255+.5,0,255).astype(np.uint8); g=lambda m,s:cv2.GaussianBlur(m,(0,0),s)
    np.dstack([q(F),g(riv,.8),g(bpl,1.),g(wl,1.)]).tofile(OUT+'/d_l.bin')
