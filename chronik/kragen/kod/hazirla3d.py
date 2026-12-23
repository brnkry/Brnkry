# Kragen 3D: doku hazırlığı. Kullanım: python3 hazirla3d.py IMG_DIR V3D_DIR
import sys,json,numpy as np,cv2
from concurrent.futures import ProcessPoolExecutor as PE
I=sys.argv[1].rstrip('/')+'/'; V=sys.argv[2].rstrip('/')+'/'; A=V+'a/'
G=lambda f:cv2.imread(f,0).astype(np.float32)/255
# ad: (dosya, kırpma x0,y0,x1,y1, hedef yükseklik, düzleştir)
P=dict(
 r38=(I+'r38_title.jpg',(112,6,868,1180),2900,1), r41=(I+'r41_title.jpg',(24,26,826,1300),2900,1),
 drill=(I+'r41p-180.jpg',(84,24,1222,1650),2600,1), gew=(I+'r41p-139.jpg',(70,34,1244,1650),2600,1),
 ehr=(V+'p120-120.png',None,2600,1), hbc=(I+'hb_cover.jpg',(12,12,2155,3334),2600,0),
 hbt=(I+'hb_p5.png',(10,10,1365,2221),2900,1), hbf=(I+'hb_fw.png',(12,12,2000,3290),2900,1),
 hb4=(I+'hb_p4.png',(12,12,2076,3334),2900,1), hbp=(I+'hbp-28.png',(10,10,1382,2221),2900,1),
 garde=(I+'garde.jpg',(70,60,2235,1440),1500,0),
 map=(I+'map_ordu.png',(0,0,3840,2160),2160,0))
def one(k):
    f,c,H,fl=P[k]; a=G(f)
    if k=='ehr':
        s=1819/868.; c=[int(v) for v in (62*s,28*s,800*s,1262*s)]
    x0,y0,x1,y1=c; W0,H0=a.shape[1],a.shape[0]; a=a[y0:y1,x0:x1]
    W=int(round(H*a.shape[1]/a.shape[0]))
    a=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4 if H>a.shape[0] else cv2.INTER_AREA)
    if fl:
        s=cv2.resize(a,(W//8,H//8),interpolation=cv2.INTER_AREA)
        bg=cv2.GaussianBlur(cv2.dilate(cv2.medianBlur(s,5),np.ones((9,9))),(0,0),14); bg=cv2.resize(bg,(W,H))
        n=np.clip(a/np.maximum(bg,.2),0,1.1)
        soft=cv2.GaussianBlur(n,(0,0),1.1); n=n+(n-soft)*.9   # hafif keskinlik
        n=np.clip((n-.30)/((.82 if k in('r38','r41') else .93)-.30),0,1.0); n=n*n*(3-2*np.clip(n,0,1)) if k in('r38','r41','ehr') else n
        shade=bg/np.percentile(bg,80); a=(.055+.765*n)*(np.clip(shade,.6,1.08)**.45)
    elif k=='hbc':
        lo,hi=np.percentile(a,1),np.percentile(a,99.3); a=.03+.66*np.clip((a-lo)/(hi-lo),0,1)**.95
    else: a=np.clip(a,0,1)*.86
    b1=cv2.GaussianBlur(a,(0,0),H*.0032); b2=cv2.GaussianBlur(a,(0,0),H*.0085)
    # tek dokuda üç odak: R keskin, G hafif, B güçlü bulanık
    out=np.stack([b2,b1,a],-1); cv2.imwrite(A+k+'.png',np.clip(out*255+.5,0,255).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,2])
    return k,dict(w=W,h=H,crop=c,src=[W0,H0])
def man():
    im=cv2.imread(I+'fw_col.jpg'); h,w=im.shape[:2]
    m=np.full((h//2,w//2),cv2.GC_PR_BGD,np.uint8); s=cv2.resize(im,(w//2,h//2),interpolation=cv2.INTER_AREA)
    m[:300]=cv2.GC_BGD; m[:, :50]=cv2.GC_BGD; m[:640,:225]=cv2.GC_BGD; m[:600,540:]=cv2.GC_BGD; m[660:,800:]=cv2.GC_BGD
    body=np.array([[245,460],[270,400],[330,350],[430,350],[500,430],[498,560],[480,640],[560,690],[680,760],[740,900],[765,1168],[90,1168],[85,900],[110,780],[240,700],[300,640],[285,560]])
    cv2.fillPoly(m,[body],cv2.GC_FGD)
    cv2.grabCut(s,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
    fg=((m==1)|(m==3)).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(fg); fg=(l==1+st[1:,4].argmax()).astype(np.uint8)
    fg=cv2.morphologyEx(fg,cv2.MORPH_CLOSE,np.ones((9,9)))
    cs,_=cv2.findContours(fg,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); fg=cv2.drawContours(np.zeros_like(fg),cs,-1,1,-1)
    al=cv2.GaussianBlur(cv2.resize(fg*1.,(w,h)),(0,0),2.2)
    y0,y1,x0,x1=1130,1400,560,1010; f=im[y0:y1,x0:x1]; gy=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32)   # yüzdeki toz izleri
    df=np.abs(gy-cv2.medianBlur(f,13).astype(np.float32).mean(-1)); dm=cv2.dilate((df>np.percentile(df,99.93)).astype(np.uint8),np.ones((5,5))); im[y0:y1,x0:x1]=cv2.inpaint(f,dm,4,cv2.INPAINT_TELEA)
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)/255.
    hz=np.zeros((h,w)); hz[560:900,440:1080]=1; hz=cv2.GaussianBlur(hz,(0,0),20)   # ince saç telleri: açık gökte koyuluk
    core=cv2.erode((al>.5).astype(np.uint8),np.ones((61,61))); ring=np.zeros((h,w)); ring[560:1420,430:1120]=1   # baş kenarında kalan parlak gök
    al=al*(1-ring*(1-cv2.GaussianBlur(core*1.,(0,0),6))*np.clip((g-.60)/.08,0,1))
    al=np.clip((al-.45)/.5,0,1)
    al=al.astype(np.float32); al[1335:]=cv2.morphologyEx(al,cv2.MORPH_CLOSE,np.ones((17,17)))[1335:]
    cs,_=cv2.findContours((al>.5).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); ic=cv2.drawContours(np.zeros((h,w),np.uint8),[max(cs,key=cv2.contourArea)],-1,1,-1)
    al=np.maximum(al,cv2.erode(ic,np.ones((13,13))).astype(np.float32))   # yüz içindeki delikler
    T=lambda p:(np.array(p,float)/1.3846+[150,1330])*8
    kr=[[(552,58),(572,62),(566,150),(594,258),(590,285),(560,330),(520,415),(498,428),(498,400),(512,250),(530,130)],
        [(1176,0),(1205,15),(1230,90),(1226,250),(1197,440),(1180,450),(1108,325),(1112,285),(1128,262),(1150,180),(1180,120)]]
    st=[[(70,330),(82,250),(180,150),(345,120),(385,72),(408,74),(408,130),(372,210),(230,265),(95,352)],
        [(1328,75),(1350,48),(1570,62),(1690,160),(1732,210),(1735,292),(1700,292),(1590,235),(1400,175),(1340,130)]]
    z=np.zeros((h,w),np.uint8)
    for p in st+kr: cv2.fillPoly(z,[np.round(T(p)).astype(np.int32)],255,cv2.LINE_AA,3)
    al=np.maximum(al,cv2.GaussianBlur(cv2.erode(z,np.ones((5,5))),(0,0),1.5).astype(np.float32)/255)
    al=np.maximum(al,hz*np.clip((.74-g)/.22,0,1)); al=np.clip(al,0,1)
    dl=cv2.dilate((al>.04).astype(np.uint8),np.ones((25,25)))
    sm=cv2.inpaint(cv2.resize(im,(w//4,h//4)),cv2.resize(dl,(w//4,h//4)),9,cv2.INPAINT_TELEA)
    bg=cv2.resize(sm,(w,h),interpolation=cv2.INTER_CUBIC); d3=dl[...,None]; bg=np.where(d3>0,bg,im)
    bgg=cv2.GaussianBlur(cv2.cvtColor(bg.astype(np.uint8),cv2.COLOR_BGR2GRAY),(0,0),5); cv2.imwrite(A+'man_bg.png',bgg)
    cv2.imwrite(A+'man.png',np.dstack([im,(al*255).astype(np.uint8)]))
    ek=[[(782,712),(850,698),(868,690),(905,680),(962,674),(925,740),(850,828),(812,855),(766,856)]]
    out=[]
    for grp in(ek,st,kr):
        z=np.zeros((h,w),np.uint8)
        for p in grp: cv2.fillPoly(z,[np.round(T(p)).astype(np.int32)],255,cv2.LINE_AA,3)
        out.append(cv2.GaussianBlur(z,(0,0),2.2))
    cv2.imwrite(A+'man_mask.png',np.dstack(out))   # R yaka, G omuz, B kurdele
    v=cv2.cvtColor(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR).astype(float); mm=np.dstack(out).max(-1)[...,None]/255.
    pv=v*(1-mm)+im*mm; pv=pv*(al[...,None]*.75+.25); cv2.imwrite(V+'man_pv.jpg',np.hstack([cv2.resize(pv,(876,1168)),cv2.resize(pv[1330:1990,150:1450],(1300,660)) if 0 else cv2.copyMakeBorder(cv2.resize(pv[1330:1990,150:1450],(1300,660)),0,508,0,0,cv2.BORDER_CONSTANT)]))
    return 'man',dict(w=w,h=h)
def gf():
    """İkinci adam (Gefreiter): kesim, arka plan, arma maskesi (R yaka şeritleri, G kol, B omuz biyesi)."""
    im=cv2.imread(I+'gf_col.jpg'); h,w=im.shape[:2]
    m=np.full((h//2,w//2),cv2.GC_PR_BGD,np.uint8); s=cv2.resize(im,(w//2,h//2),interpolation=cv2.INTER_AREA)
    m[:235]=cv2.GC_BGD; m[:,:150]=cv2.GC_BGD; m[:,745:]=cv2.GC_BGD; m[:560,:305]=cv2.GC_BGD; m[:560,555:]=cv2.GC_BGD
    body=np.array([[335,300],[400,265],[470,275],[525,330],[525,460],[500,520],[520,575],[650,640],[690,760],[715,920],[715,1030],[650,1100],[650,1168],[195,1168],[185,1060],[175,900],[185,740],[215,650],[355,580],[360,500],[335,440]])
    cv2.fillPoly(m,[body],cv2.GC_FGD)
    cv2.grabCut(s,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
    fg=((m==1)|(m==3)).astype(np.uint8); fg=cv2.morphologyEx(fg,cv2.MORPH_OPEN,np.ones((5,5))); n,l,st,_=cv2.connectedComponentsWithStats(fg); fg=(l==1+st[1:,4].argmax()).astype(np.uint8)
    fg=cv2.morphologyEx(fg,cv2.MORPH_CLOSE,np.ones((9,9))); cs,_=cv2.findContours(fg,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); fg=cv2.drawContours(np.zeros_like(fg),cs,-1,1,-1)
    al=np.clip((cv2.GaussianBlur(cv2.resize(fg*1.,(w,h)),(0,0),2.2)-.45)/.5,0,1)
    g0=cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),(0,0),1.5)/255.; sky=(g0>.72).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(sky); big=1+st[1:,4].argmax(); sky=(l==big).astype(np.uint8); sky[1165:]=0
    al=al*(1-np.clip(cv2.GaussianBlur(cv2.dilate(sky,np.ones((5,5)))*1.,(0,0),1.2),0,1)*(np.arange(h)[:,None]<1165))
    f=im[720:1130,680:1040]; gy=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32); df=np.abs(gy-cv2.medianBlur(f,13).astype(np.float32).mean(-1)); dm=cv2.dilate((df>np.percentile(df,99.93)).astype(np.uint8),np.ones((5,5))); im[720:1130,680:1040]=cv2.inpaint(f,dm,4,cv2.INPAINT_TELEA)
    dl=cv2.dilate((al>.04).astype(np.uint8),np.ones((25,25)))
    sm=cv2.inpaint(cv2.resize(im,(w//4,h//4)),cv2.resize(dl,(w//4,h//4)),9,cv2.INPAINT_TELEA); bg=np.where(dl[...,None]>0,cv2.resize(sm,(w,h),interpolation=cv2.INTER_CUBIC),im)
    cv2.imwrite(A+'gf_bg.png',cv2.GaussianBlur(cv2.cvtColor(bg.astype(np.uint8),cv2.COLOR_BGR2GRAY),(0,0),5)); cv2.imwrite(A+'gf.png',np.dstack([im,(al*255).astype(np.uint8)]))
    kr=[[(692,1150),(750,1242),(712,1290),(706,1280),(680,1196)],[(994,1143),(1025,1186),(983,1287),(934,1250)]]
    ar=[[(1314,1845),(1327,1850),(1382,1962),(1437,1826),(1450,1828),(1387,2000),(1377,2000),(1312,1868)]]
    om=[[(392,1290),(405,1262),(440,1244),(540,1238),(585,1212),(597,1180),(584,1168),(603,1170),(606,1190),(590,1224),(545,1249),(440,1254),(410,1270)],[(1143,1166),(1160,1182),(1215,1222),(1290,1258),(1320,1290),(1336,1322),(1326,1322),(1308,1294),(1280,1264),(1205,1228),(1148,1188)]]
    out=[]
    for grp in(kr,ar,om):
        z=np.zeros((h,w),np.uint8)
        for p in grp: cv2.fillPoly(z,[np.array(p,np.int32)],255,cv2.LINE_AA)
        out.append(cv2.GaussianBlur(cv2.dilate(z,np.ones((5,5))),(0,0),2.2))
    cv2.imwrite(A+'gf_mask.png',np.dstack(out[::-1]) if 0 else np.dstack(out)); return 'gf',dict(w=w,h=h)
def litze():
    """Dokuma Doppellitze: albedo (RGB) + yükseklik (A). 2400x1200; iki ayrı şerit, ortada renk çizgisi."""
    rng=np.random.default_rng(4); H,W=1200,2400; y,x=np.mgrid[0:H,0:W].astype(np.float32)
    def fib(n,L,ang0,sp,amp):
        z=np.zeros((H,W),np.float32)
        for _ in range(n):
            a=rng.normal(ang0,sp); L1=rng.uniform(.4,1)*L; px,py=rng.uniform(0,W),rng.uniform(0,H); b=a+rng.normal(0,.8)
            p=np.array([[px,py],[px+np.cos(a)*L1/2,py+np.sin(a)*L1/2],[px+np.cos(a)*L1/2+np.cos(b)*L1/2,py+np.sin(a)*L1/2+np.sin(b)*L1/2]])
            cv2.polylines(z,[np.round(p*8).astype(np.int32)],False,float(rng.uniform(.4,1)*amp),1,cv2.LINE_AA,3)
        return z
    wool=cv2.GaussianBlur(rng.random((H,W)).astype(np.float32),(0,0),3); wool=(wool-wool.mean())/wool.std()*.06
    wool+=cv2.GaussianBlur(fib(26000,46,0,3.2,1),(0,0),.8)*.42+cv2.GaussianBlur(rng.random((H,W)).astype(np.float32)-.5,(0,0),22)*3
    ht=.16+.10*wool; al=np.zeros((H,W,3),np.float32); al[:]=(.040,.105,.082); al*=(.55+1.1*np.clip(wool+.35,0,1.4))[...,None]
    def thread(u,v,dirn):  # u boyuna, v enine: balıksırtı metal iplik
        p=(u+dirn*v*.85)/15.; c=np.abs(((p%1)-.5)*2); r=np.sqrt(np.clip(1-c**2,0,1)); q=(v/11.+np.floor(p)*.5)%1
        return r*(.72+.28*np.sin(np.pi*q)), np.floor(p)
    x0,x1=300,2520
    for cy in(392,808):
        bh=148; cs=34   # yarı genişlik, renk çizgisi yarı genişliği
        dx=np.maximum(x0+70-x,0); inside=(np.abs(y-cy)<bh)&(x>x0)&((dx<=0)|((dx/70)**2.6+(np.abs(y-cy)/bh)**5<1))
        ins=cv2.GaussianBlur(inside.astype(np.float32),(0,0),2.0)
        v=y-cy; t,pid=thread(x,np.abs(v),1.0)
        endc=x<x0+128; t2,_=thread(y,(x-x0)*1.0,1.0); t=np.where(endc&(np.abs(v)<cs*2.0),t2,t)
        rnd=(np.sin(pid*12.9898)*43758.5453)%1
        dome=np.sqrt(np.clip(1-((np.abs(v)-(bh+cs)/2)/((bh-cs)/2+6))**2,0,1)); dome=np.where(endc&(np.abs(v)<cs+8),.9,dome)
        rim=np.exp(-((np.abs(v)-bh+9)/6.)**2)*.5
        hb=.50+.16*dome+.115*t+.05*rim; metal=np.stack([.60*np.ones_like(t),.615*np.ones_like(t),.60*np.ones_like(t)],-1)*(.30+.72*t[...,None])*(.86+.22*rnd[...,None])
        st=(np.abs(v)<cs)&(x>x0+128); s2=cv2.GaussianBlur(st.astype(np.float32),(0,0),2.2)
        tw=.5+.5*np.sin((x*.9+v*1.5)/3.6); hs=.47+.06*tw+.05*np.sqrt(np.clip(1-(v/cs)**2,0,1)); cst=np.stack([.030+.03*tw,.115+.07*tw,.092+.055*tw],-1)
        hb=hb*(1-s2)+hs*s2; metal=metal*(1-s2[...,None])+cst*s2[...,None]
        sh=cv2.GaussianBlur(inside.astype(np.float32),(0,0),16); sh=np.roll(sh,(14,8),(0,1)); al*=(1-.55*sh*(1-ins))[...,None]
        ht=ht*(1-ins)+hb*ins; al=al*(1-ins[...,None])+metal*ins[...,None]
    # dikiş
    for cy in(392,808):
        for sgn in(-1,1):
            for sx in range(x0+60,W,64):
                p=np.array([[sx,cy+sgn*139],[sx+17,cy+sgn*154]]); z=np.zeros((H,W),np.uint8) if 0 else None
                cv2.line(ht,tuple(map(int,p[0])),tuple(map(int,p[1])),.70,5,cv2.LINE_AA)
    ht=cv2.GaussianBlur(ht,(0,0),.9)
    cv2.imwrite(A+'litze.png',np.clip(al[...,::-1]**(1/2.2)*255,0,255).astype(np.uint8)); cv2.imwrite(A+'litze_h.png',np.clip(ht*255,0,255).astype(np.uint8))
    gx=cv2.Sobel(ht,cv2.CV_32F,1,0,ksize=3)*3; gy=cv2.Sobel(ht,cv2.CV_32F,0,1,ksize=3)*3
    n=np.dstack([-gx,gy,np.ones_like(gx)*.8]); n/=np.linalg.norm(n,axis=2,keepdims=True); cv2.imwrite(A+'litze_n.png',np.clip((n[...,::-1]*.5+.5)*255,0,255).astype(np.uint8))
    return 'litze',dict(w=W,h=H)
def desk():
    rng=np.random.default_rng(2); H=W=2048; g=np.zeros((H,W),np.float32)
    for sx,sy,am in((220,3,.5),(90,1.4,.35),(400,14,.8),(12,.8,.18)):
        n=cv2.GaussianBlur(rng.standard_normal((H,W)).astype(np.float32),(0,0),sigmaX=sx,sigmaY=sy,borderType=cv2.BORDER_REFLECT); g+=n/n.std()*am
    y,x=np.mgrid[0:H,0:W].astype(np.float32); wv=cv2.GaussianBlur(rng.standard_normal((H,W)).astype(np.float32),(0,0),160); wv=wv/wv.std()*26
    g=cv2.remap(g,x,y+wv,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); g=(g-g.mean())/g.std()
    a=.17+.045*g
    for yy in(520,1190,1740): a*=1-.75*np.exp(-((y-yy)/3.)**2)
    sc=np.zeros((H,W),np.float32)
    for _ in range(240):
        p=rng.uniform(0,W,2); an=rng.normal(0,.5); L=rng.uniform(20,220); cv2.line(sc,tuple(map(int,p)),tuple(map(int,p+np.array([np.cos(an),np.sin(an)])*L)),float(rng.uniform(.01,.05)),1,cv2.LINE_AA)
    cv2.imwrite(A+'desk.png',np.clip((a+sc)*255,0,255).astype(np.uint8)); return 'desk',dict(w=W,h=H)
def run(k): return dict(man=man,gf=gf,litze=litze,desk=desk).get(k,lambda:one(k))()
if __name__=='__main__':
    cv2.setNumThreads(1); ks=sys.argv[3:] or ['litze','man','gf','desk']+list(P)
    try: M=json.load(open(A+'meta.json'))
    except Exception: M={}
    with PE(4) as ex: M.update(dict(ex.map(run,ks)))
    json.dump(M,open(A+'meta.json','w')); print({k:(v['w'],v['h']) for k,v in M.items()})
