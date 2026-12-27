"""Köken, iki yeni kapak: python3 kapak_ursprung.py Quarterback.otf CIKTI FOTO_KLASORU [a|b|c]"""
import sys,os
QF=os.path.abspath(sys.argv[1]); HR=os.path.dirname(os.path.abspath(__file__)); K=HR+'/kapak_drei.py'; WA=(sys.argv+[''])[4]; sys.argv=sys.argv[:4]
exec(compile(open(K).read().split("if __name__=='__main__'")[0].replace('__file__',repr(K),1),K,'exec'))
WAHL=WA; P=HR+'/../serie/thumbs_personen/'
def person(n,h,cx,y0,flip=False):
    i=cv2.imread(P+n,cv2.IMREAD_UNCHANGED).astype('f4')/255; ys,xs=np.where(i[...,3]>.5); i=i[ys.min():ys.max()+1,xs.min():xs.max()+1]
    if flip: i=i[:,::-1].copy()
    z=h/i.shape[0]; M=np.float32([[z,0,cx-i.shape[1]*z/2],[0,z,y0]]); a=i[...,3:]; k=cv2.warpAffine(np.dstack([i[...,:3]*a,a]),M,(W,H),flags=cv2.INTER_AREA if z<1 else cv2.INTER_CUBIC).clip(0,1); print(n,i.shape,round(z,2)); return k
def leg(c,k,f=1.): return c*(1-k[...,3:])+k[...,:3]*f
def a1939():
    c=foto2(62,112); c=blur(ton(c,.30,1.35,(.46,.42,.42)),5); c=c*(.45+.55*np.exp(-(((X-1280)/1250)**2+((Y-900)/620)**2)))[...,None]
    c=halo(c,np.exp(-(((X-1280)/900)**2+((Y-560)/330)**2)),.35)
    c,_,_=schrift(c,'1939',250,150,700,WEISS,30)
    m=np.zeros((H,W),'f4'); rng=np.random.default_rng(4)
    for i in range(46):
        t=(i-22.5)/22.5; o=t*58; j=rng.uniform(-60,60,2); cv2.line(m,(int(130+j[0]+abs(t)*50),int(800+o)),(int(2430+j[1]-abs(t)*70),int(215+o)),float(rng.uniform(.82,1)),5,cv2.LINE_AA)
    m=blur(m,1.2); s=blur(np.roll(m,(14,8),(0,1)),14)[...,None]; c=c*(1-.7*s); c=c*(1-m[...,None])+np.float32((.17,.06,.88))*(.8+.2*m[...,None])*m[...,None]
    c=balken(c.clip(0,1),'NICHT DER ANFANG',375,1100,148,4); bitir(c,'Ursprung_A_1939')
def niemand():
    c=foto2(62,112); c=blur(ton(c,.2,1.5,(.30,.27,.27)),70); g=np.exp(-(((X-1980)/560)**2+((Y-620)/620)**2)); c=halo(c,g,.8,(60,200))
    k=person('Teil1_Hitler_freigestellt.png',1380,1960,90); f=np.zeros((H,W),'f4'); cv2.rectangle(f,(1200,960),(1497,1290),1,-1); k[...,:3]*=(1-.86*blur(f,5)*np.clip((k[...,1]-.16)/.1,0,1))[...,None]; c=c*(1-.55*blur(k[...,3],40)[...,None]); c=leg(c,k,.95)
    ch=person('Teil1_Chamberlain_freigestellt.png',980,1308,702); g=(ch[...,:3]@G)[...,None]; ch[...,:3]=g*.92; c=c*(1-.6*blur(ch[...,3],26)[...,None]); c=leg(c,ch)
    c=c*(1-.6*np.clip((Y-1190)/250,0,1))[...,None]
    c,_,_=schrift(c,'NIEMAND',90,150,230,WEISS,8); c=balken(c,'STOPPTE IHN',104,150+230+62+30,172,4)
    bitir(c.clip(0,1),'Ursprung_B_Niemand')
def faust():
    from PIL import Image,ImageDraw,ImageFont
    z=1.25; ox,oy=-150,0
    c=np.ones((H,W,3),'f4')*np.float32((.055,.045,.05)); c=halo(c,np.exp(-(((X-930)/760)**2+((Y-560)/600)**2)),.95,(60,200))
    i=cv2.imread(HR+'/../tagfuertag/thumbnails/hitler_cut.png',-1).astype('f4')/255; a=i[...,3:]
    k=cv2.warpAffine(np.dstack([i[...,:3]*a,a]),np.float32([[z,0,ox],[0,z,oy]]),(W,H),flags=cv2.INTER_CUBIC).clip(0,1)
    g=(k[...,:3]@G)[...,None]; k[...,:3]=(g+(k[...,:3]-g)*.72)*.93
    F=ImageFont.truetype(QF,600); b=F.getbbox('1939'); m=Image.new('L',(b[2]-b[0],b[3]-b[1])); ImageDraw.Draw(m).text((-b[0],-b[1]),'1939',font=F,fill=255)
    x0,x1=522,1318; hh=round((x1-x0)*m.height/m.width); y0=525-hh//2; y1=y0+hh; print('1939',x1-x0,hh); m=cv2.resize(np.asarray(m),(x1-x0,y1-y0),interpolation=cv2.INTER_AREA).astype('f4')/255; t=np.zeros((H,W),'f4'); t[y0:y1,x0:x1]=m
    c=c*(1-.8*blur(t,22))[...,None]; c=c*(1-t[...,None])+np.float32((.93,.96,.97))*t[...,None]
    m=np.zeros((H,W),'f4'); rng=np.random.default_rng(4)
    for n in range(26):
        q=(n-12.5)/12.5; o=q*11; j=rng.uniform(-22,22,2); cv2.line(m,(int(505+j[0]+abs(q)*20),int(640+o)),(int(1345+j[1]-abs(q)*24),int(410+o)),float(rng.uniform(.85,1)),5,cv2.LINE_AA)
    c=c*(1-.92*np.clip(blur(m,5)*2.2,0,1))[...,None]; m=blur(m,1.2)[...,None]; c=c*(1-m)+np.float32((.17,.06,.88))*m
    c=c*(1-.5*blur(k[...,3],22)[...,None]); c=leg(c,k); c=c*(1-.6*np.clip((Y-1040)/260,0,1))[...,None]
    c=balken(c.clip(0,1),'NICHT DER ANFANG',375,1130,148,4); bitir(c,'Ursprung_C_Faust')
if WAHL in ('','a'): a1939()
if WAHL in ('','b'): niemand()
if WAHL in ('','c'): faust()
