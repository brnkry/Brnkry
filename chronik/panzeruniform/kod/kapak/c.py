from film import *
# 3: Besatzung in Schwarz auf ihrem Panzer IV, Foto im Filmlook
KOPF=[(158,650,62),(330,405,62),(420,375,75),(530,375,62),(835,410,62),(935,405,62)]; k=1.25
yy,xx=np.mgrid[0:H,0:W].astype('f4'); s=np.clip(rauch(12)*.22+.5,0,1)[...,None]; o=np.float32([.15,.18,.21])*(1-s)+np.float32([.42,.47,.51])*s; o=licht(o,1050,420,1150,(.97,1,1.04),.65,.5)
CR=[(0,560),(250,300),(1000,300),(1010,560),(1130,900),(1240,1020),(1100,1030),(930,740),(700,640),(520,640),(490,900),(200,1010),(0,1010)]
f,m=panzer('03',0,275,k,0,0,[hx('0B0B0D'),hx('1D1F1F'),hx('485044'),hx('75806C'),hx('A7AE96')],(.17,.30,.48,.68),5,haut=(0,0,CR,KOPF))
im=cv2.warpAffine(cv2.imread(glob.glob(ARS+'03_*')[0]),np.float32([[k,0,0],[0,k,-275*k]]),(W,H),flags=cv2.INTER_CUBIC)[...,::-1].astype('f4')/255
z=np.zeros((H,W),'f4'); cv2.fillPoly(z,[np.int32([(x*k,(y-275)*k) for x,y in CR])],1); z=cv2.GaussianBlur(z,(0,0),30)[...,None]; g=im.mean(2,keepdims=True)
tank=g**1.25*np.float32([.86,.92,.88])*.72; crew=np.clip((im-.02)*1.08,0,1); dunkel=np.clip((.40-g)/.12,0,1); crew=crew*(1-.38*dunkel)
ph=tank*(1-z)+crew*z; ph=np.clip(ph+.35*(ph-cv2.GaussianBlur(ph,(0,0),2)),0,1); F=ph*.88+f*.12
rim=np.clip((1-cv2.distanceTransform((m<.5).astype('u1'),cv2.DIST_L2,5)/5)*3+.5,0,1)*(1-m); ob=np.clip((900-yy)/250,0,1)*np.clip((1330-xx)/150,0,1); leuchten(o,rim*ob,EIS,.75,(5,20,60)); ueber(o,EIS,rim*ob*.9); ueber(o,F,m)
st=np.clip((xx-1600)/420+(rausch(H,W,70,8)*.22),0,1)*np.clip((yy-820)/260,0,1); ueber(o,np.float32([.10,.12,.135])*(.6+.8*s),st); o=vignette(o,.4)
text(o,'NUR IM',1590,190,330,KNOCHEN,breite=850); text(o,'PANZER',1590,600,330,hx('DB2B20'),breite=850,dunkel=hx('A01C15'))
speichern(o,K+'C.jpg')
