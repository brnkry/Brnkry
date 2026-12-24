from stil import *
K='/tmp/claude-0/s/732440802147/scratchpad/pz/kap/'; ARS='/tmp/claude-0/s/732440802147/scratchpad/pz/ars/'
_g=cv2.imread(K+'sw.jpg',0); _m={k:v for k,v in np.load(K+'mk.npz').items()}
HAUT=[hx('4A2A22'),hx('9A5A38'),hx('D08A52'),hx('EDB278'),hx('FBDDA8')]
TUCH=[hx('0B0B0D'),hx('16171A'),hx('26282C'),hx('3A3D42')]
HEMD=[hx('1C1C20'),hx('45463F'),hx('6C6D60'),hx('8F8F7E')]
def ausschnitt(x0,y0,b,bw,hw):
    """Feld des Portraets (x0,y0,Breite b in Fotopixeln) auf bw x hw Pixel"""
    k=bw/b; M=np.float32([[k,0,-x0*k],[0,k,-y0*k]]); f=lambda a:cv2.warpAffine(a,M,(bw,hw),flags=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
    return f(_g),{n:f(v).astype('f4')/255 for n,v in _m.items()},k
def glatt(g,k,n=3):
    d=max(5,int(17*k)|1)
    for _ in range(n): g=cv2.bilateralFilter(g,min(d,21),30,max(4,14*k))
    return g.astype('f4')/255
def mann(x0,y0,b,bw,hw,haut=HAUT,tuch=TUCH,hemd=HEMD,rosa=ROSA,metall=KNOCHEN,seed=1,am=.05,win=62,gesicht=True,kragen=True):
    g,m,k=ausschnitt(x0,y0,b,bw,hw); q=glatt(g,k)
    if not kragen:   # Heer in Feldgrau: ohne Panzerspiegel, ohne Totenkopf
        c=int((1790-y0)*k); u=np.clip(m['shirt']*3,0,1); u=np.maximum(u,np.clip(m['skin']*3,0,1)); q[c:]=(q*u+(.17+.05*rausch(hw,bw,60,seed))*(1-u))[c:]; m['pink'][c:]=0
    o=flaeche(q,tuch,[.13,.25,.36],seed,win,am*.8)
    ha=flaeche(q,haut,[.24,.40,.55,.70],seed+1,win,am) if gesicht else flaeche(q*.25+.32,haut,[.24,.33,.55,.8],seed+1,win,am)
    ueber(o,flaeche(q,hemd,[.22,.36,.5],seed+2,win,am),np.clip(m['shirt']*2-.5,0,1)); ueber(o,ha,np.clip(m['skin']*3-1,0,1))
    L=linien(q,max(1.6,3.4*k),.016,1.8,seed,44)
    if not gesicht: L=L*(1-np.clip(m['skin']*3-1,0,1))
    ueber(o,TINTE,L); hell=np.clip((q-.60)*9,0,1)*(1-np.clip(m['skin']*4,0,1))*(1-np.clip(m['shirt']*4,0,1)); ueber(o,metall,hell)
    ueber(o,rosa,np.clip(m['pink']*2.2-.3,0,1)); ueber(o,ROT,np.clip(m['cock']*2-.5,0,1)); p=(m['person']>.5).astype('f4'); return o,cv2.GaussianBlur(p,(0,0),1.2)
def strahlen(c0,c1,cx,cy,n=22,seed=5,h=H,w=W,k=.35):
    yy,xx=np.mgrid[0:h,0:w].astype('f4'); a=np.arctan2(yy-cy,xx-cx)/np.pi*n/2+rausch(h,w,30,seed)*.012; m=np.clip((np.sin(a*np.pi*2)*1.0)*9+.5,0,1); o=grund(c0,c0*.90,68,k,seed); ueber(o,grund(c1,c1*.92,68,k,seed+3),m); return o
def bild(p,box,bw,hw,pal,sch,seed=0,sp=False,am=.055,win=62):
    g=cv2.imread(p,0); x,y,b=box; k=bw/b; g=cv2.warpAffine(g,np.float32([[k,0,-x*k],[0,k,-y*k]]),(bw,hw),flags=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC,borderMode=1); g=cv2.createCLAHE(2.2,(4,4)).apply(g); q=glatt(g,1,3); o=flaeche(q,pal,sch,seed,win,am); ueber(o,TINTE,linien(q,3.0,.02,1.8,seed,40)); return o
def schaedel(cx,cy,g,dreh=0,h=H,w=W,seed=0,knochen=True):
    """gezeichneter Kragen-Totenkopf: (Metallmaske, Dunkelmaske), g = Breite in Pixeln"""
    S=4; n=400; a=np.zeros((n,n),'u1'); d=np.zeros((n,n),'u1'); f=lambda m,p,c=255:cv2.fillPoly(m,[np.int32(p)],c,16)
    if knochen:
        for x0,y0,x1,y1 in ((60,258,340,372),(340,258,60,372)):
            cv2.line(a,(x0,y0),(x1,y1),255,26,16)
            for x,y in ((x0,y0),(x1,y1)): s=1 if x>200 else -1; t=1 if y>300 else -1; cv2.circle(a,(x+6*s,y-13),19,255,-1,16); cv2.circle(a,(x+2*s,y+15),19,255,-1,16)
    k=np.zeros((n,n),'u1'); cv2.ellipse(k,(200,150),(112,106),0,0,360,255,-1,16); f(k,[(118,200),(282,200),(262,262),(252,318),(148,318),(138,262)])
    if knochen: d=cv2.dilate(k,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(23,23)))
    a=np.where(d>0,0,a); a=np.maximum(a,k); d=np.where(k>0,0,d)
    cv2.ellipse(d,(152,184),(34,31),-12,0,360,255,-1,16); cv2.ellipse(d,(248,184),(34,31),12,0,360,255,-1,16); f(d,[(200,212),(218,246),(182,246)])
    for x in (166,183,200,217,234): cv2.line(d,(x,272),(x,312),255,6,16)
    M=cv2.getRotationMatrix2D((200,200),dreh,g/300); M[0,2]+=cx-200; M[1,2]+=cy-200; f=lambda m:cv2.warpAffine(m,M,(w,h),flags=cv2.INTER_AREA).astype('f4')/255; return verzug(f(a),1.5,20,seed,.5),verzug(f(d),1.5,20,seed,.5)
def schaedel_an(o,x0,y0,k,ox,oy,metall=KNOCHEN,gr=250):
    """setzt den gezeichneten Schaedel an beide Kragenspiegel (Fotokoordinaten 2048 breit)"""
    h,w=o.shape[:2]
    for px,py,r in ((410,2025,-6),(1482,2025,5)):
        a,d=schaedel((px-x0)*k+ox,(py-y0)*k+oy,gr*k,r,h,w); ueber(o,TINTE,schein(np.maximum(a,d),6*k+3,.05)); ueber(o,metall,a); ueber(o,TINTE,d)
# --- Farbwelt des Films: Schwarz, Stahl, Feldgrau, Nachtblau; Akzente nur Rosa (Waffenfarbe) und Rot
HAUT[:]=[hx('2B1E1E'),hx('6E4B3C'),hx('A67C60'),hx('CDA583'),hx('EACFB0')]
def licht(o,cx,cy,r,f=(.86,.95,1.08),k=.9,rand=.62):
    """kaltes Licht hinter der Figur, dunkle Raender (Grund, vor den Figuren)"""
    h,w=o.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype('f4'); d=np.hypot((xx-cx)/r,(yy-cy)/r); m=np.exp(-d*d); o*=(1-rand+(rand+k)*m)[...,None]*np.array(f,'f4'); return o
def vignette(o,s=.42): h,w=o.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype('f4'); o*=(1-s*np.clip(((xx/w-.5)**2*2.6+(yy/h-.5)**2*1.8)-.12,0,1))[...,None]; return o
def ruhig(o,s=.10): g=o.mean(2,keepdims=True); o[:]=g*s+o*(1-s); return o
import glob
STAHL=[hx('0C0D0F'),hx('1E2224'),hx('3A4140'),hx('616A64'),hx('949C92')]
def panzer(nr,x0,y0,k,ox=0,oy=0,pal=STAHL,sch=(.15,.29,.46,.66),seed=5,haut=False):
    """freigestellter Panzer aus dem Originalfoto (Farbe, Maske) auf der Leinwand"""
    im=cv2.imread(glob.glob(ARS+nr+'_*')[0]); m=cv2.imread(K+f'm{nr}.png',0); M=np.float32([[k,0,ox-x0*k],[0,k,oy-y0*k]]); f=lambda a:cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC)
    im=f(im); m=np.clip((cv2.GaussianBlur(f(m).astype('f4')/255,(0,0),2)-.38)*8+.5,0,1); g=cv2.createCLAHE(1.8,(4,4)).apply(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)); q=glatt(g,1,3); o=flaeche(q,pal,sch,seed,62,.05)
    if haut:
        L=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype('f4'); l=cv2.GaussianBlur(L[...,0],(0,0),3); a=cv2.GaussianBlur(L[...,1],(0,0),4); z=np.zeros_like(l); cv2.fillPoly(z,[np.int32([((x-x0)*k+ox,(y-y0)*k+oy) for x,y in haut[2]])],1); s=np.clip((a-131.5)/2.5,0,1)*np.clip((l-62)/18,0,1)*z; bb=cv2.GaussianBlur(L[...,2],(0,0),3); tu=np.maximum(np.clip((92-l)/14,0,1),np.clip((137.5-bb)/2,0,1)*np.clip((150-l)/20,0,1))*z*(1-s); ueber(o,flaeche(glatt(im[...,1],1,2),[hx('0A0A0C'),hx('17181B'),hx('2C2F34'),hx('474B52')],[.13,.21,.30],seed+2,62,.03),tu); kopf=np.zeros_like(l)
        for x,y,r in haut[3]: cv2.circle(kopf,(int((x-x0)*k+ox),int((y-y0)*k+oy)),int(r*k),1,-1)
        kopf=cv2.GaussianBlur(kopf,(0,0),5)
        # Gesichter: Zeichnung des Fotos bleibt, nur Farbtafel und leichte Schraffur
        t=im[...,1].astype('f4')/255; t=t+.7*(t-cv2.GaussianBlur(t,(0,0),2.2)); t=np.clip(t+strich(H,W,62,30,2.4,seed)*.018,0,1); pt=[0,.22,.42,.62,.85]; ht=np.stack([np.interp(t,pt,[c[i] for c in HAUT]) for i in range(3)],-1).astype('f4'); nt=np.stack([np.interp(t,[0,.2,.5,.9],[c[i] for c in (hx('08080A'),hx('17181B'),hx('6A6E70'),KNOCHEN)]) for i in range(3)],-1).astype('f4')
    ueber(o,TINTE,linien(q,2.6,.02,1.8,seed,40))
    if haut: ueber(o,ht,s); ueber(o,nt*(1-s[...,None])+ht*s[...,None],kopf)
    return o,m
def stelle(o,f,m,innen=15,aussen=12,hell=KNOCHEN):
    if aussen: ueber(o,hell,schein(m,innen+aussen,.12,9))
    ueber(o,TINTE,schein(m,innen,.12,8)); ueber(o,f,m)
def oel(o,mask,n,seed=0,lmax=420,glanz=True,y0=None,breit=(16,40),xb=None):
    """Oel laeuft von der Unterkante einer Maske herab: glatte Faeden mit Tropfen und Glanzkante"""
    r=np.random.default_rng(seed); h,w=mask.shape; f=np.zeros((h,w),'f4'); xs=np.nonzero((mask>.5).any(0))[0]; xs=xs if xb is None else xs[(xs>xb[0])&(xs<xb[1])]
    for i in range(n):
        x=int(xs[int((i+r.uniform(.2,.8))/n*len(xs))]); y=np.nonzero(mask[:,x]>.5)[0]; ya=int(y.max())-14; b=r.uniform(*breit); l=r.uniform(.22,1)**1.4*lmax
        for t in np.linspace(0,1,60): rr=b*(.5+.55*np.exp(-t*7)+.10*np.sin(t*5+i)); cv2.circle(f,(int(x),int(ya+l*t)),int(max(3,rr)),1,-1,16)
        cv2.ellipse(f,(int(x),int(ya+l)),(int(b*.78),int(b*1.15)),0,0,360,1,-1,16)
    return np.clip((cv2.GaussianBlur(f,(0,0),5)-.45)*9+.5,0,1)
def nass(o,m):
    """schwarze nasse Flaeche mit kaltem Glanz oben links"""
    b=cv2.GaussianBlur(m,(0,0),7); gx=cv2.Sobel(b,cv2.CV_32F,1,0,ksize=5)/20; gy=cv2.Sobel(b,cv2.CV_32F,0,1,ksize=5)/20; g=np.clip((gx*.9+gy*.45)*5.5-.35,0,1); F=np.empty_like(o); F[:]=hx('08080A'); ueber(F,hx('A9B4C0'),g*.95); ueber(o,F,m)
