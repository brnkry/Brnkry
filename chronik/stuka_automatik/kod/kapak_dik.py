"""Stuka-Automatik: drei Facebook-Kapaks 9:16 aus den fertigen 16:9-Kapaks: python3 kapak_dik.py BILDORDNER(k-000..002.jpg) Quarterback.otf CIKTI"""
import sys,os
BD,fn,OUT=sys.argv[1:4]; s=open(os.path.dirname(os.path.abspath(__file__))+'/../../stahlhelm/kod/kapak/kapak_helm.py').read().split("EN = os.environ")[0]; sys.argv=['x','.','.',fn,OUT,'dik']; exec(s)
A,B,C=[cv2.imread(f'{BD}/k-00{i}.jpg') for i in range(3)]; AKZ=(.24,.80,.965)
def passt(q,z,mq,mz):                                   # gleiches Flugzeug: Bild q auf Bild z legen
    d=cv2.SIFT_create(8000); g=lambda i:cv2.createCLAHE(3,(8,8)).apply(cv2.cvtColor(i,6)); r=lambda i,b:cv2.rectangle(np.zeros(i.shape[:2],'u1'),b[:2],b[2:],255,-1)
    (k1,d1),(k2,d2)=d.detectAndCompute(g(q),r(q,mq)),d.detectAndCompute(g(z),r(z,mz)); m=[a for a,b in cv2.BFMatcher().knnMatch(d1,d2,k=2) if a.distance<.78*b.distance]
    M,i=cv2.estimateAffinePartial2D(np.float32([k1[a.queryIdx].pt for a in m]),np.float32([k2[a.trainIdx].pt for a in m]),ransacReprojThreshold=2.5); print('Treffer',int(i.sum()),'von',len(m),'Zoom',round(float(np.hypot(*M[0,:2])),3)); return M
def misch(z,q,m,s=3): m=blur(m.astype('f4'),s)[...,None].clip(0,1); return (z*(1-m)+q*m).astype('u1')
def leeren(im,box,spender,spiegel=True):                # Schrift durch echte Wolken/Wald aus demselben Bild ersetzen
    x0,y0,x1,y1=box; q=cv2.resize(spender[:,::-1] if spiegel else spender,(x1-x0,y1-y0),interpolation=3); m=np.zeros(q.shape[:2],'u1'); m[3:-3,3:-3]=255; return cv2.seamlessClone(q,im,m,((x0+x1)//2,(y0+y1)//2),cv2.NORMAL_CLONE)
def farbe(q,z,m):                                       # Farben von q an z angleichen (ausserhalb der Maske, nahe dran)
    r=(cv2.dilate(m,np.ones((61,61)))>0)&(cv2.dilate(m,np.ones((9,9)))==0); q=q.astype('f4'); a,b=q[r],z[r].astype('f4'); return ((q-a.mean(0))/a.std(0)*b.std(0)+b.mean(0)).clip(0,255)
# 1: alter Pfeil weg, Rumpf und Flaeche aus Kapak 2
M=passt(B,A,(500,20,1650,800),(900,10,1850,1050)); Bw=cv2.warpAffine(B,M,(1920,1080),flags=2,borderMode=2)
hsv=cv2.cvtColor(A,40); m=np.zeros(A.shape[:2],'u1'); m[440:600,620:1210]=1; m=m*(cv2.inRange(hsv,(18,110,170),(32,255,255))>0).astype('u1'); n,l,st,_=cv2.connectedComponentsWithStats(m); m=(l==1+st[1:,4].argmax()).astype('u1'); m=cv2.dilate(m,cv2.getStructuringElement(2,(35,35)))
A2=misch(A,farbe(Bw,A,m),m)
pg=np.float64([(-8,165),(158,165),(262,292),(197,339),(100,307),(-8,274)])/1.0746+(915,283.8); m=np.zeros(A.shape[:2],'f4'); cv2.fillPoly(m,[np.int32(pg*8)],1,cv2.LINE_AA,3)      # Luecke zwischen Rumpf und Flaeche: Wolken statt Grau
q=A2.astype('f4'); st=A[430:610,20:320].astype('f4'); st=st*(A2[415:436,925:1010].mean((0,1))/st[:20].mean((0,1))); q[430:610,900:1200]=st.clip(0,255); m=blur(m,1.5)*np.clip((Y[:1080,:1920]-438)/30,0,1); A2=(A2*(1-m[...,None])+q*m[...,None]).astype('u1')
# 2: Rest von METER weg, Rad aus Kapak 3
B2=leeren(B,(660,832,1262,1040),B[640:838,500:1080]); M=passt(C,B,(1000,180,1900,960),(500,20,1650,800)); Cw=cv2.warpAffine(C,M,(1920,1080),flags=2,borderMode=2); m=np.zeros(B.shape[:2],'u1'); rad=(M@np.float64([1438,818,1])); f=np.hypot(*M[0,:2])
cv2.ellipse(m,(int(rad[0]),int(rad[1])),(int(33*f),int(41*f)),0,0,360,1,-1); print('Rad',rad); B2=misch(B2,Cw.astype('f4')*np.float32((.8,.95,1.05)),m,1.2)
# 3: beide Schriftzeilen weg
C2=leeren(C,(500,568,1240,785),C[335:572,20:760]); C2=leeren(C2,(500,785,1352,1010),C[335:572,20:800],False)
def bau(im,x0,b,yb,oben,unten,weite,ab,vor=1.):         # Ausschnitt auf Hochformat, Himmel nach oben und Boden nach unten verlaengern
    z=W/b; h=int(1080*z); q=cv2.resize(im[:,x0:x0+b],(W,h),interpolation=4).astype('f4')/255; q=np.clip(q+.35*(q-blur(q,3)),0,1); c=np.zeros((H,W,3),'f4'); e=min(H,yb+h); c[yb:e]=q[:e-yb]
    o=blur(cv2.resize(oben,(W,yb+weite),interpolation=2).astype('f4')/255,6); k=np.clip((np.arange(yb+weite)-yb)/weite,0,1); k=(k*k*(3-2*k))[:,None,None]; d=c[yb:yb+weite].mean((0,1))/o[-weite:].mean((0,1)); c[:yb+weite]=o*d*(1-k)+c[:yb+weite]*k
    if e<H: u=blur(cv2.resize(unten,(W,H-e+ab),interpolation=2).astype('f4')/255,3); k=np.clip(np.arange(H-e+ab)/ab,0,1); k=(k*k*(3-2*k))[:,None,None]; d=c[e-ab:e].mean((0,1))/u[:ab].mean((0,1)); c[e-ab:]=u*d*k+np.concatenate([c[e-ab:e],np.zeros((H-e,W,3),'f4')])*(1-k)
    k=np.clip(1-(Y-560)/900,0,1); c=c*(1-.62*k*k*(3-2*k))[...,None]; k=np.clip((Y-3050)/760,0,1); return vig(c*(1-.86*k)[...,None])
br=lambda t,h,sp:schrift(np.zeros((H,W,3),'f4'),t,0,300,h,WEISS,sp)[1]-sp; pas=lambda t,b,sp=6:int(200*b/br(t,200,sp)); mi=lambda t,h:int((W-br(t,h,6))/2)
def text(c,t1,b1,f1,t2,b2,f2,y=590,gap=78,kasten=False):
    h=pas(t1,b1); c,_,y=schrift(c,t1,mi(t1,h),y,h,f1); h2=pas(t2,b2); y+=gap
    if not kasten: return schrift(c,t2,mi(t2,h2),y,h2,f2)[0]
    x,p=mi(t2,h2),int(h2*.24); r=np.zeros((H,W),'f4'); cv2.rectangle(r,(x-p-8,y),(W-x+p+8,y+h2+2*p),1,-1); c=c*(1-.8*blur(np.roll(r,(12,8),(0,1)),18))[...,None]; c=c*(1-r[...,None])+np.float32(WEISS)*r[...,None]
    a=schrift(np.zeros((H,W,3),'f4'),t2,x,y+p,h2,(1,1,1))[0][...,:1].clip(0,1); return c*(1-a)+np.float32((.06,.05,.05))*a
def aus(c,ad): c=c+RN.normal(0,.008,(H,W,1)); cv2.imwrite(f'{OUT}/{ad}.jpg',(cv2.resize(c.clip(0,1).astype('f4'),(1080,1920),interpolation=3)*255).astype('u1'),[1,95])
c=bau(A2,915,1005,1290,A[0:250,1230:1900],A[700:1060,0:560],150,420); c=pfeil(c,(330,3020),(330,2560),(800,2420),22,42,112); aus(text(c,'ER SIEHT',1330,WEISS,'NICHTS',1600,AKZ),'Stuka_Facebook_9x16_DE_1')
c=bau(B2,690,1055,1290,B[0:300,150:760],B[640:838,500:1080],60,60); aus(text(c,'NOCH',880,WEISS,'100 METER',1640,AKZ),'Stuka_Facebook_9x16_DE_2')
c=bau(C2,570,1350,1250,C[0:170,1330:1920],C[335:572,20:760],60,80); aus(text(c,'13 STUKAS',1640,AKZ,'1 FALSCHE ZAHL',1500,WEISS,kasten=True,gap=90),'Stuka_Facebook_9x16_DE_3')
# Instagram-Story: HIER KLICKEN und Rahmen fuer den Link-Sticker
c=bau(A2,915,1005,1150,A[0:250,1230:1900],A[700:1060,0:560],150,420); c=c*(1-np.clip((Y-2740)/330,0,1)**1.1)[...,None]; c=pfeil(c,(330,2800),(330,2380),(800,2280),22,42,112); c=text(c,'ER SIEHT',1330,WEISS,'NICHTS',1600,AKZ,y=520)
c,_,_=schrift(c,'HIER KLICKEN',int((W-br('HIER KLICKEN',74,8))/2),3145,74,WEISS,8); r=np.zeros((H,W),'f4'); x1,a1,x2,a2=482,3294,1688,3556
for q in np.arange(x1,x2,72): [cv2.line(r,(int(q),v),(int(min(q+42,x2)),v),1,9,16) for v in (a1,a2)]
for q in np.arange(a1,a2,72): [cv2.line(r,(v,int(q)),(v,int(min(q+42,a2))),1,9,16) for v in (x1,x2)]
aus(c*(1-r[...,None])+np.float32(WEISS)*r[...,None],'Stuka_Story_Bild')
# Englischer Kapak 16:9: deutsche Schrift weg, Leitwerk aus Kapak 2, neue Schrift
hsv=cv2.cvtColor(A,40); t=np.zeros(A.shape[:2],'u1'); t[60:430,55:912]=1
n,l,st,_=cv2.connectedComponentsWithStats(t*((cv2.inRange(hsv,(18,110,170),(32,255,255))>0)|(cv2.inRange(hsv,(0,0,205),(180,45,255))>0)).astype('u1')); t=np.isin(l,[i for i in range(1,n) if st[i,4]>3000]).astype('u1'); print('Buchstaben',sum(st[1:,4]>3000))
t=cv2.dilate(t,cv2.getStructuringElement(2,(41,41))); k=cv2.resize(cv2.inpaint(cv2.resize(A,(480,270),interpolation=3),cv2.resize(t,(480,270),interpolation=0),9,cv2.INPAINT_TELEA),(1920,1080),interpolation=2).astype('f4'); k=blur(k,9)+np.random.default_rng(3).normal(0,3,(1080,1920,1)); E=misch(A,k.clip(0,255),t,4)
M=passt(B,A,(500,20,1650,800),(900,10,1850,1050)); Bw=cv2.warpAffine(B,M,(1920,1080),flags=2,borderMode=2); w=np.zeros(A.shape[:2],'u1'); p=lambda q:np.int32(cv2.transform(np.float64([q]),M)[0])
cv2.fillPoly(w,[p([(795,30),(803,19),(814,28),(822,54),(932,120),(1012,182),(985,184),(912,142),(818,72),(792,48)])],1); cv2.fillPoly(w,[p([(908,140),(1010,185),(985,262),(960,225)])],1); cv2.circle(w,tuple(int(v) for v in p([(927,236)])[0]),int(17*np.hypot(*M[0,:2])),1,-1); w=w*t
E=misch(E,Bw.astype('f4')*np.float32((.27,.36,.44)),w,1.5); cv2.imwrite(f'{OUT}/sauber.jpg',E)
W,H=1920,1080; X,Y=np.meshgrid(np.arange(W,dtype='f4'),np.arange(H,dtype='f4')); c=E.astype('f4')/255; h=pas('HE SEES',740); c,_,y=schrift(c,'HE SEES',70,68,h,WEISS); c,_,_=schrift(c,'NOTHING',70,y+38,pas('NOTHING',850),AKZ); cv2.imwrite(f'{OUT}/Stuka_Cover_16x9_EN.jpg',(c.clip(0,1)*255).astype('u1'),[1,95])
