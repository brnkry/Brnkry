"""Film çekimlerini sakinleştirir: tekrar eden kareleri atar, hareketi eşit aralıkla 25 kareye kurar, SAB çekimlerinde sarsıntıyı yumuşatır. NB=.. python3 ruhig.py [no..] -> NB/glatt/ (film.py orada bulduğunu kullanır; önce hoch.py)"""
import sys,os,subprocess,numpy as np,cv2
ARG=[int(a) for a in sys.argv[1:]]; sys.argv=['x']; import film as F
from multiprocessing import Pool
ALLE=[q['j'] for q in F.S if q['t']=='F' and not q.get('roh')]; SAB=[q['j'] for q in F.S if q['t']=='F' and ('pz/f3' in q['f'] or 'Heidelberg' in q['f'])]; W,H=1920,1080
def eins(j):
    cv2.setNumThreads(1); DIS=cv2.DISOpticalFlow_create(2); q=F.S[j]; n=q['f1']-q['f0']+q['tail']; v=cv2.VideoCapture(q['f']); sp,sf=F.tempo(q,v,n); ad=F.hqname(q); hq=q.get('hq') and os.path.exists(ad); zl='_zl' in q['f']
    if hq: v=cv2.VideoCapture(ad)
    else: v.set(1,round(q['s']*sf))
    G=[]; D=[]; al=None
    for i in range(int((n-1)*sp)+2):
        ok,im=v.read()
        if not ok: break
        if zl and i%2: continue
        if not hq: h,w=im.shape[:2]; x0,y0,x1,y1=q.get('cr',(.012,.012,.988,.975)); X0,X1=int(x0*w),int(x1*w); cw=X1-X0; ch=cw*9//16; cy=q.get('p',(.5,.46))[1]; Y0=int(min(max(y0*h,cy*h-ch/2),y1*h-ch)); im=cv2.resize(im[Y0:Y0+ch,X0:X1],(W,H),interpolation=2)
        g=cv2.GaussianBlur(cv2.resize(cv2.cvtColor(im,6),(480,270),interpolation=3),(0,0),1.5).astype('f4'); G.append((im,g))
    d=np.array([np.abs(a[1]-b[1]).mean() for a,b in zip(G,G[1:])]); K=[G[0]]
    for i in range(1,len(G)):
        gr=np.percentile(d[max(0,i-7):i+7],75); x=np.abs(G[i][1]-K[-1][1]).mean()
        if x>max(.3,.35*gr): K.append(G[i])
    n0=len(G); del G; N=len(K); R=[k[0] for k in K]; g=[cv2.resize(cv2.cvtColor(x,6),(960,540),interpolation=3) for x in R]; inf=''
    if j in SAB:
        M=[np.zeros(3)]
        for k in range(1,N):
            p=cv2.goodFeaturesToTrack(g[k-1],300,.01,12); r,s,_=cv2.calcOpticalFlowPyrLK(g[k-1],g[k],p,None,winSize=(31,31),maxLevel=4); s=s.ravel()==1; m,_=cv2.estimateAffinePartial2D(p[s],r[s],method=cv2.RANSAC,ransacReprojThreshold=2)
            M.append(np.array([m[0]@(480,270,1)-480,m[1]@(480,270,1)-270,np.arctan2(m[1,0],m[0,0])]) if m is not None else np.zeros(3))
        P=np.cumsum(M,0); x=np.arange(N); C=np.stack([np.array([np.polyval(np.polyfit(x,P[:,c],1,w=np.exp(-.25*((x-k)/8.)**2)),k) for k in x]) for c in range(3)],1)-P; C[:,:2]*=2; C[:,0]=C[:,0].clip(-70,70); C[:,1]=C[:,1].clip(-40,40)
        z=1+min(.075,max(np.abs(C[:,0]).max()/960,np.abs(C[:,1]).max()/540)+np.abs(C[:,2]).max()*1.8); inf='düzeltme px %s zoom %.3f'%(np.abs(C[:,:2]).max(0).round(),z)
        for k in x: A=cv2.getRotationMatrix2D((960,540),-np.degrees(C[k,2]),z); A[0,2]+=C[k,0]*z; A[1,2]+=C[k,1]*z; R[k]=cv2.warpAffine(R[k],A,(W,H),flags=2,borderMode=2)
        g=[cv2.resize(cv2.cvtColor(x,6),(960,540),interpolation=3) for x in R]
    os.makedirs(F.NB+'/glatt4',exist_ok=True); aus=F.glatt(q); w=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 25 -i - -c:v libx264 -crf 14 -preset veryfast -threads 1 -pix_fmt yuv420p {aus}'.split(),stdin=-1); yy,xx=np.mgrid[0:H,0:W].astype('f4'); c=-1
    for i in range(n):
        z=i*(N-1)/(n-1); k=min(int(z),N-2); t=z-k
        if t<.04 or t>.96: o=R[k+(t>.5)]
        else:
            if k!=c: fl=cv2.resize(DIS.calc(g[k],g[k+1],None),(W,H))*2; ba=cv2.resize(DIS.calc(g[k+1],g[k],None),(W,H))*2; c=k
            o=cv2.addWeighted(cv2.remap(R[k],xx-fl[...,0]*t,yy-fl[...,1]*t,1,borderMode=1),1-t,cv2.remap(R[k+1],xx-ba[...,0]*(1-t),yy-ba[...,1]*(1-t),1,borderMode=1),t,0)
        w.stdin.write(o.tobytes())
    w.stdin.close(); w.wait(); return f'{j} {q["c"]}: {n0} kareden {N} ayrı, çıkış {n} {inf}'
if __name__=='__main__':
    for r in Pool(3).imap_unordered(eins,ARG or ALLE): print(r,flush=True)
