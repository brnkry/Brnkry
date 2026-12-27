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
def rommel():
    P=C+'rommel/thumbnails/DE_YT_B_Die_Luege.jpg'; c=duo(ton(feld(P,0,860),.9,1.05,(1,1,1)),ton(feld(P,1032,1915),.7,1.1,(1.02,1.,1.04)),9000,9000)
    c=kasten(c,915,1640,935,1600); c=c*(1-.55*np.clip((Y-900)/400,0,1))[...,None]
    c,_,_=schrift(c,'ES WAR',952,985,150,WEISS,5); c=balken(c,'GIFT',1040,985+150+46+26,170,6); c=pfeil(c.clip(0,1),(1000,800),(1200,850),(1440,640),22,42,104); bitir(c,'Rommel_Neu')
def kaleu():
    P=C+'thumbnails_lang/LehmannWillenbrock_A.jpg'; r=feld(P,314,812,60); r=np.clip(r+.5*(r-blur(r,5)),0,1)
    c=duo(ton(feld(P,1003,1630),.8,1.1,(.85,.85,.85)),ton(r,.95,1.03,(1,1,1)),1190,9000)
    c,_,_=schrift(c,'DER ECHTE',110,945,158,WEISS,5); c=balken(c,'KALEU',124,945+158+48+28,164,7); c=pfeil(c.clip(0,1),(1010,1280),(1300,1340),(1500,1060),24,46,112); bitir(c,'Kaleu_Neu')
def woche1():
    dy=112; c=scharf(foto2(62,dy)); q=ton(c,.8,1.15,(.86,.84,.83)); q=q*(1-.5*np.clip((460-Y)/460,0,1))[...,None]; b=np.exp(-(((X-1370*Z)/200)**2+((Y-(585*Z+dy))/140)**2)); q=halo(q,b*.6,.7)
    q,_,_=schrift(q,'TAG 1',90,56,176,WEISS,8); q=balken(q,'DES KRIEGES',104,56+176+50+26,134,4); q=pfeil(q.clip(0,1),(1010,1390),(1120,1040),(1625,940),22,44,108); bitir(q,'Woche1_Neu')
def woche2():
    i=cv2.imread(C+'tagfuertag/thumbnails/quellen/Woche2_H_Bryan_0934_farbig_Boran.jpg'); z=1.24; ox=850; c=cv2.warpAffine(i,np.float32([[z,0,ox],[0,z,-20]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype('f4')/255
    c=scharf(c); k=1/(1+np.exp(-(X-1290)/75)); d=np.ones((H,W,3),'f4')*np.float32((.045,.038,.042)); d=1-(1-d)*(1-np.exp(-(((X-1240)/420)**2+((Y-720)/800)**2))[...,None]*np.float32((.10,.04,.62)))
    c=d*(1-k[...,None])+c*k[...,None]
    c,_,_=schrift(c,'WO BLEIBT',90,420,166,WEISS,6); c=balken(c,'DIE HILFE?',104,420+166+52+30,156,4); bitir(c.clip(0,1),'Woche2_Neu')
for g in (rommel,kaleu,woche1,woche2):
    if WA in ('',g.__name__): g()
