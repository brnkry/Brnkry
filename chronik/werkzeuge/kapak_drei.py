"""Köken, Bäke, Oppeln yeni kapakları (renkli fotoğraflar Boran'da, repoda yok):
python3 kapak_drei.py Quarterback.otf CIKTI FOTO_KLASORU [koeken|baeke|oppeln]   (62.jpg bariyer, 63.jpg Bäke, 64.jpg Oppeln)"""
import sys,os
f,o,FO=sys.argv[1:4]; WAHL=(sys.argv+[''])[4]; HR=os.path.dirname(os.path.abspath(__file__)); N=HR+'/../panther/kod/kapak_neu.py'; sys.argv=['x',f,o,'-']
ns={'__file__':N}; exec(open(N).read(),ns); globals().update({k:v for k,v in ns.items() if not k.startswith('__')})
Z=1.28; G=np.float32((.11,.59,.30))
def foto2(n,dy): return cv2.warpAffine(cv2.imread(f'{FO}/{n}.jpg'),np.float32([[Z,0,0],[0,Z,dy]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT).astype('f4')/255
def pol(p,dy,s): m=np.zeros((H,W),'f4'); cv2.fillPoly(m,[np.int32(np.float32(p)*Z+(0,dy))],1,cv2.LINE_AA); return blur(m,s)
def ton(c,sat,gam,mul): g=(c@G)[...,None]; return np.clip(g+(c-g)*sat,0,1)**gam*np.float32(mul)
def scharf(c): return np.clip(c+.3*(c-blur(c,2.5)),0,1)
def halo(c,m,v,s=(30,110)):
    for s_,k in zip(s,(.6,1.)): c=1-(1-c)*(1-(blur(m,s_)*v*k)[...,None].clip(0,.8)*np.float32((.13,.05,1.)))
    return c
def koeken():
    dy=112; c=scharf(foto2(62,dy)); fig=pol([(60,300),(600,270),(1100,330),(1560,270),(1700,300),(1990,330),(2000,1125),(1250,1125),(100,830)],dy,60)[...,None]
    rot=np.clip((c[...,2]-1.75*c[...,1])/.10,0,1)*np.clip((c[...,2]-.25)/.1,0,1); p=np.maximum(pol([(0,530),(560,528),(1030,538),(1400,548),(1420,610),(1000,610),(560,596),(0,585)],dy,2),pol([(1355,600),(1420,595),(1900,1090),(1850,1125),(1690,1000)],dy,2)); r=blur(rot*p,1.5)
    q=ton(c,.55,1.25,(.60,.56,.54))*(1-fig)+ton(c,.70,1.12,(.88,.86,.85))*fig; w=np.clip(p-r,0,1)[...,None]; q=q*(1-w*.6)+np.clip(c*1.05,0,1)*w*.6
    L=np.clip((c@G)*2.6,0,1.2)[...,None]; q=q*(1-r[...,None])+(L**.8*np.float32((.16,.09,1.)))*r[...,None]; b=np.exp(-(((X-1370*Z)/190)**2+((Y-(585*Z+dy))/130)**2)); q=halo(q,np.maximum(r*.55,b*.55),.75)
    q=q*(1-.45*np.clip((430-Y)/430,0,1))[...,None]; q,_,_=schrift(q,'NICHT DER',90,56,150,WEISS,6); q=balken(q,'ANFANG',104,56+150+50+28,160,6)
    q=pfeil(q.clip(0,1),(1010,1390),(1120,1040),(1625,940),22,44,108); bitir(q,'Koeken_Neu')
def baeke():
    dy=-int(125*Z); i=cv2.imread(f'{FO}/63.jpg'); c=scharf(blur(foto2(63,dy),1.6)); h=pol([(1240,520),(1480,230),(1760,230),(1990,760),(2000,1322),(1400,1322),(1270,900)],dy,55)[...,None]
    bg=ton(blur(c,5),.55,1.45,(.34,.31,.31)); q=bg*(1-h)+ton(c,.85,1.08,(.96,.96,.97))*h; k=pol([(1590,740),(1700,720),(1850,770),(1910,870),(1880,930),(1790,900),(1640,860),(1580,840)],dy,14)
    q=halo(q,k*.9,.42,(45,130)); q=1-(1-q)*(1-k[...,None]*.10)
    # links: Bäke im Turm (65.jpg, nur 385 px breit), der Mann mit Zigarette verschwindet
    z=3.05; t=cv2.imread(f'{FO}/65.jpg'); t=cv2.warpAffine(t,np.float32([[z,0,-10],[0,z,-110]]),(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE).astype('f4')/255
    t=np.clip(t+.7*(t-blur(t,4)),0,1); k=np.zeros((H,W),'f4'); cv2.circle(k,(518,103),13,1,-1); k=blur(k,3)[...,None]; t=t*(1-k)+blur(t,9)*k; t=ton(t,.85,1.12,(.95,.95,.96)); t=t*(1-.62*np.clip((Y-640)/260,0,1))[...,None]
    a=1/(1+np.exp((X-1130)/26)); r=1/(1+np.exp((X-1330)/70)); d=np.exp(-((X-1190)/120)**2)[...,None]
    q=q*(1-r[...,None]); q=t*a[...,None]+q*(1-a[...,None]); q=1-(1-q)*(1-d*np.float32((.05,.02,.42)))
    q,_,_=schrift(q,'ER WAR',84,850,170,WEISS,7); q=balken(q,'ZAHNARZT',98,850+170+52+28,146,4); q=pfeil(q.clip(0,1),(1290,1180),(1620,1240),(1985,905),24,46,112); bitir(q,'Baeke_Neu')
def oppeln():
    dy=0; c=scharf(foto2(64,dy)); k=cv2.resize(c,(640,360),interpolation=cv2.INTER_AREA); s=.32; m=np.full((360,640),cv2.GC_BGD,'u1'); P=lambda p:[np.int32(np.float32(p)*s)]
    cv2.fillPoly(m,P([(1320,60),(1490,60),(1500,260),(1610,480),(1640,620),(1710,760),(1700,1000),(1640,1125),(1230,1125),(1100,1060),(1110,980),(1170,930),(1150,640),(1240,580),(1220,480),(1290,280),(1340,250)]),cv2.GC_PR_FGD); cv2.fillPoly(m,P([(1350,100),(1465,100),(1455,260),(1540,330),(1560,560),(1590,680),(1670,800),(1600,1050),(1280,1060),(1225,860),(1200,680),(1270,600),(1270,420),(1310,320),(1380,260)]),cv2.GC_FGD); cv2.fillPoly(m,P([(1450,285),(1512,293),(1545,318),(1565,385),(1577,470),(1580,515),(1500,545),(1440,400)]),cv2.GC_FGD)
    cv2.grabCut((k*255).astype('u1'),m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK); a=np.isin(m,(1,3)).astype('u1'); n,lb,st,_=cv2.connectedComponentsWithStats(a); a=(lb==1+np.argmax(st[1:,4])).astype('f4'); a=np.clip((blur(cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC),5)-.35)/.4,0,1)
    bg=halo(ton(c,.55,1.3,(.52,.47,.45)),blur(a,30)*.9,.55); q=bg*(1-a[...,None])+ton(c,.95,1.02,(1.03,1.02,1.03))*a[...,None]
    q,_,_=schrift(q,'OLYMPIASIEGER',90,190,158,WEISS,4); q=balken(q,'UND KOMMANDEUR',104,190+158+52+26,116,3); q=pfeil(q.clip(0,1),(860,1010),(1180,1110),(1545,770),24,46,112); bitir(q,'Oppeln_Neu')
if __name__=='__main__': [g() for g in (koeken,baeke,oppeln) if WAHL in ('',g.__name__)]
