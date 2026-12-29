"""Gesichter behutsam schärfen (GFPGAN, 45 % beigemischt) und Hautton: python3 -I gesicht.py MODELLE CF"""
import sys,cv2,numpy as np,onnxruntime as o
M,A=sys.argv[1:3]; k=o.InferenceSession(M+'/up/m/gfpgan_1.4.onnx',providers=['CPUExecutionProvider'])
T=np.float32([[192.98138,239.94708],[318.90277,240.1936],[256.63416,314.01935],[201.26117,371.41043],[313.08905,371.15118]])
G={'c_eichenlaub':([[404,522],[586,490],[534,608],[478,710],[586,698]],.45,(8,14)),
   'turm':([[968,422],[1062,413],[1020,478],[985,540],[1060,530]],.40,(9,15))}
for n,(P,mi,haut) in G.items():
    i=cv2.imread(f'{A}/d3/{n}.png').astype('f4'); h,w=i.shape[:2]; m,_=cv2.estimateAffinePartial2D(np.float32(P),T,method=cv2.LMEDS); f=cv2.warpAffine(i,m,(512,512),flags=3,borderMode=2)
    r=(k.run(None,{k.get_inputs()[0].name:(f[:,:,::-1]/127.5-1).transpose(2,0,1)[None].astype('f4')})[0][0].transpose(1,2,0)[:,:,::-1].clip(-1,1)+1)*127.5
    ma=np.zeros((512,512),'f4'); cv2.ellipse(ma,(256,300),(165,215),0,0,360,1,-1); ma=cv2.GaussianBlur(ma,(0,0),22); q=cv2.invertAffineTransform(m); R=cv2.warpAffine(r.astype('f4'),q,(w,h)); X=cv2.warpAffine(ma,q,(w,h))[...,None]*mi; i=i*(1-X)+R*X
    form=1.
    if n=='c_eichenlaub': form=np.zeros((h,w),'f4'); cv2.fillPoly(form,[np.int32([(170,480),(215,300),(330,190),(560,180),(665,330),(675,440),(655,600),(640,720),(590,800),(530,835),(440,820),(370,780),(290,690),(260,660),(200,655)])],1); form=cv2.GaussianBlur(form,(0,0),7)
    if haut: L=cv2.cvtColor((i/255).astype('f4'),cv2.COLOR_BGR2Lab); s=(np.clip(X[...,0]/mi*1.3,0,1))*np.clip((L[...,0]-16)/14,0,1)*.92*form; L[...,1]+=(haut[0]-L[...,1])*s; L[...,2]+=(haut[1]-L[...,2])*s; i=cv2.cvtColor(L,cv2.COLOR_Lab2BGR)*255
    cv2.imwrite(f'{A}/d3/{n}.png',i.clip(0,255)); np.save(f'{A}/{n}_f.npy',np.hstack([f,r]).clip(0,255).astype('u1'))
