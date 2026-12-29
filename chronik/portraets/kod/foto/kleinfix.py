"""Kleine Korrekturen an fertigen Ebenen: Staubpunkte am Himmel (reihe), blaue Feldbluse (gegen)"""
import numpy as np,cv2,os
V='/dev/shm/kino/'
def lade(n):
    alt=f'/dev/shm/an/{n}_alt.npz'
    if not os.path.exists(alt): import shutil; shutil.copy2(V+n+'.npz',alt)
    return dict(np.load(alt))
def sichere(n,d): np.savez(V+n+'.neu.npz',**d); os.replace(V+n+'.neu.npz',V+n+'.npz')
d=lade('reihe'); c=d['c0'].copy(); f=c.shape[1]/1500; m=np.zeros(c.shape[:2],'u1')
for x,y,r in ((1366,466,7),(1282,307,6)): cv2.circle(m,(int(x*f),int(y*f)),int(r*f),255,-1)
t=cv2.inpaint(c[...,:3].copy(),m,7,cv2.INPAINT_TELEA); k=cv2.GaussianBlur(m.astype('f4')/255,(0,0),2)[...,None]; c[...,:3]=(c[...,:3]*(1-k)+t*k).astype('u1'); d['c0']=c; sichere('reihe',d)
d=lade('gegen'); print(d['namen'],[d[f'c{i}'].shape for i in range(len(d['namen']))])
for i,n in enumerate(d['namen']):
    if n!='hg': continue      # der blaue Mann steht in der Hintergrundebene
    c=d[f'c{i}'].copy(); h=cv2.cvtColor(c[...,:3].copy(),cv2.COLOR_RGB2HSV).astype('f4'); w=np.clip(1-np.abs(h[...,0]-113)/34,0,1)**.4; w=cv2.GaussianBlur(w,(0,0),2)
    o=np.zeros(w.shape,'f4'); y,x=[int(v) for v in (c.shape[0]*.755,c.shape[1]*.415)]; cv2.ellipse(o,(x,y),(int(.085*c.shape[1]),int(.115*c.shape[0])),0,0,360,1.,-1); w*=cv2.GaussianBlur(o,(0,0),22)
    h[...,1]*=1-.86*w; r=cv2.cvtColor(np.clip(h,0,255).astype('u1'),cv2.COLOR_HSV2RGB).astype('f4'); r*=1+w[...,None]*(np.array([1.03,1.03,.90])-1); c[...,:3]=np.clip(r,0,255).astype('u1'); d[f'c{i}']=c
sichere('gegen',d)
# hoehe: helle Staubpunkte im blauen Himmel
d=lade('hoehe'); c=d['c0'].copy(); H,W=c.shape[:2]; b=c[...,:3].copy(); l=cv2.cvtColor(b,cv2.COLOR_RGB2GRAY); e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))
auf=l.astype('i2')-cv2.morphologyEx(l,cv2.MORPH_OPEN,e); ab=cv2.morphologyEx(l,cv2.MORPH_CLOSE,e).astype('i2')-l; m=((auf>9)|(ab>12)).astype('u1'); m[int(.50*H):]=0
z,L,s,_=cv2.connectedComponentsWithStats(m,connectivity=8); k=np.zeros(z,'u1')
for i in range(1,z): k[i]=1 if 3<=s[i,4]<420 and max(s[i,2],s[i,3])<40 else 0
m=cv2.dilate(k[L],np.ones((7,7),'u1')); print('hoehe Punkte',int(k.sum()),'Anteil %.4f'%m.mean()); t=cv2.inpaint(b,m*255,5,cv2.INPAINT_TELEA); w=cv2.GaussianBlur(m.astype('f4'),(0,0),1.5)[...,None]; w=np.clip(w*1.3,0,1); c[...,:3]=(b*(1-w)+t*w).astype('u1'); d['c0']=c; sichere('hoehe',d)
# is2: Baumstamm und Laub enden oben weich statt an der Fotokante
d=lade('is2'); print(d['namen'],[np.round(d[f'feld{i}'],3).tolist() for i in range(len(d['namen']))])
for i,n in enumerate(d['namen']):
    if n=='hg': continue
    c=d[f'c{i}'].copy(); f=d[f'feld{i}']; y=f[1]+np.arange(c.shape[0])/c.shape[0]*f[3]; t=np.clip((y-.035)/.085,0,1); t=t*t*(3-2*t); c[...,3]=(c[...,3]*t[:,None]).astype('u1'); d[f'c{i}']=c
sichere('is2',d)
# karte: Nasenschatten wirkte im Film wie ein Bart: Schatten zur Hauthelligkeit daneben aufhellen
d=lade('karte'); i=[str(x) for x in d['namen']].index('mann'); c=d[f'c{i}'].copy(); f=c.shape[1]/1049.
lab=cv2.cvtColor(c[...,:3].copy(),cv2.COLOR_RGB2LAB).astype('f4'); m=np.zeros(c.shape[:2],'f4'); cv2.ellipse(m,(int(733*f),int(608*f)),(int(27*f),int(13*f)),-14,0,360,1.,-1); m=cv2.GaussianBlur(m,(0,0),5.5*f)
z=np.zeros(c.shape[:2],'u1'); cv2.ellipse(z,(int(700*f),int(610*f)),(int(9*f),int(6*f)),0,0,360,1,-1); ziel=np.array([np.median(lab[...,k][z>0]) for k in range(3)]); ziel[0]*=.90; print('Haut daneben',ziel, 'Schatten',lab[int(608*f),int(735*f)])
dunkel=np.clip((ziel[0]-lab[...,0])/30.,0,1)*m
for k,s in((0,.72),(1,.6),(2,.6)): lab[...,k]+=(ziel[k]-lab[...,k])*dunkel*s
c[...,:3]=cv2.cvtColor(np.clip(lab,0,255).astype('u1'),cv2.COLOR_LAB2RGB); d[f'c{i}']=c; sichere('karte',d)
