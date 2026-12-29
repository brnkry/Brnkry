"""Balkenkreuz, neuer Schnitt: Klips, Fotos mit Tiefe, Kreuz auf Stahl.
python3 film.py b AUS.jpg SPALTEN t...  |  python3 film.py r AUS.mp4 von bis"""
import sys,os,json,cv2,subprocess,numpy as np
from multiprocessing import get_context
from PIL import Image,ImageDraw,ImageFont
sys.path.append(os.path.dirname(os.path.abspath(__file__))+'/../film')
from foto import Foto
SP='/tmp/claude-0/s/732440802147/scratchpad/'; NEU=SP+'bk/neu/'; HIER=os.path.dirname(os.path.abspath(__file__))
W,H=1920,1080; cv2.setNumThreads(1)
G=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
def Gg(x,s,f=4): return cv2.resize(G(cv2.resize(x,(W//f,H//f),interpolation=3),s/f),(W,H))
kl=lambda x,a=0.,b=1.:float(min(b,max(a,x)))
def ss(t,a,b): x=kl((t-a)/(b-a)); return x*x*(3-2*x)
def s5(t,a,b): x=kl((t-a)/(b-a)); return x*x*x*(x*(6*x-15)+10)
mix=lambda a,b,k:(lambda r:r if isinstance(r,np.ndarray) else float(r))(a+(b-a)*k)
def puls(t,a,b,c,d): return ss(t,a,b)*(1-ss(t,c,d))
def weg(t,K):                                             # weiche Kamerafahrt durch Stuetzpunkte (t, Werte...)
    if t<=K[0][0]: return np.array(K[0][1:],float)
    for a,b in zip(K,K[1:]):
        if t<=b[0]: q=(t-a[0])/(b[0]-a[0]); q=q*q*(3-2*q); return np.array(a[1:],float)*(1-q)+np.array(b[1:],float)*q
    return np.array(K[-1][1:],float)
YY,XX=np.mgrid[0:H,0:W].astype('f4')
VIG=np.clip(1-.36*np.clip(np.hypot((XX/W*2-1)*.95,(YY/H*2-1)*.85)-.5,0,1)**1.3,0,1)[...,None].astype('f4')
SPUR={int(k):np.array(v) for k,v in json.load(open(HIER+'/spur01.json')).items()}

# ---------------------------------------------------------------- Klips
KL={'k01':'/root/.claude/uploads/20fcd4ae-a45e-586b-9e5a-d5e860e017bc/9b3cf513-download.mp4','k04':SP+'bk_mat/up1/04_Turm_hinten_weisses_Kreuz_renkli.mp4','k07':SP+'bk_mat/up1/07_Blick_aus_dem_Panzer_renkli.mp4'}
class Klip:
    def __init__(s,f):
        v=cv2.VideoCapture(f); s.F=[]
        while 1:
            ok,x=v.read()
            if not ok: break
            s.F.append(x)
        s.n=len(s.F); s.h,s.w=s.F[0].shape[:2]; s.c={}; s.d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    def fluss(s,i):
        if i not in s.c:
            q=640/s.w; a,b=[cv2.cvtColor(cv2.resize(x,None,fx=q,fy=q,interpolation=3),6) for x in (s.F[i],s.F[i+1])]; f,g=s.d.calc(a,b,None),s.d.calc(b,a,None)
            yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]].astype('f4'); e=np.abs(f+cv2.remap(g,xx+f[...,0],yy+f[...,1],1)).max(2); m=G((e<1.2).astype('f4'),4); s.c={i:[cv2.resize(x,(s.w,s.h)) for x in (f/q,g/q,m)]}
        return s.c[i]
    def bild(s,x):
        x=kl(x,0,s.n-1.001); i=int(x); k=x-i
        if k<.04: return s.F[i].astype('f4')/255
        if k>.96: return s.F[i+1].astype('f4')/255
        f,g,m=s.fluss(i); yy,xx=np.mgrid[0:s.h,0:s.w].astype('f4'); a=cv2.remap(s.F[i],xx-f[...,0]*k,yy-f[...,1]*k,1,borderMode=1).astype('f4'); b=cv2.remap(s.F[i+1],xx-g[...,0]*(1-k),yy-g[...,1]*(1-k),1,borderMode=1).astype('f4')
        n=s.F[i+(k>.5)].astype('f4'); m=m[...,None]; return ((a*(1-k)+b*k)*m+n*(1-m))/255
    def sicht(s,x,u,v,b,w_=0.):                                 # (u,v) Bildmitte in Quellpixeln, b sichtbare Breite
        b=min(b,s.w); hb=b*9/16; u=kl(u,b/2,s.w-b/2); v=kl(v,hb/2,s.h-hb/2); z=W/b; A=np.float32([[z,0,W/2-u*z],[0,z,H/2-v*z]]); A=A if not w_ else (cv2.getRotationMatrix2D((W/2,H/2),float(np.degrees(w_)),1)@np.vstack([A,[0,0,1]])).astype('f4'); o=cv2.warpAffine(s.bild(x),A,(W,H),flags=2,borderMode=1)
        r=max(1.2,z*.8); o=np.clip(o+.45*(o-G(o,r)),0,1.2); return o,(lambda px,py:(W/2+(px-u)*z,H/2+(py-v)*z,z))
K={}
def klip(n):
    if n not in K: K[n]=Klip(KL[n])
    return K[n]

# ---------------------------------------------------------------- Kreuz hervorheben (wie in den frueheren Filmen: Umgebung dunkler, Zeichen leuchtet)
def hervor(o,P,k,dunkel=.62,licht=.5,ab=.50):
    """P = Liste (x,y,Breite,Staerke) auf dem Bildschirm"""
    k=float(k)
    if k<=0: return o
    hell=o.min(2); m=np.zeros((H,W),'f4'); hof=m.copy()
    for x,y,b,s in [tuple(map(float,q)) for q in P]:
        if s<=0: continue
        r=b*.60; f=np.clip(1.15-np.maximum(np.abs(XX-x),np.abs(YY-y))/r,0,.15)/.15*s; m=np.maximum(m,np.clip((hell-ab)/.16,0,1)*f); hof=np.maximum(hof,np.exp(-((XX-x)**2+(YY-y)**2)/(2*(b*1.15)**2))*s)
    m=G(m,1.2)[...,None]; g=o.mean(2,keepdims=True); um=(g+(o-g)*.45)*np.array([1.06,1.,.95],'f4')*(1-dunkel*(1-.72*hof[...,None])); q=o*(1-k)+um*k
    q=q*(1-m*k)+m*k*(o*.35+np.array([.72,.70,.67],'f4')); m0=m[...,0]*k; return q+(Gg(m0,16)*licht+Gg(m0,60)*licht*.9)[...,None]*np.array([1.,.97,.92],'f4')

# ---------------------------------------------------------------- Stahlplatte
PL={}
def platte():
    if not PL:
        z=np.load(NEU+'platte.npz'); PL.update({k:z[k] for k in z}); PL['MD']=np.dstack([PL['M'],PL['D'][...,0],PL['D'][...,1]]); del PL['M'],PL['D']
        for k in ('n','A','MD','T'): PL[k+'2']=cv2.resize(PL[k],None,fx=.5,fy=.5,interpolation=3)
    return PL
def rot(ax,ay,az):
    c,s=np.cos,np.sin; return np.array([[1,0,0],[0,c(ax),-s(ax)],[0,s(ax),c(ax)]])@np.array([[c(ay),0,s(ay)],[0,1,0],[-s(ay),0,c(ay)]])@np.array([[c(az),-s(az),0],[s(az),c(az),0],[0,0,1]])
def stahl(ax,ay,az,ox,oy,z,lx,ly,lz,kraft=1.6,amb=.42,mw=0,mh=0,tw=0,th=0,scharf=330.,kreuz=0.,N=None):
    """Kamera schaut auf Plattenpunkt (Kreuzmitte+ox,+oy) aus Abstand z; Lampe lx,ly,lz relativ zur Kreuzmitte"""
    q=1.35; w,h=int(W*q),int(H*q); f=2200*q; r=rot(ax,ay,az); cx,cy=1920.,1440.
    Hm=np.array([[f,0,w/2],[0,f,h/2],[0,0,1.]])@np.column_stack([r[:,0],r[:,1],[0,0,z]])@np.array([[1,0,-cx-ox],[0,1,-cy-oy],[0,0,1.]])
    if N is not None: C=np.array([[1,0,w/2],[0,1,h/2],[0,0,1.]]); S=np.eye(3); S[:2,:2]=N; Hm=C@S@np.linalg.inv(C)@Hm
    p=platte(); half=f/z<.62; e='2' if half else ''; M=Hm@np.diag([2.,2.,1.]) if half else Hm
    wp=lambda x:cv2.warpPerspective(x,M,(w,h),flags=1,borderMode=cv2.BORDER_REFLECT_101)
    n=(wp(p['n'+e]).astype('f4')-128)/127; A=(wp(p['A'+e]).astype('f4')/255)**2; MD=np.dstack([wp(p['MD'+e][...,:3]),wp(p['MD'+e][...,3:])]).astype('f4')/255; ao=MD[...,0]*1.2; kr=MD[...,1]; pa=MD[...,2]
    g=np.linalg.inv(Hm); Y,X=np.mgrid[0:h,0:w].astype('f4'); den=g[2,0]*X+g[2,1]*Y+g[2,2]; px=((g[0,0]*X+g[0,1]*Y+g[0,2])/den).astype('f4'); py=((g[1,0]*X+g[1,1]*Y+g[1,2])/den).astype('f4')
    nz=np.sqrt(np.clip(1-n[...,0]**2-n[...,1]**2,.05,1)); Lx,Ly=lx+cx-px,ly+cy-py; d=np.sqrt(Lx*Lx+Ly*Ly+lz*lz); lX,lY,lZ=Lx/d,Ly/d,lz/d; nl=np.clip(n[...,0]*lX+n[...,1]*lY+nz*lZ,0,1); fall=(1700/d)**2
    au=np.array([cx+ox,cy+oy,0.])-r.T@np.array([0,0,z])*np.array([1,1,1]); vx,vy,vz=au[0]-px,au[1]-py,abs(au[2]); dv=np.sqrt(vx*vx+vy*vy+vz*vz); hx,hy,hz=lX+vx/dv,lY+vy/dv,lZ+vz/dv; hn=np.sqrt(hx*hx+hy*hy+hz*hz); nh=np.clip((n[...,0]*hx+n[...,1]*hy+nz*hz)/hn,0,1)
    ex=np.where(pa>.5,18,42).astype('f4'); sp=np.power(nh,ex)*(ex+8)/25*(.055+.25*kr+.02*(1-pa))
    o=A*((nl*fall*kraft*ao)[...,None]*np.array([.90,.98,1.05],'f4')+(np.array([.40,.33,.28],'f4')*amb)*ao[...,None])+(sp*fall*kraft/1.6)[...,None]*np.array([.92,.97,1.],'f4')
    if kreuz>0: o=o*(1-.55*kreuz*(1-pa))[...,None]+(pa*kreuz*.30)[...,None]
    un=np.clip((np.abs(r[2,0]*(px-cx-ox)+r[2,1]*(py-cy-oy))-scharf)/(z*.24),0,1)*3*q; lv=[o,G(o,2.2*q),G(o,5*q),Gg_(o,11*q)]; un=un/q; R=np.zeros_like(o)
    for i in range(4): R+=lv[i]*np.clip(1-np.abs(np.clip(un,0,3)-i),0,1)[...,None]
    o=R; L_=MD[...,3]*(np.clip((mw*1290-(px-(cx-640)))/30,0,1)) + MD[...,4]*(np.clip((mh*1290-(py-(cy-640)))/30,0,1))
    T=wp(p['T'+e]).astype('f4')/255; L_=np.clip(L_+T[...,0]*tw+T[...,1]*th,0,1); 
    if mw or mh: o=o*(1-.35*G(L_,7))[...,None]*(1-L_[...,None])+np.array([.95,.93,.90],'f4')*L_[...,None]
    o=cv2.resize(o,(W,H),interpolation=3); he=np.clip(o-.75,0,1); o=o+.35*Gg(he,14)+(.10+.5*kreuz)*Gg(he,60); return np.clip(np.clip(o,0,None)*1.25/(1+.32*np.clip(o,0,None)),0,1)**(1/2.2)
def Gg_(x,s): h,w=x.shape[:2]; return cv2.resize(G(cv2.resize(x,(w//4,h//4),interpolation=3),s/4),(w,h))

# ---------------------------------------------------------------- Schrift
FN={}
def schrift(g,w=600):
    if (g,w) not in FN:
        f=NEU+f'saira{w}.ttf'
        if not os.path.exists(f):
            from fontTools.ttLib import TTFont; x=TTFont(HIER+f'/../../../fonts/saira-condensed-latin-{w}-normal.woff'); x.flavor=None; x.save(f)
        FN[g,w]=ImageFont.truetype(f,g)
    return FN[g,w]
def zeile(o,t,a,e,gross,klein='',x=118,y=838):
    k=puls(t,a,a+.45,e-.4,e)
    k=float(k)
    if k<=0: return o
    im=Image.new('L',(W,H)); d=ImageDraw.Draw(im); d.text((x+26,y),gross,font=schrift(78,700),fill=255)
    if klein: d.text((x+28,y+88),klein,font=schrift(44),fill=225)
    o=o*(1-.50*k*np.exp(-(((XX-x-230)/560)**2+((YY-y-70)/170)**2)**1.3))[...,None]
    m=np.array(im).astype('f4')/255; s=schrift(78,700).getbbox(gross)[2]+320; m*=np.clip((ss(t,a,a+.6)*s*1.25-(XX-x))/160,0,1)*(1-ss(t,e-.4,e)); h=int((150 if klein else 92)*s5(t,a-.05,a+.35)); b=np.zeros((H,W),'f4'); b[y+8:y+8+h,x:x+5]=1-ss(t,e-.4,e)
    o=o*(1-.55*Gg(np.maximum(m,b),18)*1.6).clip(.4,1)[...,None]; o=o*(1-m[...,None])+m[...,None]*.96; return o*(1-b[...,None])+b[...,None]*np.array([.98,.83,.62],'f4')

# ================================================================ Szenen
C1=SPUR[1]; C2=SPUR[2]; M1=np.array(json.load(open(HIER+'/mass01.json')))   # M1: Mitte x,y, Breite, Hoehe
def sp(P,x): return [float(np.interp(x,range(len(P)),P[:,c])) for c in range(3)]
# Die Kamera faehrt ganz an das Kreuz heran; dort wird es zum Kreuz auf Stahl: gleicher Ort, gleiche Groesse, aufrecht
def sm(x): return [float(np.interp(x,range(145),M1[:,c])) for c in range(4)]
def kurve(t,K):                                           # glatte Fahrt durch (t, Breite des Kreuzes auf dem Schirm)
    from scipy.interpolate import PchipInterpolator as P; a=np.array(K,float); return float(np.exp(P(a[:,0],np.log(a[:,1]))(kl(t,a[0,0],a[-1,0]))))
B1=[(0,131),(1,180),(2,275),(3,430),(4.,650),(4.8,770),(6.5,840),(8.35,890),(8.75,790),(9.1,560),(9.5,400),(10.2,318),(11.8,285)]
B2=[(18.6,150),(19.8,166),(21.2,205),(22.4,285),(23.2,420),(23.8,540),(24.6,600),(26.5,618),(29.,634),(32.4,655)]
def x1(t): return 29*t                                    # alle Klips laufen in ihrem echten Tempo
def x4(t): return 70+30*(t-9.0)
def x5(t): return min(143.9,29*(t-18.62))
A4={int(k):np.array(v) for k,v in json.load(open(HIER+'/spur04.json')).items()}
def m4(x):                                                # Klip 04: Mitte des Kreuzes, Richtung und Laenge beider Balken (Pixel)
    a=lambda i:np.hstack([A4[i][:,:2]@np.array([1130.,381])+A4[i][:,2],A4[i][:,:2]@np.array([230.,-23]),A4[i][:,:2]@np.array([24.,223])])
    from scipy.interpolate import PchipInterpolator as P
    if 'm4' not in PL4:
        t=[62,66,70,74,78,82]; Q=[np.mean([a(i+d) for d in (-1,0,1)],0) for i in t]; e=Q[-1]
        for i,cx,cy,b in ((98,1095,357,211),(114,1054,326,191),(130,1034,224,165),(138,1011,208,150),(149,990,172,140)): t.append(i); Q.append(np.hstack([[cx,cy],e[2:]*b/np.hypot(*e[2:4])]))
        PL4['m4']=P(t,np.array(Q))
    return PL4['m4'](kl(x,62,149))
PL4={}
def frontal(t,x,a,e,br,ox,oy,l,**k):                      # Stahlkreuz aufrecht; am Anfang geneigt wie auf dem Turm, dann richtet es sich auf
    _,_,b,h=sm(x); q=s5(t,a,e); return stahl(float(np.arccos(kl(h/b,.6,1)))*(1-q),0,0,ox*q,oy*q,2200*1240/br,*l,**k)
def s1(t):                                                # Kolonne: heran an das weisse Kreuz, die Zeit wird langsamer
    x=x1(t); kx,ky,kb,_=sm(x); q=s5(t,.1,2.6); b=kb*W/kurve(t,B1); o,ort=klip('k01').sicht(x,mix(600,kx,q),mix(380,ky,q),b); X,Y,z=ort(kx,ky); X2,Y2,_=ort(*sp(C2,x)[:2])
    o=fokus(o,(X,Y,kb*z*.95,kb*z*.8),ss(t,2.4,3.4),st=9); o=hervor(o,[(X,Y,kb*z,1)],ss(t,1.0,1.9),dunkel=.62,licht=.45*(1-.6*ss(t,3.3,4.0))); return zeile(o,t,.35,3.2,'POLEN','SEPTEMBER 1939')
def s2(t):                                                # Kreuz auf Stahl: Licht streicht darueber; am Ende faehrt die Kamera schnell zurueck
    l=weg(t,[(3.5,-900,-1000,1300),(5.0,-1500,-700,1050),(7.9,1000,-1150,1350),(10.,1400,-1200,1350)]); q=s5(t,8.45,9.1); N=None
    if q>0: m=m4(max(71.5,x4(t))); b=np.hypot(m[2],m[3]); a=np.arctan2(m[3],m[2]); D=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]); N=np.eye(2)*(1-q)+D@np.column_stack([m[2:4],m[4:6]])/b*q
    return frontal(t,x1(t),4.0,5.6,kurve(t,B1),0,0,l,kraft=1.12,amb=.46,scharf=600,N=N,kreuz=.32*(1-ss(t,4.1,5.2))+.16*puls(t,7.9,8.3,8.4,9.0)+.25*q)
def s3(t):                                                # Kreuz mit der 8 am Turm, die Kamera weicht zurueck
    x=x4(t); m=m4(x); b=float(np.hypot(m[2],m[3])); q=s5(t,9.2,10.9); o,ort=klip('k04').sicht(x,m[0]+30*q,m[1]+150*q,b*W/kurve(t,B1),float(np.arctan2(m[3],m[2]))*(1-s5(t,9.2,10.7))); X,Y,z=ort(m[0],m[1])
    return hervor(o,[(X,Y,b*z*1.02,1)],1-ss(t,9.5,10.6),dunkel=.45,licht=.12,ab=.70)
def s3b(t):                                               # Gefecht: der Panzer im Feld wird zum Ziel
    x=30*(t-11.17); q=s5(t,12.3,15.6); a=x/30; zx=float(np.interp(a,TX,TY1)); zy=float(np.interp(a,TX,TY2)); o,ort=klip('k07').sicht(x,mix(960,zx,q),mix(540,zy-20,q),mix(1900,1000,q)); X,Y,z=ort(zx,zy+22); k=ss(t,13.0,13.6)
    o=fokus(o,(X,Y,210*z,130*z),ss(t,12.7,14.0),st=9); f=np.exp(-(((XX-X)/(330*z))**2+((YY-Y)/(220*z))**2)); o=o*(1-.38*k*(1-f))[...,None]
    return o
# Panzer im Feld (Quellsekunden -> Pixel 1920x1080)
TX=[0,.44,1.5,1.8,2.0,2.2,2.4,2.6,2.9,3.1,3.3,3.5,3.9]; TY1=[405,575,570,585,705,925,1110,1170,1130,1130,1030,995,1000]; TY2=[570,600,665,645,610,625,640,660,640,640,640,645,665]
FT={}
def s4(t):                                                # Foto mit Tiefe: dunkelgrauer Panzer, das Kreuz ist schon von weitem zu sehen
    if 'pz4' not in FT: FT['pz4']=Foto('pz4',(.46,.42,.96),(.315,.40,.40),tx=(120,-70),dol=(-.06,.24),fo=.5,un=(3,10),li=.15)
    p=(t-14.7)/4.5; p=mix(p,s5(t,14.7,19.2),.55); o,_,ort=FT['pz4'].bild(p); X,Y,k=ort(.3005,.3925); b=.0345*FT['pz4'].w*k; return hervor(o,[(X,Y,b*.92,1)],ss(t,16.5,17.4),dunkel=.55,licht=.5)
def fokus(o,P,k,st=9.):                                  # Schaerfe liegt auf dem Ziel, alles andere wird weich; P = (x,y,Radius x,Radius y)
    if k<=0: return o
    d=np.sqrt(((XX-P[0])/P[2])**2+((YY-P[1])/P[3])**2); u=np.clip((d-1)/1.1,0,1); u=u*u*(3-2*u)*k*3; lv=[o,G(o,st*.28),Gg(o,st*.62,2),Gg(o,st*1.15,4)]; r=0
    for i in range(4): r=r+lv[i]*np.clip(1-np.abs(u-i),0,1)[...,None]
    return r
def s5_(t):                                               # Kolonne in echtem Tempo: heran, die Schaerfe wandert auf das Kreuz, dann in den Stahl
    x=x5(t); kx,ky,kb,_=sm(x); q=s5(t,18.8,22.4); o,ort=klip('k01').sicht(x,mix(620,kx,q),mix(360,ky,q),kb*W/kurve(t,B2)); X,Y,z=ort(kx,ky); X2,Y2,_=ort(*sp(C2,x)[:2]); r=s5(t,20.4,23.0); an=ss(t,19.7,20.6)
    o=fokus(o,(X+12*z*(1-r),Y+10*z*(1-r),mix(330,58,r)*z,mix(260,48,r)*z),ss(t,20.4,22.4),st=10)
    return hervor(o,[(X,Y,kb*z,1)],an,dunkel=mix(.50,.36,r),licht=.45*(1-.6*ss(t,23.0,23.6)))
def s6(t):                                                # das Kreuz als Zielpunkt, dann 40 x 40 cm
    l=weg(t,[(23.,-900,-1000,1300),(25.4,-300,-1200,1250),(28.5,-1300,-1100,1400),(32.4,-700,-1250,1500)])
    return zeile(frontal(t,x5(t),23.6,25.2,kurve(t,B2),180*s5(t,25.2,27.6),105*s5(t,25.2,27.6),l,kraft=1.45,scharf=600,mw=s5(t,29.75,30.6),mh=s5(t,28.2,29.05),th=ss(t,28.75,29.1),tw=ss(t,30.3,30.65),kreuz=.32*(1-ss(t,23.7,24.2))+.42*puls(t,24.2,24.5,24.9,25.7)),t,26.2,28.1,'PANZER II','TURM, VORDERSEITE')
def zoomweich(o,k,c=(.5,.5)):                             # Bewegungsunschaerfe zur Mitte
    k=float(k)
    if k<=0: return o
    a=o.copy(); n=16
    for i in range(1,n): z=1+k*i/n; a+=cv2.warpAffine(o,np.float32([[z,0,W*c[0]*(1-z)],[0,z,H*c[1]*(1-z)]]),(W,H),flags=1,borderMode=1)
    return a/n
SZ=[(0,s1,'',0),(3.98,s2,'iris',.62),(9.32,s3,'iris',.74),(11.44,s3b,'reiss',.40),(14.88,s4,'weich',.44),(18.84,s5_,'tauch',.44),(23.48,s6,'iris',.40)]
def zentrum(j,t):                                         # wo das Zeichen beim Uebergang steht
    return (W/2,H/2)
def ueber(A,B,art,p,d,t,c=(W/2,H/2)):
    """Uebergang von A nach B, p = 0..1"""
    q=p*p*(3-2*p); bogen=float(np.sin(np.pi*p))
    if art=='gleich_': return A*(1-q)+B*q
    if art=='iris':                                       # das neue Bild waechst aus dem Zeichen nach aussen, vorn laeuft ein schmaler Lichtsaum
        rd=np.hypot(XX-c[0],(YY-c[1])*1.12); wl=np.arctan2(YY-c[1],XX-c[0]); wk=np.clip(rd/420,0,1); wk=wk*wk*(3-2*wk); rd=rd+wk*(46*np.sin(wl*3+1.3)+22*np.sin(wl*7+t)); e=p*p*(1.6-.6*p); w=170+330*e; r=-w+e*(1300+2*w); m=np.clip((r-rd)/w+.5,0,1); m=(m*m*(3-2*m))[...,None]; s=np.exp(-((rd-r)/(w*.42))**2)[...,None]*bogen*.16
        return zoomweich(A,.05*bogen,(c[0]/W,c[1]/H))*(1-m)+B*m+s*np.array([1.,.96,.90],'f4')
    if art=='licht':                                      # ein Lichtstreif zieht schraeg durch das Bild und nimmt das alte mit
        x=(XX+.36*YY)/(W+.36*H); e=-.28+1.56*q; m=np.clip((e-x)/.20+.5,0,1); m=(m*m*(3-2*m))[...,None]; A=np.roll(A,int(-46*q),1) if 0 else A; s=np.exp(-((x-e)/.085)**2)[...,None]*bogen; return A*(1-m)+B*m+s*np.array([.40,.37,.34],'f4')*(.35+(A*(1-m)+B*m))
    if art=='tiefe':                                      # durch das alte Bild hindurch in das neue
        z=1+.55*q*q; a=cv2.warpAffine(A,np.float32([[z,0,W/2*(1-z)],[0,z,H/2*(1-z)]]),(W,H),flags=1); a=zoomweich(a,.22*q); y=1.16-.16*q; b=cv2.warpAffine(B,np.float32([[y,0,W/2*(1-y)],[0,y,H/2*(1-y)]]),(W,H),flags=1); s=14*(1-q); b=Gg(b,s) if s>3 else b; k=kl((q-.18)/.64); k=k*k*(3-2*k); return a*(1-k)+b*k
    if art=='rauch':
        from motor import dunstfeld
        n=cv2.resize(dunstfeld(t,11,2.),(W,H),interpolation=1); m=np.clip((q*1.9-.45-n)/.35+.5,0,1)[...,None]; g=np.clip(bogen*1.25*(.35+n),0,.88)[...,None]; o=A*(1-m)+B*m; return o*(1-g)+g*(np.array([.36,.37,.375],'f4')*(.7+.6*n[...,None]))
    if art=='tauch': return zoomweich(A,.5*q)*(1-q)+zoomweich(B,.35*(1-q))*q
    if art=='reiss': n=int(4+230*bogen); f=lambda x,d:cv2.blur(np.roll(x,int(d*W*.18),1),(n*2+1,1)); return f(A,-q)*(1-q)+f(B,1-q)*q
    if art=='weich': s=1+26*bogen; A=Gg(A,s) if s>3 else A; B=Gg(B,s) if s>3 else B; return A*(1-q)+B*q
def rahmen(t):
    if len(SZ)<10:
        import teil2; SZ.extend(teil2.ZWEI)
    i=max(j for j in range(len(SZ)) if SZ[j][0]<=t+1e-6)
    for j in (i,i+1):
        if 0<j<len(SZ):
            a,f,art,d=SZ[j]
            if a-d/2<t<a+d/2: return ueber(SZ[j-1][1](t),f(t),art,kl((t-a+d/2)/d),d,t,zentrum(j,t))
    return SZ[i][1](t)
def fertig(t):
    n=int(round(t*25)); o=np.clip(rahmen(t),0,1.3).astype('f4'); o=np.where(o>.85,.85+(1-np.exp(-(o-.85)/.15))*.15,o); g=o.mean(2,keepdims=True); o=(g+(o-g)*.90)*np.array([1.02,1.,.985],'f4')*VIG
    r=np.random.default_rng(n); o=o+G(r.standard_normal((H//2,W//2)).astype('f4'),.6).repeat(2,0).repeat(2,1)[...,None]*.012; return (np.clip(o,0,1)*255+.5).astype('u1')
def stueck(a):
    aus,n0,n1=a; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','25','-i','-','-c:v','libx264','-preset','fast','-crf','17','-threads','1','-pix_fmt','yuv420p',aus],stdin=subprocess.PIPE)
    for n in range(n0,n1): p.stdin.write(fertig(n/25).tobytes())
    p.stdin.close(); p.wait(); print(aus[-9:],flush=True)
def bildchen(t): return cv2.resize(fertig(t),(BR,BR*9//16),interpolation=3)
if __name__=='__main__':
    sys.modules['film']=sys.modules['__main__']; import teil2; SZ.extend(teil2.ZWEI)
    zt=[float(x) for x in sys.argv[4:]] if sys.argv[1]=='b' else [float(sys.argv[3]),float(sys.argv[4])]; frueh=min(zt)<32
    if frueh: platte(); [klip(n) for n in KL if (n!='k07' or 1)]
    teil2.platte0() if max(zt)>31 else 0; teil2.vorrat(zt,sys.argv[1]=='b'); cx=get_context('fork')
    if sys.argv[1]=='b':
        sp_=int(sys.argv[3]); BR=2560//sp_; T=[float(x) for x in sys.argv[4:]]
        with cx.Pool(4) as p: R=p.map(bildchen,T,1)
        for r,t in zip(R,T): cv2.putText(r,f'{t:g}',(6,20),0,.6,(0,255,255),1)
        while len(R)%sp_: R.append(R[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(R[i:i+sp_]) for i in range(0,len(R),sp_)]),[1,92])
    else:
        aus=sys.argv[2]; a,b=int(float(sys.argv[3])*25),int(round(float(sys.argv[4])*25)); d=aus+'.t'; os.makedirs(d,exist_ok=True); J=[(f'{d}/{n:05d}.mp4',n,min(b,n+25)) for n in range(a,b,25)]
        neu=[int(x) for x in sys.argv[5].split(',')] if len(sys.argv)>5 else None                       # nur diese Stuecke (Anfangsbild) neu rechnen
        with cx.Pool(4) as p: p.map(stueck,[j for j in J if neu is None or j[1] in neu],1)
        open(d+'/l.txt','w').write(''.join(f"file '{j[0]}'\n" for j in J)); subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',d+'/l.txt','-c','copy',aus],check=True); print('FERTIG')
