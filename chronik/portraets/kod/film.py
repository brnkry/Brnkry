"""Otto Carius, 9:16, 2,5D-Film. python3 film.py CF AUS.mp4 i0 i1 | python3 film.py CF blatt.jpg blatt t,t,... | python3 film.py CF - plan
Zeiten: geschätzt aus der Satzlänge, bis CF/zeiten.json (Beginn je Szene + Ende) aus der echten Stimme vorliegt."""
import sys,subprocess,json,os
from motor25 import *
CF,AUS,MOD=sys.argv[1:4]; P20='panzer-38-t-20th-panzer-division-and-infanterie-eastern-front'
# Foto, gesprochener Text, Kamera (u,v,z)->(u,v,z), tx0,tx1, tz0,tz1, Übergang am Ende, Dunkelpunkt hinaus/hinein, Titel
S=[
('turm','Ein sowjetischer Offizier schoss diesem Panzerkommandanten in den Hals, doch der überlebte und wurde später Apotheker: Otto Carius.',(.508,.34,2.5),(.508,.50,1.03),60,-60,0,.16,'punkt',(.452,.232),None,('Otto Carius',.72)),
('strasse','Dabei wollte ihn die Wehrmacht anfangs gar nicht haben. Zweimal wurde er abgelehnt, weil er zu schmächtig war.',(.417,.56,1.75),(.47,.50,1.03),110,-90,.02,.16,'schwenk',None,(.412,.83),None),
(P20+'-2','Erst beim dritten Mal, im Mai 1940, wurde er genommen.',(.18,.52,1.12),(.30,.50,1.03),90,-90,0,.2,'tief',None,None,None),
(P20,'Sein Vater war selbst Offizier und gab ihm einen Rat mit: bloß nicht zu den Panzern.',(.33,.50,1.03),(.66,.50,1.08),120,-120,0,.18,'rauch',None,None,None),
('panzer-38t-tank-8','Carius meldete sich trotzdem, als dort Freiwillige gesucht wurden.',(.47,.72,1.75),(.50,.42,1.3),60,-60,0,.15,'schwenk',None,None,None),
('panzer-38t-russia','Im Juli 1941 durchschlug eine Granate seinen Panzer.',(.42,.50,1.03),(.50,.50,1.22),100,-60,0,.15,'tief',None,None,('Juli 1941',.12)),
('knocked-out-panzer-38t','Der Funker verlor einen Arm, Carius mehrere Zähne.',(.34,.50,1.05),(.62,.50,1.08),110,-110,0,.18,'rauch',None,None,None),
('t217','Kurz darauf war er wieder bei seiner Einheit, und zwei Jahre später saß er im Tiger.',(.40,.34,2.7),(.60,.50,1.04),90,-90,0,.16,'punkt',(.952,.183),None,None),
('is2_baltikum','Im Juli 1944 entdeckte er in einem lettischen Dorf sowjetische Panzer.',(.32,.50,1.04),(.56,.50,1.10),110,-110,0,.18,'tief',None,(.16,.42),('Lettland, Juli 1944',.18)),
('dorf','Acht Tiger hatte er dabei, aber nur zwei fuhren hinein, seiner voran.',None,None,-150,120,-.30,.50,'rauch',None,None,None),
('tiger-tank-damaged','Nach etwa einer Viertelstunde war das Gefecht im Dorf vorbei.',(.71,.58,1.35),(.42,.50,1.05),-90,90,0,.14,'schwenk',None,None,None),
('c_feld','Carius meldete 22 zerstörte Panzer. Ein lettischer Historiker kommt auf dreizehn.',(.32,.50,1.04),(.54,.50,1.10),110,-110,0,.16,'rauch',None,None,None),
('is1_krad','Viele der sowjetischen Soldaten waren an diesem Tag zum ersten Mal im Gefecht.',(.80,.50,1.04),(.52,.50,1.08),-120,120,0,.18,'schwenk',None,None,None),
('karte','Wenige Tage später erwischte es ihn selbst.',(.585,.50,1.03),(.60,.48,1.16),70,-50,0,.10,'punkt',(.56,.345),None,None),
('tiger-eastern-front','Er war mit einem Motorrad vorausgefahren und in einen Hinterhalt geraten.',(.55,.56,1.12),(.42,.44,1.5),60,-60,0,.2,'tief',None,(.50,.27),None),
('tiger-113-eastern-front','Sechs Kugeln hatten ihn schon getroffen, als er hörte, wie seine Tiger näher kamen. Zwei sowjetische Soldaten liefen weg.',(.72,.50,1.06),(.27,.50,1.04),-130,130,0,.2,'rauch',None,None,None),
('c_eichenlaub','Der dritte, ein Offizier, zog noch seine Pistole und schoss dreimal. Zwei Kugeln gingen daneben, die dritte traf Carius in den Hals.',(.52,.33,1.7),(.505,.462,2.7),50,-50,0,.10,'schwenk',None,None,None),
('c_besatzung','Seine Männer brachten ihn gerade noch rechtzeitig weg.',(.26,.50,1.04),(.46,.50,1.08),100,-100,0,.18,'schwenk',None,None,None),
('tiger-winter-camo-russia-5','Über 150 Panzer soll er insgesamt zerstört haben. Er selbst sprach von etwa hundert, vielleicht auch weniger.',(.86,.40,1.75),(.60,.50,1.04),-90,90,.1,.16,'rauch',None,None,None),
('c_alt','Nach dem Krieg studierte er Pharmazie und machte in der Pfalz eine Apotheke auf. Er nannte sie Tiger-Apotheke und führte sie, bis er 88 war.',(.31,.30,2.3),(.52,.50,1.05),70,-70,0,.12,'rauch',None,None,None),
('c_91','Otto Carius starb 2015, mit 92 Jahren.',(.50,.50,1.03),(.485,.47,1.16),60,-40,0,.10,None,None,None,None)]
if os.path.exists(CF+'/zeiten.json'): B=json.load(open(CF+'/zeiten.json'))
else:
    B=[0.]
    for s in S: B.append(B[-1]+len(s[1])/15.2+.38*sum(s[1].count(c) for c in '.:')+.08*s[1].count(','))
    B[-1]+=2.6
NG=int(B[-1]*F); U={'punkt':.30,'schwenk':.34,'tief':.70,'rauch':.75}; VOR=.55   # Überlappung; hinaus beschleunigt VOR s vorher
CACHE={}
def foto(n):
    if n in CACHE: return CACHE[n]
    while len(CACHE)>2: CACHE.pop(next(iter(CACHE)))
    if n=='dorf': f=dorf()
    else:
        i=cv2.imread(f'{CF}/d3/{n}.png'); d=np.load(f'{CF}/d3/{n}_d.npy').astype('f4'); c=max(4,int(.008*max(d.shape))); i=i[c:-c,c:-c]; d=d[c:-c,c:-c]; h,w=d.shape
        if n in('strasse','turm','karte'): i,G=alt(n,i.astype('f4'),d)
        else: G=[.12,.45] if n=='c_feld' else [.07,.32,.55,.78]
        if h>1500 and n!='c_eichenlaub' or h<900: s=1400/h; i=cv2.resize(np.float32(i),None,fx=s,fy=s,interpolation=3 if s<1 else 2).clip(0,255); d=cv2.resize(d,(i.shape[1],i.shape[0]))
        f=Foto(i,d,G)
    CACHE[n]=f; return f
import types; _q=open(os.path.dirname(os.path.abspath(__file__))+'/probe.py').read(); _m=types.ModuleType('p'); _a=sys.argv; sys.argv=['p',CF+'/d3','-']; exec(compile(_q.split('def wackel')[0],'probe','exec'),_m.__dict__); sys.argv=_a
def dorf(): f,o=_m.dorf(); f.o=o; return f
def alt(n,i,d):
    if n=='strasse': g=cv2.GaussianBlur(i,(0,0),4); m=cv2.GaussianBlur((d<.03).astype('f4'),(0,0),2)[...,None]; return _m.satt(i*(1-m)+g*m,.72),[.05,.33,.60,.80]
    if n=='karte': return _m.satt(i,.88),[.17,.38,.66]
    y=cv2.cvtColor(i,6)[...,None]; k=_m.satt(i,.8); st=ss((d-.70)/.08)[...,None]; k=k*(1-st)+y*np.float32((.86,.97,1.02))*st; hi=ss((.10-d)/.06)[...,None]; return k*(1-hi)+y*.88*hi,[.10,.34,.60,.78]
def szene(j,T):
    """Bild von Szene j zur Filmzeit T, dazu Tiefe und waagerechte Wischgeschwindigkeit"""
    n,_,a,b,tx0,tx1,tz0,tz1,ueb,raus,rein,_=S[j]; f=foto(n); t0,t1=B[j],B[j+1]; vor=S[j-1][8] if j else None; e1=t1+(U.get(ueb,0)); p=(T-t0)/(e1-t0); e=.55*p+.45*ss(p); t=T-t0
    if n=='dorf': u,v,z=1335,f.o+175+230*e,1.; S0=1.; a=b=None
    else: S0=1920/f.h*1.0; u,v,z=[mix(x,y,e) for x,y in zip(a,b)]; u*=f.w; v*=f.h; z=np.exp(mix(np.log(a[2]),np.log(b[2]),e))
    tx,tz=mix(tx0,tx1,e),mix(tz0,tz1,e); sc=S0*z; fo=mix(.42,.72,ss(t/1.2)); un=9; bl=0; tx=tx/ sc if n!='dorf' else tx
    k=ss((T-(t1-VOR))/(VOR+U.get(ueb,0)))**1.6 if ueb else 0     # hinaus
    if ueb=='punkt': sc*=np.exp(np.log(7.5*S0/sc*1.0)*k) if 7.5*S0>sc else 1; q=ss(k*1.7); u=mix(u,raus[0]*f.w,q); v=mix(v,raus[1]*f.h,q); tx*=1-q; tz*=1-q
    if ueb=='tief': tz=mix(tz,.80,k)
    if ueb=='schwenk': u+=760/sc*k; bl=max(bl,k*(1-k)*4*190+k*40)
    if ueb=='rauch': tz=mix(tz,tz+(0 if n=='dorf' else .18),k)
    if j:
        r=1-ss(t/(.95 if vor=='punkt' else .75))**.6
        if vor=='punkt' and rein: sc*=np.exp(np.log(6*S0/sc)*r); q=ss(r*1.35); u=mix(u,rein[0]*f.w,q); v=mix(v,rein[1]*f.h,q)
        if vor=='punkt' and not rein: sc*=1+2.*r
        if vor=='schwenk': u-=760/sc*r; bl=max(bl,r*150)
        if vor=='tief': sc*=1+.10*r
    wx,wy=3.2*np.sin(T*2.1)+1.7*np.sin(T*4.7+1),2.6*np.sin(T*1.7+2)+1.4*np.sin(T*5.3)
    hh=H/2/sc; vb=lambda x:float(np.clip(x,hh*.985,f.h-hh*.985)) if 2*hh<f.h else f.h/2
    if n!='dorf' : v=vb(v); hw=W/2/sc; u=float(np.clip(u,hw,f.w-hw)) if bl==0 else u
    o,zz=f.bild(sc,u+wx/sc,v+wy/sc,tx=tx,tz=tz,roll=.010*np.sin(T*.45+j),fo=fo,un=un,dunst=.36 if n=='dorf' else 0,t=T,dcol=(188,202,214)); o=staub(o,T,tx*sc*.6,tz,k=.36)
    if bl>3: o=cv2.blur(o,(int(bl)|1,1)); o=cv2.blur(o,(int(bl*.6)|1,1))
    return o,zz
from PIL import Image,ImageDraw,ImageFont
SCH=[p for p in (CF+'/schrift.ttf',) if os.path.exists(p)]
_T={}
def titel(o,txt,k):
    if txt not in _T:
        im=Image.new('L',(W,220),0); g=ImageDraw.Draw(im); f=ImageFont.truetype(SCH[0],76); l=g.textlength(txt,font=f); g.text(((W-l)/2,70),txt,255,font=f); _T[txt]=np.float32(im)/255
    m=_T[txt]; s=cv2.GaussianBlur(m,(0,0),17); y=1015; r=o[y:y+220]; r=r*(1-(np.clip(s*1.9,0,1)*.78*k)[...,None]); o[y:y+220]=r*(1-(m*k)[...,None])+246*(m*k)[...,None]; return o
def kare(i):
    T=i/F; j=max(q for q in range(len(S)) if B[q]<=T) if T<B[-1] else len(S)-1; h=1.
    ueb=S[j-1][8] if j else None; d=U.get(ueb,0)
    if j and T<B[j]+d:
        p=(T-B[j])/d; a,z=szene(j-1,T); b,_=szene(j,T)
        if ueb=='tief': o=tiefenblende(a,z,b,p)
        elif ueb=='rauch':
            r=cv2.remap(RAU,((XX/1.7+T*60)%RW).astype('f4'),((YY/1.7-T*110)%RH).astype('f4'),1,borderMode=3); m=ss((p*1.5-(1-r)*.55-.12)/.30)[...,None].astype('f4'); o=a*(1-m)+b*m; q=np.sin(np.pi*min(1,p))**1.3; o=o*(1-.62*q*r[...,None])+np.float32((150,160,170))*(.62*q*r[...,None])
        else: o=mix(a,b,float(ss(p)))
    else: o,_=szene(j,T)
    o=film(o,i,h)
    for q in (j,):
        ti=S[q][11]
        if ti:
            t0=B[q]+(B[q+1]-B[q])*ti[1]; t1=min(t0+2.9,B[q+1]-.25); k=ss((T-t0)/.45)*(1-ss((T-t1+.35)/.35))
            if k>0: o=titel(o.astype('f4'),ti[0],float(k)).clip(0,255).astype('u1')
    return o
if __name__=='__main__':
    if MOD=='plan': print(NG,round(B[-1],2)); [print(round(b,2),s[0],s[8]) for b,s in zip(B,S)]; sys.exit()
    if MOD=='blatt':
        L=[]
        for x in sys.argv[4].split(','): k=cv2.resize(kare(int(float(x)*F)),(270,480),interpolation=3); cv2.putText(k,x,(6,20),0,.5,(255,255,255),1); L.append(k)
        cv2.imwrite(AUS,np.hstack(L))
    else:
        i0,i1=int(MOD),min(int(sys.argv[4]),NG); p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(F),'-i','-','-c:v','libx264','-preset','fast','-crf','16','-pix_fmt','yuv420p','-threads','1',AUS],stdin=subprocess.PIPE)
        for i in range(i0,i1): p.stdin.write(kare(i).tobytes())
        p.stdin.close(); p.wait()
