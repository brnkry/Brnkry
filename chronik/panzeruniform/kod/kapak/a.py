from film import *
# 1: Wort aus Oel, Pfeil auf die leuchtenden Kragenspiegel
o=licht(stoff(hx('59644F'),11),1050,560,1350,(1,1,.99),.55,.55)
b=1330; k=b/2048; X,Y=1230,45; f,m,ms=mann_film(0,270,2048,b,1440)
F=np.zeros((H,W,3),'f4'); M=np.zeros((H,W),'f4'); G=M.copy(); F[Y:,X:]=f[:H-Y]; M[Y:,X:]=m[:H-Y]
# Kragenspiegel: Schaedel und rosa Paspel des Kragens
S=np.zeros((H,W),'f4'); DD=S.copy()
for px,py,r in ((410,2025,-6),(1482,2025,5)): a,d=schaedel(px*k+X,(py-270)*k+Y,225*k,r); S=np.maximum(S,a); DD=np.maximum(DD,d)
P=S*0; P[Y:,X:]=np.clip(ms['pink'][:H-Y]*2.2-.3,0,1); P[:900]=0
ueber(o,np.zeros(3,'f4'),np.clip(cv2.GaussianBlur(M,(0,0),40)*.8,0,.7)); F*=.92; ueber(o,F,M)
ueber(o,hx('0A0A0C'),schein(np.maximum(S,DD),9,.02)); ueber(o,KNOCHEN,S); ueber(o,hx('0A0A0C'),DD); ueber(o,hx('FF9DB6'),P)
leuchten(o,S,EIS,.55,(6,22,70)); leuchten(o,P,np.float32([1,.52,.66]),.8,(5,16,46)); ueber(o,hx('0A0A0C'),DD*.8); kr=np.zeros((H,W),'f4'); cv2.circle(kr,(1995,209),19,1,-1,16); ueber(o,cv2.GaussianBlur(o,(0,0),9),cv2.GaussianBlur(kr,(0,0),4)); o=vignette(o,.4)
text(o,'WARUM',110,120,330,KNOCHEN,breite=1090)
w=text(o,'SCHWARZ?',110,560,400,None,breite=1250,fett=9,schatten=False); d=oel(o,w,5,9,400,xb=(100,760)); g=np.maximum(w,d); r=np.clip((1-cv2.distanceTransform((g<.5).astype('u1'),cv2.DIST_L2,5)/9)*4+.5,0,1); leuchten(o,r,EIS,.42,(10,34,90)); ueber(o,hx('FBF6E8'),r); nass(o,g)
pfeil(o,[(880,1075),(990,1270),(1262,1215)],26,kopf=78)
speichern(o,K+'A.jpg')
