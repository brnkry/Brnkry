"""Tiefenkarten (Depth Anything) für fertige Farbfotos: python3 -I tiefe.py MODELLE CF name..."""
import sys,cv2,numpy as np,onnxruntime as r
M,A=sys.argv[1:3]; o=r.SessionOptions(); o.intra_op_num_threads=2; s=r.InferenceSession(M+'/ana/onx/da.onnx',o,providers=['CPUExecutionProvider'])
for n in sys.argv[3:]:
    f=cv2.imread(f'{A}/d3/{n}.png'); h,w=f.shape[:2]; z=(800*800/(h*w))**.5; W,H=[max(14,round(v*z/14)*14) for v in(w,h)]
    x=cv2.resize(cv2.cvtColor(f,4),(W,H),interpolation=3)/255.; x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('f4'); d=s.run(None,{s.get_inputs()[0].name:x})[0].squeeze(); d=(d-d.min())/(d.max()-d.min()); np.save(f'{A}/d3/{n}_d.npy',cv2.resize(d,(w,h),interpolation=2).astype('f4')); print(n,flush=True)
