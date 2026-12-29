"""Kombat: Himmel über dem Foto weiterführen (die Oberkante war als schräge Linie zu sehen) und den Rahmen des Originals im Himmel verwischen"""
import numpy as np,cv2,os,shutil
V='/dev/shm/kino/kombat.npz'; A='/dev/shm/an/kombat_alt.npz'
if not os.path.exists(A): shutil.copy2(V,A)
d=dict(np.load(A)); c=d['c0'].copy(); H,W=c.shape[:2]; b=c[...,:3].astype('f4'); yy,xx=np.mgrid[:H,:W].astype('f4')
# 1. Rahmenlinien: Foto lag bei x 240..2640, y ab 351
g=lambda v:np.exp(-(v/78.)**2)
unten=1-np.clip((yy-1650)/250,0,1); w=np.maximum(g(yy-351)*np.clip((xx-150)/90,0,1)*np.clip((2730-xx)/90,0,1),np.maximum(g(xx-240),g(xx-2640))*np.clip((yy-270)/80,0,1)*unten)
k=cv2.resize(b,(W//8,H//8),interpolation=cv2.INTER_AREA); k=cv2.resize(cv2.GaussianBlur(k,(0,0),17),(W,H),interpolation=cv2.INTER_CUBIC); w=np.clip(w*1.25,0,1)[...,None]; b=b*(1-w)+k*w
# 1b. Fleck und Punkt im Himmel links unter der Pistole
m=np.zeros((H,W),'f4'); cv2.ellipse(m,(775,1550),(44,62),0,0,360,1.,-1); cv2.circle(m,(782,1422),14,1.,-1); m=cv2.GaussianBlur(m,(0,0),7)[...,None]; b=b*(1-m)+np.roll(b,-170,1)*m
# 2. oben 900 Zeilen Himmel anfügen: gespiegelt, nach oben immer weicher
P=900; o=b[1:P+1][::-1].copy(); weich=cv2.resize(cv2.GaussianBlur(cv2.resize(np.vstack([o,b[:600]]),(W//8,(P+600)//8),interpolation=cv2.INTER_AREA),(0,0),26),(W,P+600),interpolation=cv2.INTER_CUBIC); t=np.clip((np.arange(P+600)-(P-40))/330.,0,1); t=(t*t*(3-2*t))[:,None,None]
ganz=np.vstack([o,b]); ganz[:P+600]=weich*(1-t)+ganz[:P+600]*t; r=np.random.RandomState(5).normal(0,1,ganz.shape[:2]).astype('f4'); r=cv2.GaussianBlur(r,(0,0),1.3); m=np.zeros(ganz.shape[:2],'f4'); m[:P+600]=(1-t[...,0]); ganz+=(r*4.5*m)[...,None]
d['c0']=np.dstack([np.clip(ganz,0,255).astype('u1'),np.vstack([np.full((P,W),255,'u1'),c[...,3]])]); f=d['feld0']; d['feld0']=np.array([f[0],-P/H*f[3],f[2],f[3]*(1+P/H)],'f4')
for n in('q0','n0','f0'):
    a=d[n]; p=int(round(P/H*a.shape[0])); z=np.repeat(a[:1],p,0); d[n]=np.concatenate([z,a],0)
    if n=='q0': d[n][:p+int(.10*a.shape[0])]=np.median(a[:40])      # Himmelstiefe ohne Stufe
np.savez(V+'.neu.npz',**d); os.replace(V+'.neu.npz',V); print(d['c0'].shape,d['feld0'],d['q0'].shape,d['n0'].shape,d['f0'].shape)
cv2.imwrite('/dev/shm/an/n/kb.jpg',cv2.resize(d['c0'][...,:3][...,::-1],None,fx=.3,fy=.3,interpolation=cv2.INTER_AREA))
