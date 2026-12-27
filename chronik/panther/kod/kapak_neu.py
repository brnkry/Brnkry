"""Panther uzun video, yeni kapaklar (Narben/Panzeruniform tarzı): python3 kapak_neu.py Quarterback.otf CIKTI [1 2 3 4 5] (yayındaki: 5)"""
import sys,os
f,o=sys.argv[1:3]; NR=sys.argv[3:] or ['5']; HERE=os.path.dirname(os.path.abspath(__file__)); K0=HERE+'/../../narben/kod/kapak'
s=open(K0+'/kapak_narben.py').read().split('# 1: Skorzeny')[0].replace('__file__','DATEI'); DATEI=K0+'/x'; sys.argv=['x','.',f,o]; exec(s)
AKZ=(.24,.08,.90); KIRMIZI=np.float32(AKZ)
R=np.random.default_rng(7)
def duman(seed):
    r=np.random.default_rng(seed); m=np.zeros((H,W),'f4')
    for k,w in ((5,1.),(11,.5),(23,.25),(47,.12)): m+=w*cv2.resize(r.random((max(2,k*9//16),k)).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC)
    m-=m.min(); return blur(m/m.max(),18)
def tank(c,z,dx,dy,isik=1.05):
    i=cv2.imread(HERE+'/panther_front.png',-1).astype('f4')/255; M=np.float32([[z,0,dx],[0,z,dy]])
    p=cv2.warpAffine(i[...,:3],M,(W,H),flags=cv2.INTER_CUBIC); a_=cv2.warpAffine(i[...,3],M,(W,H),flags=cv2.INTER_LINEAR)
    a_=np.clip((a_-.45)/.4,0,1); p=np.clip(p+.35*(p-blur(p,3)),0,1)
    g=p@np.float32((.11,.59,.30)); p=g[...,None]+(p-g[...,None])*.80; p=p**1.12*isik
    p=p*(1-.75*np.clip((Y-1130)/330,0,1))[...,None]*(1-.55*np.clip((X-2200)/420,0,1))[...,None]
    return c*(1-a_[...,None])+p*a_[...,None],a_
def zemin(seed,sicak=0.):
    d=duman(seed); t=np.clip(1-(Y/H)*.75,0,1); v=(.04+.36*d**1.4*t)[...,None]*np.float32((1.05,1.0,.95))
    if sicak: h=np.exp(-(((X-1900)/900)**2+((Y-420)/420)**2))*d*sicak; v=v+h[...,None]*np.float32((.06,.20,.62))
    return v
def bitir(c,ad): c=c+R.normal(0,.010,(H,W,1)); cv2.imwrite(f'{o}/{ad}.jpg',(c.clip(0,1)*255).astype('u1'),[1,94])
# 1: rakam, 2: soru; ikisinde de yazı namlunun üstünde, mürettebatın solunda
if '1' in NR: c,m=tank(zemin(3,1.0),1.34,590,415); c,_,_=schrift(c,'NUR NOCH',100,92,190,WEISS,8); c=balken(c,'10 VON 200',104,372,186,4); c=pfeil(c,(330,1330),(470,1080),(890,1085),20,38,96); bitir(c,'Panther_Neu_1_10_von_200')
if '2' in NR: c,m=tank(zemin(5,.55),1.34,590,415); c,_,_=schrift(c,'PANTHER',100,92,190,WEISS,8); c=balken(c,'VERSAGT?',104,372,186,4); c=pfeil(c,(330,1330),(470,1080),(890,1085),20,38,96); bitir(c,'Panther_Neu_2_Versagt')
# 3 ve 4: zayıf nokta (ön tahrik, Seitenvorgelege) kırmızı parlar, tankın geri kalanı soğuk ve geride
PAL=[(1838,1180),(1850,1112),(1960,1138),(2085,1128),(2140,1120),(2150,1230),(2150,1500),(1815,1500),(1822,1290)]
def parla(c,m):
    g=(c@np.float32((.11,.59,.30)))[...,None]; q=(g*np.float32((1.04,1.0,.96))*.45+c*.55)*.84; q=c*(1-m[...,None])+q*m[...,None]
    k=np.zeros((H,W),'f4'); cv2.fillPoly(k,[np.int32(PAL)-[0,43]],1); k=blur(k,5)*m; L=np.clip(g[...,0]*1.9,0,1.25)
    r=(L[...,None]**1.05)*np.float32((.20,.13,1.0))+(np.clip(L-.72,0,1)[...,None]*np.float32((.55,.55,.25))); q=q*(1-k[...,None])+r*k[...,None]
    for s_,v in ((22,.30),(80,.42)): q=1-(1-q)*(1-(blur(k,s_)*(1-.75*k)*v)[...,None]*np.float32((.16,.06,1.)))
    return q.clip(0,1)
def tank2(c,z,dx,dy):      # tahrik altta kararmasın
    i=cv2.imread(HERE+'/panther_front.png',-1).astype('f4')/255; M=np.float32([[z,0,dx],[0,z,dy]]); p=cv2.warpAffine(i[...,:3],M,(W,H),flags=cv2.INTER_CUBIC); a_=np.clip((cv2.warpAffine(i[...,3],M,(W,H))-.45)/.4,0,1)
    p=np.clip(p+.35*(p-blur(p,3)),0,1)**1.12; return c*(1-a_[...,None])+p*a_[...,None],a_
for t1,t2,ad in (('SEINE','SCHWACHSTELLE','Panther_Neu_3_Schwachstelle'),('WARUM','SO OFT DEFEKT?','Panther_Neu_4_Defekt')):
    if ad[12] not in NR: continue
    c,m=tank2(zemin(3,.8),1.34,590,372); c=parla(c,m); N0=np.zeros((H,W,3),'f4'); b=schrift(N0,t2,0,300,150,WEISS,4)[1]; h2=int(min(186,150*1640/b)); p=int(h2*.17)
    c,_,_=schrift(c,t1,100,66,190,WEISS,8); c=balken(c,t2,104,66+190+52+p,h2,4); c=pfeil(c,(1130,1375),(1340,1150),(1740,1215),22,42,104); bitir(c,ad)
# 5: Panzermuseum Munster (mürettebatsız, HD); kesim eşiklenir, tek parça bırakılır, kenar 1 px içeri alınır
def mus(c,z,dx,dy):
    i=cv2.imread(HERE+'/panther_mun.png',-1); a0=(i[...,3]>150).astype('u1'); a0=cv2.morphologyEx(a0,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
    # namlu ucu eski kesimde yarı saydam kalmıştı: rengi geri hesaplanır, boş yer çevresinden doldurulur, yan delik koyu kalır
    A=i[...,3:].astype('f4')/255; rgb=np.clip(i[...,:3]/np.maximum(A,.05),0,255).astype('u1'); mz=np.zeros(a0.shape,'u1'); cv2.fillPoly(mz,[np.int32([(171,283),(190,287),(210,294),(228,300),(245,313),(262,326),(262,392),(230,393),(196,396),(172,389),(164,365),(161,337),(164,308)])],1)
    dl=np.zeros(a0.shape,'u1'); cv2.fillPoly(dl,[np.int32([(187,291),(195,301),(200,316),(202,332),(200,347),(193,357),(186,361),(190,340),(190,312)])],1); bos=((mz>0)&((A[...,0]<.42)|(np.arange(a0.shape[1])[None]<176))&(dl==0)).astype('u1')
    f_=cv2.inpaint(rgb,cv2.dilate(bos,np.ones((3,3),'u1')),6,cv2.INPAINT_TELEA); i=i.copy(); u=mz>0; i[...,:3][u]=(f_[u]*.80).astype('u1'); i[...,:3][dl>0]=(14,14,16); a0[:400,:262]=0; a0=np.maximum(a0,mz)
    n,lb,st,_=cv2.connectedComponentsWithStats(a0); a0=(lb==1+np.argmax(st[1:,4])).astype('u1'); a0=cv2.erode(a0,np.ones((3,3),'u1')); al=cv2.GaussianBlur(a0.astype('f4'),(0,0),1.2)
    b=cv2.fastNlMeansDenoisingColored(i[...,:3],None,5,8,5,15).astype('f4')/255; M=np.float32([[z,0,dx],[0,z,dy]]); w=lambda v:cv2.warpAffine(v,M,(W,H),flags=cv2.INTER_CUBIC)
    p=w(b); a_=w(al).clip(0,1); p=np.clip(p+.55*(p-blur(p,3))+.30*(p-blur(p,40)),0,1)**.92*1.12
    k=np.zeros(i.shape[:2],'f4'); cv2.fillPoly(k,[np.int32([(1030,880),(1075,868),(1322,868),(1334,1000),(1352,1200),(1396,1385),(1300,1420),(1160,1412),(1070,1230),(1015,1050)])],1); k=blur(w(k),4)*a_
    g=(p@np.float32((.11,.59,.30)))[...,None]; q=(g*np.float32((1.02,1.,.98))*.25+p*.75)*(1-.93*np.clip((dx+300-X)/300,0,1)**1.4*np.clip((Y-560)/200,0,1))[...,None]*(1-.45*np.clip((Y-1240)/200,0,1)*(1-blur(k,20).clip(0,1)))[...,None]
    L=np.clip(g*1.75,0,1.3); r=L**1.1*np.float32((.18,.11,1.))+np.clip(L-.75,0,1)*np.float32((.5,.5,.2)); q=q*(1-k[...,None])+r*k[...,None]
    c=c*(1-.6*blur(a_,40)[...,None])*(1-a_[...,None])+q*a_[...,None]
    for s_,v in ((24,.32),(90,.45)): c=1-(1-c)*(1-(blur(k,s_)*(1-.75*k)*v)[...,None]*np.float32((.16,.06,1.)))
    return c.clip(0,1)
if '5' in NR: c=mus(zemin(3,.9),1.13,2560-1400*1.13,-165); c,_,_=schrift(c,'WARUM',96,440,196,WEISS,8); c=balken(c,'DEFEKT?',100,714,168,4); c=pfeil(c,(1560,1400),(1690,1180),(2085,1090),22,42,104); bitir(c,'Panther_Neu_5_Defekt')
