"""Eski videolara yeni kapaklar: python3 kapak_alt.py Quarterback.otf CIKTI FOTO_KLASORU [rommel|kaleu|woche1|woche2]"""
import sys,os
HR=os.path.dirname(os.path.abspath(__file__)); WA=(sys.argv+[''])[4]; K=HR+'/kapak_drei.py'; sys.argv=sys.argv[:4]
exec(compile(open(K).read().split("if __name__=='__main__'")[0].replace('__file__',repr(K),1),K,'exec')); C=HR+'/../'
def feld(p,x0,x1,y0=0): # Ausschnitt x0..x1 auf eine Hälfte (1280 px)
    i=cv2.imread(p); z=1280/(x1-x0); return cv2.warpAffine(i,np.float32([[z,0,-x0*z],[0,z,-y0*z]]),(1280,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE).astype('f4')/255
def duo(l,r,yl,yr):
    l=scharf(l); r=scharf(r); y=Y[:,:1280]; c=np.hstack([l*(1-np.clip((y-yl+230)/230,0,1)**.8)[...,None],r*(1-np.clip((y-yr+230)/230,0,1)**.8)[...,None]])
    c=np.clip(c,0,1); c=c*(1-.9*np.exp(-((X-1280)/60)**2))[...,None]; return 1-(1-c)*(1-np.exp(-((X-1280)/34)**2)[...,None]*np.float32((.12,.05,.8)))
def kasten(c,x0,x1,y0,y1,s=34,v=.985): m=np.zeros((H,W),'f4'); cv2.rectangle(m,(x0,y0),(x1,y1),1,-1); return c*(1-v*blur(m,s))[...,None]
def marke(c,t,x,y,h):
    q,_,_=schrift(np.zeros((H,W,3),'f4'),t,x,y,h,WEISS,5); k=np.where(q.max((0,2))>.3)[0]; c=c.copy(); p=int(h*.34); a,b=k.min()-p-4,k.max()+p+4
    m=np.zeros((H,W),'f4'); cv2.rectangle(m,(a,y-p),(b,y+h+p),1,-1); c=c*(1-.6*blur(m,16))[...,None]; c[y-p:y+h+p,a:b]=np.float32((.16,.07,.80)); return schrift(c,t,x,y,h,WEISS,5)[0]
def maske(): # Totenmaske ohne Schrift: zwei alte Cover (16:9 und 9:16) deckungsgleich zusammengesetzt
    a=cv2.imread(C+'rommel/thumbnails/DE_YT_B_Die_Luege.jpg').astype('f4'); b=cv2.imread(C+'rommel/thumbnails/DE_FB_B_Die_Luege.jpg')
    w=cv2.warpAffine(b,np.float32([[.88888216,0,960.018],[0,.88888216,-740.025]]),(1920,1080),flags=cv2.INTER_CUBIC).astype('f4'); g=np.ones(1080,'f4')
    for y in range(600,960): xs=slice(1290,1690) if y>=790 else slice(1725,1745); g[y]=a[y,xs].mean()/max(w[y,xs].mean(),4)
    g[960:]=g[950:960].mean(); g=cv2.GaussianBlur(g[:,None],(0,0),12); w*=g[...,None]
    m=np.zeros((1080,1920),'f4'); m[640:966,960:1264]=1; n=np.zeros((1080,1920),'u1'); n[628:772,1180:1276]=255; n[958:1080,960:1262]=255
    k=blur(m,3)[...,None]; o=(a*(1-k)+w*k).clip(0,255).astype('u1'); o=cv2.inpaint(o,n,7,cv2.INPAINT_TELEA).astype('f4'); h=np.roll(a-blur(a,9),(130,-70),(0,1)); e=n.copy(); e[900:]=0; e=blur((e>0).astype('f4'),5)[...,None]; o=blur(o,7)*e+o*(1-e); return (o+h*e*1.05).clip(0,255).astype('u1') # Struktur der Wange daneben
def portraet(): # Hochformat-Cover, Logo auf der Stirn durch dieselbe Stelle aus dem 16:9-Cover ersetzt
    b=cv2.imread(C+'rommel/thumbnails/DE_FB_B_Die_Luege.jpg')[:954].astype('f4'); a=cv2.warpAffine(cv2.imread(C+'rommel/thumbnails/DE_YT_B_Die_Luege.jpg'),np.float32([[1.0715,0,25.71],[0,1.0715,0]]),(1080,954),flags=cv2.INTER_CUBIC).astype('f4')
    ring=np.zeros((954,1080),'f4'); ring[70:270,390:680]=1; ring[95:240,415:645]=0; g=(b*ring[...,None]).sum((0,1))/(a*ring[...,None]).sum((0,1))
    m=np.zeros((954,1080),'f4'); m[92:244,412:648]=1; k=blur(m,8)[...,None]; return (b*(1-k)+a*g*k).clip(0,255).astype('u1')
def rommel():
    cv2.imwrite(o+'/_maske.png',maske()); cv2.imwrite(o+'/_portraet.png',portraet()); c=duo(ton(feld(o+'/_portraet.png',100,945),.9,1.05,(1,1,1)),ton(feld(o+'/_maske.png',1024,1912),.7,1.0,(1.06,1.04,1.08)),9000,9000)
    d=np.clip((Y-1000)/260,0,1)*np.clip((1330-X)/80,0,1); c=c*(1-.7*d)[...,None]
    c,_,_=schrift(c,'ES WAR',90,1160,128,WEISS,4); c=balken(c,'GIFT',800,1160,128,5); c=pfeil(c.clip(0,1),(1000,830),(1200,880),(1440,660),22,42,104); bitir(c,'Rommel_Neu')
def kaleu():
    P=C+'thumbnails_lang/LehmannWillenbrock_A.jpg'; r=feld(P,314,812,142); r=np.clip(r+.5*(r-blur(r,5)),0,1)
    c=duo(ton(feld(P,1003,1850),.8,1.1,(.95,.95,.95)),ton(r,.95,1.03,(1,1,1)),1000,1440)
    c=c*(1-np.clip((Y-1215)/95,0,1)*(X>1296))[...,None]
    c=c.copy(); c[62:236,944:1256]=np.float32((.16,.07,.80)); c,_,_=schrift(c,'FILM',974,106,84,WEISS,4)
    c,_,_=schrift(c,'DAS BOOT',100,985,176,WEISS,6); c=balken(c,'WAR ECHT',114,985+176+52+26,132,4); c=pfeil(c.clip(0,1),(1090,1290),(1330,1290),(1480,950),22,44,108); bitir(c,'Kaleu_Neu')
def woche1():
    dy=112; c=scharf(foto2(62,dy)); q=ton(c,.8,1.15,(.86,.84,.83)); q=q*(1-.5*np.clip((460-Y)/460,0,1))[...,None]; b=np.exp(-(((X-1370*Z)/200)**2+((Y-(585*Z+dy))/140)**2)); q=halo(q,b*.6,.7)
    q,_,_=schrift(q,'TAG 1',90,56,176,WEISS,8); q=balken(q,'DES KRIEGES',104,56+176+50+26,134,4); q=pfeil(q.clip(0,1),(1010,1390),(1120,1040),(1625,940),22,44,108); q=marke(q,'WOCHE 1',1880,96,96); bitir(q,'Woche1_Neu')
def woche2():
    i=cv2.imread(C+'tagfuertag/thumbnails/quellen/Woche2_H_Bryan_0934_farbig_Boran.jpg'); z=1.24; ox=850; c=cv2.warpAffine(i,np.float32([[z,0,ox],[0,z,-20]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype('f4')/255
    c=scharf(c); k=1/(1+np.exp(-(X-1290)/75)); d=np.ones((H,W,3),'f4')*np.float32((.045,.038,.042)); d=1-(1-d)*(1-np.exp(-(((X-1240)/420)**2+((Y-720)/800)**2))[...,None]*np.float32((.10,.04,.62)))
    c=d*(1-k[...,None])+c*k[...,None]
    c,_,_=schrift(c,'WO BLEIBT',90,420,166,WEISS,6); c=balken(c,'DIE HILFE?',104,420+166+52+30,156,4); c=marke(c.clip(0,1),'WOCHE 2',122,250,96); bitir(c,'Woche2_Neu')
for g in (rommel,kaleu,woche1,woche2):
    if WA in ('',g.__name__): g()
