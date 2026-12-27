# kapak karesi: 56. kare çevresindeki ham kareler hizalanıp birleştirilir (gerçek ayrıntı artar), sonra x4
import cv2,numpy as np,onnxruntime as r,sys
O='/tmp/claude-0/s/732440802147/scratchpad/nb'; v=cv2.VideoCapture(O+'/PAKET/film/F1_Skorzeny_nah1.mp4'); fr=[]
while 1:
    ok,x=v.read()
    if not ok: break
    fr.append(cv2.cvtColor(x,6))
U=[53,54,55,56,58,59,60]; up=lambda x:cv2.resize(x,None,fx=2,fy=2,interpolation=4); R=up(fr[56]); h,w=R.shape; Y,X=np.mgrid[0:h,0:w].astype('f4'); d=cv2.DISOpticalFlow_create(2); S=[]; G=[]
b=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
for n in U:
    x=up(fr[n]); f=b(d.calc(R,x,None),2) if n!=56 else np.zeros((h,w,2),'f4'); q=cv2.remap(x,X+f[...,0],Y+f[...,1],2,borderMode=1).astype('f4'); q=q-b(q,20)+b(R.astype('f4'),20); S.append(q); G.append(np.exp(-(b(q-R,2)/9)**2)+(n==56)*.5)
G=np.array(G); F=(np.array(S)*G).sum(0)/G.sum(0); F=F+.9*(F-b(F,1.6)); q=cv2.resize(F.clip(0,255),(636,478),interpolation=3)[48:334,90:599]
def sr(m,g):
    H,W=g.shape; p=cv2.copyMakeBorder(g.astype('f4'),0,-H%4,0,-W%4,cv2.BORDER_REFLECT_101)/255; s=r.InferenceSession(f'{O}/../ana/sr/{m}.onnx',providers=['CPUExecutionProvider']); o=s.run(None,{s.get_inputs()[0].name:np.repeat(p[None,None],3,1)})[0][0].mean(0)*255; k=o.shape[0]//p.shape[0]; return o[:H*k,:W*k]
A=cv2.resize(sr('nomos8k_sc_x4',q),(2560,1440),interpolation=4); B=cv2.resize(sr('real_esrgan_x2',q),(2560,1440),interpolation=4); C=.6*A+.4*B; C=C+.5*(C-b(C,2.2))+.25*(C-b(C,12)); cv2.imwrite(O+'/gir/kapak_e.png',C.clip(0,255)); cv2.imwrite(O+'/gir/o.jpg',np.vstack([cv2.resize(cv2.imread(O+'/gir/e2/56.png',0),(1600,900)),cv2.resize(C,(1600,900),interpolation=3).clip(0,255).astype('u1')]))
