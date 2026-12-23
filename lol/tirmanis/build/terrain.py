"""Mountain heightfield: warped ridged noise + a tall central peak, then droplet hydraulic erosion.
Writes h.bin (float32 N*N, world height), and s.bin (uint8 RGBA: sun shadow, ambient occlusion, flow, -)"""
import numpy as np, numba as nb, sys, math
from scipy.ndimage import gaussian_filter, zoom, map_coordinates
N=1024; SZ=40.0; rng=np.random.default_rng(27)
def vnoise(n,f,seed):
    r=np.random.default_rng(seed); g=r.random((f+4,f+4))*2-1
    c=np.linspace(1,f+1,n,endpoint=False); y,x=np.meshgrid(c,c,indexing='ij')
    return map_coordinates(g,[y,x],order=3,mode='nearest')
def fbm(f,o,seed,ridge=False,gain=.5):
    s=0;a=1;t=0;w=1
    for i in range(o):
        n=vnoise(N,min(f*2**i,N//2),seed+i)
        if ridge: n=(1-np.abs(n)*1.6); n=np.clip(n,0,1)**2*w; w=np.clip(n*1.6,0,1)
        s=s+n*a;t+=a;a*=gain
    return s/t
y,x=np.mgrid[0:N,0:N]/N*2-1
wx=fbm(3,5,10)*.16; wy=fbm(3,5,40)*.16
X=x+wx; Y=y+wy
r=np.hypot(X*1.12,Y)
peak=np.clip(1-r/.62,0,1)**1.75                       # sharp main summit
ang=np.arctan2(Y,X)
but=np.clip(1-r/.8,0,1)*(.5+.5*np.cos(ang*5+1.1+3*r))**2*.28   # buttress ridges
side=.36*np.exp(-(((x+.52)/.17)**2+((y+.30)/.2)**2))+.30*np.exp(-(((x-.56)/.16)**2+((y+.22)/.22)**2))+.24*np.exp(-(((x-.2)/.2)**2+((y+.66)/.14)**2))
f=fbm(6,8,130); f2=fbm(24,6,170)
# uplift map: where the ground rises; the river network then carves ridges and valleys into it
U=peak**.8*1.0+but*.9+side*.75+.05*np.clip(1.15-np.hypot(x,y),0,1)
rim=np.clip((np.hypot(x,y)-.66)/.3,0,1); U+=rim*.20*(1+f*1.5)*(1-np.clip((y-.2)/.3,0,1))
U*=1+f*.55+f2*.25; U=np.clip(U,.004,None)
front=np.clip((y-.42)/.22,0,1); U*=1-front*.93
@nb.njit(cache=True)
def stream(h,U,K,it,dt,talus,sz):
    N=h.shape[0]; n=N*N; H=h.ravel().copy(); Uf=U.ravel(); Kf=K.ravel(); T=talus.ravel(); c=sz/N
    rec=np.empty(n,np.int64); dist=np.empty(n); A=np.empty(n)
    for k in range(it):
        for i in range(n):
            y=i//N;x=i%N; rec[i]=i; dist[i]=c; best=0.
            if y==0 or x==0 or y==N-1 or x==N-1: continue
            for q in (-1,0,1):
                for p in (-1,0,1):
                    if q==0 and p==0: continue
                    j=(y+q)*N+x+p; d=c*(1.41421 if q*p!=0 else 1.)
                    g=(H[i]-H[j])/d*(1+.06*np.random.random())
                    if g>best: best=g;rec[i]=j;dist[i]=d
        o=np.argsort(H); A[:]=c*c
        for t in range(n-1,-1,-1):
            i=o[t]
            if rec[i]!=i: A[rec[i]]+=A[i]
        for t in range(n):
            i=o[t];r=rec[i]
            if r==i:
                y=i//N;x=i%N
                if not(y==0 or x==0 or y==N-1 or x==N-1): H[i]+=dt*Uf[i]
                continue
            F=dt*Kf[i]*A[i]**.45/dist[i]
            H[i]=(H[i]+dt*Uf[i]+F*H[r])/(1+F)
            m=H[r]+T[i]*dist[i]
            if H[i]>m: H[i]=m
    return H.reshape(N,N),A.copy().reshape(N,N)
def up(a,n): return zoom(a,n/a.shape[0],order=1)[:n,:n]
tal=1.75+f*.5+f2*.35+peak*1.1
h=np.random.default_rng(1).random((256,256))*.02
for n,it in ((256,260),(512,90),(1024,34)):       # coarse to fine
    if h.shape[0]!=n: h=up(h,n)+np.random.default_rng(n).random((n,n))*.004
    k=N//n; h,A=stream(h,U[::k,::k].copy(),(1+f[::k,::k]*.4)*.9,it,.16,tal[::k,::k].copy(),SZ)
H=h/h.max()*15.5
H+= (fbm(48,4,300,True)*.16+f2*.05)*np.clip(H/4,.15,1)     # rock detail
H=gaussian_filter(H,.55); fl=A
@nb.njit(parallel=True,cache=True)
def light(H,sz,lx,ly,lz):
    N=H.shape[0]; c=sz/N; sh=np.ones_like(H); ao=np.zeros_like(H)
    for i in nb.prange(N):
        for j in range(N):
            z=H[i,j]+.03; m=1.
            for s in range(1,260):
                d=s*1.6; x=j+lx*d; y=i+ly*d
                if x<0 or y<0 or x>=N-1 or y>=N-1: break
                g=z+lz*d*c-H[int(y),int(x)]
                m=min(m,.5+g/(d*c)*9)
                if m<0: break
            sh[i,j]=max(0.,min(1.,m))
            o=0.
            for a in range(12):
                ca=math.cos(a*.5236);sa=math.sin(a*.5236);t=0.
                for s in (2,4,8,14,24,40,64):
                    x=int(j+ca*s);y=int(i+sa*s)
                    if 0<=x<N and 0<=y<N: t=max(t,(H[y,x]-H[i,j])/(s*c))
                o+=1-t/math.sqrt(1+t*t)
            ao[i,j]=o/12
    return sh,ao
L=np.array([-.93,.36,.62]); L[:2]/=np.hypot(*L[:2])     # x, z(row), up : low light from back left
sh,ao=light(H,SZ,L[0],L[1],.62)
fl=np.log(fl/fl.min()); fl=gaussian_filter(fl,.8); fl/=np.percentile(fl,99.8)
H.astype('<f4').tofile('h.bin')
np.dstack([sh,ao,np.clip(fl,0,1),np.ones_like(sh)]).__mul__(255).astype('u1').tofile('s.bin')
print('height',H.min(),H.max(),'peak at',np.unravel_index(H.argmax(),H.shape))
np.savez_compressed('ter.npz',H=H.astype('f4'),sh=sh.astype('f4'),ao=ao.astype('f4'),fl=fl.astype('f4'))
from PIL import Image
gy,gx=np.gradient(H,SZ/N); n=1/np.sqrt(1+gx**2+gy**2)
v=np.clip(n*(.25*ao+.85*sh*np.clip((-gx*L[0]-gy*L[1]+.5)*n,0,1)),0,1)
Image.fromarray((np.clip(np.hstack([v,H/H.max()]),0,1)*255).astype('u1')).resize((1600,800)).save(sys.argv[1])
