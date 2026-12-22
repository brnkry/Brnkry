import onnxruntime as ort, numpy as np, cv2, sys
G,O,M=sys.argv[1:4]
s=ort.InferenceSession(M+'/isnet.onnx',providers=['CPUExecutionProvider']); i=s.get_inputs()[0]; print(i.name,i.shape,i.type)
src={'er':(G+'/renk/gefreiter_renk.jpg',(0,350,1752,1650)),'offz':(G+'/renkli/krammer_portre_litzen_renk.jpg',(140,440,1330,2130)),'nara':(G+'/renkli/nara_er_portre_litzen_renk.jpg',(1080,130,1960,1080))}
for k,(p,(x0,y0,x1,y1)) in src.items():
    im=cv2.imread(p)[y0:y1,x0:x1]; h,w=im.shape[:2]
    a=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/255; a=(a-.5).transpose(2,0,1)[None].astype(np.float16 if 'float16' in i.type else np.float32)
    o=s.run(None,{i.name:a})[0].squeeze().astype(np.float32); o=1/(1+np.exp(-o)) if o.min()<-.1 or o.max()>1.1 else o
    m=cv2.resize(o,(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1); cv2.imwrite(f'{O}/{k}.png',np.dstack([im,(m*255).astype(np.uint8)])); print(k,w,h)
