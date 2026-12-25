import cv2,numpy as np,glob,os,subprocess
D=os.path.dirname(os.path.abspath(__file__)); W,H,F,N=1920,1080,25,190
g=cv2.imread(glob.glob(D+'/ix*.png')[0],0); h,w=g.shape
g=g[int(h*.262):int(h*.775),int(w*.222):int(w*.765)]; h,w=g.shape
bg=cv2.medianBlur(cv2.resize(g,None,fx=.25,fy=.25),31); bg=cv2.resize(bg,(w,h)); d=np.clip((bg.astype('f4')-g)/90,0,1); d=cv2.resize(d,None,fx=1.25,fy=1.25,interpolation=3); h,w=d.shape; d=np.clip(d,0,1)
m=(cv2.dilate(d,np.ones((5,5)))>.22).astype('u1'); n,lb,st,ce=cv2.connectedComponentsWithStats(m,connectivity=8)
keep=st[:,4]>60; keep[0]=False; m=keep[lb].astype('u1'); d*=cv2.GaussianBlur(m.astype('f4'),(0,0),1)
# ortadan disa: her parcanin baslangic noktasi ve cizim suresi
T=np.full((h,w),1e6,'f4'); seed=np.zeros((h,w),'u1'); start=np.zeros(n,'f4'); rng=np.random.default_rng(3)
for i in np.where(keep)[0]:
    x,y,ww,hh,a=st[i]; ys,xs=np.where(lb[y:y+hh,x:x+ww]==i); j=np.argmin(np.abs(xs+x-w/2)+.3*ys); seed[ys[j]+y,xs[j]+x]=1; start[i]=abs(xs[j]+x-w/2)/w*3.2+rng.random()*.5
cur=seed.copy(); T[cur>0]=0; k=0; K=np.ones((3,3),'u1')
while k<1500:
    k+=1; nx=cv2.dilate(cur,K,iterations=3)&m; neu=(nx>0)&(T>1e5)
    if not neu.any(): break
    T[neu]=k; cur=neu.astype('u1')
P=np.minimum(T/140,3.2)+start[lb]; P=cv2.blur(np.where(m>0,P,0),(3,3)); print(n,k,w,h,P.max())
rad=np.random.default_rng(1).normal(0,1,(H//2,W//2)).astype('f4'); tex=cv2.resize(cv2.GaussianBlur(rad,(0,0),1.2),(W,H))*5+cv2.resize(cv2.GaussianBlur(rad,(0,0),40),(W,H))*90
Y,X=np.mgrid[0:H,0:W].astype('f4'); vig=np.exp(-(((X-W/2)/1150)**2+((Y-H*.5)/720)**2)); base=np.dstack([44+tex,34+tex,27+tex])*vig[...,None]
p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - -c:v libx264 -crf 16 -pix_fmt yuv420p {D}/a.mp4'.split(),stdin=-1)
for f in range(N):
    t=f/F; s=lambda a,b:(lambda q:q*q*(3-2*q))(min(1,max(0,(t-a)/(b-a))))
    on=np.clip((t*.66-P)/.10,0,1); tip=np.exp(-((t*.66-P)/.09)**2)*(m>0)
    z=(W/w)*(1.0+.05*t/7+.62*s(4.6,7.4)); cx,cy=w/2,h*(.52+.02*s(4.6,7.4)); M=np.float32([[z,0,W/2-cx*z],[0,z,H/2-cy*z]])
    a=cv2.warpAffine((d*on).astype('f4'),M,(W,H),flags=cv2.INTER_AREA if z<1 else 1); b=cv2.warpAffine((tip*d).astype('f4'),M,(W,H))
    k=s(4.6,6.4); mid=np.exp(-(((X-W/2)/(620*z/1.0))**4)); foc=1-k*.72*(1-mid)
    glow=cv2.resize(cv2.GaussianBlur(cv2.resize(a*foc+b,(W//4,H//4)),(0,0),5),(W,H))
    L=(a*foc*205+b*150+glow*70*(1+k))[...,None]*np.array((1.,.95,.89),'f4'); p.stdin.write(np.clip(base*(1-.25*k)+L,0,255).astype('u1').tobytes())
p.stdin.close(); p.wait()
