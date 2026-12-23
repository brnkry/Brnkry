"""Natural trail from the valley to the summit (Dijkstra, steep steps cost a lot), 10 rank stations, glow map."""
import numpy as np, numba as nb, json, heapq
from scipy.ndimage import gaussian_filter, distance_transform_edt
from scipy.interpolate import splprep, splev
d=np.load('ter.npz'); H=d['H']; N=1024; SZ=40.; q=2; h=gaussian_filter(H,1.5)[::q,::q].astype('f8'); n=N//q; c=SZ/n
@nb.njit
def dij(h,c,s,g):
    n=h.shape[0]; D=np.full(n*n,1e18); P=np.full(n*n,-1); D[s]=0; pq=[(0.,s)]
    while pq:
        dd,i=heapq.heappop(pq)
        if dd>D[i]: continue
        if i==g: break
        y=i//n;x=i%n
        for a in range(-2,3):
            for b in range(-2,3):
                if a==0 and b==0: continue
                yy=y+a;xx=x+b
                if yy<1 or xx<1 or yy>=n-1 or xx>=n-1: continue
                L=c*(a*a+b*b)**.5; sl=abs(h[yy,xx]-h[y,x])/L
                back=max(0.,(n*.485-yy)/n)      # stay on the side the camera sees
                w=dd+L*(1+(sl/.62)**4+back*160)
                j=yy*n+xx
                if w<D[j]: D[j]=w;P[j]=i;heapq.heappush(pq,(w,j))
    return P
py,px=np.unravel_index(H.argmax(),H.shape); g=(py//q)*n+px//q; s=int(n*.80)*n+int(n*.56)
P=dij(h,c,s,g); r=[g]
while r[-1]!=s: r.append(P[r[-1]])
r=np.array(r[::-1]); X=(r%n)*q; Y=(r//n)*q
X=gaussian_filter(np.pad(X.astype('f8'),12,mode='edge'),2.2)[12:-12]; Y=gaussian_filter(np.pad(Y.astype('f8'),12,mode='edge'),2.2)[12:-12]
X[-1],Y[-1]=px,py
seg=np.r_[0,np.cumsum(np.hypot(np.diff(X),np.diff(Y)))]; M=1400; t=np.linspace(0,seg[-1],M); X=np.interp(t,seg,X); Y=np.interp(t,seg,Y)
from scipy.ndimage import map_coordinates
Z=map_coordinates(H,[Y,X],order=1)
Z=np.maximum(Z,gaussian_filter(Z,3)) 
wx=X/N*SZ-SZ/2; wz=Y/N*SZ-SZ/2
hs=np.array([.35,1.7,3.1,4.6,6.1,7.6,9.2,10.8,12.7,Z[-1]]); mono=np.maximum.accumulate(Z)
st=[int(np.argmax(mono>=v-1e-6)) for v in hs]; st[0]=60
print('len',seg[-1]*SZ/N,'stations',[(round(wx[i],1),round(Z[i],1),round(wz[i],1),round(i/M,2)) for i in st])
m=np.ones((N,N),bool); pr=np.zeros((N,N))
for a in range(M-1):
    for k in np.linspace(0,1,4):
        yy=int(round(Y[a]+(Y[a+1]-Y[a])*k));xx=int(round(X[a]+(X[a+1]-X[a])*k)); m[yy,xx]=0; pr[yy,xx]=a/M
dist,(iy,ix)=distance_transform_edt(m,return_indices=True)
glow=np.exp(-dist*SZ/N/.22)*.75+.25*np.exp(-dist*SZ/N/.8); prog=pr[iy,ix]
np.dstack([d['sh'],d['ao'],np.clip(d['fl'],0,1),np.ones_like(H)]).__mul__(255).clip(0,255).astype('u1').tofile('s.bin')
np.dstack([glow*255,prog*255,0*H,0*H+255]).clip(0,255).astype('u1').tofile('p.bin')
json.dump({'path':np.c_[wx,Z,wz].round(3).tolist(),'st':st},open('route.json','w'))
from PIL import Image
gy,gx=np.gradient(H,SZ/N); nn=1/np.sqrt(1+gx**2+gy**2); L=(-.93,.36)
v=np.clip(d['ao']*.35+.9*d['sh']*np.clip((-gx*L[0]-gy*L[1]+.62)*nn,0,1),0,1); im=np.dstack([v+glow,v+glow*.6,v]).clip(0,1)
for i in st: im[int(Y[i])-7:int(Y[i])+7,int(X[i])-7:int(X[i])+7]=(1,0,0)
Image.fromarray((im*255).astype('u1')).save('/tmp/claude-0/s/320202327351/scratchpad/route.jpg')
