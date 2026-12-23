# Kısım 5 dokuları: python3 hazirla5.py IMG V3D HB26.png [adlar]   (biçimler: ABD 1943 el kitabı s. 21, 22, 25)
import sys,json,numpy as np,cv2; from concurrent.futures import ProcessPoolExecutor as PE
import hazirla2 as Z; _sv=Z.save; Z.save=lambda nm,al,ht,k=3.:_sv(nm,al,ht.astype(np.float32),k); H=Z.H; A=Z.A; G=Z.G; GR=(.016,.047,.037); FG=(.082,.086,.090); SI=(.46,.47,.45)
H.P.update(hb22=(G+'hb1943_s22_astsubaylar.jpg',(10,10,1382,2221),2900,1),of=(G+'nara/nara_subay_esirler_1944.jpg',(110,560,3130,2060),1700,0),wn=(G+'nara/nara_esirler_gemide_winkel.jpg',(170,190,3020,2380),2000,0))
sm=lambda e,w=3:np.clip(e/w+.5,0,1)
def cloth(h,w,rng,c): q=Z.wool(h,w,rng); a=np.zeros((h,w,3),np.float32); a[:]=c; return a*(.55+1.1*np.clip(q+.35,0,1.4))[...,None],.16+.10*q,q
def over(al,ht,m,c,hh,sh=14,k=.6):   # m maskeli katmanı gölgesiyle bindirir
    s=np.roll(cv2.GaussianBlur(m.astype(np.float32),(0,0),sh),(int(sh*.8),int(sh*.55)),(0,1)); al=al*(1-k*s*(1-m))[...,None]; return al*(1-m[...,None])+c*m[...,None],(ht*(1-m)+hh*m).astype(np.float32)
def tresse(u,v,hw,c=SI):   # Unteroffizierstresse: baklava desenli dokuma; u boyuna, v enine (-hw..hw)
    L=hw*1.5; r=np.abs(((u/L)%1)-.5)*2+np.abs(v)/hw*.95; ri=.5+.5*np.cos(r*2*np.pi*2.); wv=.5+.5*np.sin(u*2*np.pi/7.)*np.sin(v*2*np.pi/7.); ed=sm(np.abs(v)-hw*.86,3)
    t=np.clip(.30+.55*ri*(1-ed)+.62*ed*(.6+.4*np.sin(u*2*np.pi/9.)),0,1); return np.stack([x*(.42+.62*t)*(.86+.2*wv) for x in c],-1),.50+.07*t+.035*wv
def knopf(al,ht,x,y,cx,by,rng):
    h,w=x.shape; r=np.hypot(x-cx,y-by); b=sm(92-r); g=cv2.GaussianBlur(rng.random((h,w)).astype(np.float32),(0,0),3.2); g=(g-g.mean())/g.std()
    return over(al,ht,b,np.repeat((.40+.03*g)[...,None],3,-1),.62+.34*np.sqrt(np.clip(1-(r/96)**2,0,1))+.012*g*(r<74)-.05*np.exp(-((r-78)/5)**2),12,.7)
def mk(nm,r,g=None): z=np.zeros_like(r); cv2.imwrite(A+nm+'_m.png',np.clip(np.dstack([z,z if g is None else g,r])*255,0,255).astype(np.uint8))
def kragen():
    """Yaka yarısı: kt0 = şeritli yaka, kt = aynısı + Tresse (G kanalı = kenar boyunca ilerleme)."""
    rng=np.random.default_rng(21); h,w=1500,2400; y,x=np.mgrid[0:h,0:w].astype(np.float32); al,ht,_=cloth(h,w,rng,FG); c,hc,q=cloth(h,w,rng,GR)
    n=np.hypot(1050,190); e1=((x-420)*1050+(y-200)*190)/n; yb=1255+.00002*(x-1200)**2; e2=yb-y; e3=y-(190-.03*(x-420)); e=np.minimum(np.minimum(e1,e2),e3); m=sm(e)
    al,ht=over(al,ht,m,c*(1-.35*np.exp(-(np.clip(e,0,99)/12)**2))[...,None],.40+.10*q+.05*np.sqrt(np.clip(e/40,0,1)),24,.7)
    P=cv2.imread(A+'gk.png')[130:1070,310:2080]; N=cv2.imread(A+'gk_n.png')[130:1070,310:2080]; Mk=cv2.imread(A+'gk_m.png',0)[130:1070,310:2080]; W=1130; Hh=round(W*940/1770); X0,Y0=610,390
    r=lambda a:cv2.resize(a,(W,Hh),interpolation=cv2.INTER_AREA); f=np.zeros((h,w),np.float32); f[Y0+8:Y0+Hh-8,X0+8:X0+W-8]=1; f=cv2.GaussianBlur(f,(0,0),5)[...,None]
    pa=np.zeros((h,w,3),np.float32); pa[Y0:Y0+Hh,X0:X0+W]=(r(P)[...,::-1]/255.)**2.2; pn=np.zeros((h,w,3),np.float32); pn[...]=(255,128,128); pn[Y0:Y0+Hh,X0:X0+W]=r(N); mm=np.zeros((h,w),np.float32); mm[Y0:Y0+Hh,X0:X0+W]=r(Mk)/255.
    def out(nm,a,b,g):
        a=a*(1-f)+pa*f; Z.save(nm,a,b); nn=cv2.imread(A+nm+'_n.png')*(1-f)+pn*f; cv2.imwrite(A+nm+'_n.png',nn.astype(np.uint8)); mk(nm,mm,g)
    L1=np.hypot(1050,190); u1=np.clip(((y-200)*1050-(x-420)*190)/n,0,L1); u2=L1+np.clip(x-230,0,2200); fr=(e1<e2).astype(np.float32); g=np.clip((u1*fr+u2*(1-fr))/(L1+2170),0,1); out('kt0',al,ht,None)
    hw=62; v=np.where(fr>0,e1,e2)-26-hw; tm=sm(hw-np.abs(v))*sm(e3-4); t,b=tresse(np.where(fr>0,u1,u2),v,hw); ln=np.abs(e1-e2)/1.41; t*=(1-.55*np.exp(-(ln/3)**2))[...,None]; a2,h2=over(al,ht,tm,t,b+.12,10,.55); out('kt',a2,h2,g); return 'kt',dict(w=w,h=h)
CX,R,TOP,BOT=800,330,130,1770
def dist(x,y): return np.where(y<TOP+R,R-np.hypot(x-CX,y-TOP-R),R-np.abs(x-CX))
def basis(rng,h=2000,w=1600):   # omuz kumaşı + kol dikişi
    y,x=np.mgrid[0:h,0:w].astype(np.float32); al,ht,_=cloth(h,w,rng,FG); a2,h2,_=cloth(h,w,np.random.default_rng(5),tuple(c*.92 for c in FG)); s=sm(y-BOT-4); al,ht=over(al,ht,s,a2,h2+.12*np.sqrt(np.clip((y-BOT)/60,0,1)),16,.6); return y,x,al,ht
def klappen():
    """s0 düz, su Tresse altta açık, sc dört yanı kapalı. R = biye, G = Tresse ilerlemesi."""
    rng=np.random.default_rng(11); y,x,al,ht=basis(rng); h,w=x.shape; d=dist(x,y); low=sm(BOT-y); pat=sm(d)*low; c,_,q=cloth(h,w,rng,GR); al,ht=over(al,ht,pat,c,.40+.10*q,22,.7)
    pi=sm(40-d)*pat; tw=.5+.5*np.sin((x+y)*2*np.pi/9.); dm=np.sqrt(np.clip(1-((d-20)/22)**2,0,1)); al=al*(1-pi[...,None])+((.42+.14*tw)*(.7+.3*dm))[...,None]*pi[...,None]; ht=ht*(1-pi)+(.40+.20*dm+.02*tw)*pi
    an=np.arctan2(x-CX,TOP+R-y); LL=BOT-TOP-R; AR=np.pi*.5*(R-110); u=np.where(y>TOP+R,np.where(x<CX,TOP+R-y-AR,y-TOP-R+AR),an*(R-110)); U=(u+LL+AR)/(2*(LL+AR)); hw=64; v=d-52-hw; tm=sm(hw-np.abs(v))*pat; by=TOP+R-10
    def out(nm,a,b,g=None): a,b=knopf(a,b,x,y,CX,by,np.random.default_rng(3)); mk(nm,pi,g); return Z.save(nm,a,b)
    out('s0',al,ht); t,b=tresse(u,v,hw); a1,h1=over(al,ht,tm,t,b,9,.5); out('su',a1,h1,np.clip(U,0,1))
    v2=(BOT-y)-2-hw; bm=sm(hw-np.abs(v2))*sm(d-44); di=(d-52)-(BOT-y-2); b2=bm*sm(di*1.0,3); t2,bb=tresse(x-CX,v2,hw); t2=t2*(1-.55*np.exp(-(di/4)**2))[...,None]; a2,h2=over(a1,h1,b2,t2,bb,9,.5); out('sc',a2,h2,np.clip((x-CX+R)/(2*R),0,1)); return 's0',dict(w=w,h=h)
def stern():
    """Dienstgradstern: vier köşeli, kabartmalı; ss gümüş, sg altın (şeffaf)."""
    n=420; y,x=np.mgrid[0:n,0:n].astype(np.float32)-n/2+.5; r=np.abs(x)+np.abs(y); a=np.arctan2(y,x); R0=165; m=sm((R0-r)/1.41); ray=np.abs(np.cos(a*8)); f=np.clip(1-r/R0,0,1); rim=np.exp(-((r-R0+13)/8)**2); ce=sm(30-np.hypot(x,y))
    ht=.35+.42*f+.045*ray*(1-ce)*sm(r-34)*sm(R0-26-r)+.05*rim+.10*np.sqrt(np.clip(1-(np.hypot(x,y)/32)**2,0,1)); to=(.62+.30*ray*(1-ce)+.12*rim); s=np.roll(cv2.GaussianBlur(m,(0,0),13),(13,8),(0,1))*.75
    for nm,c in(('ss',(.60,.61,.59)),('sg',(.80,.52,.16))):
        al=np.stack([k*to for k in c],-1)*m[...,None]; Z.save(nm,al,ht*m,3.); im=cv2.imread(A+nm+'.png'); cv2.imwrite(A+nm+'.png',np.dstack([im,(np.maximum(m,s*(1-m))*255).astype(np.uint8)]))
    return 'ss',dict(w=n,h=n)
def aermel():
    """Kol işaretleri: a1 Oberschütze (yıldız ayrı konur), a2 bir Winkel, a3 iki Winkel."""
    h=w=1500; y,x=np.mgrid[0:h,0:w].astype(np.float32); cx=750; rng=np.random.default_rng(31); base=cloth(h,w,rng,FG); c,_,q=cloth(h,w,rng,GR)
    st=lambda e:.5*np.exp(-((e-15)/3.)**2)
    d=390-np.hypot(x-cx,y-750); al,ht=over(base[0],base[1],sm(d),c*(1-st(d))[...,None],.34+.10*q-.05*st(d),18,.65); Z.save('a1',al,ht)
    ha=np.radians(33); ya,yt=1210,330; ax=np.abs(x-cx); e=(ya-y)*np.sin(ha)-ax*np.cos(ha); u=(ya-y)*np.cos(ha)+ax*np.sin(ha); pm=sm(np.minimum(e,y-yt)); a0,h0=over(base[0],base[1],pm,c,.34+.10*q,18,.65); hw=52
    def chev(al,ht,e0): v=e-e0-hw; t,b=tresse(u,v,hw,(.52,.53,.51)); t=t*(1-.5*np.exp(-(ax/3)**2))[...,None]; return over(al,ht,sm(hw-np.abs(v))*sm(y-yt-16),t,b,8,.5)
    a,b=chev(a0,h0,24); Z.save('a2',a,b); a,b=chev(a,b,24+2*hw+16); Z.save('a3',a,b); return 'a1',dict(w=w,h=h)
def spiess():
    """Unterärmel mit zwei Tressenringen. co0 ringsiz, co halkalı (G = sırayla sarılma)."""
    h,w=1700,1700; y,x=np.mgrid[0:h,0:w].astype(np.float32); rng=np.random.default_rng(41); al,ht,q=cloth(h,w,rng,FG); hw=560-.03*(y-850); X=np.clip((x-850)/hw,-1,1); cu=52*(1-np.sqrt(1-X**2)); yy=y+cu
    fo=sum(a*np.sin((x*.004*k+yy*.0065*j+p)) for k,j,p,a in((1,1,0,.5),(2,-1.3,1.7,.35),(.7,2.1,3.,.3))); fo=cv2.GaussianBlur(fo.astype(np.float32),(0,0),30)*(1-ss_(900,1150,yy)); ht=ht+fo*1.1
    ed=sm(yy-1010); a2,h2,_=cloth(h,w,np.random.default_rng(42),FG); al,ht=over(al,ht,ed,a2,h2+.10*np.sqrt(np.clip((yy-1010)/30,0,1)),14,.6); al=al*(1-.62*np.exp(-((yy-1002)/7)**2)-.18*np.exp(-np.clip(1002-yy,0,999)/22)*(yy<1002))[...,None]   # Aufschlag
    s=np.arcsin(X)*560; mk('co0',np.zeros((h,w),np.float32)); Z.save('co0',al,ht); g=np.zeros((h,w),np.float32); T=52
    for i,yc in enumerate((640,830)): v=yy-yc; t,b=tresse(s,v,T); al,ht=over(al,ht,sm(T-np.abs(v)),t,b,10,.5); r=np.abs(v)<95; g[r]=(.5*i+.5*((X+1)/2))[r]
    mk('co',np.zeros((h,w),np.float32),g); return Z.save('co',al,ht)
ss_=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def offkragen():
    """Offizierslitze: von Hand gestickt, zwei gepolsterte Silberstege je Litze, Waffenfarbe dazwischen."""
    rng=np.random.default_rng(51); h,w=1200,2400; y,x=np.mgrid[0:h,0:w].astype(np.float32); al,ht,_=cloth(h,w,rng,GR); X1=2060; M=np.zeros((h,w),np.float32); no=cv2.GaussianBlur(rng.random((h,w)).astype(np.float32),(0,0),1.2); no=(no-no.mean())/no.std()
    for cy in(395,805):
        v=y-cy; x0=430; bh=140; cs=25; dx=np.maximum(x0+120-x,0); rr=1-((dx/120)**2.4+(np.abs(v)/bh)**4*(dx>0)); ins=sm(bh-np.abs(v))*sm(rr*60*(dx>0)+99*(dx<=0))*sm(X1-x); c2=(bh+cs)/2; hw=(bh-cs)/2; vv=(np.abs(v)-c2)/hw
        endc=x<x0+140; ex=(x-x0-70)/72; dome=np.where(endc&(np.abs(v)<cs+hw*.9),np.sqrt(np.clip(1-ex**2,0,1)),np.sqrt(np.clip(1-vv**2,0,1))); dome=np.maximum(dome,.12)
        p=(x*1.0+np.abs(v)*.55)/10.5; p=np.where(endc&(np.abs(v)<cs+hw*.9),(y+x*.4)/10.5,p); r=np.sqrt(np.clip(1-(np.abs((p%1)-.5)*2)**2,0,1)); id_=np.floor(p); rn=(np.sin(id_*12.9898)*43758.5453)%1
        m=np.stack([k*(.30+.62*r)*(.80+.28*rn)*(.62+.42*dome) for k in(.86,.86,.83)],-1); al,ht=over(al,ht,ins,m,.42+.34*dome+.05*r+.006*no,14,.7)
        co=sm(cs-np.abs(v))*sm(x-x0-140)*sm(X1-x); tw=.5+.5*np.sin((x*.9+v*1.6)/3.4); al=al*(1-co[...,None])+(.46+.16*tw)[...,None]*co[...,None]; ht=ht*(1-co)+(.47+.13*np.sqrt(np.clip(1-(v/cs)**2,0,1))+.03*tw)*co; M=np.maximum(M,co)
    mk('oc',M); return Z.save('oc',al,ht)
def schnur(o,u,cw=37.):   # Plattschnur: o = şeridin enine konumu, her cw bir kordon
    f=(o/cw)%1; k=np.floor(o/cw); dm=np.sqrt(np.clip(1-(f*2-1)**2,0,1)); tw=.5+.5*np.sin((u+(f-.5)*cw*1.4*np.where(k%2>0,1,-1))*2*np.pi/11.); return np.repeat(((.22+.50*dm)*(.80+.26*tw))[...,None],3,-1)*np.float32([1,1,.97]),.50+.17*dm+.03*tw
def offklappen():
    """ol: Leutnant bis Hauptmann (glatt), oz: Major bis Oberst (geflochten). R = Waffenfarbe altlık."""
    y,x,al0,ht0=basis(np.random.default_rng(61)); h,w=x.shape; q=Z.wool(h,w,np.random.default_rng(62)); un=np.repeat((.50*(.75+.6*np.clip(q+.35,0,1.2)))[...,None],3,-1); by=TOP+R-10; d=dist(x,y); low=sm(BOT-y)
    pat=sm(d)*low; al,ht=over(al0,ht0,pat,un,.34+.08*q,22,.7); an=np.arctan2(x-CX,TOP+R-y); u=np.where(y>TOP+R,np.where(x<CX,TOP+R-y,y-TOP-R),an*200); c,b=schnur(d-34,u); m=sm(d-34)*sm(BOT-6-y); al,ht=over(al,ht,m,c,b,8,.5); mk('ol',pat*(1-m)); Z.save('ol',*knopf(al,ht,x,y,CX,by,np.random.default_rng(3)))
    # üç kollu örgü: x = a sin t, z = b sin 2t; her kol dört kordon
    AA,LM,W2=212,600.,76; best=np.full((h,w),-9.,np.float32); C=np.zeros((h,w,3),np.float32); Hh=np.zeros((h,w),np.float32); cov=np.zeros((h,w),np.float32); y0=by+60
    for k in range(3):
        th=2*np.pi*((y-y0)/LM+k/3.); xc=CX+AA*np.sin(th); sl=AA*2*np.pi/LM*np.cos(th); L=np.sqrt(1+sl**2); o=(x-xc)/L
        for _ in range(3):   # en yakın noktaya düzeltme
            yy=y+(x-xc)*sl/L**2*.9; th2=2*np.pi*((yy-y0)/LM+k/3.); xc2=CX+AA*np.sin(th2); sl2=AA*2*np.pi/LM*np.cos(th2)
        o=np.sign(x-xc)*np.minimum(np.abs(o),np.hypot(x-xc2,y-yy)); z=np.sin(2*th2); mm=sm(W2-np.abs(o))*sm(y-y0+30)*sm(BOT-6-y); c,b=schnur(o+W2,yy*1.25,38.); eg=1-.55*np.exp(-((W2-np.abs(o))/9)**2); up=(mm>.5)&(z>best); C[up]=(c*eg[...,None])[up]; Hh[up]=(b+.10*z)[up]; best[up]=z[up]; cov=np.maximum(cov,mm)
    r=np.hypot(x-CX,y-by); ro=250; c,b=schnur(ro-r,an*170,38.); rm=sm(ro-r); C=C*(1-rm[...,None])+c*rm[...,None]; Hh=Hh*(1-rm)+(b+.14)*rm; cov=np.maximum(cov,rm)
    dt=cv2.distanceTransform((cov<.5).astype(np.uint8),cv2.DIST_L2,5); un_m=cv2.GaussianBlur((cv2.morphologyEx((dt<36).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((91,91),np.uint8))).astype(np.float32),(0,0),3)*low
    al,ht=over(al0,ht0,un_m,un,.34+.08*q,22,.7); al,ht=over(al,ht,cov,C,Hh,9,.6); mk('oz',un_m*(1-cov)); Z.save('oz',*knopf(al,ht,x,y,CX,by,np.random.default_rng(3))); return 'ol',dict(w=w,h=h)
if __name__=='__main__':
    cv2.setNumThreads(1); M=json.load(open(A+'meta.json')); E=dict(kt=['kt0'],s0=['su','sc'],ss=['sg'],a1=['a2','a3'],co=['co0'],ol=['oz']); ks=sys.argv[4:] or ['hb22','wn','of','kragen','klappen','stern','aermel','spiess','offkragen','offklappen']
    with PE(4) as ex: r=[ex.submit(globals()[k]) if k in globals() else ex.submit(H.one,k) for k in ks]; r=[v.result() for v in r]
    for k,v in r:
        for n in [k,*E.get(k,[])]: M[n]=v
    json.dump(M,open(A+'meta.json','w')); print([k for k,_ in r])
