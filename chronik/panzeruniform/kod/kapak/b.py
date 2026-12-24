from film import *
# 2: Kragenspiegel als Metallrelief, davor der echte Panzer im Rauch
o=licht(stoff(hx('0F1012'),21,s=.22)+.012,1880,470,760,(.95,1,1.08),1.6,.35)
P=np.int32([(1330,-60),(2450,-60),(2540,1500),(1230,1500)]); p=np.zeros((H,W),'u1'); cv2.polylines(p,[P],True,255,30,16); p=p.astype('f4')/255; yy,xx=np.mgrid[0:H,0:W].astype('f4')
aus=np.zeros((H,W),'u1'); cv2.fillPoly(aus,[P],1,16); T=licht(stoff(hx('4F5A47'),31),1300,500,1100,(1,1,.99),.3,.55); ueber(o,T,cv2.GaussianBlur(1-aus.astype('f4'),(0,0),2))
kord=.62+.38*np.sin((xx+yy*1.0)*.16); ueber(o,np.zeros(3,'f4'),np.clip(cv2.GaussianBlur(p,(0,0),18)*1.3,0,.8)); ueber(o,hx('EE8AA5')*kord[...,None],p); leuchten(o,p,np.float32([1,.5,.65]),.22,(10,30,80))
a,d=schaedel(1890,490,930,0); d=schaedel(1890,490,930,0,knochen=False)[1]; v=np.maximum(a,d); ueber(o,np.zeros(3,'f4'),np.clip(cv2.GaussianBlur(np.roll(v,(26,22),(0,1)),(0,0),20)*1.2,0,.92))
R=relief(v,d); ueber(o,np.clip(R[...,None]*np.float32([1.0,.985,.94]),0,1),a); ueber(o,hx('070708'),d); leuchten(o,a,EIS,.10,(14,50,120)); ueber(o,hx('070708'),d*.85)
k=.80; f,m=panzer('09',210,60,k,1130,900); im=cv2.imread(glob.glob(ARS+'09_*')[0]); ph=cv2.warpAffine(im,np.float32([[k,0,1130-210*k],[0,k,900-60*k]]),(W,H),flags=cv2.INTER_AREA)[...,::-1].astype('f4')/255; ph=ph.mean(2,keepdims=True)*np.float32([.93,1,1.03])*.95
rk=np.clip(rauch(5)*.25+.5,0,1); ueber(o,np.float32([.30,.33,.36]),np.clip((yy-820)/420,0,1)*rk*.75); ueber(o,np.zeros(3,'f4'),np.clip(cv2.GaussianBlur(m,(0,0),26),0,.8)); ueber(o,ph*.8+f*.2,m); ueber(o,np.float32([.20,.22,.24]),np.clip((yy-1200)/300,0,1)*np.clip(rauch(9)*.3+.5,0,1)*.9)
o=vignette(o,.45); text(o,'WARUM',110,330,320,KNOCHEN,breite=960); text(o,'TOTENKOPF?',110,740,320,hx('DB2B20'),breite=1110,dunkel=hx('A01C15'))
speichern(o,K+'B.jpg')
