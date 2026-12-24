import cv2,numpy as np,onnxruntime as o,sys
s=o.InferenceSession('/tmp/claude-0/s/732440802147/scratchpad/ana/onx/da.onnx',providers=['CPUExecutionProvider']);n=s.get_inputs()[0].name
def depth(im):
    h,w=im.shape[:2];k=518/min(h,w);W,H=[max(14,int(round(x*k/14))*14) for x in(w,h)]
    x=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA)[...,::-1]/255.;x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('f4')
    d=s.run(None,{n:x})[0].squeeze();d=(d-np.percentile(d,1))/(np.percentile(d,99)-np.percentile(d,1));return cv2.resize(np.clip(d,0,1).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC)
for f in sys.argv[1:]:
    im=cv2.imread(f);d=depth(im);cv2.imwrite(f.rsplit('.',1)[0]+'_d.png',(np.clip(d,0,1)*255).astype('u1'));print(f)
