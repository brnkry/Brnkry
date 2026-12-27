"""eski, küçük film parçalarını 1080p yapar, tekrar eden (donuk) karelerin yerine ara kare koyar: python3 hoch.py UP_KLASORU"""
import sys,os,cv2,subprocess,time,numpy as np,onnxruntime as o
UP=sys.argv[1]; import film as F
cv2.setNumThreads(4); so=o.SessionOptions(); so.intra_op_num_threads=4; N=o.InferenceSession(UP+'/x4.onnx',so); DIS=cv2.DISOpticalFlow_create(1)
def up(im): return (N.run(None,{'input':im[...,::-1].astype('f4').transpose(2,0,1)[None]/255})[0][0].transpose(1,2,0)[...,::-1].clip(0,1)*255)
def gross(im): kl=cv2.resize(im,(576,324) if im.shape[1]>620 and SK else (512,288),interpolation=3); return (cv2.resize(up(kl),(1920,1080),interpolation=3)*.72+cv2.resize(im,(1920,1080),interpolation=2).astype('f4')*.28).clip(0,255).astype('u1')
def zwischen(a,b,g):      # iki kare arası, optik akışla
    k=(480,270); A,B=[cv2.cvtColor(cv2.resize(x,k,interpolation=3),6) for x in(a,b)]; f=cv2.resize(DIS.calc(A,B,None),(1920,1080))*4; h=cv2.resize(DIS.calc(B,A,None),(1920,1080))*4; y,x=np.mgrid[0:1080,0:1920].astype('f4')
    return cv2.addWeighted(cv2.remap(a,x-f[...,0]*g,y-f[...,1]*g,1,borderMode=1),1-g,cv2.remap(b,x-h[...,0]*(1-g),y-h[...,1]*(1-g),1,borderMode=1),g,0)
for q in F.S:
    if not q.get('hq'): continue
    ad=F.hqname(q)
    if os.path.exists(ad): continue
    T0=time.time(); SK='Skorzeny' in q['f']; v=cv2.VideoCapture(q['f']); sf=v.get(5); n=q['f1']-q['f0']+F.UB; sp,_=F.tempo(q,v,n); v.set(1,round(q['s']*sf)); G=[]; U=[]; p=None; E=0
    for i in range(int((n-1)*sp)+3):
        ok,im=v.read()
        if not ok: break
        E=i; h,w=im.shape[:2]; x0,y0,x1,y1=q.get('cr',(.012,.02,.988,.98)); X0,X1=int(x0*w),int(x1*w); cw=X1-X0; ch=cw*9//16; cy=q.get('p',(.5,.46))[1]; Y0=int(min(max(y0*h,cy*h-ch/2),y1*h-ch)); im=im[Y0:Y0+ch,X0:X1]; g=cv2.resize(cv2.cvtColor(im,6),(64,48),interpolation=3).astype('f4')
        if p is None or abs(g-p).mean()>.05: G.append(gross(im)); U.append(i); p=g
    w=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1920x1080 -r {sf} -i - -c:v libx264 -crf 14 -preset veryfast -pix_fmt yuv420p {ad}.tmp.mp4'.split(),stdin=-1)
    for i in range(E+1):
        z=float(np.interp(i*U[-1]/E,U,range(len(U)))); k=int(z); g=z-k; w.stdin.write((G[k] if g<.02 or k+1>=len(G) else zwischen(G[k],G[k+1],g)).tobytes())
    w.stdin.close(); w.wait(); os.rename(ad+'.tmp.mp4',ad); print(q['c'],E+1,'tekrarsız',len(U),'%.0f sn'%(time.time()-T0),flush=True)
