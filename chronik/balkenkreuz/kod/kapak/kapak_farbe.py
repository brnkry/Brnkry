"""Farbige Balkenkreuz-Kapaks: python3 kapak_farbe.py BILDORDNER Quarterback.otf CIKTI quer|dik|post|story 300|t34|p4 gelb|rot
Foto bleibt farbig, nur die weissen Winkel des Kreuzes leuchten (Schein gelb oder rot)."""
import sys,os
BD,fn,OUT,ART,MOT,FARBE=sys.argv[1:7]; K0=os.path.dirname(os.path.abspath(__file__))+'/../../../'
s=open(K0+'stahlhelm/kod/kapak/kapak_helm.py').read().split("EN = os.environ")[0]; sys.argv=['x','.','.',fn,OUT]+({'dik':['dik'],'story':['story'],'post':['post']}.get(ART,['1'])); exec(s)
AKZ={'gelb':(.04,.78,.98),'rot':(.14,.07,.90)}[FARBE]; SCHEIN=np.float32({'gelb':(.10,.70,1.),'rot':(.13,.10,1.)}[FARBE])
P=dict(                                                 # Datei, Kreuzmitte, halbe Fensterbreite; je Format: Zoom und Platz des Kreuzes; Pfeil
 _300=('k300.png',(1782,744),76,dict(quer=(1.62,2334,1164),dik=(1.9,1400,2420),story=(1.8,1400,2180),post=(1.55,1640,1560)),((1130,860),(1700,700),(2180,975)),('WARUM','DIESES KREUZ?')),
 _300n=('k300.png',(1782,744),76,dict(quer=(2.75,2180,800),dik=(2.9,1400,2300),story=(2.8,1400,2100),post=(2.6,1640,1480)),((1240,350),(1640,270),(1960,590)),('WARUM','DIESES KREUZ?')),   # nah
 _300m=('k300.png',(1782,744),76,dict(quer=(1.62,2334,1168)),((1130,860),(1700,700),(2180,975)),('WARUM','DIESES KREUZ?')),
 _t34=('T34.jpg',(691,402),100,dict(quer=(1.1,760,442),dik=(2.9,1080,2200),story=(2.7,1080,2010),post=(2.7,1080,1430)),((1640,960),(1330,900),(960,590)),('WARUM','DIESES KREUZ?')),
 _p4=('k09.png',(1249,825),150,dict(quer=(1.6,1800,1040),dik=(2.6,1080,2430),story=(2.5,1080,2300),post=(2.2,1080,1600)),((700,1230),(1100,1290),(1500,1090)),('SCHUTZ','ODER ZIEL?')))['_'+MOT]
im=cv2.imread(BD+'/'+P[0]); (KX,KY),hb=P[1:3]; z,zx,zy=P[3][ART]; t1,t2=P[5]
M=np.float32([[z,0,zx-KX*z],[0,z,zy-KY*z]]); w=lambda a:cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
c=w(im).astype('f4')/255; c=np.clip(c+.45*(c-blur(c,3))+.30*(c-blur(c,16)),0,1)
# Maske: weisse Striche im Fenster
r=hb*z; f=np.clip((r*1.08-np.maximum(np.abs(X-zx),np.abs(Y-zy)))/(r*.08),0,1); g=c.min(2); sa=c.max(2)-c.min(2); m=np.clip((blur(g,2)-.50)/.16,0,1)*np.clip((.36-blur(sa,2))/.10,0,1)*f
n,l,st,ce=cv2.connectedComponentsWithStats((m>.5).astype('u1')); ok=np.zeros(n,'f4')
for i in range(1,n): ok[i]=st[i,4]>(r*.09)**2*4 and np.hypot(ce[i][0]-zx,ce[i][1]-zy)<r*1.0
m=blur(m*cv2.dilate(ok[l],np.ones((7,7))),1.2).clip(0,1)
fw=np.exp(-((X-zx)**2+(Y-zy)**2)/(2*(r*.62)**2))[...,None]; gr=c.mean(2,keepdims=True); c=c*(1-fw*.8)+(gr*np.float32((.98,1,1.02)))*fw*.8 if MOT=='t34' else c        # Blaustich im Kreuz
lum=np.exp(-(((X-zx)/(W*(.50 if ART=='quer' else .75)))**2+((Y-zy)/(H*.62 if ART=='quer' else W*.85))**2))[...,None]
gr=c.mean(2,keepdims=True); o=np.clip(gr+(c-gr)*1.18,0,1); o=o**1.10*(.56+.66*lum)
o=o*dict(p4=1.30,t34=.95).get(MOT,1.08); o=np.where(o>.55,.55+.23*np.tanh((o-.55)/.23),o)     # Himmel bleibt grau, damit nur das Kreuz strahlt
if ART=='quer': k=np.clip((1250-X)/900,0,1); k=k*0 if MOT=='t34' else k; o=o*(1-.50*k*k*(3-2*k))[...,None]
S_=min(1.15,z*hb/115)                                             # Schein waechst mit dem Kreuz
q4=cv2.resize(m,(W//4,H//4),interpolation=3); ke=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(r*(.9 if MOT=='p4' else .62)/4)|1,)*2); kern=blur(cv2.resize(cv2.morphologyEx(q4,cv2.MORPH_CLOSE,ke),(W,H))*(1-m),2).clip(0,1)   # schwarzer Kern bleibt schwarz
hal=1-.80*kern[...,None]; o=o*(1-.45*kern[...,None])
NEON=((190,2.6),(95,3.6),(42,3.0),(15,2.2),(6,1.2)) if MOT!='p4' else ((120,3.0),(55,2.2),(20,1.3))      # Leuchtfarbe
for q,v in NEON: o=1-(1-o)*(1-(blur(m,q*S_)*v)[...,None].clip(0,.94 if MOT!='p4' else .85)*SCHEIN*hal)
o=o*(1-m[...,None])+(np.float32((.96,.99,1.))*.88+.12*gr)*m[...,None]
br=lambda t,h,sp:schrift(np.zeros((H,W,3),'f4'),t,0,300,h,WEISS,sp)[1]-sp
pas=lambda t,b,sp:int(200*b/br(t,200,sp))
def balken(c,t,x,y,hm,sp=2):                            # Kasten in der Akzentfarbe
    p=int(hm*.17); x1=x+br(t,hm,sp); r=np.zeros((H,W),'f4'); cv2.rectangle(r,(x-p,y-p),(int(x1)+p,y+hm+p),1,-1); c=c*(1-.8*blur(np.roll(r,(12,8),(0,1)),18))[...,None]; c=c*(1-r[...,None])+np.float32(AKZ)*r[...,None]
    v=np.float32((.05,.05,.06) if FARBE=='gelb' else WEISS); a=np.asarray(schrift(np.zeros((H,W,3),'f4'),t,x,y,hm,(1,1,1),sp)[0][...,:1]).clip(0,1); return c*(1-a)+v*a
if ART=='quer':
    h2=min(pas(t2,1010,2),165); h1=min(pas(t1,1000,6),215); TX,TY=(1722,300) if MOT=='t34' else (84,130); (h1,h2)=(160,pas(t2,760,2)) if MOT=='t34' else (h1,h2); o,_,_=schrift(o,t1,TX,TY,h1,WEISS); o=balken(o,t2,TX+4,TY+h1+int(h1*.33)+int(h2*.17),h2); o=pfeil(o,*P[4],18,34,88); ende(vig(o),f'Balkenkreuz_Kapak_{MOT}_{FARBE}')
else:
    h2=pas(t2,1480,2); h1=min(int(h2*1.55),pas(t1,1250,8)); p=int(h2*.17); y1=dict(dik=640,story=520,post=110)[ART]; k=np.clip((Y-(y1+h1+h2+60))/520,0,1); k=k*k*(3-2*k); o=blur(o,34)*.42*(1-k)[...,None]+o*k[...,None]
    if ART!='post': u=np.clip(((3500 if ART=='dik' else 3060)-Y)/620,0,1); o=o*(.05+.95*u*u*(3-2*u))[...,None]
    o,_,_=schrift(o,t1,int((W-br(t1,h1,8))/2),y1,h1,WEISS,8); o=balken(o,t2,int((W-br(t2,h2,2))/2),y1+h1+70+p,h2)
    if ART=='story':
        o,_,_=schrift(o,'HIER KLICKEN',int((W-br('HIER KLICKEN',74,8))/2),3145,74,WEISS,8); r=np.zeros((H,W),'f4'); x1,a1,x2,a2=482,3294,1688,3556
        for q in np.arange(x1,x2,72): [cv2.line(r,(int(q),v),(int(min(q+42,x2)),v),1,9,16) for v in (a1,a2)]
        for q in np.arange(a1,a2,72): [cv2.line(r,(v,int(q)),(v,int(min(q+42,a2))),1,9,16) for v in (x1,x2)]
        o=o*(1-r[...,None])+np.float32(WEISS)*r[...,None]
    o=o+RN.normal(0,.009,(H,W,1)); Z=(1080,1080) if ART=='post' else (1080,1920); cv2.imwrite(f"{OUT}/Balkenkreuz_{dict(dik='Facebook_9x16_DE',story='Story_Bild',post='YouTube_Gonderi_DE')[ART]}_{MOT}_{FARBE}.jpg",(cv2.resize(o.clip(0,1).astype('f4'),Z,interpolation=3)*255).astype('u1'),[1,95])
