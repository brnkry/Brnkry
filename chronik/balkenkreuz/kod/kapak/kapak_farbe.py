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
 _t34=('T34.jpg',(691,402),100,dict(quer=(1.65,440,432),dik=(1.8,524,1724),story=(1.7,524,1600),post=(1.5,541,1190)),((1310,1010),(960,1000),(690,665)),('WARUM','DIESES KREUZ?')),
 _pz4=('pz4.jpg',(753,655),50,dict(quer=(1.7,1278,481),dik=(1.55,1130,1960),story=(1.5,1130,1830),post=(1.5,1130,1330)),((1010,1010),(980,800),(1130,590)),('WARUM','DIESES KREUZ?')),
 _114=('k114.png',(617,499),66,dict(quer=(1.9,892,800),dik=(2.5,1180,2300),story=(2.1,1071,2090),post=(1.75,800,1520)),((1335,1150),(1150,1160),(1035,985)),('WARUM','DIESES KREUZ?')),
 _park=('park.jpg',(285,622),350,dict(quer=(1.28,365,796),dik=(2.0,560,2330),story=(1.7,480,1960),post=(1.45,413,1300)),((1330,640),(1030,600),(715,800)),('WARUM','DIESES KREUZ?')),
 _park2=('park2.jpg',(1534,534),185,dict(quer=(1.4,1898,735)),((1000,700),(1290,560),(1590,650)),('WARUM','DIESES KREUZ?')),
 _p4=('k09.png',(1249,825),150,dict(quer=(1.6,1800,1040),dik=(2.6,1080,2430),story=(2.5,1080,2300),post=(2.2,1080,1600)),((700,1230),(1100,1290),(1500,1090)),('SCHUTZ','ODER ZIEL?')))['_'+MOT]
UMRISS={'park2':[(1473,356),(1597,343),(1590,461),(1711,452),(1706,594),(1581,597),(1575,724),(1449,722),(1456,601),(1357,601),(1364,479),(1464,471)],
 'park':[(191,276),(325,314),(365,514),(455,521),(492,719),(404,729),(436,932),(322,967),(279,752),(132,772),(81,486),(231,499)],
 '114':[(569,455),(602,435),(623,469),(654,445),(676,484),(645,504),(667,540),(636,561),(612,525),(580,546),(559,507),(590,490)],   # Aussenkante des Kreuzes im Foto
 't34':[(711,308),(756,311),(733,371),(780,377),(746,441),(697,434),(668,497),(622,487),(656,426),(610,422),(642,359),(688,363)]}
im=cv2.imread(BD+'/'+P[0]); (KX,KY),hb=P[1:3]; z,zx,zy=P[3][ART]; t1,t2=P[5]
M=np.float32([[z,0,zx-KX*z],[0,z,zy-KY*z]]); w=lambda a:cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
c=w(im).astype('f4')/255
if ART!='quer' and MOT in ('t34','114'):               # Himmel nach oben glatt verlaengern
    y0=int(zy-KY*z); q=c.copy(); q[:y0+30]=c[y0+4:y0+34].mean(0)[None]; q=cv2.GaussianBlur(q[:y0+31],(0,0),70,sigmaY=1); k=np.clip((y0+30-np.arange(y0+31))/30.,0,1)[:,None,None]; c[:y0+31]=q*k+c[:y0+31]*(1-k)
sf=.35 if MOT[:4]=='park' else 1; c=np.clip(c+sf*(.45*(c-blur(c,3))+.30*(c-blur(c,16))),0,1)
# Maske: weisse Striche im Fenster
r=hb*z; f=np.clip((r*1.08-np.maximum(np.abs(X-zx),np.abs(Y-zy)))/(r*.08),0,1); g=c.min(2); sa=c.max(2)-c.min(2); m=np.clip((blur(g,2)-.50)/.16,0,1)*np.clip((.36-blur(sa,2))/.10,0,1)*f
n,l,st,ce=cv2.connectedComponentsWithStats((m>.5).astype('u1')); ok=np.zeros(n,'f4')
for i in range(1,n): ok[i]=st[i,4]>(r*.09)**2*4 and np.hypot(ce[i][0]-zx,ce[i][1]-zy)<r*1.0
m=m*0 if MOT[:4]=='park' else blur(m*cv2.dilate(ok[l],np.ones((7,7))),1.2).clip(0,1)
fw=np.exp(-((X-zx)**2+(Y-zy)**2)/(2*(r*.62)**2))[...,None]; gr=c.mean(2,keepdims=True); c=c*(1-fw*.8)+(gr*np.float32((.98,1,1.02)))*fw*.8 if MOT=='t34' else c        # Blaustich im Kreuz
lum=np.exp(-(((X-zx)/(W*(.50 if ART=='quer' else .75)))**2+((Y-zy)/(H*.62 if ART=='quer' else W*.85))**2))[...,None]
gr=c.mean(2,keepdims=True); o=np.clip(gr+(c-gr)*(1.18 if MOT!='114' else 1.9),0,1); o=o*np.float32((1.05,1.,.95)) if MOT=='114' else o; o=o**1.10*(.56+.66*lum)
o=o*dict(p4=1.30,t34=.95).get(MOT,1.08); o=np.where(o>.55,.55+.23*np.tanh((o-.55)/.23),o)     # Himmel bleibt grau, damit nur das Kreuz strahlt
if MOT[:4]=='park' and ART=='quer':                       # Laub ruhiger und dunkler, Panzer rechts bleibt lesbar
    d=np.clip((1560-1.1*np.maximum(Y-380,0)-X)/300,0,1)*np.clip((800-Y)/480,0,1)**.7 if MOT=='park2' else np.clip((X-(700+.62*(Y-300)))/260,0,1)*np.clip((760-Y)/520,0,1)**.7; gr=o.mean(2,keepdims=True); o=o*(1-.35*d[...,None])+gr*.35*d[...,None]; o=o*(1-.62*d)[...,None]
if ART=='quer': k=np.clip((1250-X)/900,0,1); k=k*0 if MOT in ('park','park2','t34','114','pz4') else k; o=o*(1-.50*k*k*(3-2*k))[...,None]
S_=min(1.15,z*hb/115)                                             # Schein waechst mit dem Kreuz
q4=cv2.resize(m,(W//4,H//4),interpolation=3); ke=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(r*(.9 if MOT=='p4' else .62)/4)|1,)*2); kern=blur(cv2.resize(cv2.morphologyEx(q4,cv2.MORPH_CLOSE,ke),(W,H))*(1-m),2).clip(0,1)   # schwarzer Kern bleibt schwarz
hal=1-.80*kern[...,None]; o=o*(1-.45*kern[...,None])
NEON=((190,2.6),(95,3.6),(42,3.0),(15,2.2),(6,1.2)) if MOT!='p4' else ((120,3.0),(55,2.2),(20,1.3))      # Leuchtfarbe
if MOT in UMRISS: NEON=()
for q,v in NEON: o=1-(1-o)*(1-(blur(m,q*S_)*v)[...,None].clip(0,.94 if MOT!='p4' else .85)*SCHEIN*hal)
o=o*(1-m[...,None])+(np.float32((.96,.99,1.))*(.88 if MOT not in UMRISS else .70)+.12*gr)*m[...,None]
if MOT in UMRISS:                                      # leuchtende Linie wie an der Helmkante (lichtkante im Stahlhelm-Kapak)
    pk=np.float64([((x-KX)*z+zx,(y-KY)*z+zy) for x,y in UMRISS[MOT]]); L_=np.zeros((H,W),'f4'); pa=pk.mean(0)+(pk-pk.mean(0))*(1.012 if MOT[:4]=='park' else 1.035); cv2.polylines(L_,[np.int32(pa[[i,i+1,(i+2)%12]]*8) for i in (1,4,7,10)],False,1,5 if MOT=='t34' else 9 if MOT[:4]=='park' else 8,cv2.LINE_AA,3); L_=blur(L_,.9); inn=np.zeros((H,W),'f4'); cv2.fillPoly(inn,[np.int32(pk*8)],1,cv2.LINE_AA,3); inn=1-.62*blur(inn,3)   # vier Winkel, Balkenenden bleiben offen
    HL=np.float32(AKZ)*np.float32([.4,.86,1.03]) if FARBE=='gelb' else SCHEIN
    if MOT[:4]=='park':                                     # Blech dunkler, Kreuz bleibt weiss und schwarz
        o=o*(1-.56*np.exp(-(((X-zx)/(1.35*z*hb))**2+((Y-zy)/(1.6*z*hb))**2)**1.5))[...,None]; pi=np.zeros((H,W),'f4'); cv2.fillPoly(pi,[np.int32(pk*8)],1,cv2.LINE_AA,3); pi=blur(pi,1.2)[...,None]; gg=c.mean(2,keepdims=True); o=o*(1-pi)+np.clip((c*.5+gg*.5-.12)*1.08,0,.93)*pi
    if MOT=='t34': o=o*(1-.45*np.exp(-(((X-zx)**2+(Y-zy)**2)/(2*(z*hb*1.15)**2))**1.5)*(1-m))[...,None]      # helle Turmwand etwas dunkler, damit der Schein traegt
    for q,v in ((60,7.),(24,4.2),(8,2.)) if MOT=='t34' else ((60,5.),(24,2.6),(8,1.2)): o=1-(1-o.clip(0,1))*(1-((blur(L_,q*S_*.9)*v).clip(0,.85)*inn)[...,None]*HL)
    o=o*(1-L_[...,None])+np.float32([.80,.97,1.] if FARBE=='gelb' else [.86,.88,1.])*L_[...,None]
br=lambda t,h,sp:schrift(np.zeros((H,W,3),'f4'),t,0,300,h,WEISS,sp)[1]-sp
pas=lambda t,b,sp:int(200*b/br(t,200,sp))
def balken(c,t,x,y,hm,sp=2):                            # Kasten in der Akzentfarbe
    p=int(hm*.17); x1=x+br(t,hm,sp); r=np.zeros((H,W),'f4'); cv2.rectangle(r,(x-p,y-p),(int(x1)+p,y+hm+p),1,-1); c=c*(1-.8*blur(np.roll(r,(12,8),(0,1)),18))[...,None]; c=c*(1-r[...,None])+np.float32(AKZ)*r[...,None]
    v=np.float32((.05,.05,.06) if FARBE=='gelb' else WEISS); a=np.asarray(schrift(np.zeros((H,W,3),'f4'),t,x,y,hm,(1,1,1),sp)[0][...,:1]).clip(0,1); return c*(1-a)+v*a
if MOT[:4]=='park' and ART=='quer':
    o=vig(o); o=pfeil(o,*P[4],18,36,92); tx,tb,tk=(84,1500,1120) if MOT=='park2' else (810,1660,1180); ha=pas('WARUM DIESES',tb,6); o,_,y=schrift(o,'WARUM DIESES',tx,64 if MOT=='park2' else 56,ha,WEISS); o,_,_=schrift(o,'KREUZ?',tx,y+48,pas('KREUZ?',tk,6),AKZ); ende(o,f'Balkenkreuz_Kapak_{MOT}_{FARBE}')
elif MOT in UMRISS and ART=='quer':                      # Schrift wie im Stahlhelm-Kapak: drei Zeilen, letzte gross in der Akzentfarbe
    x0,y0,b3,h1,gap=dict(t34=(1395,668,1085,168,50),_114=(1395,668,1085,168,50))['_114' if MOT=='114' else MOT]; h3=pas('KREUZ?',b3,6)
    o=vig(o); o=pfeil(o,*P[4],18,34,88); y=y0
    for t,h,fa in (('WARUM',h1,WEISS),('DIESES',h1,WEISS),('KREUZ?',h3,AKZ)): o,_,y=schrift(o,t,x0,y,h,fa); y+=gap
    ende(o,f'Balkenkreuz_Kapak_{MOT}_{FARBE}')
elif ART=='quer':
    h2=min(pas(t2,1010,2),165); h1=min(pas(t1,1000,6),215); TX,TY=dict(t34=(1562,318),pz4=(84,1010),_114=(1385,725)).get('_114' if MOT=='114' else MOT,(84,130)); (h1,h2)=(189,pas(t2,915,2)) if MOT=='t34' else (222,pas(t2,1075,2)) if MOT=='114' else (h1,h2); o,_,_=schrift(o,t1,TX,TY,h1,WEISS); o=balken(o,t2,TX+4,TY+h1+int(h1*.33)+int(h2*.17),h2); o=pfeil(o,*P[4],18,34,88); ende(vig(o),f'Balkenkreuz_Kapak_{MOT}_{FARBE}')
else:
    h2=pas(t2,1480,2); h1=min(int(h2*1.55),pas(t1,1250,8)); p=int(h2*.17); y1=dict(dik=640,story=520,post=110)[ART]; k=np.clip((Y-(y1+h1+(h2+60 if MOT not in ('t34','114') else -420)))/(520 if MOT not in ('t34','114') else 1000),0,1); k=k*k*(3-2*k); o=blur(o,34)*.42*(1-k)[...,None]+o*k[...,None]
    if ART!='post': u=np.clip((min(3500 if ART=='dik' else 3060,int(zy+(im.shape[0]-KY)*z)-(20 if MOT!='114' else 60)-(40 if MOT[:4]=='park' else 0))-Y)/620,0,1); e=0 if MOT in ('114','park') else .05; o=o*(e+(1-e)*u*u*(3-2*u))[...,None]
    a=lambda dx,dy:(int(zx+dx*r_),int(zy+dy*r_)); r_=max(z*hb,150)*1.0; o=pfeil(o,*((a(2.05,1.25),a(1.45,1.35),a(.80,.70)) if MOT[:4]=='park' else (a(4.6,3.6),a(2.7,3.3),a(1.25,1.35))),20,38,96)
    if MOT in UMRISS: ha=pas('WARUM DIESES',1560,6); hb_=pas('KREUZ?',1500,6); o,_,_=schrift(o,'WARUM DIESES',int((W-br('WARUM DIESES',ha,6))/2),y1,ha,WEISS); o,_,_=schrift(o,'KREUZ?',int((W-br('KREUZ?',hb_,6))/2),y1+ha+64,hb_,AKZ)
    else: o,_,_=schrift(o,t1,int((W-br(t1,h1,8))/2),y1,h1,WEISS,8); o=balken(o,t2,int((W-br(t2,h2,2))/2),y1+h1+70+p,h2)
    if ART=='story':
        o,_,_=schrift(o,'HIER KLICKEN',int((W-br('HIER KLICKEN',74,8))/2),3145,74,WEISS,8); r=np.zeros((H,W),'f4'); x1,a1,x2,a2=482,3294,1688,3556
        for q in np.arange(x1,x2,72): [cv2.line(r,(int(q),v),(int(min(q+42,x2)),v),1,9,16) for v in (a1,a2)]
        for q in np.arange(a1,a2,72): [cv2.line(r,(v,int(q)),(v,int(min(q+42,a2))),1,9,16) for v in (x1,x2)]
        o=o*(1-r[...,None])+np.float32(WEISS)*r[...,None]
    o=o+RN.normal(0,.009,(H,W,1)); Z=(1080,1080) if ART=='post' else (1080,1920); cv2.imwrite(f"{OUT}/Balkenkreuz_{dict(dik='Facebook_9x16_DE',story='Story_Bild',post='YouTube_Gonderi_DE')[ART]}_{MOT}_{FARBE}.jpg",(cv2.resize(o.clip(0,1).astype('f4'),Z,interpolation=3)*255).astype('u1'),[1,95])
