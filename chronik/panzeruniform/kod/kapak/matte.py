import onnxruntime as rt,cv2,numpy as np,sys
s=rt.InferenceSession('/tmp/claude-0/s/732440802147/scratchpad/thk/onx/isnet.onnx',providers=['CPUExecutionProvider']); i=s.get_inputs()[0]
for a,b in zip(sys.argv[1::2],sys.argv[2::2]):
    im=cv2.imread(a); x=cv2.resize(im,(1024,1024))[...,::-1].astype('f4')/255-.5; m=s.run(None,{i.name:x.transpose(2,0,1)[None]})[0][0,0]; m=(m-m.min())/(m.max()-m.min()); cv2.imwrite(b,(cv2.resize(m,im.shape[1::-1],interpolation=3).clip(0,1)*255).astype('u1'))
