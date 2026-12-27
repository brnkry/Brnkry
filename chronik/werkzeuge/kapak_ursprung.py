"""Köken, iki yeni kapak: python3 kapak_ursprung.py Quarterback.otf CIKTI FOTO_KLASORU [a|b]"""
import sys,os
HR=os.path.dirname(os.path.abspath(__file__)); K=HR+'/kapak_drei.py'; WA=(sys.argv+[''])[4]; sys.argv=sys.argv[:4]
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
if WAHL!='b': a1939()
if WAHL!='a': niemand()
