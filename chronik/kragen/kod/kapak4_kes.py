import onnxruntime as ort, numpy as np, cv2, sys
im=cv2.imread(sys.argv[1]); h,w=im.shape[:2]; im=im[:int(h*.72)]; h=im.shape[0]
s=ort.InferenceSession(sys.argv[3],providers=['CPUExecutionProvider'])
a=(cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/255-.5).transpose(2,0,1)[None]
o=s.run(None,{s.get_inputs()[0].name:a})[0].squeeze(); m=cv2.resize(o,(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1); cv2.imwrite(sys.argv[2],np.dstack([im,(m*255).astype(np.uint8)])); print(im.shape)
z=w/1125; c=im[int(930*z):int(1180*z),int(370*z):int(750*z)]; c=cv2.resize(c,None,fx=4/z,fy=4/z,interpolation=cv2.INTER_CUBIC)
for i in range(0,380,20): cv2.line(c,(i*4,0),(i*4,1000),(0,255,255),1); cv2.putText(c,str(370+i),(i*4,14),0,.45,(255,255,255),1)
for i in range(0,250,20): cv2.line(c,(0,i*4),(1520,i*4),(0,255,255),1); cv2.putText(c,str(930+i),(0,i*4+12),0,.45,(255,255,255),1)
cv2.imwrite(sys.argv[4],c)
