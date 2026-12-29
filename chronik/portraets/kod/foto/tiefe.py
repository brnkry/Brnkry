"""Tiefe mit Depth Anything V2 ViT-L (feste 518er Eingabe): ganzes Foto + 2 bis 3 überlappende Quadrate, angepasst.
python3 tiefe.py datei aus.npy [datei aus.npy ...]"""
import sys,cv2,numpy as np,onnxruntime as r,time,os
o=r.SessionOptions(); o.intra_op_num_threads=int(os.environ.get('NT','2')); o.enable_cpu_mem_arena=False; s=None
def lade():
    global s
    if s is None: import ovnetz; s=ovnetz.Netz('/dev/shm/mod2/dal.onnx',int(os.environ.get('NT','2')))
def frei():
    global s
    import gc,ctypes; s=None; gc.collect(); ctypes.CDLL('libc.so.6').malloc_trim(0)
def netz(b): x=cv2.resize(cv2.cvtColor(b,4),(518,518),interpolation=3)/255.; x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('f4'); lade(); return s.run(None,{'l_x_':x})[0].squeeze().astype('f4')
def tiefe(b,teile=True):
    h,w=b.shape[:2]; z=1036/max(h,w); W,H=round(w*z),round(h*z); b=cv2.resize(b,(W,H),interpolation=3 if z<1 else 2); d=cv2.resize(netz(b),(W,H),interpolation=2)
    if teile and max(W,H)>1.15*min(W,H):
        k=min(W,H); L=max(W,H); n=2 if L<1.7*k else 3; su=np.zeros((H,W),'f4'); ge=su.copy()
        for i in range(n):
            a=round(i*(L-k)/(n-1)); q=(slice(0,k),slice(a,a+k)) if W>H else (slice(a,a+k),slice(0,k)); e=cv2.resize(netz(b[q]),(k,k),interpolation=2); r0=cv2.GaussianBlur(d[q],(0,0),3).ravel()[::17]; e0=cv2.GaussianBlur(e,(0,0),3).ravel()[::17]; A=np.stack([e0,np.ones_like(e0)],1); c=np.linalg.lstsq(A,r0,rcond=None)[0]
            f=np.hanning(k+2)[1:-1]**.7; g=(np.tile(f,(k,1)) if W>H else np.tile(f[:,None],(1,k))).astype('f4')+.02; su[q]+=(e*c[0]+c[1])*g; ge[q]+=g
        d=.35*d+.65*su/ge
    return ((d-d.min())/(d.max()-d.min())).astype('f4')
if __name__=='__main__':
    for a in range(1,len(sys.argv)-1,2): t=time.time(); d=tiefe(cv2.imread(sys.argv[a])); np.save(sys.argv[a+1],d); print(sys.argv[a],d.shape,round(time.time()-t,1),'s',flush=True)
