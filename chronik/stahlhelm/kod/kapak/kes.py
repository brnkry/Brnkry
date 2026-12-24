import onnxruntime as ort, numpy as np, cv2, glob, sys
s=ort.InferenceSession('/tmp/claude-0/s/732440802147/scratchpad/thk/onx/isnet.onnx',providers=['CPUExecutionProvider']); i=s.get_inputs()[0]
for k in ('07','12','13','15'):
    im=cv2.imread(glob.glob(f'../renk/{k}_*')[0])
    if k=='07': im=im[:int(im.shape[0]*.80)]
    h,w=im.shape[:2]; a=(cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA)[...,::-1].astype('f4')/255-.5).transpose(2,0,1)[None]
    o=s.run(None,{i.name:a})[0].squeeze(); m=cv2.resize(o,(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1); cv2.imwrite(f'{k}.png',np.dstack([im,(m*255).astype('u1')]))
