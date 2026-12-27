"""python3 tiefe.py da.onnx CIKTI : film karelerinin derinliği (3D kamera için) -> tiefe.npy (yarım çözünürlük)"""
import sys,cv2,numpy as np,onnxruntime as r
O=sys.argv[2]; s=r.InferenceSession(sys.argv[1],providers=['CPUExecutionProvider']); n=s.get_inputs()[0].name; U=[int(x) for x in open(O+'/einzel.txt').read().split() if int(x)>=8]; R=[]
def d(g): x=cv2.resize(g,(602,336),interpolation=3)[...,None].repeat(3,2)/255.; x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('f4'); o=s.run(None,{n:x})[0].squeeze(); a,b=np.percentile(o,(1,99)); return cv2.resize(np.clip((o-a)/(b-a),0,1).astype('f4'),(960,540),interpolation=2)
for u in U: R.append(d(cv2.imread(f'{O}/e2/{u:02d}.png',0)))
R=np.array(R); q=R.copy()
for i in range(len(R)): q[i]=R[max(0,i-1):i+2].mean(0)
np.save(O+'/tiefe.npy',q.astype('f2')); cv2.imwrite(O+'/tiefe.jpg',np.hstack([q[0],q[28],q[54]])*255)
