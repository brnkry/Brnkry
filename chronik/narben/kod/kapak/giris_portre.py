"""Narben girişi (Boran'ın son kararı): tek görsel, geçiş yok, yaraya yakınlaşma yok, beyaz çizgi yok.
python3 giris_portre.py PORTRE.jpg TIEFE.png CIKTI [t]   -> Giris_Portre.mp4 (5 sn, 25 k/s) + kapak_bild.png (ilk kare)
Yara fotoğrafın KENDİ pikselleriyle öne çıkar (yerel kontrast + kendi kırmızısı) ve 3D kameradan ÖNCE görsele işlenir: tenden ayrı oynayamaz."""
import cv2,numpy as np,sys,subprocess
from multiprocessing import get_context
PF,TF,OUT=sys.argv[1:4]; TEST='t' in sys.argv[4:]; W,H,F,N=1920,1080,25,125; import os; NG=int(os.environ.get('NG',125)); cv2.setNumThreads(1); b=lambda a,s:cv2.GaussianBlur(a,(0,0),float(s)); mix=lambda a,c,k:a+(c-a)*k; ss=lambda a,c,t:float((lambda q:q*q*(3-2*q))(min(1.,max(0.,(t-a)/(c-a)))))
P=cv2.imread(PF).astype('f4')/255; h,w=P.shape[:2]; T=cv2.resize(cv2.imread(TF,0),(w,h)).astype('f4')/255; y,x=np.mgrid[0:h,0:w].astype('f4')
# --- gerçek yara izleri (foto üzerinde ölçüldü, 2000x1125)
L=[[(1592,505),(1570,520),(1530,528),(1495,538),(1465,550),(1425,565),(1395,585)],[(1357,597),(1330,625),(1305,652),(1277,683)],[(1242,660),(1220,685),(1205,720),(1200,750),(1185,780),(1170,805),(1162,822)],[(1152,858),(1172,868),(1190,885)],[(1140,872),(1115,905),(1090,940),(1070,980),(1048,1030),(1030,1075)],[(1595,432),(1565,447),(1530,455)]]; G=[1,1,.9,.8,.75,.45]
M=np.zeros((h,w),'f4')
for l,g in zip(L,G): m=np.zeros((h,w),'f4'); cv2.polylines(m,[np.int32(np.array(l)*8)],False,1,23,cv2.LINE_AA,3); M=np.maximum(M,g*np.clip(b(m,6)*1.25,0,1))
lab=cv2.cvtColor(P,cv2.COLOR_BGR2Lab); l0=lab[...,0]; d=(b(l0,.8)-b(l0,15))*M
lab[...,0]=l0+np.where(d<0,.50*d,.40*d)      # derinlik: gölge tarafı koyulaşır, parlak taraf beyaza kaçmaz
ab=lab[...,1:]; lab[...,1:]=ab+(ab-b(ab,26))*(.35*M)[...,None]+np.float32((2.6,.6))*M[...,None]
C=cv2.cvtColor(lab,cv2.COLOR_Lab2BGR).clip(0,1)
# ışık yanağa toplanır, geri kalan bir ton geri çekilir
fo=np.exp(-((x-1330)/430)**2-((y-700)/360)**2); q=C.mean(2,keepdims=True); C=(q+(C-q)*(.66+.14*fo)[...,None])*(.62+.34*fo)[...,None]
CN=C.clip(0,1).copy()      # kırmızısız hali: video açılınca renk buna doğru yavaşça söner
# renk vurgusu: ÇİZGİ YOK, parlaklık eklenmez. Fotoğrafın ışık-gölgesi aynen kalır, yalnızca yara etinin RENGİ kırmızıya döner; çevresi çok yumuşak kızarır. ROTK = güç
import os; RK=float(os.environ.get('ROTK','.7')); tx_=np.clip(b(np.abs(l0-b(l0,9)),1.6)/5,0,1); kn=np.clip(M*1.1,0,1)*(.30+.70*tx_)
lb=cv2.cvtColor(C.clip(0,1).astype('f4'),cv2.COLOR_BGR2Lab); br=.55*b(kn,14)+.9*b(kn,42)
lb[...,1]+=RK*(30*kn+26*br); lb[...,2]+=RK*(13*kn+9*br); lb[...,0]=lb[...,0]*(1-.10*RK*kn)+RK*1.35*np.clip(d,0,9)*M*.5
C=cv2.cvtColor(lb,cv2.COLOR_Lab2BGR).clip(0,1)
# --- 3D: arka plan (perde) ayrı katman, arkası doldurulmuş; baş ve omuz sürekli derinlikle
def fill(im,m):
    py=[(im*m[...,None],m)]
    while min(py[-1][1].shape)>4: a,c=py[-1]; s=(max(1,a.shape[1]//2),max(1,a.shape[0]//2)); py.append((cv2.resize(a,s,interpolation=3),cv2.resize(c,s,interpolation=3)))
    a,c=py[-1]; r=a/np.maximum(c,1e-4)[...,None]
    for a,c in py[-2::-1]: u=cv2.resize(r,(a.shape[1],a.shape[0]),interpolation=1); k=np.clip(c,0,1)[...,None]; r=np.where(k>1e-3,a/np.maximum(k,1e-3),0)*k+u*(1-k)
    return r
gc=np.where(T>.42,cv2.GC_PR_FGD,cv2.GC_PR_BGD).astype('u1'); e=lambda r:np.ones((r,r),'u1'); fg=(T>.42).astype('u1'); gc[cv2.erode(fg,e(61))>0]=1; gc[cv2.dilate(fg,e(81))==0]=0
_s=(w//2,h//2); g2=cv2.resize(gc,_s,interpolation=0); cv2.grabCut(cv2.resize((np.clip(P*1.5,0,1)*255).astype('u1'),_s),g2,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); S=np.isin(g2,(1,3)).astype('u1'); S=cv2.morphologyEx(cv2.morphologyEx(S,cv2.MORPH_OPEN,e(7)),cv2.MORPH_CLOSE,e(15)); S=cv2.resize(S.astype('f4'),(w,h)); _p=lambda l,v:cv2.fillPoly(S,[np.int32(np.array(l)*w/1400)],v)
_p([(22,790),(34,742),(52,700),(74,664),(100,638),(128,622),(180,605),(250,588),(420,547),(528,512),(560,600),(640,790)],1.); _p([(1195,455),(1262,460),(1330,483),(1400,500),(1400,790),(1100,790)],1.); _p([(1284,0),(1400,0),(1400,497),(1330,480),(1262,457),(1222,455),(1245,435),(1286,345),(1296,200),(1284,110)],0.)
A=np.clip((b(S,2.2)-.40)/.5,0,1); _m=b(((x<w*.375)&(y>w*.34)&(x<w*.30+(y-w*.36)*.9)).astype('f4'),12); A=A*(1-_m)+b(S,7)*_m      # omuz fotoğrafta zaten bulanık: kenarı da yumuşak
PAD=400; BG=fill(C,(cv2.dilate((A>.02).astype('u1'),e(25))==0).astype('f4')); BG=b(cv2.copyMakeBorder(BG,PAD,PAD,PAD,PAD,cv2.BORDER_REFLECT_101),5)
FGc=fill(C,(cv2.erode((A>.97).astype('u1'),e(3))>0).astype('f4')); FGc=np.where((A>.97)[...,None],C,FGc); FG=np.dstack([FGc,A]); FGN=np.dstack([np.where((A>.97)[...,None],CN,FGc),A]).astype('f4'); FG=FG.astype('f4'); TI=b(fill(T[...,None]*np.ones(3,'f4'),(A>.9).astype('f4'))[...,0],14); TI=(TI-np.percentile(TI[A>.9],5))/np.ptp(np.percentile(TI[A>.9],(5,97))); TI=TI.clip(-.2,1.2).astype('f4')
Y,X=np.mgrid[0:H,0:W].astype('f4'); rs=np.random.default_rng(4).random((90,5)); GR=[cv2.resize(np.random.default_rng(i).normal(0,.011,(H*2//3,W*2//3)).astype('f4'),(W,H)) for i in range(8)]
GX,GY=[cv2.Sobel(b(TI,10),5,*o,ksize=5) for o in ((1,0),(0,1))]; _n=np.percentile(np.hypot(GX,GY)[A>.9],90); GX,GY=GX/_n,GY/_n
def kare(f):
    t=f/(N-1)*(1 if NG==N else .9); s_=float(t+.10*np.sin(np.pi*t)/np.pi)      # ilk kareden itibaren hareketli, sonda yumuşak
    z=mix(1.0,1.06,s_); cx,cy=mix(908,940,s_),mix(543,556,s_); tx=mix(-1,1,s_)      # kamera soldan sağa kayar, hafifçe yaklaşır
    dx=(X-W/2)/z; dy=(Y-H/2)/z
    bx=cx+dx/1.0*(1+.03*s_)+85*tx; by=cy+dy*(1+.03*s_); o=cv2.remap(BG,bx+PAD,by+PAD,1,borderMode=cv2.BORDER_REPLICATE)
    mx,my=cx+dx,cy+dy
    for _ in range(3): q=cv2.remap(TI,mx,my,1,borderMode=cv2.BORDER_REPLICATE); k=1+.05*s_*(q-.5); mx=cx+dx/k-tx*27*(q-.5); my=cy+dy/k
    rot=1-ss(.9,4.3,f/F); c=cv2.remap(FGN+(FG-FGN)*rot,mx,my,2,borderMode=cv2.BORDER_REPLICATE); a=c[...,3:].clip(0,1); gx,gy=[cv2.remap(g,mx,my,1,borderMode=cv2.BORDER_REPLICATE) for g in (GX,GY)]
    lx=mix(-.75,.75,s_); li=1+.36*np.clip(-(gx*lx+gy*.25),-1,1); fg=c[...,:3]*li[...,None]      # ışık yüzün üstünde çok yavaş döner
    l=np.zeros((H//2,W//2),'f4')
    for p0,p1,p2,p3,p4 in rs: u=((p0*W+(p2-.5)*60*f/F-tx*60*p3)%W)/2; v=((p1*H-(8+16*p3)*f/F)%H)/2; cv2.circle(l,(int(u*8),int(v*8)),int((.5+2.2*p3*p3)*8),float(.10+.22*p4),-1,16,3)
    st=cv2.resize(b(l,1.3),(W,H))[...,None]*np.float32((.50,.62,.72)); o=o+st*.8; o=o*(1-a)+fg*a+st*.25*(1-a*.7)
    vg=np.clip(1.10-.42*(((X-W*.62)/1300)**2+((Y-H*.5)/820)**2),.25,1)[...,None]; vg=vg*(1-.75*np.clip((X-1560)/160,0,1)*np.clip((Y-960)/70,0,1))[...,None]; o=o*vg; o=np.where(o>.8,.8+.2*np.tanh((o-.8)/.2),o)
    return ((o+GR[f%8][...,None]).clip(0,1)*255).astype('u1')
if __name__=='__main__':
    with get_context('fork').Pool(4) as p:
        if TEST:
            R=p.map(kare,[0,40,82,124]); cv2.imwrite(OUT+'/t_portre.jpg',np.vstack([np.hstack(R[:2]),np.hstack(R[2:])])[::2,::2]); cv2.imwrite(OUT+'/t0.jpg',R[0]); cv2.imwrite(OUT+'/t_wunde.jpg',np.hstack([(P[380:1100,950:1650]*255),(C[380:1100,950:1650]*255)])); cv2.imwrite(OUT+'/t_a.jpg',np.hstack([A*255,TI.clip(0,1)*255])[::2,::2])
        else:
            o=subprocess.Popen((f'''ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - -c:v libx264 -crf 15 -preset medium -pix_fmt yuv420p -movflags +faststart {OUT}/'''+('Giris_Film' if NG>N else 'Giris_Portre')+'.mp4').split(),stdin=-1)
            for i,k in enumerate(p.imap(kare,range(NG),2)):
                if i==0: cv2.imwrite(OUT+'/kapak_portre.png',k)
                o.stdin.write(k.tobytes())
            o.stdin.close(); o.wait()
