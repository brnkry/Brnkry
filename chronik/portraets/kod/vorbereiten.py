import sys,cv2,numpy as np,onnxruntime as r
sys.path.insert(0,'/home/user/Brnkry/chronik/narben/kod/kapak'); import ddcolor as dd
D=sys.argv[1]; n=sys.argv[2]; o=r.SessionOptions(); o.intra_op_num_threads=2; S=lambda p:r.InferenceSession(p,o,providers=['CPUExecutionProvider'])
i=cv2.imread(f'roh/{n}.jpg'); g=cv2.cvtColor(i,6)
def esr(im,m='real_esrgan_x2',f=2):
    s=S(D+'/ana/sr/'+m+'.onnx'); nm=s.get_inputs()[0].name; T,p=224,16; st=T-2*p; h,w=im.shape[:2]; q=cv2.copyMakeBorder(im,p,p+T,p,p+T,cv2.BORDER_REFLECT_101 if min(h,w)>T+p else cv2.BORDER_REPLICATE); O=np.zeros((h*2,w*2,3),'u1')
    for y in range(0,h,st):
        for x in range(0,w,st):
            a=s.run(None,{nm:(q[y:y+T,x:x+T,::-1].astype('f4')/255).transpose(2,0,1)[None]})[0][0].transpose(1,2,0)[p*2:-p*2,p*2:-p*2,::-1]; b=O[y*2:(y+st)*2,x*2:(x+st)*2]; b[:]=(a.clip(0,1)*255)[:b.shape[0],:b.shape[1]]
    return O
if n in('dorf','karte'):
    big=esr(i if n=='karte' else cv2.cvtColor(cv2.fastNlMeansDenoising(g,None,3,5,15),8)); pass
else: big=cv2.fastNlMeansDenoising(g,None,8 if n=='strasse' else 10,5,15); big=cv2.cvtColor(big,8)
if n!='karte':
    G=cv2.cvtColor(big,6); s=dd.netz(D+'/ana/ddc/ddcolor.onnx'); a=dd.ab(s,G,512); f=(dd.farbe(G,a,1.0)*255).astype('u1')
else: f=big
cv2.imwrite(f'd3/{n}.png',f)
h,w=f.shape[:2]; z=(800*800/(h*w))**.5; W,H=[max(14,round(v*z/14)*14) for v in(w,h)]; x=cv2.resize(cv2.cvtColor(f,4),(W,H),interpolation=3)/255.; x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('f4'); s=S(D+'/ana/onx/da.onnx'); d=s.run(None,{s.get_inputs()[0].name:x})[0].squeeze(); d=(d-d.min())/(d.max()-d.min()); np.save(f'd3/{n}_d.npy',cv2.resize(d,(w,h),interpolation=2).astype('f4')); print(n,f.shape)
