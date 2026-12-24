"""Globus-Texturen 8192x4096: Farbe, Wolken (VIIRS), Relief, Stadtlichter. python3 bake_globus.py SCRATCH"""
import sys, json, math, numpy as np, cv2
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
from scipy.ndimage import gaussian_filter
S=sys.argv[1]; DL=S+'/sin/dl'; OUT=S+'/sin/data'; W,H=8192,4096
E=cv2.resize(cv2.imread(S+'/wk/earth_l4.jpg')[...,::-1],(W,H),interpolation=cv2.INTER_AREA)
V=np.zeros((5120,10240,3),np.uint8)
for x in range(20):
    for y in range(10): V[y*512:y*512+512,x*512:x*512+512]=np.asarray(Image.open(f'{DL}/cl/{x}_{y}.jpg').convert('RGB'))
V=cv2.resize(V,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255; e=E.astype(np.float32)/255
mn=V.min(2); sat=V.max(2)-mn; base=e.min(2)
c=np.clip((mn-.24-base*.75)/.70,0,1)*np.clip(1.25-sat*3.2,0,1); c=c**1.35
gl=np.clip(1-np.abs(np.linspace(90,-90,H))/90*1.0,0,1)
D=np.zeros((4096,4096),np.float32)
for x in range(16):
    for y in range(16):
        a=np.asarray(Image.open(f'{DL}/d4/{x}_{y}.png').convert('RGB'),np.float32); D[y*256:y*256+256,x*256:x*256+256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
la=np.clip(np.linspace(90,-90,H),-85,85)[:,None].repeat(W,1); lo=np.linspace(0,1,W,endpoint=False)[None].repeat(H,0)
h=cv2.remap(D,(lo*4096).astype(np.float32),((1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*4096).astype(np.float32),cv2.INTER_LINEAR); h=np.maximum(h,0)
gy,gx=np.gradient(gaussian_filter(h,.8)); k=1/900.
L=np.zeros((H,W),np.float32); rng=np.random.default_rng(4)
big={'United States of America':.6,'United Kingdom':1,'France':.9,'Germany':1,'Japan':.7,'Italy':.8}
for f in json.load(open(DL+'/ne_10m_populated_places.geojson'))['features']:
    a,b=f['geometry']['coordinates'][:2]; p=(f['properties'].get('POP_MAX') or 0)/1000; eu=-11<a<32 and 36<b<62; p*=.6 if eu else big.get(f['properties'].get('ADM0NAME'),.10)
    if p<3: continue
    for _ in range(int(1+min(p,4000)**.72*.8)):
        r=abs(rng.normal())*(.3+math.sqrt(p)*.075); t=rng.random()*6.283; x=int(((a+180)/360*W+r*math.cos(t)/max(.3,math.cos(math.radians(b))))%W); y=int((90-b)/180*H+r*math.sin(t))
        if 0<=y<H: L[y,x]+=.10+.7*rng.random()**2
L=1-np.exp(-(gaussian_filter(L,.5)*1.5+gaussian_filter(L,1.4)*.5))
# Europa fein: 0.0054 Grad je Pixel, einzelne Lichter
F=np.zeros((H,W),np.float32); lo0,la0,sx,sy=-12.,62.,44./W,26./H; T=[]
for f in json.load(open(DL+'/ne_10m_populated_places.geojson'))['features']:
    a,b=f['geometry']['coordinates'][:2]; p=(f['properties'].get('POP_MAX') or 3000)/1000*.6
    if lo0<a<32 and 36<b<la0: T.append(((a-lo0)/sx,(la0-b)/sy,p,1/math.cos(math.radians(b))))
land=cv2.resize(np.uint8(h>0)*255,(W,H)); 
def put(x,y,v):
    i,j=y.astype(int),x.astype(int); m=(i>=0)&(i<H)&(j>=0)&(j<W); np.add.at(F,(i[m],j[m]),v[m])
for x,y,p,k in T:
    n=int(14+min(p,5000)**.9*3.2); r=2.2+math.sqrt(p)*.62; arm=rng.random(6)*6.283; A=np.where(rng.random(n)<.42,arm[rng.integers(0,6,n)]+rng.normal(size=n)*.07,rng.random(n)*6.283); q0=np.abs(rng.normal(size=n))*r*np.where(rng.random(n)<.42,1.7,.7)
    put(x+q0*np.cos(A)*k,y+q0*np.sin(A),.1+.9*rng.random(n)**3)
P=np.array([(x,y,p) for x,y,p,k in T]); ci=rng.integers(0,len(T),90000); d=np.abs(rng.normal(size=90000))*110+4; a=rng.random(90000)*6.283; vx,vy=P[ci,0]+d*np.cos(a)*1.5,P[ci,1]+d*np.sin(a)
ii=np.clip(((90-(la0-vy*sy))/180*H).astype(int),0,H-1); jj=np.clip(((lo0+vx*sx+180)/360*W).astype(int),0,W-1); m=h[ii,jj]>0; put(vx[m],vy[m],.05+.5*rng.random(m.sum())**4)
F=1-np.exp(-(gaussian_filter(F,.55)*1.5+gaussian_filter(F,2.4)*.8)); np.clip(F*255+.5,0,255).astype(np.uint8).tofile(OUT+'/gl.bin')
q=lambda a:np.clip(a*255+.5,0,255).astype(np.uint8)
np.dstack([E,q(L)]).tofile(OUT+'/ge.bin'); np.dstack([q(c),q(np.clip(gx*k*8,-1,1)*.5+.5),q(np.clip(gy*k*8,-1,1)*.5+.5),q(h>0)]).tofile(OUT+'/gc.bin')
Image.fromarray(np.vstack([cv2.resize(np.dstack([q(c)]*3),(2048,1024)),cv2.resize(np.dstack([q(L)]*3),(2048,1024),interpolation=cv2.INTER_AREA)])).save(S+'/sin/kontrolle_g.jpg')
