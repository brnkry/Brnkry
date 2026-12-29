import sys; sys.path.insert(0,'/dev/shm/f'); import platz; platz.nimm(2800)
import sys,cv2,numpy as np
sys.path.insert(0,'/home/user/Brnkry/chronik/narben/kod/kapak'); import ddcolor as dd,onnxruntime as r
S='/tmp/claude-0/s/732440802147/scratchpad'; o=r.SessionOptions(); o.intra_op_num_threads=2; s=r.InferenceSession(S+'/ana/ddc/ddcolor.onnx',o,providers=['CPUExecutionProvider'])
for n in sys.argv[1:]:
    g=cv2.cvtColor(cv2.imread(f'/dev/shm/f/roh/{n}.jpg'),6); g=cv2.fastNlMeansDenoising(g,None,5,5,15); a=(dd.ab(s,g,512)*2+dd.ab(s,g[:,::-1],512)[:,::-1])/3; np.save(f'/dev/shm/f/ab/{n}.npy',a.astype('f4')); cv2.imwrite(f'/dev/shm/f/ab/{n}.jpg',(dd.farbe(g,a,1.)*255).astype('u1')); print(n,flush=True)
