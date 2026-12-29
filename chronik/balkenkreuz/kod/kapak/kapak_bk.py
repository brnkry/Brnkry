"""Balkenkreuz kapağı: python3 kapak_bk.py KLIP.mp4 KARE Quarterback.otf CIKTI quer|dik|post|story
Filmin ilk klibinden tek kare; yalnız beyaz haç parlar (kuralı: tek parlayan nesne, kısa soru)."""
import sys,os
kl_,nr,fn,OUT,ART=sys.argv[1:6]; K0=os.path.dirname(os.path.abspath(__file__))+'/../../../'
s=open(K0+'stahlhelm/kod/kapak/kapak_helm.py').read().split("EN = os.environ")[0]; sys.argv=['x','.','.',fn,OUT]+({'dik':['dik'],'story':['story'],'post':['post']}.get(ART,['1'])); exec(s)
q=open(K0+'narben/kod/kapak/kapak_narben.py').read(); exec(q[q.index('def balken'):q.index('# 1: Skorzeny')] if q.index('def balken')<q.index('# 1: Skorzeny') else ''); 
v=cv2.VideoCapture(kl_); v.set(1,int(nr)); im=v.read()[1]; k_=im.shape[1]/1280; AKZ=(.24,.08,.90)
KX,KY=464*k_,537*k_                                    # Mitte des Kreuzes im Quellbild
z,zx,zy=dict(quer=(4.5,1610,720),dik=(6.,900,2260),story=(5.8,900,1990),post=(5.2,960,1470))[ART]; z=z/k_
M=np.float32([[z,0,zx-KX*z],[0,z,zy-KY*z]]); c=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101).astype('f4')/255
c=np.clip(c+.5*(c-blur(c,4))+.35*(c-blur(c,14)),0,1); g=c.mean(2,keepdims=True)
# Kreuzmaske: hell und farblos, nur im Fenster um das Kreuz
b=150*z*k_/4.5*1.55; fen=((np.abs(X-zx)<b)&(np.abs(Y-zy)<b)).astype('f4'); m=np.clip((g[...,0]-.55)/.15,0,1)*fen
n,l,st,_=cv2.connectedComponentsWithStats((m>.5).astype('u1')); i=1+int(np.argmax(st[1:,4])); m=blur(m*(cv2.dilate((l==i).astype('f4'),np.ones((9,9)))),1.5)
lum=np.exp(-(((X-zx)/(W*.42 if ART=='quer' else W*.62))**2+((Y-zy)/(H*.55 if ART=='quer' else W*.75))**2))
o=(g*.75+c*.25)*np.float32((1.08,1.,.93)); o=np.clip(o,0,1)**1.15*(.20+.86*lum)[...,None]
for r,k in ((110,.75),(45,.6),(16,.35)): o=1-(1-o)*(1-(blur(m,r)*k)[...,None].clip(0,.75)*np.float32((1.,.95,.88)))
o=o*(1-m[...,None])+np.float32((1.,.99,.97))*(.90+.10*g)*m[...,None]
br=lambda t,h,sp:schrift(np.zeros((H,W,3),'f4'),t,0,300,h,WEISS,sp)[1]-sp
pas=lambda t,b,sp:int(200*b/br(t,200,sp))
t1,t2='WARUM','DIESES KREUZ?'
if ART=='quer':
    o=o*(1-.45*np.clip((1000-X)/800,0,1))[...,None]; h2=pas(t2,1010,2); o,_,_=schrift(o,t1,84,170,215,WEISS); o=balken(o,t2,88,480,h2); o=pfeil(o,(600,1220),(960,1170),(1330,870),18,34,88); ende(vig(o),'Balkenkreuz_Kapak_1')
else:
    B=1500 if ART!='post' else 1500; h2=pas(t2,B,2); h1=int(h2*1.55); p=int(h2*.17); y1=dict(dik=640,story=520,post=120)[ART]
    k=np.clip((Y-(y1+h1+h2+90))/420,0,1); k=k*k*(3-2*k); o=(blur(o,30)*.6*(1-k)[...,None]+o*k[...,None])
    if ART!='post': u=np.clip(((3330 if ART=='dik' else 3020)-Y)/560,0,1); o=o*(.05+.95*u*u*(3-2*u))[...,None]
    o,_,_=schrift(o,t1,int((W-br(t1,h1,8))/2),y1,h1,WEISS,8); o=balken(o,t2,int((W-br(t2,h2,2))/2),y1+h1+70+p,h2)
    if ART=='story':
        o,_,_=schrift(o,'HIER KLICKEN',int((W-br('HIER KLICKEN',74,8))/2),3145,74,WEISS,8); r=np.zeros((H,W),'f4'); x1,a1,x2,a2=482,3294,1688,3556
        for q in np.arange(x1,x2,72): [cv2.line(r,(int(q),w),(int(min(q+42,x2)),w),1,9,16) for w in (a1,a2)]
        for q in np.arange(a1,a2,72): [cv2.line(r,(w,int(q)),(w,int(min(q+42,a2))),1,9,16) for w in (x1,x2)]
        o=o*(1-r[...,None])+np.float32(WEISS)*r[...,None]
    o=o+RN.normal(0,.009,(H,W,1)); Z=(1080,1080) if ART=='post' else (1080,1920); cv2.imwrite(OUT+'/'+dict(dik='Balkenkreuz_Facebook_9x16_DE',story='Balkenkreuz_Story_Bild',post='Balkenkreuz_YouTube_Gonderi_DE')[ART]+'.jpg',(cv2.resize(o.clip(0,1).astype('f4'),Z,interpolation=3)*255).astype('u1'),[1,95])
