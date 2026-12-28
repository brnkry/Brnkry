import sys,cv2,numpy as np,onnxruntime as r,os,time
A='/tmp/claude-0/s/732440802147/scratchpad/'; o=r.SessionOptions(); o.intra_op_num_threads=1; s=r.InferenceSession(A+'ana/sr/real_esrgan_x2.onnx',o,providers=['CPUExecutionProvider']); nm=s.get_inputs()[0].name
for n in sys.argv[1:]:
    t=time.time(); g=cv2.fastNlMeansDenoising(cv2.imread(f'{A}cf/w/{n}.jpg',0),None,5,5,15); h,w=g.shape
    if h*w<1.2e6:
        T,p=224,16; st=T-2*p; q=cv2.copyMakeBorder(cv2.cvtColor(g,8),p,p+T,p,p+T,cv2.BORDER_REFLECT_101); O=np.zeros((h*2,w*2),'u1')
        for y in range(0,h,st):
            for x in range(0,w,st):
                a=s.run(None,{nm:(q[y:y+T,x:x+T,::-1].astype('f4')/255).transpose(2,0,1)[None]})[0][0].mean(0)[p*2:-p*2,p*2:-p*2]; b=O[y*2:(y+st)*2,x*2:(x+st)*2]; b[:]=(a.clip(0,1)*255)[:b.shape[0],:b.shape[1]]
    else: O=cv2.fastNlMeansDenoising(g,None,6,5,15)
    cv2.imwrite(f'{A}cf/gr/{n}.png',O); print(n,O.shape,round(time.time()-t),flush=True)
