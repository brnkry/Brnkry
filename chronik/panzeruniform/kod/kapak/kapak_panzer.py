# Panzeruniform-Kapaks im Stil der Stahlhelm-Kapaks: python3 kapak_panzer.py KD Quarterback.otf OUT 1|2 [weiss|kasten|rosa]
import sys,os,numpy as np,cv2
KD0,FN0,OD0,NR0=sys.argv[1:5]; VAR=(sys.argv[5:] or ['weiss'])[0]; H0=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../stahlhelm/kod/kapak/kapak_helm.py')
sys.argv=[H0,KD0,KD0,FN0,OD0,'0']; exec(open(H0).read())     # Werkzeuge: figur, schrift, pfeil, lichtkante, vig, ende
def zemin(ad,sx=0,sy=0,z=1.,w=5.,hell=.8,ayna=False):
    """Standbild aus dem eigenen Panzerfilm: unscharf, kalt, dunkel"""
    y=cv2.imread(f'{KD}/{ad}',0).astype('f4')/255; y=y[:,::-1] if ayna else y; k=W/y.shape[1]*z; y=cv2.warpAffine(y,np.float32([[k,0,-sx*k],[0,k,-sy*k]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT); y=blur(y,w); a,b=np.percentile(y,(1,99)); y=np.clip((y-a)/(b-a),0,1)**1.15*.62+.03; n=gur(1000,520,3); return np.clip((y*(1-.35*n)+.08*n)[...,None]*np.float32((1.,.97,.94))*1.15*hell,0,1)
def lampe(c,cx,cy,a=900,b=700,u=.5,v=.75): return c*(u+v*np.exp(-(((X-cx)/a)**2+((Y-cy)/b)**2)))[...,None]
def leucht(c,m,k=1.):
    """gelber Schein um eine Maske"""
    for s,v in ((60,3.2),(24,1.6),(8,.8)): c=1-(1-c.clip(0,1))*(1-(blur(m,s)*v*k).clip(0,.8)[...,None]*HALO)
    return c
def umriss(m,d): e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*d+1,2*d+1)); return blur((cv2.dilate(m,e)-m).clip(0,1),.9)
def leg(ad,sc,win,cx,cy,spiegel=False):
    k=cv2.imread(f'{KD}/{ad}',-1).astype('f4')/255; k=k[:,::-1] if spiegel else k; h,w=k.shape[:2]; M=cv2.getRotationMatrix2D((w/2,h/2),win,sc); M[0,2]+=cx-w/2; M[1,2]+=cy-h/2; s=blur(k,max(.01,.42/sc)) if sc<1 else k; q=cv2.warpAffine(s,M,(W,H),flags=cv2.INTER_AREA); return q[...,:3],q[...,3]
ROSA=np.float32([168,156,207])/255     # Paspel, im Foto gemessen: RGB 207,156,168
AKZ={'weiss':WEISS,'kasten':(.06,.05,.05),'rosa':ROSA}[VAR]; PF=WEISS if VAR!='rosa' else ROSA
_mitte=mitte; mitte=lambda s,hm: int(_mitte(s,hm))
_schrift=schrift
def schrift(c,t,x,y,hm,fg,sp=6):
    """'kasten': zweites Wort schwarz auf hellem Balken"""
    if VAR!='kasten' or fg is WEISS: return _schrift(c,t,x,y,hm,fg,sp)
    _,x1,_=_schrift(np.zeros((H,W,3),'f4'),t,x,y,hm,WEISS,sp); r=np.zeros((H,W),'f4'); p=int(hm*.17); cv2.rectangle(r,(x-p,y-p),(int(x1)-sp+p,y+hm+p),1,-1); s=blur(np.roll(r,(12,8),(0,1)),18); c=c*(1-.8*s)[...,None]; c=c*(1-r[...,None])+np.float32(WEISS)*r[...,None]
    m=(_schrift(np.zeros((H,W,3),'f4'),t,x,y,hm,(1,1,1),sp)[0][...,:1]).clip(0,1); return c*(1-m)+np.float32(fg)*m,x1,y+hm
SILBER=np.float32([1.,.97,.92])
_pfeil=pfeil
def pfeil(*a):
    global AKZ
    v,AKZ=AKZ,PF; r=_pfeil(*a); AKZ=v; return r
def glut(c,m,halo,kern=None,k=1.,r=((60,3.2),(24,1.7),(8,1.))):
    """eigene Farbe des Teils leuchtet: weicher Schein, heller Kern"""
    for q,v in r: c=1-(1-c.clip(0,1))*(1-(blur(m,q)*v*k).clip(0,.85)[...,None]*halo)
    return c if kern is None else c*(1-m[...,None])+kern*m[...,None]
HK=(25,33,24); TK=1.32
FORM=os.environ.get('FORM','')     # story | dik (1080x1920) | post (1080x1080): dieselbe Montage wie Vorschaubild 1
if FORM: W,H={'story':(2160,3840),'dik':(2160,3840),'post':(2160,2160)}[FORM]; X,Y=np.meshgrid(np.arange(W,dtype='f4'),np.arange(H,dtype='f4'))
if NR0=='1':
    sc,dx,dy=.735,1140,-195
    if FORM: sc,dx,dy={'story':(.84,240,830),'dik':(.96,60,790),'post':(.74,640,420)}[FORM]; c=lampe(zemin('bg_2_6.png',300,0,H/W*1.05,4,1.35),W*.55,dy+1500*sc,1300,1300,.6,.6)
    else: c=lampe(zemin('bg_2_6.png',90,190,1.,4,1.35),1200,560,1300,800,.6,.6)
    p=lambda q,ox,oy:[((ox+x*.4667)*sc+dx,(oy+y*.4667)*sc+dy) for x,y in q]
    L=p([(515,195),(338,232),(300,380),(190,800),(215,835),(540,740),(572,700),(698,180),(680,160),(515,195)],200,1810); R=p([(270,390),(264,110),(300,86),(410,160),(600,218),(622,480),(640,790),(610,806),(290,690),(248,660),(270,390)],1270,1810)
    k8=cv2.imread(f'{KD}/p08.png',-1); f8=k8[...,:3].astype('f4')/255; l8=f8.mean(2,keepdims=True); dk=np.clip((.42-l8)/.16,0,1)*np.clip((.22-(f8.max(2,keepdims=True)-f8.min(2,keepdims=True)))/.06,0,1); f8=f8*(1-.42*dk)
    for x0,y0,x1,y1 in ((345,1965,478,2085),(1412,1968,1546,2078)):     # unlesbaren hellen Fleck durch Tuch ersetzen
        z=np.zeros(f8.shape[:2],'u1'); cv2.ellipse(z,((x0+x1)//2,(y0+y1)//2),((x1-x0)//2,(y1-y0)//2),0,0,360,255,-1); u=cv2.inpaint((f8*255).clip(0,255).astype('u1'),z,5,cv2.INPAINT_TELEA).astype('f4')/255; r=blur(np.random.default_rng(2).normal(0,1,f8.shape[:2]).astype('f4'),1.5)[...,None]*.012; z=cv2.GaussianBlur(z.astype('f4')/255,(0,0),4)[...,None]; f8=f8*(1-z)+(u+r)*z
    f8=f8; a8=k8[...,3]*np.clip(np.arange(2048)/170,0,1)[None]; cv2.imwrite(f'{KD}/p08d_{VAR}.png',np.dstack([(f8*255).clip(0,255).astype('u1'),a8.astype('u1')])); c,_=figur(c,f'p08d_{VAR}.png',sc,dx,dy,0,.98,1.18,knack=.55,glanz=.22)
    kr=np.zeros((H,W),'f4'); cv2.circle(kr,(int(1140*sc+dx+HK[0]),int(478*sc+dy+HK[1])),HK[2],1,-1,16); kr=blur(kr,4)[...,None]; c=c*(1-kr)+blur(c,10)*kr
    ro=cv2.imread(f'{KD}/rosa08.png',0); ro[1955:2090,1412:1538]=0
    m=blur(cv2.warpAffine(np.clip(ro.astype('f4')/255*2.2-.3,0,1),np.float32([[sc,0,dx],[0,sc,dy]]),(W,H),flags=cv2.INTER_AREA),1.2); c=glut(c,m,ROSA,ROSA*1.03,.5)
    # Totenkoepfe genau dort und so geneigt, wie die echten auf den Kragenspiegeln sitzen (Fotokoordinaten)
    SAGK=1.26
    for yan,cx,cy in (('r',410,2036),('l',1483,2014)):     # echtes Paar: spiegelbildlich geneigt, gleich gross, Mitte der Paspellinien (wie im Film)
        k=cv2.imread(f'{KD}/rozet_{yan}.png',-1).astype('f4')/255; k[...,:3]*=k[...,3:]; y_,x_=np.nonzero(k[...,3]>.5); o_=(x_.min(),y_.min()); u_=(x_.max(),y_.max()); qx,qy=108*sc/(u_[0]-o_[0]),97*sc/(u_[1]-o_[1]); q=cv2.warpAffine(blur(k,.40/qx),np.float32([[qx,0,cx*sc+dx-qx*(o_[0]+u_[0])/2],[0,qy,cy*sc+dy-qy*(o_[1]+u_[1])/2]]),(W,H),flags=cv2.INTER_LINEAR); a=q[...,3]; s=q[...,:3]/np.maximum(a,.02)[...,None]
        l=np.clip((s.mean(2,keepdims=True)-.05)*1.3,0,1)**.85; m_=a>.9; PQ=np.linspace(0,100,41); lq=np.percentile(l[m_],PQ)
        if yan=='r': HQ=lq
        else: l=np.interp(l,lq+np.arange(41)*1e-6,HQ*SAGK).astype('f4')   # rechter Schädel glänzt genau wie der linke; SAGK gleicht die Vignette aus
        s=l*np.float32([.93,.94,.95]); c=c*(1-.75*blur(np.roll(a,(4,3),(0,1)),3.5))[...,None]; c=c*(1-.35*blur(a,12))[...,None]; c=c*(1-a[...,None])+s*a[...,None]
    if FORM:
        if FORM=='dik': kr=np.zeros((H,W),'f4'); cv2.circle(kr,(int(218*sc+dx),int(2908*sc+dy)),19,1,-1,16); kr=blur(kr,3)[...,None]; c=c*(1-kr)+blur(c,9)*kr     # Brustadler: nur das Hakenkreuz
        c=vig(c)
        if FORM=='post': c,_,y=schrift(c,'WARUM',90,130,190,WEISS); c,_,y=schrift(c,'SCHWARZ?',90,y+84,190,AKZ); c=pfeil(c,(170,1240),(230,1660),(410*sc+dx-150,2050*sc+dy),22,40,108)
        else:
            y0,h1,h2={'story':(480,190,250),'dik':(600,190,250)}[FORM]; c=c*(1-np.clip((Y-2850)/280,0,1)**1.1)[...,None] if FORM=='story' else c
            c,_,y=schrift(c,'WARUM',mitte('WARUM',h1),y0,h1,WEISS); c,_,y=schrift(c,'SCHWARZ?',mitte('SCHWARZ?',h2),y+96,h2,AKZ); c=pfeil(c,(130,1960),(110,2300),(410*sc+dx-170,2030*sc+dy),22,40,108)
        if FORM=='story':
            c,_,_=schrift(c,'HIER KLICKEN',mitte('HIER KLICKEN',78),3140,78,WEISS); m=np.zeros((H,W),'f4'); x0,y0,x1,y1=480,3290,1680,3550
            for a in range(x0,x1,75): m[y0:y0+10,a:a+42]=1; m[y1:y1+10,a:a+42]=1
            for a in range(y0,y1,65): m[a:a+36,x0:x0+10]=1; m[a:a+36,x1:x1+10]=1
            c=c*(1-m[...,None])+np.float32(WEISS)*m[...,None]
        c=cv2.resize((c+RN.normal(0,.010,(H,W,1))).clip(0,1).astype('f4'),(1080,H//2),interpolation=cv2.INTER_AREA); cv2.imwrite(f"{OD}/{dict(story='Panzeruniform_Story_Bild',dik='Panzeruniform_Facebook_9x16',post='YouTube_Post_Panzer_DE')[FORM]}.jpg",(c*255).astype('u1'),[1,94]); sys.exit()
    c=vig(c); c,_,y=schrift(c,'WARUM',84,190,190,WEISS); c,_,y=schrift(c,'SCHWARZ?',84,y+(62 if VAR!='kasten' else 84),190,AKZ)
    c=pfeil(c,(520,1030),(830,1275),(1222,1262),20,38,100); ende(c,'Panzer_1_Warum_schwarz_'+VAR)
if NR0=='2':
    sc,dx,dy=1.17,215,-285; t=cv2.imread(f'{KD}/tuch_echt.jpg').astype('f4')/255; t=cv2.warpAffine(t,np.float32([[sc,0,dx],[0,sc,dy]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    g=t.mean(2,keepdims=True); rosa=np.clip((t[...,2]-t[...,1]-.10)/.08,0,1); rosa=blur(rosa,3)[...,None]; c=(g*np.float32((1.03,1.,.97))*2.0)*(1-rosa)+np.clip(t*1.35,0,1)*rosa
    k=cv2.imread(f'{KD}/kopf_echt.png',-1).astype('f4')/255; n=700; T=cv2.getRotationMatrix2D((575,575),-23,n/1150); T[:,2]+=(1384-575,748-575); a=cv2.warpAffine(blur(k[...,3],.8),np.float32([[sc*T[0,0],sc*T[0,1],sc*T[0,2]+dx],[sc*T[1,0],sc*T[1,1],sc*T[1,2]+dy]]),(W,H),flags=cv2.INTER_AREA)
    b=zemin('bg_5_2.png',0,250,1.,5,.9); u=np.clip((X-(1330-(Y-700)*.42))/60,0,1)
    m=blur(cv2.warpAffine(np.uint8(rosa[...,0]>.45),np.float32([[1,0,0],[0,1,0]]),(W,H)).astype('f4'),2); g3=g; n,lb,st,_=cv2.connectedComponentsWithStats((m>.3).astype('u1')); m=m*np.isin(cv2.dilate(lb.astype('u2'),np.ones((9,9))),[i for i in range(1,n) if st[i,4]>9000])
    c=c*np.clip((X-60)/520,.12,1)[...,None]
    c=lampe(c,1760,640,820,640,.45,.8); c=vig(c*(1-.55*np.clip((1400-X)/700,0,1))[...,None])
    kord=np.clip((g3*1.9)[...,0],0,1)[...,None]; c=glut(c,m,ROSA,None,.26); c=c*(1-m[...,None])+(ROSA*(.62+.50*kord).clip(0,1.06)).clip(0,1)*m[...,None]
    c=glut(c,a,SILBER,None,.45,((26,1.2),(9,1.))); s=np.clip(t*1.30,0,1); s=s+(s-blur(s,3))*.5; s=s*.45+s.mean(2,keepdims=True)*np.float32([1.03,1.,.97])*.55; c=c*(1-a[...,None])+s*a[...,None]; e=umriss(a,5); c=c*(1-e[...,None])+np.float32([1.,.99,.97])*e[...,None]
    SP=os.environ.get('SPRACHE','de')
    if SP=='de': c,_,y=schrift(c,'WARUM',84,240,205,WEISS); c,_,y=schrift(c,'TOTENKOPF?',84,y+(62 if VAR!='kasten' else 84),156 if VAR!='kasten' else 146,AKZ,sp=2)
    else:
        t1,h1,t2,h2={'en':('WHY A',195,'SKULL?',178),'es':('¿POR QUÉ UNA',118,'CALAVERA?',160),'pt':('POR QUE UMA',126,'CAVEIRA?',180)}[SP]; c,_,y=schrift(c,t1,84,240,h1,WEISS); c,x_,y=schrift(c,t2,84,y+84,h2,AKZ,sp=2); print(SP,'Breite',x_)
    c=pfeil(c,(770,800),(960,985),(1296,868),20,38,100); ende(c,'Panzer_2_Totenkopf_'+VAR+('' if SP=='de' else '_'+SP.upper()))
