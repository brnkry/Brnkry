import cv2,numpy as np,onnxruntime as o,sys
D=sys.argv[1]; F=sys.argv[2]
S=lambda p:o.InferenceSession(p,providers=['CPUExecutionProvider'])
i=cv2.imread(F); g=cv2.cvtColor(i,6); 
# JPEG-Artefakte leicht glätten
g=cv2.fastNlMeansDenoising(g,None,4,5,15); x=cv2.cvtColor(g,8)
s=S(D+'/up/m/real_esrgan_x4.onnx'); a=s.get_inputs()[0]; print(a.shape,a.type)
def esr(im):
    p=16; h,w=im.shape[:2]; q=cv2.copyMakeBorder(im,p,p,p,p,cv2.BORDER_REFLECT); T=128 if not isinstance(a.shape[2],int) else a.shape[2]; st=T-2*p; out=np.zeros((h*4,w*4,3),'f4')
    for y in range(0,h,st):
        for z in range(0,w,st):
            t=q[y:y+T,z:z+T]; e=cv2.copyMakeBorder(t,0,T-t.shape[0],0,T-t.shape[1],cv2.BORDER_REFLECT_101) if t.shape[:2]!=(T,T) else t
            r=s.run(None,{a.name:(e[:,:,::-1].astype('f4')/255).transpose(2,0,1)[None]})[0][0].transpose(1,2,0)[:,:,::-1]
            r=r[p*4:-p*4,p*4:-p*4]; hh=min(st,h-y); ww=min(st,w-z); out[y*4:(y+hh)*4,z*4:(z+ww)*4]=r[:hh*4,:ww*4]
    return (out.clip(0,1)*255).astype('u1')
u=esr(x); cv2.imwrite('u4.png',u)
# Gesicht: 5 Punkte im Original gemessen, FFHQ-Ausrichtung 512
P=np.float32([[112,152],[160,149],[131,184],[122,206],[161,203]])*4
T=np.float32([[192.98138,239.94708],[318.90277,240.1936],[256.63416,314.01935],[201.26117,371.41043],[313.08905,371.15118]])
M,_=cv2.estimateAffinePartial2D(P,T,method=cv2.LMEDS); f=cv2.warpAffine(u,M,(512,512),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT)
k=S(D+'/up/m/gfpgan_1.4.onnx'); print([(q.name,q.shape) for q in k.get_inputs()])
d={k.get_inputs()[0].name:(f[:,:,::-1].astype('f4')/127.5-1).transpose(2,0,1)[None]}
r=((k.run(None,d)[0][0].transpose(1,2,0)[:,:,::-1].clip(-1,1)+1)*127.5).astype('u1'); cv2.imwrite('f0.png',f); cv2.imwrite('f1.png',r)
np.save('M.npy',M)
c=S(D+'/ana/ddc/ddcolor.onnx'); print([(q.name,q.shape) for q in c.get_inputs()],[(q.name,q.shape) for q in c.get_outputs()])
cv2.imwrite(D+'/nb/v.jpg',np.hstack([f,r,cv2.resize(u,(500,772))[100:612]]))
