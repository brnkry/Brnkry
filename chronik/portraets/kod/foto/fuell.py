"""LaMa: Löcher im Foto füllen (Hintergrund hinter ausgeschnittenen Personen/Panzern, Rand erweitern)"""
import os,sys,cv2,numpy as np
_M=None
def _netz():
    global _M
    if _M is None: sys.path.insert(0,'/dev/shm/pt/lib26'); import torch; torch.set_num_threads(int(os.environ.get('NT','2'))); _M=(torch,torch.jit.load('/dev/shm/mod/lama.pt',map_location='cpu').eval())
    return _M
def fuelle(b,m,px=896):
    """b: BGR u8, m: bool/0..1 Loch -> BGR u8 (nur im Loch verändert, Übergang weich)"""
    T,M=_netz(); h,w=b.shape[:2]; m=(m>.5).astype('u1'); s=min(1.,px/max(h,w)); W,H=[max(8,round(v*s/8)*8) for v in(w,h)]; i=cv2.resize(b,(W,H),interpolation=3); k=(cv2.resize(m.astype('f4'),(W,H),interpolation=3)>.02).astype('f4')
    with T.no_grad(): o=M(T.from_numpy(i[...,::-1].astype('f4').transpose(2,0,1)[None].copy()/255),T.from_numpy(k[None,None]))[0].numpy().transpose(1,2,0)[...,::-1]
    o=cv2.resize(o,(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1)*255
    # Korn/Feinstruktur des Fotos ins Loch übernehmen
    g=b.astype('f4'); f=g-cv2.GaussianBlur(g,(0,0),1.6); a=~cv2.dilate(m,np.ones((9,9),'u1')).astype(bool); st=float(np.median(np.abs(f[a])))*1.48 if a.any() else 2.; r=cv2.GaussianBlur(np.random.default_rng(3).normal(0,1,(h,w)).astype('f4'),(0,0),.9); r/=r.std(); o=o+r[...,None]*min(st,6.)
    e=cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3),'u1')).astype('f4'),(0,0),max(1.,w/1200))[...,None]; e=np.maximum(e,m[...,None]); return (g*(1-e)+o*e).clip(0,255).astype('u1')
def rahmen(b,l,o,r,u,px=896,m=None,art='lama'):
    """Foto um Anteile nach links/oben/rechts/unten weiterführen; Helligkeit folgt dem Foto. art 'spiegel': nur gespiegelt und zunehmend weich"""
    h,w=b.shape[:2]; L,O,R,U=[int(x) for x in(l*w,o*h,r*w,u*h)]; e=max(2,int(.014*w)); y0,y1,x0,x1=e if O else 0,h-(e if U else 0),e if L else 0,w-(e if R else 0); q=cv2.copyMakeBorder(b[y0:y1,x0:x1],O+y0,U+h-y1,L+x0,R+w-x1,cv2.BORDER_REFLECT_101); k=np.ones(q.shape[:2],'u1'); k[O+y0:O+y1,L+x0:L+x1]=0
    d=cv2.distanceTransform(k,cv2.DIST_L2,3); s=max(L,O,R,U,1); K=cv2.GaussianBlur(k.astype('f4'),(0,0),w/900)[...,None]; K=np.maximum(K*(k[...,None]),0); q=q.astype('f4')
    if art=='spiegel':
        a=cv2.GaussianBlur(q,(0,0),w/260); c=cv2.GaussianBlur(q,(0,0),w/60); t=(d/s)[...,None]; g=q*(1-np.clip(t*5,0,1))+a*np.clip(t*5,0,1); g=g*(1-np.clip(t*1.6-.3,0,1))+c*np.clip(t*1.6-.3,0,1); return (q*(1-K)+g*K).clip(0,255).astype('u1'),(L,O)
    f=fuelle(q.astype('u1'),k,px).astype('f4'); kl=lambda v,s_:cv2.resize(cv2.GaussianBlur(cv2.resize(v,None,fx=.125,fy=.125,interpolation=3),(0,0),s_/8),(v.shape[1],v.shape[0]),interpolation=1); f=f+(kl(q,w/14)-kl(f,w/14))*np.clip(d/(w/60),0,1)[...,None]; return (q*(1-K)+f*K).clip(0,255).astype('u1'),(L,O)

def frei():
    global _M
    import gc,ctypes; _M=None; gc.collect(); ctypes.CDLL('libc.so.6').malloc_trim(0)
