"""Stil A canlı: 1820'ler çizimi kendini çizer, sonra düellocular hareket eder. Katmanlı 2.5D kamera."""
import cv2,numpy as np,os,sys,subprocess,math
from multiprocessing import get_context
cv2.setNumThreads(1); D=os.path.dirname(os.path.abspath(__file__)); W,H,F=1920,1080,25; DUR=11.0
ss=lambda a,b,t:(lambda q:q*q*(3-2*q))(min(1.,max(0.,(t-a)/(b-a))))
g=cv2.imread(D+'/../stil/crop.png',0); h,w=g.shape
bg=cv2.resize(cv2.medianBlur(cv2.resize(g,None,fx=.25,fy=.25),31),(w,h)); d=np.clip((bg.astype('f4')-g)/85,0,1)
m=(cv2.dilate(d,np.ones((3,3)))>.24).astype('u1'); n,lb,st,_=cv2.connectedComponentsWithStats(m,connectivity=8); keep=st[:,4]>45; keep[0]=False; keep&=~((st[:,1]>1190)&(st[:,0]<260)); m=keep[lb].astype('u1'); d*=cv2.GaussianBlur(m.astype('f4'),(0,0),.8)
# çizilme sırası
T=np.full((h,w),1e6,'f4'); sd=np.zeros((h,w),'u1'); stt=np.zeros(n,'f4'); r=np.random.default_rng(3)
for i in np.where(keep)[0]:
    x,y,ww,hh,a=st[i]; ys,xs=np.where(lb[y:y+hh,x:x+ww]==i); j=np.argmin(np.abs(xs+x-w/2)+.3*ys); sd[ys[j]+y,xs[j]+x]=1; stt[i]=abs(xs[j]+x-w/2)/w*2.2+r.random()*.4
cur=sd.copy(); T[cur>0]=0; k=0
while k<1200:
    k+=1; nx=cv2.dilate(cur,np.ones((3,3),'u1'),iterations=3)&m; neu=(nx>0)&(T>1e5)
    if not neu.any(): break
    T[neu]=k; cur=neu.astype('u1')
P=cv2.blur(np.where(m>0,np.minimum(T/110,1.6)+stt[lb],0),(3,3))
# katmanlar
PO=dict(AL=[(712,655),(735,640),(886,640),(886,712),(700,738)],AR=[(1012,622),(1130,625),(1165,655),(1215,690),(1215,735),(1100,715),(1012,700)],
PL=[(355,695),(430,690),(520,650),(520,560),(720,548),(722,650),(700,745),(592,808),(630,960),(770,1200),(180,1200),(180,1070),(240,985),(300,930),(305,870),(335,830)],
PR=[(1125,515),(1385,515),(1405,640),(1550,735),(1580,820),(1625,945),(1800,1180),(1690,1185),(1680,1125),(1555,988),(1500,950),(1495,1200),(1090,1200),(1230,930),(1290,815),(1175,800),(1175,665),(1125,640)],
REF=[(855,495),(1020,495),(1020,1032),(855,1032)],SL=[(0,420),(312,420),(360,680),(335,830),(305,870),(300,930),(240,985),(200,1062),(0,1080)],SR=[(1515,420),(1900,420),(1900,1150),(1515,1150)])
own=np.zeros((h,w),'u1'); NA=['BG','SL','SR','REF','PL','PR','AL','AR']
for a in ['SR','SL','REF','PR','PL','AR','AL']: cv2.fillPoly(own,[np.array(PO[a])],NA.index(a))
kl=np.zeros((h,w),'u1'); cv2.fillPoly(kl,[np.array([(722,612),(1160,600),(1160,730),(722,738)])],1); d[(kl>0)&np.isin(own,[0,3])]=0
def el(pts,k=.85):
    p=np.array(pts,'f4'); q=[p[0]]
    for i in range(len(p)-1): q+= [p[i]+(p[i+1]-p[i])*u for u in np.linspace(.12,1,8)]
    q=np.array(q)+cv2.GaussianBlur(np.random.default_rng(len(pts)+int(p.sum())).normal(0,2.2,(len(q),2)).astype('f4'),(1,5),1.); a=np.zeros((h,w),'f4'); cv2.polylines(a,[np.int32(q*8)],False,k,3,16,3); d[:]=np.maximum(d,a)
for q in ([(905,606),(893,640),(889,672),(897,712)],[(1000,604),(1009,640),(1011,676),(1000,712)],[(951,606),(950,640),(948,706)],[(918,622),(916,655),(934,676),(972,672)],[(986,620),(988,652),(970,672),(930,684)],[(962,628),(964,632)],[(962,652),(964,656)]): el(q)
Z=dict(BG=.0,SL=.42,SR=.42,REF=.36,PL=.8,PR=.8,AL=.86,AR=.86); L={}
for a in NA:
    M=(own==NA.index(a)).astype('f4'); q=d*M; f=None
    if a!='BG':
        b=cv2.morphologyEx((q>.25).astype('u1'),cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(61,61) if a in('AL','AR') else (95,95) if a=='REF' else (41,41))); c,_=cv2.findContours(b,0,2); f=np.zeros((h,w),'u1'); cv2.drawContours(f,[x for x in c if cv2.contourArea(x)>900],-1,1,-1); f=cv2.GaussianBlur(cv2.erode(f,np.ones((5,5))).astype('f4'),(0,0),1.6)
    L[a]=(q,P,f)
YY,XX=np.mgrid[0:H,0:W].astype('f4')
nz=[[cv2.resize(np.random.default_rng(s*2+c).normal(0,1,(28,50)).astype('f4'),(W,H),interpolation=3)*1.15 for c in(0,1)] for s in range(4)]
rad=np.random.default_rng(1).normal(0,1,(H//2,W//2)).astype('f4'); tex=cv2.resize(cv2.GaussianBlur(rad,(0,0),1.2),(W,H))*5+cv2.resize(cv2.GaussianBlur(rad,(0,0),40),(W,H))*80
# hareket: (zaman, sol kol açısı, sol kılıç, sağ kol, sağ kılıç, sol gövde, sağ gövde)
K=np.array([(0,0,-.03,0,.05,0,0),(3.3,0,-.03,0,.05,0,0),(3.8,-.05,-.16,.05,.18,-10,8),(4.4,-.34,-.95,.02,.02,-26,10),(4.68,.02,.10,.10,.34,24,16),(4.9,-.02,-.02,.06,.22,14,20),(5.4,-.02,-.10,.38,1.0,-4,30),(5.68,-.12,-.36,-.02,-.10,-12,-22),(5.9,-.06,-.20,.02,.03,-6,-14),(6.2,-.28,-.7,.2,.55,-14,12),(6.42,.0,.06,.04,.16,18,-6),(6.62,-.18,-.5,.02,.02,4,6),(6.84,.03,.12,.08,.26,22,2),(7.2,.0,-.02,.3,.75,6,22),(7.46,-.08,-.3,-.02,-.06,-4,-20),(8.1,-.10,-.22,.05,.12,-10,-4),(9.3,-.42,-1.12,.0,.0,-30,6),(10.35,-.40,-1.05,.0,.0,-26,8),(10.62,-.10,-.16,-.03,-.10,34,20),(11.2,-.08,-.12,-.03,-.10,36,22)],'f4')
def pose(t):
    i=max(0,min(len(K)-2,int(np.searchsorted(K[:,0],t,'right'))-1)); a,b=K[i],K[i+1]; return a[1:]+(b[1:]-a[1:])*ss(a[0],b[0],t)
KL=[4.68,5.68,6.42,6.84,7.46]
def wgt(y): return np.clip((1165-y)/560,0,1.05)**1.25
SHL,SHR=np.array((702.,698.)),np.array((1212.,698.)); GL,GR=np.array((872.,672.)),np.array((1022.,658.))
rot=lambda a:np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]])
def hands(p):
    dl,dr=p[4]*wgt(698.),p[5]*wgt(698.); a=rot(p[0])@(GL-SHL)+SHL+(dl,0); b=rot(p[2])@(GR-SHR)+SHR+(-dr*-1,0); return a,b
def kamera(t):
    z=W/w*(1.10+.10*ss(0,4,t)+.62*ss(3.2,5.2,t)+.10*ss(5.2,8,t)+.75*ss(8.1,10.6,t)); cx=w/2+(-150)*(1-ss(0,4.6,t))+120*math.sin((t-3)*.42)*ss(3,5,t)*(1-ss(8,9.6,t))+150*ss(8.1,10.5,t); cy=h*.52+(-.02*h)*ss(3,5,t)-70*ss(8.1,10.5,t)
    for q in KL:
        if 0<=t-q<.3: cy+=5*math.sin((t-q)*70)*(1-(t-q)/.3)
    return cx,cy,z
def pr(p,zz,c):  # nokta -> ekran
    cx,cy,z=c; s=z*(1+.26*(zz-.5)); return ((p[0]-w/2)-(cx-w/2)*(1+.55*(zz-.5)))*s+W/2,(p[1]-cy)*s+H/2
def inv(zz,c,b):
    cx,cy,z=c; s=z*(1+.26*(zz-.5)); return (XX+nz[b][0]-W/2)/s+w/2+(cx-w/2)*(1+.55*(zz-.5)),(YY+nz[b][1]-H/2)/s+cy
def frame(f):
    t=f/F; c=kamera(t); p=pose(t); b=(f//3)%4; al=ss(8.3,10,t); fig=ss(3.0,4.2,t)
    flash=max([math.exp(-(t-q)/.09) if t>=q else 0 for q in KL]+[0]); vig=np.exp(-(((XX-W/2)/1180)**2+((YY-H*.48)/760)**2)); o=(np.dstack([44+tex,33+tex,25+tex])*vig[...,None]*(1-.3*al)).astype('f4'); glow=np.zeros((H,W),'f4')
    for a in NA:
        q,Pq,fl=L[a]; mx,my=inv(Z[a],c,b)
        if a=='PL': mx=mx-p[4]*wgt(my)
        elif a=='PR': mx=mx-p[5]*wgt(my)
        elif a in('AL','AR'):
            s,an,dd=(SHL,p[0],p[4]) if a=='AL' else (SHR,p[2],p[5]); ux,uy=mx-s[0]-dd*wgt(698.),my-s[1]; C,S=math.cos(an),math.sin(an); mx,my=C*ux+S*uy+s[0],-S*ux+C*uy+s[1]
        elif a!='BG': mx=mx-2.2*math.sin(t*1.3+NA.index(a)*2)*wgt(my)
        mx,my=mx.astype('f4'),my.astype('f4')
        if t<3.6: on=np.clip((t*.95-Pq)/.10,0,1); tip=np.exp(-((t*.95-Pq)/.08)**2)*(q>.05); l=cv2.remap(q*on+tip*q*.9,mx,my,1); oc=ss(1.6,3.2,t)
        else: l=cv2.remap(q,mx,my,1); oc=1.
        dim=1.
        if a in('BG','SL','SR','REF'): dim=1-(.45*fig+.3*al)
        if a in('SL','SR','REF','BG') and al+fig>.1: l=cv2.GaussianBlur(l,(0,0),.6+1.6*al*(1-Z[a])+.7*fig)
        if fl is not None:
            A=cv2.remap(fl,mx,my,1)*oc; ly=np.clip(1.25-YY/H,.3,1.1); col=np.dstack([58*ly,45*ly,35*ly])*(1.0 if Z[a]>.6 else .62); col=col*(1+1.5*flash*np.exp(-((XX-W/2)/520)**2-((YY-H*.42)/420)**2)[...,None]*(Z[a]>.3)); o=o*(1-A[...,None]*.93)+col*A[...,None]*.93; glow*=1-A*.9
        o+=(l*dim*215)[...,None]*np.array((1.,.95,.89),'f4'); glow+=l*dim
    # kılıçlar
    ov=np.zeros((H,W),'f4')
    if t>1.4:
        gr=ss(1.4,2.4,t); tl=[]
        for j in range(9):
            tt=t-j*.012; q=pose(tt); A,B=hands(q); cc=c; e1=(math.cos(q[1]),math.sin(q[1])); e2=(-math.cos(q[3]),-math.sin(q[3])) if 0 else (-math.cos(q[3]),-math.sin(q[3])*1.)
            s1=(pr(A+np.array(e1)*22,.86,cc),pr(A+np.array(e1)*(22+300*gr),.86,cc)); s2=(pr(B+np.array(e2)*22,.86,cc),pr(B+np.array(e2)*(22+300*gr),.86,cc)); tl.append((s1,s2))
        for i in (0,1):
            for j in range(8,0,-1):
                a0,a1,b0,b1=tl[j][i][0],tl[j][i][1],tl[j-1][i][0],tl[j-1][i][1]
                if math.dist(a1,b1)>7:
                    ly=np.zeros((H,W),'u1'); cv2.fillPoly(ly,[np.int32([[(a0[0]+a1[0])/2,(a0[1]+a1[1])/2],a1,b1,[(b0[0]+b1[0])/2,(b0[1]+b1[1])/2]])],255,16); ov+=ly.astype('f4')/255*.10*(1-j/9)
                    cv2.line(ov,tuple(np.int32(a1)),tuple(np.int32(b1)),.55*(1-j/9),2,16)
            a0,a1=tl[0][i]; r=np.random.default_rng(f//3*7+i); s=c[2]
            for off,al2,th in((-1.6,.95,2),(1.6,.8,1)):
                x0,y0=a0; x1,y1=a1; L_=max(1,math.dist(a0,a1)); nx,ny=-(y1-y0)/L_,(x1-x0)/L_; j0,j1=r.normal(0,.7,2); lay=np.zeros((H,W),'f4'); cv2.line(lay,(int((x0+nx*(off*s+j0))*8),int((y0+ny*(off*s+j0))*8)),(int((x1+nx*j1)*8),int((y1+ny*j1)*8)),al2,th if s<1.8 else th+1,16,3); ov=np.maximum(ov,lay)
        q=pose(t); A,B=hands(q)
        for cen,an in((A,q[1]),(B,math.pi+q[3])):
            R_=rot(an); arc=lambda rx,ry,x0,a0,a1:np.array([pr(cen+R_@np.array((x0+rx*math.cos(u),ry*math.sin(u))),.86,c) for u in np.linspace(a0,a1,22)]); sh=np.int32(arc(26,31,-4,-math.pi/2,math.pi/2)*8); ma=np.zeros((H,W),'u1'); cv2.fillPoly(ma,[sh],255,16,3); ma=(ma/255.*gr)[...,None].astype('f4'); o=o*(1-ma)+np.array((62,48,38),'f4')*ma; glow*=1-ma[...,0]; ov*=1-ma[...,0]*.9; lay=np.zeros((H,W),'f4')
            for rx in(26,14): cv2.polylines(lay,[np.int32(arc(rx,31,-4,-math.pi/2,math.pi/2)*8)],False,.95*gr,3,16,3)
            for u in(-.55,.55): cv2.line(lay,*[tuple(np.int32(np.array(pr(cen+R_@np.array(v),.86,c))*8)) for v in((-4,31*u*1.5),(23*math.cos(u),31*math.sin(u)))],.8*gr,2,16,3)
            cv2.line(lay,*[tuple(np.int32(np.array(pr(cen+R_@np.array(v),.86,c))*8)) for v in((-4,-31),(-4,31))],.95*gr,3,16,3); ov=np.maximum(ov,lay)
        for q in KL:
            e=t-q
            if 0<=e<.5:
                qq=pose(q); A,B=hands(qq); p1,p2=[np.array(pr(x,.86,c)) for x in(A+np.array((math.cos(qq[1]),math.sin(qq[1])))*175,B-np.array((math.cos(qq[3]),math.sin(qq[3])))*175)]; X,Y=(p1+p2)/2; r=np.random.default_rng(int(q*100)); k=1-e/.5
                ov+=k**3*(.95*np.exp(-((XX-X)**2+(YY-Y)**2)/(2*15**2))+.22*np.exp(-((XX-X)**2+(YY-Y)**2)/(2*95**2))+.5*np.exp(-np.abs(XX-X)/190-((YY-Y)/2.2)**2))
                for _ in range(26): an,v=r.random()*6.28,180+r.random()*620; x=X+math.cos(an)*v*e*(1-.6*e); y=Y+math.sin(an)*v*e*(1-.6*e)+420*e*e; cv2.line(ov,(int(x),int(y)),(int(x-math.cos(an)*16*k),int(y-math.sin(an)*16*k)),float(k),2,16)
    o+=(np.clip(ov,0,1.4)*235)[...,None]*np.array((1.,.98,.94),'f4'); G=np.clip(glow+ov*1.6,0,2); G=cv2.resize(cv2.GaussianBlur(cv2.resize(G,(W//4,H//4),interpolation=3),(0,0),6),(W,H)); o+=(G*(62+55*flash))[...,None]*np.array((1.,.88,.76),'f4')
    e=ss(10.52,10.66,t); o=o*(1-e)+np.array((255,250,244),'f4')*e
    return np.clip(o,0,255).astype('u1')
def part(a):
    i,f0,f1=a; p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - -c:v libx264 -crf 16 -preset fast -pix_fmt yuv420p {D}/a2_{i}.mp4'.split(),stdin=-1)
    for f in range(f0,f1): p.stdin.write(frame(f).tobytes())
    p.stdin.close(); p.wait()
if __name__=='__main__':
    if len(sys.argv)>1:
        fr=[float(x) for x in sys.argv[1:]]
        with get_context('fork').Pool(4) as p: I=p.map(frame,[int(x*F) for x in fr])
        I=[cv2.resize(i,(960,540),interpolation=3) for i in I]; I+=[I[0]*0]*(-len(I)%2); cv2.imwrite(D+'/a2.jpg',np.vstack([np.hstack(I[j:j+2]) for j in range(0,len(I),2)]))
    else:
        N=int(DUR*F)-6; E=np.linspace(0,N,9).astype(int)
        with get_context('fork').Pool(4) as p: p.map(part,[(i,E[i],E[i+1]) for i in range(8)],1)
        open(D+'/a2.txt','w').write(''.join(f"file a2_{i}.mp4\n" for i in range(8))); subprocess.run(f'ffmpeg -v error -y -f concat -i {D}/a2.txt -c copy {D}/a2.mp4'.split())
