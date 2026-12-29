"""Foto säubern und vergrößern: python3 gross.py name faktor(2|4) modell rausch  -> gross/name.png"""
import sys,cv2,numpy as np,onnxruntime as r,time
S='/tmp/claude-0/s/732440802147/scratchpad'; n,f,m,h=sys.argv[1],int(sys.argv[2]),sys.argv[3],float(sys.argv[4]); aus=sys.argv[5] if len(sys.argv)>5 else n
P={'x2':S+'/ana/sr/real_esrgan_x2.onnx','x4':S+'/up/m/real_esrgan_x4.onnx','n4':S+'/ana/sr/nomos8k_sc_x4.onnx'}[m]
o=r.SessionOptions(); o.intra_op_num_threads=int(sys.argv[6]) if len(sys.argv)>6 else 4; s=r.InferenceSession(P,o,providers=['CPUExecutionProvider']); I=s.get_inputs()[0]; print(I.shape,I.type)
i=cv2.imread(f'/dev/shm/f/roh/{n}.jpg'); g=cv2.cvtColor(i,6)
if h>0: g=cv2.fastNlMeansDenoising(g,None,h,5,17)
i=cv2.cvtColor(g,8); F=2 if m=='x2' else 4; T=I.shape[2] if isinstance(I.shape[2],int) else 256; p=16; st=T-2*p; H,W=g.shape; q=cv2.copyMakeBorder(i,p,p+T,p,p+T,cv2.BORDER_REPLICATE); O=np.zeros((H*F,W*F),'f4'); t=time.time()
for y in range(0,H,st):
    for x in range(0,W,st):
        a=s.run(None,{I.name:(q[y:y+T,x:x+T,::-1].astype('f4')/255).transpose(2,0,1)[None].astype('f2' if '16' in I.type else 'f4')})[0][0].mean(0)[p*F:-p*F,p*F:-p*F]; b=O[y*F:(y+st)*F,x*F:(x+st)*F]; b[:]=a[:b.shape[0],:b.shape[1]]
O=(O.clip(0,1)*255).astype('u1')
if f!=F: O=cv2.resize(O,(W*f,H*f),interpolation=cv2.INTER_AREA)
cv2.imwrite(f'/dev/shm/f/gross/{aus}.png',O); print(n,m,O.shape,round(time.time()-t,1),'s')
