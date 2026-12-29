"""Nesneleri nokta/kutu ile kes: SAM ViT-B (iki geçiş: tüm foto + yakın kırpım) + kenar yumuşatma"""
import os,sys,cv2,numpy as np,onnxruntime as r
T=int(os.environ.get('NT','2')); o=r.SessionOptions(); o.intra_op_num_threads=T; o.enable_cpu_mem_arena=False; o.enable_mem_pattern=False; _E=_D=None
def _netze():
    global _E,_D
    if _E is None: _E=r.InferenceSession('/dev/shm/mod/sam_enc.onnx',o,providers=['CPUExecutionProvider']); _D=r.InferenceSession('/dev/shm/mod/sam_dec.onnx',o,providers=['CPUExecutionProvider'])
def frei():
    global _E,_D
    import gc,ctypes; _E=_D=None; gc.collect(); ctypes.CDLL('libc.so.6').malloc_trim(0)
def enc(rgb):
    _netze(); h,w=rgb.shape[:2]; s=1024/max(h,w); a=cv2.resize(rgb,(round(w*s),round(h*s)),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC); q=np.empty((1024,1024,3),'f4'); q[:]=(123.7,116.3,103.5); q[:a.shape[0],:a.shape[1]]=a; return _E.run(None,{'input_image':q})[0],a.shape[:2]
def dec(e,sz,P,L,m=None):
    P=np.float32(P).reshape(-1,2)*[sz[1],sz[0]]; P=np.vstack([P,[[0,0]]]) if 2 not in L else P; L=list(L)+([-1] if 2 not in L else []); f={'image_embeddings':e,'point_coords':P[None].astype('f4'),'point_labels':np.float32(L)[None],'mask_input':np.zeros((1,1,256,256),'f4') if m is None else m.astype('f4'),'has_mask_input':np.float32([0 if m is None else 1]),'orig_im_size':np.float32([64,64])}
    a,b,c=_D.run(None,f); return cv2.resize(c[0,0],(1024,1024),interpolation=cv2.INTER_CUBIC)[:sz[0],:sz[1]],float(b[0,0]),c
def gf(I,p,rad,eps):
    I=I.astype('f4'); k=(2*rad+1,)*2; B=lambda x:cv2.blur(x,k); mI,mp=B(I),B(p); a=(B(I*p)-mI*mp)/(B(I*I)-mI*mI+eps); b=mp-a*mI; return B(a)*I+B(b)
def maske(rgb,P,L,E=None,nah=True,rund=2):
    """P: Punkte 0..1 (x,y), L: 1 dazu, 0 weg, 2/3 Kutzecken -> weiche Maske f4 in Fotogröße"""
    h,w=rgb.shape[:2]; e,sz=E or enc(rgb); m,q,l=dec(e,sz,P,L)
    for _ in range(rund): m,q,l=dec(e,sz,P,L,l)
    if nah:
        b=np.argwhere(m>0)
        if len(b):
            (y0,x0),(y1,x1)=b.min(0)/sz,b.max(0)/sz; g=max(.02,.10*max(x1-x0,y1-y0)); x0,y0,x1,y1=max(0,x0-g),max(0,y0-g),min(1,x1+g),min(1,y1+g)
            if (x1-x0)*(y1-y0)<.72:
                X0,X1,Y0,Y1=int(x0*w),int(x1*w),int(y0*h),int(y1*h); k=rgb[Y0:Y1,X0:X1]; e2,s2=enc(k); full=cv2.resize(m,(w,h),interpolation=1)[Y0:Y1,X0:X1]; s=256/max(k.shape[:2]); a=np.full((256,256),-8.,'f4'); t=cv2.resize(full,(max(1,round(k.shape[1]*s)),max(1,round(k.shape[0]*s))),interpolation=cv2.INTER_AREA); a[:t.shape[0],:t.shape[1]]=np.clip(t,-12,12); Q=[((x*w-X0)/(X1-X0),(y*h-Y0)/(Y1-Y0)) for x,y in P]; Q=[(min(1,max(0,a)),min(1,max(0,b))) if c>1 else (a,b) for (a,b),c in zip(Q,L)]; J=[i for i,(x,y) in enumerate(Q) if 0<=x<=1 and 0<=y<=1]
                m2,q2,l2=dec(e2,s2,[Q[i] for i in J],[L[i] for i in J],a[None,None]); m2,q2,l2=dec(e2,s2,[Q[i] for i in J],[L[i] for i in J],l2); f=np.full((h,w),-10.,'f4'); f[Y0:Y1,X0:X1]=cv2.resize(m2,(X1-X0,Y1-Y0),interpolation=1); return 1/(1+np.exp(-np.clip(f*1.5,-20,20))),q2
    return 1/(1+np.exp(-np.clip(cv2.resize(m,(w,h),interpolation=1)*1.5,-20,20))),q
if __name__=='__main__':
    import time; i=cv2.imread(sys.argv[1])[...,::-1]; t=time.time(); E=enc(i); print('enc',time.time()-t); m,q=maske(i,[(.38,.25),(.35,.55),(.6,.6),(.2,.1),(.3,.75)],[1]*5,E); print(q,m.mean(),time.time()-t); v=i[...,::-1]*(.25+.75*m[...,None]); cv2.imwrite('/dev/shm/an/sam.jpg',v)
