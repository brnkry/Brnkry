"""Filmi gerçek zamanlamasıyla hazırlar: python3 film_echt.py MODELKLASOR NB GIR_ESKI GIR_YENI
Kaynak 30 k/s, asıl film 25 k/s (her 6 karede 1 tekrar: 3,9,15,...). Diğer tekrarlar = eksik kare -> optik akışla ara kare.
Her kare netleştirmeden ÖNCE komşularıyla hizalanıp birleştirilir: dişler/ten kareden kareye değişmez."""
import sys,os,cv2,numpy as np,onnxruntime as r,time
MD,NB,G1,G2=sys.argv[1:5]; os.makedirs(G2+'/e2',exist_ok=True); b=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
v=cv2.VideoCapture(NB+'/PAKET/film/F1_Skorzeny_nah1.mp4'); fr=[]
while 1:
    ok,x=v.read()
    if not ok: break
    fr.append(cv2.cvtColor(x,6))
U=[int(n) for n in open(G1+'/einzel.txt').read().split()]; slot=lambda n:n-(n+3)//6 if n>=3 else n     # 3,9,15.. tekrar
S={slot(n):n for n in U}; K=[k for k in range(slot(8),slot(8)+48)]; Y,X=np.mgrid[0:478,0:636].astype('f4')
fl=lambda a,c:b(cv2.DISOpticalFlow_create(2).calc(a,c,None),1.2); wp=lambda I,f,t=1.:cv2.remap(I,X+f[...,0]*t,Y+f[...,1]*t,2,borderMode=1)
ids=[]; src=[]; roh={}
for k in K:
    if k in S: roh[k]=fr[S[k]].astype('f4'); ids.append(S[k]); src.append((S[k],S[k],0.))
    else:
        p=max(j for j in S if j<k); q=min(j for j in S if j>k); t=(k-p)/(q-p); A,B=fr[S[p]],fr[S[q]]; f,g=fl(A,B),fl(B,A); roh[k]=wp(A.astype('f4'),g,t)*(1-t)+wp(B.astype('f4'),f,1-t)*t; ids.append(100+k); src.append((S[p],S[q],t))
open(G2+'/einzel.txt','w').write(' '.join(map(str,ids))); np.save(G2+'/quelle.npy',np.array(src)); print('kareler',ids,flush=True)
if 'nur' in sys.argv: sys.exit()
o_=r.SessionOptions(); o_.intra_op_num_threads=4; SS=[r.InferenceSession(f'{MD}/{n}.onnx',o_,providers=['CPUExecutionProvider']) for n in ('nomos8k_sc_x4','real_esrgan_x2')]
def lauf(s,g): h,w=g.shape; p=cv2.copyMakeBorder(g,0,-h%4,0,-w%4,cv2.BORDER_REFLECT_101); o=s.run(None,{s.get_inputs()[0].name:np.repeat((p.astype('f4')/255)[None,None],3,1)})[0][0].mean(0)*255; k=o.shape[0]//p.shape[0]; return o[:h*k,:w*k]
def netz(g,wh,k=.62): a,c=[cv2.resize(lauf(s,g),wh,interpolation=3 if i==0 else 4) for i,s in enumerate(SS)]; m=cv2.resize(g.astype('f4'),wh,interpolation=2); o=a*k+c*(1-k); return (o-b(o,25)+b(m,25)).clip(0,255)
for z,(k,n) in enumerate(zip(K,ids)):
    f=f'{G2}/e2/{n:02d}.png'
    if os.path.exists(f): continue
    t0=time.time(); R=roh[k]; Q=[R]; W=[np.full(R.shape,1.6,'f4')]
    for j in range(k-3,k+4):
        if j==k or j not in S or S[j]<7: continue
        x=fr[S[j]]; q=wp(x.astype('f4'),fl(R.clip(0,255).astype('u1'),x)); q=q-b(q,20)+b(R,20); Q.append(q); W.append(np.exp(-(b(np.abs(q-R),1.6)/7)**2)*np.exp(-.5*((j-k)/2.)**2))
    W=np.array(W); F=(np.array(Q)*W).sum(0)/W.sum(0); F=F+.6*(F-b(F,1.3)); cv2.imwrite(f,netz(F.clip(0,255)[48:334,90:599],(1920,1080)).astype('u1')); print(z,n,round(time.time()-t0,1),flush=True)
