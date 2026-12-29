"""Bilderrahmen aus c_alt entzerren: Rahmen + Passepartout als Textur, Bildausschnitt als Loch; fehlende Ecke (hinter dem Kopf) aus der linken Ecke gespiegelt"""
import cv2,numpy as np,math
i=cv2.imread('/tmp/claude-0/s/732440802147/scratchpad/cf/d3/c_alt.png'); h,w=i.shape[:2]; print(w,h)
AU=np.float32([(.1505,.0225),(.4822,.0675),(.4822,.3552),(.1505,.3465)]); IN=np.float32([(.230,.0815),(.4115,.1025),(.4115,.311),(.2285,.303)])
f=w/2/math.tan(math.radians(48)/2); A=AU*[w,h]-[w/2,h/2]; H=cv2.getPerspectiveTransform(np.float32([[0,0],[1,0],[1,1],[0,1]]),A.astype('f4')); K=np.diag([f,f,1.]); G=np.linalg.inv(K)@H; r=np.linalg.norm(G[:,0])/np.linalg.norm(G[:,1]); print('Verhältnis Rahmen b/h',r,'Winkel',float(G[:,0]@G[:,1]/np.linalg.norm(G[:,0])/np.linalg.norm(G[:,1])))
R=1200; W=int(R*r); T=cv2.getPerspectiveTransform((AU*[w,h]).astype('f4'),np.float32([[0,0],[W,0],[W,R],[0,R]])); o=cv2.warpPerspective(i,T,(W,R),flags=cv2.INTER_LANCZOS4); q=cv2.perspectiveTransform((IN*[w,h]).astype('f4')[None],T)[0]/[W,R]; print('Bild im Rahmen',np.round(q,4),'Verhältnis',(q[1,0]-q[0,0])*W/((q[3,1]-q[0,1])*R)); cv2.imwrite('/dev/shm/an/rahmen.jpg',o); np.save('/dev/shm/f/rahmen_in.npy',q)
# fehlende Ecke spiegeln, Bild durch Passepartout ersetzen, Loch 9:16 mit Schattenfuge
o=o.astype('f4'); sp=o[:,::-1].copy(); m=np.zeros((R,W),'f4'); m[:,int(.52*W):]=1; m=cv2.GaussianBlur(m,(0,0),14)[...,None]; o=o*(1-m)+sp*m
X=np.linspace(0,1,W); a,b=int(.185*W),int(.80*W); y0,y1=int(.125*R),int(.885*R); L=cv2.GaussianBlur(o[:,a-10:a+1].mean(1,keepdims=True),(1,0),0,sigmaY=25) if 0 else cv2.blur(o[:,a-10:a+1].mean(1,keepdims=True),(1,61)); Q=cv2.blur(o[:,b:b+10].mean(1,keepdims=True),(1,61)); k=np.clip((np.arange(W)-a)/(b-a),0,1)[None,:,None]; F=L*(1-k)+Q*k; F+=np.random.default_rng(1).normal(0,1.2,F.shape); m=np.zeros((R,W),'f4'); m[y0:y1,a:b]=1; m=cv2.GaussianBlur(m,(0,0),5)[...,None]; o=o*(1-m)+F*m
o=o+(o.mean(2,keepdims=True)-o)*.55
x0,x1,yo,yu=[v for v in (.2538,.7311,.1519,.8562)]; z=np.zeros((R,W),'f4'); cv2.rectangle(z,(int(x0*W)-5,int(yo*R)-5),(int(x1*W)+4,int(yu*R)+4),1.,-1); z=cv2.GaussianBlur(z,(0,0),2.2)[...,None]; o=o*(1-.62*z)
cv2.imwrite('/dev/shm/kino/rahmen.png',o.clip(0,255).astype('u1')); cv2.imwrite('/dev/shm/an/rahmen2.jpg',cv2.resize(o.clip(0,255).astype('u1'),None,fx=.6,fy=.6))
