"""DDColor (facefusion ddcolor.onnx) ile renklendirme: python3 ddcolor.py MODEL CIKTI.npz BOYUT resim1 resim2 ...  -> her resim için Lab ab kanalları"""
import sys,cv2,numpy as np,onnxruntime as r
def netz(p): o=r.SessionOptions(); o.intra_op_num_threads=4; return r.InferenceSession(p,o,providers=['CPUExecutionProvider'])
def ab(s,g,n=512):   # g: gri u8/f4 0..255 -> ab (h,w,2)
    x=cv2.resize(g.astype('f4')/255,(n,n),interpolation=3 if g.shape[0]>n else 2); L=cv2.cvtColor(np.dstack([x]*3),cv2.COLOR_BGR2Lab)[...,0]
    q=cv2.cvtColor(np.dstack([L,L*0,L*0]),cv2.COLOR_Lab2RGB); o=s.run(None,{'input':q.transpose(2,0,1)[None].astype('f4')})[0][0].transpose(1,2,0); return cv2.resize(o,g.shape[::-1],interpolation=1)
def farbe(g,a,k=1.): L=cv2.cvtColor(np.dstack([g.astype('f4')/255]*3),cv2.COLOR_BGR2Lab)[...,:1]; return cv2.cvtColor(np.dstack([L,a.astype('f4')*k]),cv2.COLOR_Lab2BGR).clip(0,1)
