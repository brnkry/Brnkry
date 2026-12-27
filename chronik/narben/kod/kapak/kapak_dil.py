"""Narben kapağı, dört dil: python3 kapak_dil.py ILK_KARE.png Quarterback.otf CIKTI quer|dik|post|story de en es pt
quer = YouTube 16:9 (2560x1440), dik = Facebook 9:16 (1080x1920), post = YouTube gönderisi (1080x1080, yalnız de), story = Instagram/Facebook story (1080x1920, link çerçeveli, yalnız de). Yazı güvenli alanda: y 270..1240, x 65..920."""
import sys,os
a,f,o,art=sys.argv[1:5]; LG=sys.argv[5:]; K0=os.path.dirname(os.path.abspath(__file__)); s=open(K0+'/kapak_narben.py').read().split('# 1: Skorzeny')[0].replace('__file__','DATEI'); DATEI=K0+'/x'; sys.argv=['x','.',f,o]; exec(s)
if art in('dik','story'): W,H=2160,3840; X,Y=np.meshgrid(np.arange(W,dtype='f4'),np.arange(H,dtype='f4'))
if art=='post': W,H=2160,2160; X,Y=np.meshgrid(np.arange(W,dtype='f4'),np.arange(H,dtype='f4'))
AKZ=(.24,.08,.90); TX_=dict(de=('WARUM','NARBEN?'),en=('WHY','SCARS?'),es=('¿POR QUÉ','CICATRICES?'),pt=('POR QUE','CICATRIZES?')); N0=np.zeros((H,W,3),'f4'); im=cv2.imread(a)
br=lambda t,h,sp:schrift(N0,t,0,300,h,WEISS,sp)[1]-sp
def pas(t,b,hmax,sp): return int(min(hmax,200*b/br(t,200,sp)))      # verilen genişliğe sığan harf boyu
for l in LG:
    t1,t2=TX_[l]
    if art=='quer':
        c=cv2.resize(im,(W,H),interpolation=2).astype('f4')/255; c=c*(1-.25*np.clip((760-X)/500,0,1))[...,None]
        h2=143 if l=='de' else pas(t2,838,170,2); h1=166 if l=='de' else pas(t1,812,215,6); p=int(h2*.17); hg=60+p; y1=int(664-(h1+hg+h2)/2)
        if l=='de': y1=478
        y2=704 if l=='de' else y1+h1+hg; c,_,_=schrift(c,t1,78,y1,h1,WEISS); c=balken(c,t2,82,y2,h2); c=pfeil(c,(2430,1215),(2350,960),(2092,802),18,32,84); ende(c,'Narben_Kapak_'+l.upper())
    elif art=='post':      # kare: yazı sol üstte alnın üstünde, yara ve ok tamamen açıkta
        z,x0,y0=1.72,668,302; c=cv2.warpAffine(im,np.float32([[z,0,-x0*z],[0,z,y0]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101).astype('f4')/255; c=np.clip(c+.25*(c-blur(c,3)),0,1)
        k=np.clip((Y-y0+10)/330,0,1); k=k*k*(3-2*k); g=blur(c,60)*np.float32((.62,.66,.80))*.62; c=(c*k[...,None]+g*(1-k)[...,None])*(1-.42*np.clip((760-Y)/260,0,1))[...,None]
        h2=pas(t2,1180,200,4); h1=pas(t1,900,172,8); p=int(h2*.17); y1=84; c,_,_=schrift(c,t1,96,y1,h1,WEISS,8); c=balken(c,t2,100,y1+h1+56+p,h2,4)
        c=pfeil(c,(1870,1800),(1810,1590),(1522,1392),18,32,82); c=c+RN.normal(0,.010,(H,W,1)); cv2.imwrite(f'{o}/Narben_YouTube_Gonderi_{l.upper()}.jpg',(cv2.resize(c.clip(0,1).astype('f4'),(1080,1080),interpolation=3)*255).astype('u1'),[1,95])
    elif art=='story':      # altta HIER KLICKEN ve link çıkartması için kesikli çerçeve
        z,x0,y0=1.92,742,800; c=cv2.warpAffine(im,np.float32([[z,0,-x0*z],[0,z,y0]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101).astype('f4')/255; c=np.clip(c+.25*(c-blur(c,3)),0,1)
        k=np.clip((Y-y0+10)/420,0,1); k=k*k*(3-2*k); g=blur(c,70)*np.float32((.62,.66,.80))*.62; u=np.clip((2860-Y)/520,0,1); u=u*u*(3-2*u); c=(c*k[...,None]+g*(1-k)[...,None])*(u*(1-.35*np.clip((1250-Y)/350,0,1)))[...,None]
        h2=pas(t2,1560,250,4); h1=pas(t1,1120,215,8); p=int(h2*.17); y1=440; c,_,_=schrift(c,t1,int((W-br(t1,h1,8))/2),y1,h1,WEISS,8); c=balken(c,t2,int((W-br(t2,h2,4))/2),y1+h1+72+p,h2,4)
        c=pfeil(c,(1950,2480),(1890,2220),(1590,2010),19,34,88); c,_,_=schrift(c,'HIER KLICKEN',int((W-br('HIER KLICKEN',74,8))/2),3145,74,WEISS,8)
        m=np.zeros((H,W),'f4'); x1,y1_,x2,y2_=482,3294,1688,3556
        for q in np.arange(x1,x2,72): [cv2.line(m,(int(q),v),(int(min(q+42,x2)),v),1,9,cv2.LINE_AA) for v in (y1_,y2_)]
        for q in np.arange(y1_,y2_,72): [cv2.line(m,(v,int(q)),(v,int(min(q+42,y2_))),1,9,cv2.LINE_AA) for v in (x1,x2)]
        c=c*(1-m[...,None])+np.float32(WEISS)*m[...,None]; c=c+RN.normal(0,.008,(H,W,1)); cv2.imwrite(f'{o}/Narben_Story_Bild.jpg',(cv2.resize(c.clip(0,1).astype('f4'),(1080,1920),interpolation=3)*255).astype('u1'),[1,95])
    else:
        z,x0,y0=2.9,862,560; c=cv2.warpAffine(im,np.float32([[z,0,-x0*z],[0,z,y0]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101).astype('f4')/255; c=np.clip(c+.35*(c-blur(c,3)),0,1)
        k=np.clip((Y-y0+10)/420,0,1); k=k*k*(3-2*k); u=np.clip((3690-Y)/480,0,1); u=(.02+.98*u*u*(3-2*u))*(1-.38*np.clip((1330-Y)/420,0,1)*np.clip(Y/500,0,1)); g=blur(c,70)*np.float32((.62,.66,.80))*(.42+.30*np.clip(Y/y0,0,1))[...,None]; c=(c*k[...,None]+g*(1-k)[...,None])*u[...,None]      # alın karanlıktan çıkar
        c=c.clip(0,1); h2=pas(t2,1460,250,4); h1=pas(t1,1120 if len(t1)<6 else 1240,245,8); p=int(h2*.17); y1=545; c,_,_=schrift(c,t1,int((W-br(t1,h1,8))/2),y1,h1,WEISS,8); c=balken(c,t2,int((W-br(t2,h2,4))/2),y1+h1+78+p,h2,4)
        c=pfeil(c,(1850,3010),(1840,2720),(1590,2480),20,36,92); c=c+RN.normal(0,.010,(H,W,1)); cv2.imwrite(f'{o}/Narben_Facebook_9x16_{l.upper()}.jpg',(cv2.resize(c.clip(0,1).astype('f4'),(1080,1920),interpolation=3)*255).astype('u1'),[1,95])
