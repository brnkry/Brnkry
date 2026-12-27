"""Yazısız iki giriş denemesi: ilk kare = kapağın yazısız hali.
A: renkli film karesi canlanır, renk çekilir, gerçek film oynar.  B: renkli portre (3D) -> yumuşak geçiş -> film.
python3 giris.py NB CIKTI [A_renkli.png B_renkli.png]  (renkli kareler 16:9; verilmezse kaba yer tutucu renk)"""
import sys,os,cv2,numpy as np,subprocess
from multiprocessing import get_context
cv2.setNumThreads(1); NB,OUT=sys.argv[1:3]; W,H,F=1280,720,25; Y,X=np.mgrid[0:H,0:W].astype('f4'); LK=np.float32((1.,.97,.92))
ss=lambda a,b,t:(lambda q:(lambda r:r if np.ndim(r) else float(r))(q*q*(3-2*q)))(np.clip((t-a)/(b-a),0,1)); mix=lambda a,b,k:a+(b-a)*k; blur=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
def lin(L,b): m=np.zeros((H,W),'f4'); [cv2.polylines(m,[np.int32(np.float64(p)*8)],False,1,b,cv2.LINE_AA,3) for p in L]; return np.clip(blur(m,6)*1.2,0,1)
def pol(p,s=7,w=W): m=np.zeros((H,w),'f4'); cv2.fillPoly(m,[np.int32(p)],1); return blur(m,s)
def norm(g,g_=.92): a,b=np.percentile(g,(.8,99.4)); return np.clip((g-a)/(b-a),0,1)**g_
def film():   # 56..83. kareler, ara kareler hazır
    p=OUT+'/f'; 
    if not os.path.isdir(p):
        os.makedirs(p); subprocess.run(f"ffmpeg -v error -y -i {NB}/PAKET/film/F1_Skorzeny_nah1.mp4 -vf select='gte(n\\,56)',setpts=N/30/TB,crop=509:286:90:48,minterpolate=fps=180:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,format=gray {p}/%03d.png",shell=True,check=True)
    return [cv2.resize(cv2.imread(f'{p}/{n}',0),(W,H),interpolation=4) for n in sorted(os.listdir(p))]
FI=film(); a_,b_=np.percentile(FI[0],(.8,99.4)); FI=[(np.clip((x.astype('f4')-a_)/(b_-a_),0,1)**.92).astype('f4') for x in FI]
GA0=lin([[(566,446),(585,420),(602,402),(630,400),(665,401),(718,394)],[(676,326),(718,336)],[(690,372),(728,386)]],26)
dis=cv2.DISOpticalFlow_create(1); u8=lambda x:(x*255).astype('u1'); FL=[]; fl=None
for x in FI: fl=blur(dis.calc(u8(x),u8(FI[0]),fl),9); FL.append(fl.copy())   # yara ışığı yüzle birlikte gider
p_=cv2.imread(NB+'/d3/sk_por.jpg',0); k=720/455; MB=np.float32([[k,0,75*k],[0,k,-215*k]]); W2=1551; X2=np.mgrid[0:H,0:W2][1].astype('f4')   # portre sağa doğru daha geniş: kamera kayınca kenar boş kalmasın
PB=norm(cv2.warpAffine(cv2.fastNlMeansDenoising(p_,None,6,5,13),MB,(W2,H),flags=2,borderMode=cv2.BORDER_REFLECT).astype('f4'))
PB=PB*np.clip((X2+60)/420,.25,1); d=cv2.imread(NB+'/d3/sk_por_d.png',0); d=cv2.resize(d,p_.shape[::-1]).astype('f4')/255; DB=blur(cv2.dilate(cv2.warpAffine(d,MB,(W2,H),flags=1,borderMode=cv2.BORDER_REPLICATE),np.ones((9,9))),5)
GB0=lin([[(1192,448),(1150,456),(1118,470),(1085,492),(1052,516),(1030,536)]],26); GB0=cv2.copyMakeBorder(GB0,0,0,0,W2-W,cv2.BORDER_CONSTANT)
def tint(g,reg):   # kaba yer tutucu renk
    t=np.ones((*g.shape,3),'f4')*np.float32(reg[0]); 
    for m,c in reg[1:]: t=t*(1-m[...,None])+np.float32(c)*m[...,None]
    return np.clip(g[...,None]*t,0,1)
def renkA():
    if len(sys.argv)>3: return cv2.resize(cv2.imread(sys.argv[3]),(W,H),interpolation=3).astype('f4')/255
    g=FI[0]; sky=np.clip((blur(g,3)-.62)/.2,0,1)*(1-pol([(100,0),(870,0),(890,200),(835,520),(180,520)],4)); face=pol([(172,285),(185,205),(330,112),(520,85),(640,95),(700,190),(750,262),(790,228),(838,300),(822,490),(795,505),(812,640),(700,725),(240,725),(190,470)])
    return tint(g,[(.86,1.,.95),(pol([(0,380),(180,390),(260,725),(0,725)]),(.80,.92,1.1)),(sky,(1.05,1.0,.94)),(face,(.70,.86,1.12))])
def renkB():
    if len(sys.argv)>4: return cv2.resize(cv2.imread(sys.argv[4]),(W2,H),interpolation=3).astype('f4')/255
    face=pol([(565,150),(600,60),(760,40),(1080,45),(1150,130),(1200,330),(1255,225),(1312,225),(1325,300),(1300,440),(1255,545),(1205,530),(1190,725),(690,725),(600,560),(570,400)],w=W2)
    return tint(PB,[(1.0,.93,.86),(pol([(520,0),(1290,0),(1260,200),(1190,230),(1110,60),(600,60),(560,190)],w=W2),(.72,.88,1.05)),(face,(.72,.86,1.10))])
AB0=np.load(OUT+'/film_ab.npz')['ab'].astype('f4') if os.path.exists(OUT+'/film_ab.npz') else None   # DDColor (film_ab.py), kare 56 koordinatında
def labf(g,ab): L=cv2.cvtColor(np.dstack([g.astype('f4')]*3),cv2.COLOR_BGR2Lab)[...,:1]; return cv2.cvtColor(np.dstack([L,ab]),cv2.COLOR_Lab2BGR).clip(0,1)
VOLL=os.environ.get('VOLL')   # film baştan sona renkli
CA,CB=(renkA() if AB0 is None else labf(FI[0],AB0)),renkB(); grau=lambda c:(c@np.float32((.114,.587,.299)))[...,None]
kalt=lambda g:np.clip(g**1.08*np.float32((1.02,.97,.90))*(1-.08*(1-g))+np.float32((.035,.024,.017))*(1-g),0,1)
VG=np.clip(1.14-.5*(((X-W/2)/840)**2+((Y-H*.48)/520)**2),.25,1)[...,None]
def glut(c,g):
    c=c*(1+.62*g[...,None]); c=np.where(c>.74,.74+.26*np.tanh((c-.74)/.26),c)
    for s,v in ((12,.16),(40,.18)): c=1-(1-c)*(1-(blur(g,s)*v)[...,None].clip(0,.6)*LK)
    return c
welle=lambda x,x0,x1,q,b=.24:np.exp(-(((x-x0)/(x1-x0)-(-.4+1.8*q))/b)**2)
def zoom(c,z,px,py,ty=0.,b=1): M=np.float32([[z,0,px-z*px],[0,z,py-z*py+ty]]); return cv2.warpAffine(c,M,(W,H),flags=b,borderMode=cv2.BORDER_REPLICATE)
def fin(c,f,k=1.): return (np.clip(c*mix(1,VG,k),0,1)*255+np.random.default_rng(f).normal(0,3.2,(H,W,1))).clip(0,255).astype('u1')
def filmbild(sp,farbe,g,z):   # sp: ara kare no; farbe 1=renkli
    i=min(len(FI)-1,int(round(sp))); x=FI[i][...,None]; fl=FL[i]; mx,my=X+fl[...,0],Y+fl[...,1]
    c=kalt(x)
    if farbe>0 and AB0 is not None: c=mix(c,labf(x[...,0],cv2.remap(AB0,mx,my,1,borderMode=1)),farbe)
    elif farbe>0: q=cv2.remap(CA/np.maximum(blur(grau(CA)[...,0],2)[...,None],.05),mx,my,1,borderMode=1).clip(0,3); q=blur(q,2.); c0=np.clip(x*q,0,1); c0=c0 if i else CA; c=mix(c,c0,farbe)
    m=cv2.remap(GA0,mx,my,1)*g(cv2.remap(X,mx,my,1)); return zoom(glut(c,m),z,690,360,b=2)
nA,nB1,nU,nB=82,72,14,136
def A(f):
    t=f/F; r=np.arange(f)/F; sp=float(np.sum(.55+2.6*ss(.1,1.5,r)) if f else 0)*(len(FI)-1)/A.tot
    return fin(filmbild(sp,1. if VOLL else 1-ss(.7,2.1,t),lambda x:.35+.9*welle(x,560,730,ss(.1,2.2,t)),1+.20*ss(-1.2,3.6,t)-.2*ss(-1.2,3.6,0)),f,ss(0,.8,t))
A.tot=float(np.sum(.55+2.6*ss(.1,1.5,np.arange(nA)/F)))
def portre(t):
    p=t/3.; z=1+.30*p**1.15+1.5*ss(2.2,3.6,t)**1.3; tx=95*p; q=DB[:,:W]; px,py=1110,480
    for _ in range(3): zz=z*(1+.30*p*(q-.55)); mx=(X-px)/zz+px-tx*(q-.55)+(px-W*.62)*min(p,1.2)*.5; my=(Y-py)/zz+py+16*p*(q-.55)+(py-H*.5)*min(p,1.2)*.35; q=cv2.remap(DB,mx,my,1,borderMode=1)
    c=cv2.remap(CB,mx,my,2,borderMode=1).clip(0,1); c=mix(c,kalt(grau(c)),ss(2.2,3.1,t)*.85); g=cv2.remap(GB0,mx,my,1)*(.35+.9*welle(cv2.remap(X2,mx,my,1),1200,1025,ss(.2,2.2,t)))
    return glut(c,g)
def B(f):
    t=f/F; u=np.clip((f-(nB1-nU))/nU,0,1) if f>=nB1-nU else 0; u=float(u)
    if u<1: a=portre(t); a=blur(a,.01+13*ss(0,1,u)) if u>0 else a
    if u>0:
        g0=f-(nB1-nU); sp=float(np.sum(.6+1.5*ss(.2,1.4,np.arange(g0)/F)))*(len(FI)-1)/B.tot; tb=g0/F
        b=filmbild(sp,0,lambda x:.30+.9*welle(x,560,730,ss(.5,2.6,tb)),1.12+.75*(1-ss(-.2,1.5,tb))); b=blur(b,.01+13*(1-ss(0,1,u))) if u<1 else b
        e=ss(.12,.88,u); a=b if u>=1 else a*(1-e)+b*e; bl=np.exp(-((u-.5)/.22)**2); a=1-(1-a.clip(0,1))*(1-.42*bl*np.exp(-((X-W*(.2+.7*u))/520)**2)[...,None]*LK)   # soğuk projektör ışığı
    return fin(a,f,ss(0,.8,t))
B.tot=float(np.sum(.6+1.5*ss(.2,1.4,np.arange(nB-nB1+nU)/F)))
if __name__=='__main__':
    with get_context('fork').Pool(4) as P:
        if os.environ.get('T'): cv2.imwrite(OUT+'/A_ilk.png',CA*255); cv2.imwrite(OUT+'/B_ilk.png',CB*255); cv2.imwrite(OUT+'/t.jpg',np.vstack([np.hstack([cv2.resize(x,(640,360),interpolation=3) for x in P.map(fn,L)]) for fn,L in ((A,[0,20,45,80]),(B,[0,35,55,60]),(B,[64,67,71,130]))])); cv2.imwrite(OUT+'/A_ilk.png',CA*255); cv2.imwrite(OUT+'/B_ilk.png',CB*255)
        else:
            for fn,n,nm in ((A,nA,'A'),(B,nB,'B')):
                if VOLL and nm=='B': continue
                o=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - -c:v libx264 -crf 17 -preset fast -pix_fmt yuv420p {OUT}/{nm}.mp4'.split(),stdin=-1)
                for x in P.imap(fn,range(n),2): o.stdin.write(x.tobytes())
                o.stdin.close(); o.wait()
