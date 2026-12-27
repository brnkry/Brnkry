# Narben kapakları: python3 kapak_narben.py FOTO_KLASORU Quarterback.otf CIKTI  (yaralar büyütülmez, yalnızca ışık)
import sys,os,cv2,numpy as np
FD,FN0,OD0=sys.argv[1:4]; H0=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../stahlhelm/kod/kapak/kapak_helm.py'); sys.argv=[H0,FD,FD,FN0,OD0,'0']; exec(open(H0).read())
cv2.setNumThreads(2); AKZ=WEISS
def foto(ad,box,h=0):   # box: x0,y0,yükseklik (foto px) -> tam kare, gürültüsü azaltılmış
    im=cv2.imread(f'{FD}/{ad}.jpg'); im=cv2.fastNlMeansDenoising(cv2.cvtColor(im,6),None,h,5,15) if h else cv2.cvtColor(im,6)
    x0,y0,hh=box; s=H/hh; g=im.astype('f4')/255; k=2.
    g=cv2.resize(g,None,fx=k,fy=k,interpolation=2); g=blur(g,.8); q=cv2.warpAffine(g,np.float32([[s/k,0,-x0*s],[0,s/k,-y0*s]]),(W,H),flags=2,borderMode=cv2.BORDER_REPLICATE); a,b=np.percentile(q,(1,99.6)); q=np.clip((q-a)/(b-a),0,1)
    return np.clip(q+.16*(q-blur(q,7))+.14*(q-blur(q,60)),0,1)
def licht(q,cx,cy,a,b,u,v,g=1.15): m=np.exp(-(((X-cx)/a)**2+((Y-cy)/b)**2)); y=np.clip(q,0,1)**g*(u+v*m); return np.clip(y[...,None]*(np.float32((1.03,.99,.95))*(1-m[...,None])+np.float32((.86,.97,1.07))*m[...,None]),0,1)
def korn(c): return c*(1+blur(np.random.default_rng(1).normal(0,1,(H,W)).astype('f4'),1.3)[...,None]*.10)
def links(c,a,b,k=.94): return c*(1-k*np.clip((b-X)/(b-a),0,1)**1.1)[...,None]
def balken(c,t,x,y,hm,sp=2):
    p=int(hm*.17); x1=schrift(np.zeros((H,W,3),'f4'),t,x,y,hm,WEISS,sp)[1]; r=np.zeros((H,W),'f4'); cv2.rectangle(r,(x-p,y-p),(int(x1)-sp+p,y+hm+p),1,-1); c=c*(1-.8*blur(np.roll(r,(12,8),(0,1)),18))[...,None]; c=c*(1-r[...,None])+np.float32(WEISS)*r[...,None]
    m=schrift(np.zeros((H,W,3),'f4'),t,x,y,hm,(1,1,1),sp)[0][...,:1].clip(0,1); print(t,int(x1)); return c*(1-m)+np.float32((.06,.05,.05))*m
# 1: Skorzeny 1943, aşırı yakın, kuru kafa ve yaka kadraj dışı
q=foto('sk43',(68,104,150),7); c=licht(q,2130,850,600,480,.44,.80); c=links(korn(c),760,1560); c=vig(c)
# ışık yalnızca gerçek yaranın üstünde: çizgi fotoğraftan ölçüldü, biçimi değişmez
def linie(p,b): m=np.zeros((H,W),'f4'); cv2.polylines(m,[np.int32(np.float64(p)*8)],False,1,b,cv2.LINE_AA,3); return m
NARBE=[(2075,966),(2105,947),(2140,922),(2175,893),(2215,866),(2250,858),(2290,848),(2318,850)]; NARBE2=[(2050,1122),(2082,1112),(2117,1102)]
GL=np.clip(blur(np.maximum(np.maximum(linie(NARBE,46),linie([(2305,728),(2292,790),(2290,845)],44)),.75*linie(NARBE2,30)),11)*1.15,0,1); LK=np.float32((1.,.97,.90))
c=c.clip(0,1); c=c*(1-.34*(1-np.clip(blur(GL,38)*1.5,0,1)))[...,None]   # yüzün geri kalanı biraz geride
def glut(c,gl,k=1.):   # doku kalır: yalnızca çarpan ışık ve yumuşak hale
    y=c*(1+.55*k*gl[...,None]); y=np.where(y>.72,.72+.28*np.tanh((y-.72)/.28),y)
    for r,v in ((30,.13),(90,.16)): y=1-(1-y)*(1-(blur(gl,r)*v*k)[...,None].clip(0,.6)*LK)
    return y.clip(0,1)
def text1(c): c,_,_=schrift(c,'WARUM',84,430,205,WEISS); return balken(c,'DIESE NARBEN?',84,722,112)
if os.environ.get('KATMAN'):   # canlanan kapak (kapak_canli.py) için katmanlar
    T=text1(np.zeros((H,W,3),'f4')); A=text1(np.ones((H,W,3),'f4'))-T; np.savez(os.environ['KATMAN'],c=(c*65535).astype('u2'),g=(GL*255).astype('u1'),T=T.astype('f2'),A=A.astype('f2')); sys.exit()
ende(text1(glut(c,GL)),'Narben_1')
if os.environ.get('NUR1'): sys.exit()
# 2: portre, yarım yüz karanlıkta, ok yanağa
q=foto('sk_por',(-75,215,455),0); c=licht(q,1960,930,560,460,.36,1.05,1.05); c=links(korn(c),700,1400); c=vig(c)
c,_,_=schrift(c,'WOHER',84,430,205,WEISS); c=balken(c,'DIE NARBEN?',84,722,122); ende(c,'Narben_2')
# 3: 1906 sargılı öğrenci
q=foto('juden06',(145,38,110),4); c=licht(q,1900,700,800,700,.45,.75); c=links(korn(c),500,1300,.85); c=vig(c)
c,_,_=schrift(c,'WARUM',84,430,205,WEISS); c=balken(c,'FREIWILLIG?',84,722,132); ende(c,'Narben_3')
