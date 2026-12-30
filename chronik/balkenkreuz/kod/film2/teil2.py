"""Balkenkreuz ab 31,5 s: gemaltes Zeichen auf Stahl (jede Form), 3D-Panzer, Klips, Fotos mit Tiefe, Karten"""
import os,json,glob,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
import film as f
from film import W,H,XX,YY,NEU,SP,HIER,G,Gg,Gg_,kl,ss,s5,mix,puls,weg,hervor,fokus,zeile,rot,schrift,Foto,FT
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
F0=np.float32
# ================================================================ Klips: Bilder als JPEG im Speicher
class KlipJ(f.Klip):
    def __init__(s,p):
        v=cv2.VideoCapture(p); s.J=[]
        while 1:
            ok,x=v.read()
            if not ok: break
            s.J.append(cv2.imencode('.jpg',x,[1,97])[1])
        s.n=len(s.J); s.h,s.w=x0.shape[:2] if (x0:=cv2.imdecode(s.J[0],1)) is not None else (H,W); s.c={}; s.q={}; s.d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); s.F=s
    def __getitem__(s,i):
        if i not in s.q: s.q={k:v for k,v in list(s.q.items())[-3:]}; s.q[i]=cv2.imdecode(s.J[i],1)
        return s.q[i]
U1=SP+'bk_mat/up1/'; DAT={**{k:glob.glob(U1+k+'_*_renkli.mp4')[0] for k in ('05','06','08','09','12','14','15')},**{m:SP+f'bk/m3d/{m}.mp4' for m in ('m0','m1','mr','m2','m3','m4','m5','m6','m7')}}
MA=dict(m0=780,m1=1290,mr=1484,m2=1614,m3=1930,m4=3580,m5=4012,m6=4640,m7=7324)
KJ={}
def kj(n):
    if n not in KJ: KJ[n]=KlipJ(DAT[n])
    return KJ[n]
S2=json.load(open(HIER+'/spur2.json')) if os.path.exists(HIER+'/spur2.json') else {}
def pk(n,x):                                              # verfolgtes Zeichen (geglaettet) bei Klipbild x
    a=[(i,p) for i,p in enumerate(S2[n]) if p]; i=[q[0] for q in a]; P=np.array([q[1] for q in a]); w=np.exp(-((np.array(i)-x)/2.2)**2); w=w if w.sum()>1e-3 else (np.array(i)==min(i,key=lambda q:abs(q-x))).astype(float); return (P*w[:,None]).sum(0)/w.sum()
def drei(n,t):                                            # vorgerenderte 3D-Einstellung
    o=kj(n).bild(int(round(t*25))-MA[n]); return np.clip(o,0,1)
def rauch(o,t,k,seed=1,farbe=(.40,.41,.42),gr=1.):
    from motor import dunstfeld
    d=cv2.resize(dunstfeld(t,seed,1.3,gr),(W,H),interpolation=1); a=np.clip((d-.36)*2.0,0,1)*k; return o*(1-a[...,None])+a[...,None]*F0(farbe)*(.8+.45*d[...,None])
# ================================================================ Stahl mit beliebiger Bemalung
P0={}
def platte0():
    if not P0:
        z=np.load(NEU+'platte0.npz'); P0.update({k:z[k] for k in ('n','A','M','R')})
        for k in ('n','A','M','R'): P0[k+'2']=cv2.resize(P0[k],None,fx=.5,fy=.5,interpolation=3)
    return P0
WS,SW,RT,GE,GR=[F0(x) for x in ((.86,.87,.86),(.014,.013,.013),(.050,.040,.40),(.17,.37,.50),(.112,.099,.090))]
def stahl2(malen,ax,ay,az,ox,oy,z,l,kraft=1.35,amb=.44,scharf=420.,ton=(1,1,1),leucht=0.,un=3.,um=1.,zf=1.36):
    """malen(U,V,rand,strich) -> Liste (Maske, Farbe linear BGR); leucht = Zeichen leuchtet, um = Helligkeit der Umgebung"""
    z=z*zf; q=1.35; w,h=int(W*q),int(H*q); fo=2200*q; r=rot(ax,ay,az); cx,cy=1920.,1440.; p=platte0()
    Hm=np.array([[fo,0,w/2],[0,fo,h/2],[0,0,1.]])@np.column_stack([r[:,0],r[:,1],[0,0,z]])@np.array([[1,0,-cx-ox],[0,1,-cy-oy],[0,0,1.]])
    half=fo/z<.62; e='2' if half else ''; M=Hm@np.diag([2.,2.,1.]) if half else Hm; wp=lambda x:cv2.warpPerspective(x,M,(w,h),flags=1,borderMode=cv2.BORDER_REFLECT_101)
    n=(wp(p['n'+e]).astype('f4')-128)/127; A=(wp(p['A'+e]).astype('f4')/255)**2*F0(ton); MD=wp(p['M'+e]).astype('f4'); RR=wp(p['R'+e]).astype('f4'); ao=MD[...,0]/255*1.2; kr=MD[...,1]/255; ra=(MD[...,2]-128)/24; ch=(RR[...,0]-128)/30; st=(RR[...,1]-128)/30; dr=RR[...,2]/400
    g=np.linalg.inv(Hm); Y,X=np.mgrid[0:h,0:w].astype('f4'); den=g[2,0]*X+g[2,1]*Y+g[2,2]; px=((g[0,0]*X+g[0,1]*Y+g[0,2])/den).astype('f4'); py=((g[1,0]*X+g[1,1]*Y+g[1,2])/den).astype('f4')
    pa=np.zeros((h,w),'f4'); hell=pa.copy(); ab=1-sm(2.75,3.0,ch)
    for m,c in malen(px-cx,py-cy,ra,st):
        m=(m*ab).astype('f4'); c=F0(c); C=c*(1+.05*st)[...,None]*(1-dr[...,None]*F0([.75,.62,.55])*(c.mean()>.3))*(1-.35*kr)[...,None]; A=A*(1-m[...,None])+C*m[...,None]; pa=np.maximum(pa,m); hell=hell*(1-m)+m*float(np.clip((c.min()-.1)/.3,0,1))
    n[...,0]-=cv2.Sobel(pa,5,1,0,ksize=3)*.12; n[...,1]-=cv2.Sobel(pa,5,0,1,ksize=3)*.12
    nz=np.sqrt(np.clip(1-n[...,0]**2-n[...,1]**2,.05,1)); lx,ly,lz=l; Lx,Ly=lx+cx-px,ly+cy-py; d=np.sqrt(Lx*Lx+Ly*Ly+lz*lz); lX,lY,lZ=Lx/d,Ly/d,lz/d; nl=np.clip(n[...,0]*lX+n[...,1]*lY+nz*lZ,0,1); fall=(1700/d)**2
    au=np.array([cx+ox,cy+oy,0.])-r.T@np.array([0,0,z]); vx,vy,vz=au[0]-px,au[1]-py,abs(au[2]); dv=np.sqrt(vx*vx+vy*vy+vz*vz); hx,hy,hz=lX+vx/dv,lY+vy/dv,lZ+vz/dv; hn=np.sqrt(hx*hx+hy*hy+hz*hz); nh=np.clip((n[...,0]*hx+n[...,1]*hy+nz*hz)/hn,0,1)
    ex=np.where(pa>.5,18,42).astype('f4'); sp=np.power(nh,ex)*(ex+8)/25*(.055+.25*kr+.02*(1-pa))
    o=A*((nl*fall*kraft*ao)[...,None]*F0([.90,.98,1.05])+(F0([.40,.33,.28])*amb)*ao[...,None])+(sp*fall*kraft/1.6)[...,None]*F0([.92,.97,1.])
    if um<1: o=o*(um+(1-um)*hell)[...,None]
    if leucht>0: o=o*(1-.5*leucht*(1-pa))[...,None]+(hell*leucht*.30)[...,None]
    if un>0:
        u=np.clip((np.abs(r[2,0]*(px-cx-ox)+r[2,1]*(py-cy-oy))-scharf)/(z*.24),0,1)*un; lv=[o,G(o,2.2*q),G(o,5*q),Gg_(o,11*q)]; R=np.zeros_like(o)
        for i in range(4): R+=lv[i]*np.clip(1-np.abs(np.clip(u,0,3)-i),0,1)[...,None]
        o=R
    o=cv2.resize(o,(W,H),interpolation=3); he=np.clip(o-.75,0,1); o=o+.35*Gg(he,14)+(.10+.5*leucht)*Gg(he,60); return np.clip(np.clip(o,0,None)*1.25/(1+.32*np.clip(o,0,None)),0,1)**(1/2.2)
# ---------------------------------------------------------------- Formen (Abstand, negativ = innen)
def balken(u,v,l=620.,b=165.):
    k=lambda a,c:(lambda qx,qy:np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0))(np.abs(u)-a,np.abs(v)-c); return np.minimum(k(l,b),k(b,l))
def geschwungen(u,v,l=620.,w0=95.,w1=335.,p=1.75):      # Kreuz mit geschwungenen Armen
    def arm(a,c): a=np.abs(a); x=np.clip(a/l,0,1); w=w0+(w1-w0)*x**p; s=(w1-w0)*p*x**(p-1)/l; return np.maximum((np.abs(c)-w)/np.sqrt(1+s*s),a-l)
    return np.minimum(arm(u,v),arm(v,u))
TX={}
def form(n):                                              # Schrift, Stern: Abstandskarte 1200 x 1200, 1 Bildpunkt = 2 Platteneinheiten
    if n not in TX:
        im=Image.new('L',(2400,1200)); d=ImageDraw.Draw(im)
        if n=='stern': d.polygon([(1200+(300 if i%2==0 else 300*.382)*np.sin(i*np.pi/5),600-(300 if i%2==0 else 300*.382)*np.cos(i*np.pi/5)) for i in range(10)],fill=255)
        else: fo=schrift(560,700); x0,y0,x1,y1=fo.getbbox(n); d.text((1200-(x0+x1)/2,600-(y0+y1)/2),n,font=fo,fill=255)
        a=(np.array(im)>127).astype('u1'); TX[n]=(cv2.distanceTransform(1-a,2,5)-cv2.distanceTransform(a,2,5)).astype('f4')
    return TX[n]
def tex(n,u,v,gr=1.): return cv2.remap(form(n),u/(2*gr)+1200,v/(2*gr)+600,1,borderMode=1)*2*gr
ma=lambda d,ra=0,w=2.5:sm(w,-w,d+ra)
def pinsel(u,v,k,reihen=9,l=700.,ra=0):                  # Farbe wird Strich fuer Strich aufgetragen: 0..1
    if k<=0: return np.zeros_like(u)
    if k>=1: return np.ones_like(u)
    hh=2*l/reihen; y=(v+l)/hh+.10*np.sin(u/130.); r=np.clip(np.floor(y),0,reihen-1); e=np.clip(k*(reihen+1.5)-r,0,2.5)/2.5; s=np.where(r%2==0,1,-1); return sm(-40,40,e*2*(l+90)-(l+90)-s*u+ra*26*np.sin(r*3+1)+ra*14)
def bk_(u,v,ra,l=620.,b=165.,rd=50.,ks=1.): return [(ma(balken(u,v,l,b+rd),ra),WS),(ma(balken(u,v,l+3,b),ra)*ks,SW)]      # schwarze Balken, weisse Winkel, Enden offen
def rund(u,v,ra,l=620.,rd=42.): return [(ma(geschwungen(u,v,l+rd*.8,95+rd,335+rd),ra),WS),(ma(geschwungen(u,v,l),ra),SW)]
def cam(t,K): return weg_(t,K)
def weg_(t,K):                                            # stetige Fahrt ohne Halt an den Stuetzpunkten
    from scipy.interpolate import PchipInterpolator as Pi; a=np.array(K,float); return Pi(a[:,0],a[:,1:])(kl(t,a[0,0],a[-1,0]))
# ================================================================ Szenen auf Stahl
def k1(t):                                                # Farbe abkratzen
    def m(u,v,ra,st):
        k=(t-36.45)/1.75; w=ma(balken(u,v),ra); a=u*.82+v*.57; b=-u*.57+v*.82; hh=118.; r=np.floor((b+900)/hh+.12*np.sin(a/90)); e=np.clip(k*13-(r*7%13)*.75,0,2.2)/2.2; s=sm(-30,30,e*2200-1100-np.where(r%2==0,1,-1)*a+40*ra); rest=sm(1.0,1.6,np.abs(st+ra*.4)); return [(w*(1-s*(1-.75*rest)),WS)]
    a=cam(t,[(35.8,.42,-.30,.10,2550),(38.6,.30,-.10,.04,2050)]); return stahl2(m,a[0],a[1],a[2],0,0,a[3],(-900+330*(t-36),-900,900),kraft=1.25)
def k2(t):                                                # Mitte uebermalen, dann das kleine Kreuz
    def m(u,v,ra,st):
        q=s5(t,44.3,45.15); L=[]
        if q<1: L=[(ma(balken(u,v),ra)*(1-pinsel(u,v,q,7)),WS),(ma(balken(u,v,574,119),ra)*pinsel(u,v,s5(t,38.75,40.15),10,620,ra)*(1-pinsel(u,v,q,7)),GE),(ma(balken(u,v,574,119),ra)*pinsel(v,u,s5(t,40.55,41.7),10,620,ra)*(1-pinsel(u,v,q,7)),GR)]
        if q>0: L.append((ma(balken(u,v,215,58),ra)*pinsel(u,v,s5(t,45.15,46.3),6,260,ra),WS))
        return L
    a=cam(t,[(38.,-.16,.40,-.05,2500),(41.8,-.06,.12,-.02,2120),(43.6,.02,-.06,0,2020),(45.3,.08,-.17,.02,1650),(47.8,.12,-.26,.03,1000)]); return stahl2(m,*a[:3],0,0,a[3],(900-260*(t-38),-950,1000),kraft=1.3,leucht=.8*puls(t,42.0,42.5,43.4,44.1)+.7*ss(t,46.5,47.0))
def k4(t):                                                # weisses Kreuz im Streiflicht
    a=cam(t,[(69.4,.62,.52,-.16,2600),(74.6,.40,.24,-.08,2050)]); return stahl2(lambda u,v,ra,st:[(ma(balken(u,v),ra),WS)],*a[:3],-40,0,a[3],(-1700+560*(t-69.5),-500,560),kraft=.72,amb=.33,leucht=.12*ss(t,71.4,72.2))
def k5(t):                                                # aus dem weissen wird das schwarze Kreuz mit weissem Rand
    q=pin=s5(t,86.2,87.4)
    def m(u,v,ra,st): return [(ma(balken(u,v,620,165),ra),WS),(ma(balken(u,v,578,123),ra)*pinsel(u,v,q,10,640,ra),SW)]
    a=cam(t,[(82.6,-.34,-.46,.10,2500),(88.4,-.12,-.08,.02,1980)]); return stahl2(m,*a[:3],0,0,a[3],(1300-420*(t-82.6),-900,900),kraft=1.25,leucht=.45*puls(t,83.4,84.2,85.4,86.4)+.3*ss(t,87.2,87.7))
def k6(t):                                                # Flugzeugkreuz mit geschwungenen Armen
    a=cam(t,[(92.2,.10,.62,-.22,1650),(95.2,.10,.34,-.10,2150),(98.9,.06,.10,-.02,2350)]); return stahl2(lambda u,v,ra,st:rund(u,v,ra),*a[:3],320*(1-s5(t,92.6,95.6)),-150*(1-s5(t,92.6,95.6)),a[3],(-1100+260*(t-92),-1000,1000),kraft=1.45,ton=(.72,1.12,1.02),leucht=.35*puls(t,95.4,96,97.4,98.4))
def k7(t):                                                # Maerz 1918: gerade Balken; auch von weitem zu erkennen
    q=s5(t,101.05,102.1)
    def m(u,v,ra,st): d=geschwungen(u,v,620)*(1-q)+balken(u,v,620,150)*q; e=geschwungen(u,v,652,137,377)*(1-q)+balken(u,v,662,192)*q; return [(ma(e,ra),WS),(ma(d,ra),SW)]
    a=cam(t,[(98.,-.24,-.40,.08,2250),(101.6,-.10,-.10,.02,2150),(103.2,-.04,.02,0,2500),(106,0,.10,-.02,3500)]); return zeile(stahl2(m,*a[:3],0,0,a[3],(900-240*(t-98),-1000,1050),kraft=1.45,ton=(.72,1.12,1.02),leucht=.4*ss(t,102.,102.8)),t,99.0,101.6,'MÄRZ 1918')
def k8(t):                                                # der Name
    a=cam(t,[(125.2,.16,.44,-.10,2350),(129.4,.06,.10,-.02,2150),(132.3,.0,-.12,.02,1950)]); h1=puls(t,129.9,130.3,130.6,131.0); h2=puls(t,130.6,131.0,131.7,132.2)
    def m(u,v,ra,st):
        L=bk_(u,v,ra); qa=np.maximum(np.abs(u)-620,np.abs(v)-165); qb=np.maximum(np.abs(v)-620,np.abs(u)-165); return L+[(ma(qa)*h1*.55,(.62,.55,.48)),(ma(qb)*h2*.55,(.62,.55,.48))]
    return zeile(stahl2(m,*a[:3],-240*(1-s5(t,128.6,130.4)),60*(1-s5(t,128.6,130.4)),a[3],(-1200+400*(t-125),-900,950),kraft=1.35,leucht=.3),t,126.2,129.1,'BALKENKREUZ',x=118,y=880)
def k9(t):                                                # Oktober 1939
    a=cam(t,[(140.,.30,-.42,.10,2300),(144.7,.10,-.10,.02,1850)]); return zeile(stahl2(lambda u,v,ra,st:[(ma(balken(u,v),ra),WS)],*a[:3],-200,40,a[3],(-1300+480*(t-140),-820,820),kraft=1.15,um=1-.35*ss(t,142,144)),t,140.5,143.7,'OKTOBER 1939')
def k10(t):                                               # schwarz mit weissen Winkeln; dann ohne Schwarz
    q=s5(t,157.0,158.2)
    def m(u,v,ra,st): z=balken(u,v,440,118); w=ma(balken(u,v,437,154),ra)*(1-ma(z,ra)); return [(w,WS),(ma(z,ra)*(1-pinsel(u,v,q,8,460,ra)),SW)]
    a=cam(t,[(153.2,-.10,.46,-.08,1900),(157,-.04,.12,-.02,1560),(161.4,.04,-.20,.03,1420)]); return stahl2(m,*a[:3],0,0,a[3],(1000-240*(t-153),-900,900),kraft=1.4,zf=1.2,leucht=.55*puls(t,154.0,154.5,155.6,156.4)+.2*ss(t,158.4,159.2))
OL=(.55,1.05,.98)
def stern(t,u,v,ra,ver=0.): 
    w=ma(tex('stern',u,v,.98),ra); k=kl((t-225.35)/1.0); k=k*k*(3-2*k); L=[(w,WS)]
    if k>0: r=np.hypot(u,v); a=(np.arctan2(u,-v)+np.pi*2)%(2*np.pi); L.append((ma(np.abs(r-700)-34,ra)*(sm(.05,-.05,a-k*6.4)),WS))
    return L
def k11(t):                                               # Stern in der Ferne wie ein Kreuz; 1943 kommt der Kreis
    fern=puls(t,219.7,221.3,222.9,223.9); a=cam(t,[(219.,.06,.26,-.04,2300),(221.6,.04,.12,-.02,5600),(222.8,.03,.06,-.01,5900),(225.4,.0,-.04,0,2500),(227.5,-.03,-.14,.02,2300)]); o=stahl2(lambda u,v,ra,st:stern(t,u,v,ra),*a[:3],0,0,a[3],(-900+200*(t-219),-1000,1200),kraft=1.35,ton=OL,leucht=.5*fern+.3*ss(t,226.0,226.6),un=3*(1-fern))
    if fern>.02: s=24*fern; o=o*(1-min(1,s/2))+Gg(o,max(s,2.2),2)*min(1,s/2)
    return zeile(o,t,223.9,226.6,'1943')
def k12(t):                                               # auch dieses Zeichen wird stumpf gemacht
    def m(u,v,ra,st):
        L=stern(300,u,v,ra); q=s5(t,228.4,230.4); L=[(x*(1-.94*pinsel(u,v,q,9,760,ra)),c) for x,c in L]; return L
    a=cam(t,[(226.6,.36,.42,-.12,2700),(230.6,.14,.12,-.03,2350),(234.2,.04,-.06,0,2150)]); return stahl2(m,*a[:3],0,0,a[3],(1100-260*(t-226.6),-900,900),kraft=1.3,ton=OL,um=1-.3*ss(t,231,233))
SA=(1.30,2.05,2.60)
def ziffern(n,u,v,ra,h,rand,x=0.):
    L=[]; d=tex(n,u-x,v,h)
    if rand>0: L.append((ma(d-26*rand,ra),WS))
    return L+[(ma(d,ra),RT)]
def k13(t):                                               # 1 - 3 - 1
    T=[(-385,241.7,243.9),(0,244.15,246.2),(385,246.3,248.6)]; k=[puls(t,a,a+.35,b,b+.3) for _,a,b in T]; ge=max(k)
    def m(u,v,ra,st):
        L=[]
        for (x,_,_),c,kk in zip(T,'131',k): e=1-.72*ge*(1-kk); L=[(ma(tex(c,u-x,v,.92)-30,ra),WS*e)]+L+[(ma(tex(c,u-x,v,.92),ra),RT*(e+.35*kk))]
        return L
    fx=-355*k[0]+355*k[2]; a=cam(t,[(237.6,.10,.44,-.06,3000),(241.,.05,.16,-.02,2500),(249.2,.02,-.16,.02,2250)]); o=stahl2(m,*a[:3],.30*(-355*ss(t,241,242.2)+355*ss(t,244,244.9)+355*ss(t,246,247)),0,a[3],(-1100+190*(t-238),-1000,1100),kraft=1.3,ton=SA,zf=1.12,leucht=.35*ge)
    o=zeile(o,t,241.8,244.05,'1. KOMPANIE'); o=zeile(o,t,244.2,246.25,'3. ZUG'); return zeile(o,t,246.35,248.6,'1. PANZER')
def k14(t):                                               # R vorn: Stab des Regiments
    k=ss(t,249.3,249.8)
    def m(u,v,ra,st):
        L=[]
        for x,c in ((-450,'R'),(25,'0'),(425,'1')): e=1 if c=='R' else 1-.7*k; L=[(ma(tex(c,u-x,v,.92)-30,ra),WS*e)]+L+[(ma(tex(c,u-x,v,.92),ra),RT*(e+.4*k*(c=='R')))]
        return L
    a=cam(t,[(248.3,.06,-.44,.07,2650),(253.1,.02,-.08,.01,2100)]); return zeile(stahl2(m,*a[:3],-190,0,a[3],(1000-380*(t-248.4),-900,1000),kraft=1.35,ton=SA,zf=1.12,leucht=.3*k),t,249.5,252.4,'STAB DES REGIMENTS')
def k15(t):                                               # Tiger 131: grosse Ziffern mit Rand, dann kleiner und ganz rot
    q=s5(t,269.75,270.9); r=1-s5(t,270.7,271.6)
    a=cam(t,[(263.6,-.06,.42,-.05,2700),(268.4,-.02,.10,-.01,2500),(271.6,.02,-.06,.01,2250),(275.3,.04,-.18,.02,1950)]); return zeile(stahl2(lambda u,v,ra,st:ziffern('131',u,v,ra,mix(1.05,.72,q),r),*a[:3],0,0,a[3],(1200-230*(t-263.6),-1000,1050),kraft=1.35,ton=SA,zf=1.12,leucht=.35*puls(t,265.4,266,267.2,268)),t,272.3,274.8,'2001')
def k16(t):                                               # Bundeswehr: geschwungene Arme, Enden offen
    def m(u,v,ra,st): d=geschwungen(u,v,620); return [(ma(np.maximum(geschwungen(u,v,900,137,335+(335-95)*((900/620)**1.75-1)+42),np.maximum(np.abs(u),np.abs(v))-618),ra),WS),(ma(d,ra),SW)]
    a=cam(t,[(281.8,0,0,0,3600),(283.6,.04,.12,-.02,2350),(287.4,.10,.34,-.08,2150)]); return stahl2(m,*a[:3],0,0,a[3],(-1000+330*(t-282),-1000,1100),kraft=1.45,ton=(.55,1.12,.95),leucht=.35*puls(t,282.8,283.4,285,286))
def k17(t):                                               # Kompromiss: im Licht gut zu sehen, im Dunkeln verschwindet es
    hl=mix(.45,1.35,s5(t,290.0,291.3))*(1-.80*s5(t,292.2,293.6)); a=cam(t,[(286.6,.34,-.40,.10,2500),(290.6,.12,-.10,.03,2250),(294.2,.04,.06,0,2600)]); return stahl2(lambda u,v,ra,st:bk_(u,v,ra),*a[:3],0,0,a[3],(-1200+330*(t-286.6),-900,900),kraft=hl,amb=.40*(1-.45*s5(t,292.2,293.6)),leucht=.35*puls(t,290.6,291.2,291.9,292.8))
# ================================================================ Fotos
FD=dict(pz4nah=((.52,.50,.96),(.655,.45,.56),dict(tx=(90,-60),dol=(-.05,.22),fo=.6,un=(2,8),li=.15)),
 bf110=((.50,.50,.97),(.60,.44,.66),dict(tx=(140,-90),dol=(-.04,.16),fo=.7,un=(0,5),li=.1)),
 F1=((.40,.52,.95),(.60,.58,.52),dict(tx=(110,-70),dol=(-.05,.24),fo=.55,un=(2,8),li=.18)),
 F2=((.50,.52,.97),(.44,.56,.60),dict(tx=(-100,80),dol=(-.05,.22),fo=.6,un=(2,7),li=.18)),
 F5=((.52,.52,.97),(.60,.40,.60),dict(tx=(100,-70),dol=(-.05,.22),fo=.6,un=(2,7),li=.18)),
 F4=((.52,.52,.95),(.66,.42,.56),dict(tx=(-90,70),dol=(-.05,.22),fo=.6,un=(2,7),li=.18)),
 F3=((.52,.50,.95),(.34,.50,.58),dict(tx=(-100,80),dol=(-.05,.22),fo=.6,un=(2,7),li=.18)),
 schnee=((.42,.52,.97),(.58,.46,.76),dict(tx=(18,-14),dol=(-.01,.03),fo=.55,un=(2,6),li=.15)),
 T34=((.50,.50,.97),(.36,.32,.56),dict(tx=(-120,80),dol=(-.05,.22),fo=.5,un=(1,6),li=.15)),
 F6=((.52,.50,.95),(.46,.50,.66),dict(tx=(100,-70),dol=(-.05,.22),fo=.6,un=(2,6),li=.15)),
 familie=((.52,.52,.96),(.44,.44,.62),dict(tx=(-90,60),dol=(-.05,.20),fo=.6,un=(2,6),li=.12)),
 F7=((.50,.50,.96),(.434,.425,.30),dict(tx=(110,0),dol=(-.05,.20),fo=.6,un=(2,5),li=.10)))
def foto(n,p):
    if n not in FT:
        for k in list(FT)[:-1]: del FT[k]
        a,b,kw=FD[n]; FT[n]=Foto(n,a,b,**kw)
    return FT[n].bild(p)
def zart(o,P,k,dunkel,licht,weiss=1):                             # wie hervor, aber nur die duennen hellen Striche des Zeichens leuchten (kein Himmel, keine Gesichter)
    m=np.zeros((H,W),'f4'); hof=m.copy(); hell=o.min(2)
    for x,y,b,s in P:
        r=b*.62; x0,x1,y0,y1=[int(np.clip(v,0,g)) for v,g in ((x-r*1.6,W),(x+r*1.6,W),(y-r*1.6,H),(y+r*1.6,H))]; hof=np.maximum(hof,np.exp(-((XX-x)**2+(YY-y)**2)/(2*(b*1.05)**2))*s)
        if x1-x0<20 or y1-y0<20: continue
        c=G(hell[y0:y1,x0:x1],max(.6,b/260)); q=max(1,int(b/150)); c=cv2.resize(c,None,fx=1/q,fy=1/q,interpolation=3); n=max(3,int(.17*b/q))|1; h=c-cv2.morphologyEx(c,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(n,n))); h=cv2.resize(np.clip((h-.10)/.14,0,1),(x1-x0,y1-y0)); f_=1-np.clip((np.maximum(np.abs(XX[y0:y1,x0:x1]-x),np.abs(YY[y0:y1,x0:x1]-y))/r-.80)/.2,0,1); m[y0:y1,x0:x1]=np.maximum(m[y0:y1,x0:x1],h*f_*s)
    if not weiss:                                         # rauer Untergrund: nur ein Lichtkegel auf dem Zeichen
        g=o.mean(2,keepdims=True); hf=hof[...,None]; return o*(1-k)+k*((g+(o-g)*(.45+.4*hf))*(1-dunkel*(1-hf))*(1+.42*hf))
    m=G(m,1.); m0=m*k; m=m[...,None]; g=o.mean(2,keepdims=True); um=(g+(o-g)*.45)*F0([1.06,1.,.95])*(1-dunkel*(1-.72*hof[...,None])); q=o*(1-k)+um*k; q=q*(1-m*k*.85)+m*k*.85*F0([.98,.97,.95]); return q+(Gg(m0,14)*licht*.8+Gg(m0,50)*licht*.7)[...,None]*F0([1.,.97,.92])
def pf(t,a,b,m=.5): p=(t-a)/(b-a); return mix(kl(p),s5(t,a,b),m)
def fo(n,a,b,Z=(),m=.5,licht=.5,dunkel=.55,gl=None):     # Z: (u,v,Breite im Foto, von, voll, bis, aus)
    def g(t):
        p=pf(t,a-.3,b+.3,m) if gl is None else gl(t); o,_,ort=foto(n,p); q=[]; ks=0.
        for u,v,br,*z in Z:
            k=ss(t,z[0],z[1])*(1-(ss(t,z[2],z[3]) if len(z)>2 else 0)); ks=max(ks,k)
            if k>0: X,Y,s=ort(u,v); q.append((X,Y,br*FT[n].w*s,k))
        return zart(o,[(x,y,w,s/ks) for x,y,w,s in q],ks,dunkel,licht,n in ('pz4nah','bf110','F1','F7')) if ks>0 else o
    return g
s_pz=fo('pz4nah',47.38,52.56,[(.683,.435,.060,48.4,49.2)])
s_bf=fo('bf110',74.18,77.88,[(.772,.412,.075,75.6,76.3)],dunkel=.35)
s_f1=fo('F1',87.96,92.64,[(.481,.595,.085,88.3,89.0),(.773,.583,.12,89.9,90.6)],dunkel=.5)
s_f2=fo('F2',105.56,109.28,[(.333,.602,.10,107.0,107.6),(.548,.624,.10,107.0,107.6)])
_f5=fo('F5',109.28,116.9,[(.533,.304,.17,115.0,115.6)],licht=.35)
s_f5=lambda t:zeile(_f5(t),t,112.6,115.0,'A7V','DEUTSCHER KAMPFWAGEN, 1918')
s_f4=fo('F4',116.9,119.64,[(.715,.397,.12,118.5,119.0)],licht=.35)
s_f3=fo('F3',119.64,125.58,[(.317,.514,.085,123.0,123.7)],dunkel=.5)
s_sc=fo('schnee',194.46,204.18,m=.35)
s_t34=fo('T34',204.18,214.46,[(.271,.257,.085,205.6,206.4,209.6,210.4),(.271,.257,.085,213.2,213.8)],m=.35)
def s_t34b(t): o=s_t34(t); k=puls(t,209.8,210.8,212.9,213.6); g=o.mean(2,keepdims=True); return o*(1-k)+k*(g*.55+.02)*F0([1.10,1.,.92])
_f6=fo('F6',260.14,263.98); s_f6=lambda t:zeile(_f6(t),t,260.4,263.4,'TUNESIEN 1943','EIN TIGER DERSELBEN ABTEILUNG')
s_fam=fo('familie',274.92,279.08,m=.3)
_f7=fo('F7',279.08,282.5,[(.4345,.4235,.03,281.0,281.7)],m=.75,dunkel=.45); s_f7=lambda t:zeile(_f7(t),t,279.9,281.9,'BUNDESWEHR','SEIT 1956')
# ================================================================ Klips
def sicht(n,x,u,v,b): return kj(n).sicht(kl(x,0,kj(n).n-1.01),u,v,b)
def c05(t):
    x=29.97*(t-131.86)+31; X0,Y0,B0=pk('05',x); q=s5(t,131.9,134.6); o,ort=sicht('05',x,mix(900,X0+250,q),mix(520,Y0,q),mix(1900,1420,q)); X,Y,z=ort(X0,Y0); return hervor(o,[(X,Y,B0*z,1)],puls(t,133.6,134.3,136.0,136.8),dunkel=.45,licht=.4)
def c06(t):
    x=29.97*(t-148.72); a,b=pk('06a',x),pk('06b',max(x,40)); q=s5(t,149.6,152.6); o,ort=sicht('06',x,mix(1010,b[0]-60,q),mix(540,b[1]+40,q),mix(1900,1180,q)); X,Y,z=ort(*a[:2]); U,V,_=ort(*b[:2]); return hervor(o,[(X,Y,a[2]*z,1-ss(t,150.3,150.7)),(U,V,b[2]*z,ss(t,150.2,150.7))],ss(t,149.6,150.1),dunkel=.45,licht=.4)
def c08(t):
    x=30*(t-180.33); q=pf(t,180.3,186.0,.4); o,_=sicht('08',x,mix(960,1050,q),mix(540,590,q),mix(1900,1420,q)); return o
def c09(t):
    x=30*(t-190.24); X0,Y0,B0=pk('09',x); q=pf(t,190.3,194.7,.5); o,ort=sicht('09',x,mix(960,X0+40,q),mix(540,900,q),mix(1880,1180,q)); X,Y,z=ort(X0,Y0); return hervor(o,[(X,Y,B0*z*.95,1)],ss(t,191.6,192.4),dunkel=.42,licht=.32)
def c12(t):
    x=30*(t-214.2); X0,Y0,B0=pk('12',x); q=pf(t,214.3,219.7,.6); o,ort=sicht('12',x,mix(960,X0,q),mix(540,Y0+40,q),mix(1900,720,q)); X,Y,z=ort(X0,Y0); return hervor(o,[(X,Y,B0*z,1)],ss(t,217.5,218.4),dunkel=.5,licht=.45)
def c14(t):
    x=29.97*(t-233.55); A_=pk('14',x); N_=pk('14n',x); q=pf(t,233.6,238.2,.5); o,ort=sicht('14',x,mix(960,1420,q),mix(540,740,q),mix(1900,1060,q)); X,Y,z=ort(*A_[:2]); U,V,_=ort(*N_[:2]); k=ss(t,235.6,236.3); return hervor(o,[(X,Y,A_[2]*z,1-k),(U,V,N_[2]*z,k)],ss(t,233.9,234.5),dunkel=.42,licht=.32)
def c15(t):
    x=30*(t-252.52); N_=pk('15',x); q=pf(t,252.6,260.2,.35); o,ort=sicht('15',x,mix(960,1360,q),mix(540,500,q),mix(1900,1180,q)); X,Y,z=ort(*N_[:2]); return hervor(o,[(X,Y,N_[2]*z,1)],puls(t,255.3,256.0,257.4,258.2),dunkel=.4,licht=.25)
# ================================================================ Karten
GEO={}
def geo():
    if not GEO:
        from shapely.geometry import shape,box
        from shapely.ops import unary_union
        a=box(-8,40,32,60); d=json.load(open(SP+'geo/cshapes.geojson')); C={}
        for q in d['features']:
            p=q['properties']; von=(p['gwsyear'],p['gwsmonth'],p['gwsday']); bis=(p['gweyear'],p['gwemonth'],p['gweday'])
            if von<=(1939,8,31)<=bis:
                g=shape(q['geometry']).buffer(0).intersection(a)
                if not g.is_empty: C[p['cntry_name']]=g
        l=unary_union([shape(q['geometry']).buffer(0).intersection(a) for q in json.load(open(SP+'geo/ne_10m_land.geojson'))['features']])
        rn=[]
        for n in ('ne_10m_rivers_lake_centerlines','ne_10m_rivers_europe'):
            for q in json.load(open(SP+f'sin/dl/{n}.geojson'))['features']:
                if q['geometry']:
                    g=shape(q['geometry']).intersection(a)
                    if not g.is_empty: rn.append(g)
        rings=lambda g:[np.array(p.exterior.coords)[:,:2] for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon']
        GEO.update(L=rings(l),C={k:rings(g.intersection(l)) for k,g in C.items()},R=[np.array(s.coords)[:,:2] for g in rn for s in getattr(g,'geoms',[g]) if s.geom_type=='LineString'])
    return GEO
def karte(t,K,ziel,namen,orte,neig=.50):
    """K: (t, Laenge, Breite, sichtbare Breite in Grad); ziel = hervorgehobenes Land"""
    g=geo(); lo,la,b=cam(t,[(a,x,y,np.log(z)) for a,x,y,z in K]); b=np.exp(b); my=lambda y:np.degrees(np.log(np.tan(np.pi/4+np.radians(y)/2))); s=W*1.18/b; c,sn=np.cos(neig),np.sin(neig)
    def pr(P):
        P=np.atleast_2d(P); x=(P[:,0]-lo)*s; y=-(my(P[:,1])-my(la))*s; z=1/(1-np.clip(y*sn/2300,-3,.75)); return np.column_stack([W/2+x*z,H*.52+y*c*z])
    F_=[pr(p) for p in g['L']]; i=lambda P:[np.int32(np.clip(p,-9000,9000)*16) for p in P]
    def fl(P): m=np.zeros((H,W),'u1'); [cv2.fillPoly(m,[q],255,cv2.LINE_AA,4) for q in i(P)]; return m.astype('f4')/255
    def li(P,d,zu): m=np.zeros((H,W),'u1'); cv2.polylines(m,i(P),zu,255,d,cv2.LINE_AA,4); return m.astype('f4')/255
    from motor import wolke
    Yp=YY-H*.52; yk=Yp/(c+Yp*sn/2300); kz=1-yk*sn/2300; Lo=(lo+(XX-W/2)*kz/s).astype('f4'); La=(-my(la)+yk/s).astype('f4'); sl=lambda sd,q:cv2.remap(wolke(sd),(Lo*q)%1024,(La*q)%512,1,borderMode=cv2.BORDER_WRAP); fi=float(np.clip(np.log(12/b)/1.4,0,1)); ra=.5*sl(5,38)+.3*sl(6,150)+.2*(sl(7,150)*(1-fi)+sl(7,560)*fi); la_=fl(F_); zi=fl([pr(p) for p in g['C'][ziel]]); o=np.ones((H,W,3),'f4')*F0([.085,.062,.045])*(.75+.5*ra[...,None]); kante=np.clip(Gg(la_,10)-la_,0,1); o+=kante[...,None]*F0([.16,.12,.085])
    ld=F0([.205,.185,.170])*(.72+.56*ra[...,None]); o=o*(1-la_[...,None])+ld*la_[...,None]; k=ss(t,K[0][0]+.5,K[0][0]+1.5); o=o*(1+zi[...,None]*k*F0([.95,1.05,1.15])); sch=np.clip(Gg(la_,6)-Gg(np.roll(la_,5,0),6),-1,1); o*=1-.35*np.clip(-sch,0,1)[...,None]
    r=li([pr(p) for p in g['R']],1 if b>6 else 2,False)*la_; o=o*(1-.55*r[...,None])+r[...,None]*F0([.17,.12,.085])*.55*2; gr=li([pr(p) for v in g['C'].values() for p in v],2,True)*la_; o=o*(1-.7*gr[...,None])+gr[...,None]*F0([.50,.47,.44])*.7; zg=li([pr(p) for p in g['C'][ziel]],3,True)*k; o=o+(Gg(zg,9)*.35+zg*.55)[...,None]*F0([.95,.88,.80])
    im=Image.new('L',(W,H)); d=ImageDraw.Draw(im); T=im.copy(); 
    for n,x,y,gr_,a,e in namen:
        q=pr([x,y])[0]; k_=ss(t,a,a+.5)*(1-ss(t,e,e+.5)); T_=Image.new('L',(W,H)); ImageDraw.Draw(T_).text(tuple(q),n,font=schrift(gr_,600),fill=int(255*k_),anchor='mm'); T=Image.fromarray(np.maximum(np.array(T),np.array(T_)))
    m=np.array(T).astype('f4')/255
    for n,x,y,a,gross in orte:
        k_=ss(t,a,a+.4)
        if k_<=0: continue
        q=pr([x,y])[0]; r_=9 if gross else 6; dd=np.hypot(XX-q[0],(YY-q[1])*1.25); m=np.maximum(m,np.clip(r_-dd,0,1)*k_)
        if gross: ph=(t-a)%1.6/1.6; o=o+(np.exp(-(dd/70)**2)*.30*k_+np.exp(-((dd-20-95*ph)/3.5)**2)*(1-ph)*.6*k_)[...,None]
        T_=Image.new('L',(W,H)); ImageDraw.Draw(T_).text((q[0]+24,q[1]-6),n,font=schrift(60 if gross else 38,700 if gross else 600),fill=int(255*k_),anchor='lm'); m=np.maximum(m,np.array(T_).astype('f4')/255)
    o=o*(1-.5*Gg(m,8))[...,None]; o=o*(1-m[...,None])+.95*m[...,None]; tief=np.clip((YY/H-.02)/.42,0,1); return np.clip(o*(.35+.65*tief)[...,None]*1.35,0,1)
def mp(t): return karte(t,[(136.2,17.5,52.0,17),(140.8,20.2,52.0,11.5)],'Poland',[('DEUTSCHES REICH',12.9,51.3,46,136.4,138.0),('POLEN',20.6,51.45,104,137.1,141),('LITAUEN',24.2,55.4,34,136.4,141),('SOWJETUNION',28.0,53.3,40,136.4,141)],[('Warschau',21.01,52.23,137.5,False),('Danzig',18.65,54.35,137.5,False),('Berlin',13.4,52.52,136.4,False)])
def mf(t): return zeile(karte(t,[(174.6,3.4,48.6,15),(177.2,3.9,49.1,9.5),(181,4.80,49.62,2.9)],'France',[('FRANKREICH',2.9,47.6,96,175.2,178.2),('DEUTSCHES REICH',7.9,50.7,44,175.2,177.0),('BELGIEN',4.7,50.65,44,175.2,178.8)],[('Paris',2.352,48.857,175.6,False),('Sedan',4.94,49.702,178.8,False),('Chémery',4.843,49.597,179.3,True)]),t,177.3,180.2,'14. MAI 1940')
# ================================================================ 3D-Einstellungen
def d0(t): return drei('m0',t)
def d1(t): return zeile(drei('m1',t),t,53.6,56.6,'JULI 1939')
def dr(t): return rauch(np.clip(kj('mr').bild(min(129,(64.48-(65.4-t)*.86)*25-MA['mr'])),0,1),t,.58-.36*s5(t,60.,62.8),3)
def d2(t): return drei('m2',t)
def d3(t): return drei('m3',t)
def d4(t): return drei('m4',t)
def d5(t): return drei('m5',t)
def d6(t): return rauch(drei('m6',t),t,.72*(1-.35*s5(t,187,190)),7,(.30,.31,.33),1.25)
def d7(t): return drei('m7',t)
# Beginn, Szene, Uebergang hinein, Dauer, Punkt fuer 'iris'
ZWEI=[(31.54,d0,'tiefe',.50),(36.12,k1,'tauch',.44),(38.26,k2,'licht',.60),(47.38,s_pz,'weich',.50),(52.56,d1,'licht',.60),(59.74,dr,'rauch',.70),(65.12,d2,'weich',.44),(69.82,k4,'tauch',.44),(74.18,s_bf,'licht',.60),(77.88,d3,'tiefe',.50),(83.02,k5,'weich',.50),(87.96,s_f1,'iris',.70),(92.64,k6,'tauch',.44),(98.44,k7,'reiss',.40),
 (105.56,s_f2,'iris',.70),(109.28,s_f5,'reiss',.40),(116.9,s_f4,'weich',.44),(119.64,s_f3,'tiefe',.50),(125.58,k8,'iris',.70),(131.86,c05,'reiss',.36),(136.62,mp,'tiefe',.50),(140.38,k9,'weich',.50),(144.28,d4,'tauch',.44),(149.02,c06,'reiss',.36),(153.62,k10,'iris',.60),(161.02,d5,'weich',.50),(175.0,mf,'licht',.60),(180.58,c08,'reiss',.40),(185.70,d6,'rauch',.50),(190.48,c09,'tauch',.36),(194.46,s_sc,'weich',.44),(204.18,s_t34b,'licht',.60),
 (214.46,c12,'reiss',.40),(219.42,k11,'iris',.60),(227.0,k12,'tiefe',.50),(233.76,c14,'reiss',.36),(238.02,k13,'weich',.40),(248.70,k14,'reiss',.40),(252.76,c15,'tauch',.40),(260.05,s_f6,'weich',.40),(263.98,k15,'licht',.60),(274.92,s_fam,'weich',.60),(279.08,s_f7,'licht',.60),(282.5,k16,'iris',.60),(287.0,k17,'tauch',.44),(293.62,d7,'weich',.60)]
def vorrat(z,einzeln):                                    # nur die Klips laden, die im Abschnitt vorkommen
    B=dict(m0=(31,36.5),m1=(52,60.2),mr=(59.2,65.5),m2=(64.7,70.2),m3=(77.4,83.4),m4=(143.8,149.4),m5=(160.6,175.5),m6=(185.3,190.8),m7=(293,300),**{'05':(131.5,137),'06':(148.7,154.1),'08':(180.2,186.1),'09':(190.1,194.8),'12':(214.1,219.9),'14':(233.4,238.4),'15':(252.4,260.4)})
    for n,(a,b) in B.items():
        if (any(a<=t<=b for t in z) if einzeln else z[0]<b and z[1]>a) and os.path.exists(DAT[n]): kj(n)
    if any(136<=t<=181 for t in z) if einzeln else (z[0]<141 and z[1]>136 or z[0]<181 and z[1]>174): geo()
