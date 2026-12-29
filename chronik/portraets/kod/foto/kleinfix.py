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
# m2: nur Gesicht und Gewehr waren ausgeschnitten, Helm und Körper lagen im Hintergrund und rissen beim Kameraweg auseinander: den ganzen Mann neu ausschneiden, Feld dahinter ergänzen
i=[str(x) for x in d['namen']].index('m2'); c=d['c0'].copy(); m=d[f'c{i}']; f=d[f'feld{i}']; H,W=c.shape[:2]; X,Y=int(round(f[0]*W)),int(round(f[1]*H)); h,w=m.shape[:2]; al=m[...,3:]/255.
c[Y:Y+h,X:X+w,:3]=(c[Y:Y+h,X:X+w,:3]*(1-al)+m[...,:3]*al).astype('u1')
x0,y0,x1,y1=880,1140,1290,1480; Q=cv2.resize(d['q0'].astype('f4'),(W,H),interpolation=cv2.INTER_LINEAR); li=np.median(Q[y0:y1,846:880],1); re=np.median(Q[y0:y1,1300:1350],1); u=np.linspace(0,1,x1-x0)[None]; fq=li[:,None]*(1-u)+re[:,None]*u; Z=Q[y0:y1,x0:x1]
yy=np.arange(y0,y1)[:,None].astype('f4'); unten=1-np.clip((yy-1425)/40.,0,1); r=((Z-fq)>.05).astype('u1'); r[1440-y0:]=0; z,lb,st,_=cv2.connectedComponentsWithStats(r); r=(lb==1+np.argmax(st[1:,4])).astype('u1'); print('m2 Maske',st[1:].tolist()[:4])
ma=cv2.GaussianBlur(cv2.dilate(r,np.ones((9,9),'u1')).astype('f4'),(0,0),2.2)*unten
zeile=np.array([np.median(Z[k][r[k]>0]) if (r[k]>0).any() else np.nan for k in range(y1-y0)]); ok=np.where(~np.isnan(zeile))[0]; zeile=np.interp(np.arange(y1-y0),ok,zeile[ok]); zeile[:200]=zeile[200]; zeile=cv2.GaussianBlur(zeile[:,None].astype('f4'),(1,0+81),16); print('m2 Tiefe',zeile[40],zeile[200],zeile[300])
g=cv2.GaussianBlur(cv2.dilate(r,np.ones((27,27),'u1')).astype('f4'),(0,0),5)*unten; v0=c[y0:y1,x0-330:x1-330,:3].astype('f4'); v1=c[y0:y1,x0+330:x1+330,:3].astype('f4'); t=np.clip((yy-1205)/25.,0,1)[...,None]; v=v0*(1-t)+v1*t
neu=np.dstack([c[y0:y1,x0:x1,:3],(ma*255).astype('u1')]); c[y0:y1,x0:x1,:3]=np.clip(c[y0:y1,x0:x1,:3]*(1-g[...,None])+v*g[...,None],0,255).astype('u1'); Q[y0:y1,x0:x1]=Z*(1-g)+fq*g
d['c0']=c; d['q0']=cv2.resize(Q,(d['q0'].shape[1],d['q0'].shape[0]),interpolation=cv2.INTER_AREA).astype('f2'); d[f'c{i}']=neu; d[f'feld{i}']=np.array([x0/W,y0/H,(x1-x0)/W,(y1-y0)/H],'f4'); d[f'q{i}']=np.repeat(zeile[::2],(x1-x0)//2,1).astype('f2'); d[f'n{i}']=np.tile(np.array([128,128,255,0],'u1'),(d[f'q{i}'].shape[0],d[f'q{i}'].shape[1],1))
# Rauch: vom Vergrößerungsnetz erfundene harte Ränder (sahen aus wie ein Baumstumpf) weich zeichnen
c=d['c0'].copy(); r=c[...,:3].astype('f4'); m=np.zeros(c.shape[:2],'f4')
for x,y,a,b in ((1035,655,125,125),(745,700,85,72),(900,700,190,120),(560,830,70,40)): cv2.ellipse(m,(x,y),(a,b),0,0,360,1.,-1)
m[845:]=0; m=cv2.GaussianBlur(m,(0,0),16)[...,None]; w=cv2.GaussianBlur(r,(0,0),20)*.8+cv2.GaussianBlur(r,(0,0),7)*.2; c[...,:3]=np.clip(r*(1-m)+w*m,0,255).astype('u1'); d['c0']=c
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
# glas: hinter dem Ärmel klaffte ein grauer Streifen; die Zugmaschine wird gespiegelt ein Stück unter den Mann verlängert
d=lade('glas'); i=[str(x) for x in d['namen']].index('kette'); c=d[f'c{i}']; h,w=c.shape[:2]; E=110; W0=w/float(d[f'feld{i}'][2])
C=np.zeros((h,w+E,4),'u1'); C[:,E:]=c; kante=np.full(h,-1)
for y in range(int(.10*h),h):
    z=np.where(c[y,:,3]>235)[0]
    if len(z)>60: kante[y]=z[0]
k=kante.astype('f4'); ok=np.where(k>=0)[0]; k=np.interp(np.arange(h),ok,k[ok]); k=cv2.GaussianBlur(k[:,None].astype('f4'),(1,0+0) if False else (1,15),4)[:,0]
for y in ok:
    x0=int(k[y])+7
    for t in range(1,E): 
        xz=E+x0-t
        if xz<0: break
        C[y,xz,:3]=c[y,min(w-1,x0+t),:3]; C[y,xz,3]=int(255*np.clip((E-t)/25.,0,1))
    C[y,E+x0:E+x0+9,3]=255
f=d[f'feld{i}'].copy(); d[f'c{i}']=C; d[f'feld{i}']=np.array([f[0]-E/W0,f[1],f[2]+E/W0,f[3]],'f4')
for n in('q','n'):
    a=d[f'{n}{i}']; p=int(round(E/w*a.shape[1])); d[f'{n}{i}']=np.concatenate([np.repeat(a[:,:1],p,1),a],1)
sichere('glas',d); cv2.imwrite('/dev/shm/an/n/kette.jpg',(C[...,:3][...,::-1]*(C[...,3:]/255.)+np.array([200,120,200])*(1-C[...,3:]/255.)).astype('u1'))
# glas: das vordere Rohr des Fernglases lag im Hintergrund und löste sich beim Heranfahren von der Hand; es kommt in die Ebene des Mannes
hg=d['c0'].copy(); i=[str(x) for x in d['namen']].index('mann'); m=d[f'c{i}'].astype('f4'); f=d[f'feld{i}'].copy(); W0=hg.shape[1]/float(d['feld0'][2]); H0=hg.shape[0]/float(d['feld0'][3]); X,Y=int(round(f[0]*W0)),int(round(f[1]*H0)); R=40
P=[[(858,716),(880,706),(905,696),(922,690),(940,691),(955,702),(970,716),(990,731),(1000,738),(998,744),(1037,772),(1018,798),(1005,801),(985,800),(960,797),(900,775),(856,774)],
   [(868,790),(985,801),(1012,814),(1030,829),(1047,847),(1034,876),(1008,902),(986,935),(966,972),(958,975),(940,967),(925,951),(917,946),(920,985),(905,1018),(876,1016),(890,940),(893,860),(880,840),(866,815)]]
b=np.zeros(hg.shape[:2],'u1')
for p in P: cv2.fillPoly(b,[np.array(p,'i4')],255)
ab_=cv2.GaussianBlur(cv2.erode(b,np.ones((3,3),'u1')).astype('f4'),(0,0),1.5)/255.
h,w=m.shape[:2]; m=np.concatenate([m,np.repeat(m[:,-1:]*[1,1,1,0],R,1)],1); am=m[...,3]/255.; aus=np.zeros((h,w+R),'f4'); cv2.fillPoly(aus,[np.array([(903,850),(975,846),(985,950),(900,950),(897,880)],'i4')-[X,Y]],1.); am*=1-cv2.GaussianBlur(aus,(0,0),2.5)
hb=hg[Y:Y+h,X:X+w+R,:3].astype('f4'); bb=ab_[Y:Y+h,X:X+w+R]*(1-am); s=am+bb; rgb=(m[...,:3]*am[...,None]+hb*bb[...,None])/np.maximum(s,1e-3)[...,None]; rgb=np.where(s[...,None]>.01,rgb,m[...,:3])
d[f'c{i}']=np.dstack([np.clip(rgb,0,255),np.clip(s*255,0,255)]).astype('u1'); d[f'feld{i}']=np.array([f[0],f[1],f[2]+R/W0,f[3]],'f4')
for n in('q','n'):
    a=d[f'{n}{i}']; p=int(round(R/w*a.shape[1])); d[f'{n}{i}']=np.concatenate([a,np.repeat(a[:,-1:],p,1)],1)
g=cv2.GaussianBlur(cv2.dilate(b,np.ones((23,23),'u1')).astype('f4')/255.,(0,0),5)[...,None]; v=np.roll(hg[...,:3],-205,1).astype('f4'); hg[...,:3]=np.clip(hg[...,:3]*(1-g)+v*g,0,255).astype('u1'); d['c0']=hg; sichere('glas',d)
# glas: einzelne dunkle Staubpunkte im Himmel
hg=d['c0'].copy(); him=hg[:int(.318*hg.shape[0]),:,:3].copy(); gl=cv2.medianBlur(him,31); df=np.abs(him.astype('f4')-gl.astype('f4')).max(2); mk=(df>9).astype('u1')
z,lb,st,_=cv2.connectedComponentsWithStats(cv2.dilate(mk,np.ones((5,5),'u1')))
gut=np.isin(lb,[k for k in range(1,z) if st[k,4]<900 and st[k,0]>25 and st[k,0]+st[k,2]<him.shape[1]-25]); g=cv2.GaussianBlur(cv2.dilate(gut.astype('u1'),np.ones((7,7),'u1')).astype('f4'),(0,0),2.5)[...,None]
rausch=him.astype('f4')-cv2.GaussianBlur(him.astype('f4'),(0,0),3); hg[:him.shape[0],:,:3]=np.clip(him*(1-g)+(gl+np.roll(rausch,60,1)*(1-g))*g,0,255).astype('u1'); print('glas Himmelspunkte',int(len(np.unique(lb[gut])))); d['c0']=hg; sichere('glas',d)
# winter5: dunkle Punkte im Himmel
d=lade('winter5'); hg=d['c0'].copy(); m=np.zeros(hg.shape[:2],'f4')
for x,y,a,b in ((1978,640,16,14),(1989,677,18,18),(2040,856,15,14),(357,945,42,14)): cv2.ellipse(m,(x,y),(a,b),0,0,360,1.,-1)
m=cv2.GaussianBlur(m,(0,0),4)[...,None]; hg[...,:3]=np.clip(hg[...,:3]*(1-m)+np.roll(hg[...,:3],-95,1).astype('f4')*m,0,255).astype('u1'); d['c0']=hg; sichere('winter5',d)
# haus38: der Tiefensprung zwischen Dach und Himmel ergab eine Sägezahnkante; der Himmel steigt jetzt weich vom Dachrand weg
d=lade('haus38'); q=d['q0'].astype('f4'); h,w=q.shape; rgb=cv2.resize(d['c0'][...,:3],(w,h),interpolation=cv2.INTER_AREA).astype('f4').mean(2); gr=float(np.percentile(q,99)-np.percentile(q,1)); u=np.percentile(q,1)
him=((q-u)/gr<.115).astype('u1'); him[int(.50*h):]=0; him=cv2.dilate(him,np.ones((5,5),'u1')); dist,lab=cv2.distanceTransformWithLabels(him,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
z=np.zeros(lab.max()+1,'f4'); z[lab[him==0]]=q[him==0]; nah=z[lab]; t=np.clip(dist/230.,0,1); t=t*t*(3-2*t); n=np.where(him>0,nah*(1-t)+q*t,q); nn=cv2.GaussianBlur(n,(0,0),6); k=cv2.GaussianBlur(cv2.dilate(him,np.ones((9,9),'u1')).astype('f4'),(0,0),4); n=n*(1-k)+nn*k; d['q0']=n.astype('f2'); sichere('haus38',d)
# reihe: schmaler Kontaktschatten unter den Tigern (im Original vorhanden, beim Ausschneiden verloren gegangen); er liegt in der Ebene des Panzers und fährt mit
d=dict(np.load(V+'reihe.npz')); H,W=d['c0'].shape[:2]; PU,PR=44,44
for n in ('t4','t5','t6'):
    i=[str(x) for x in d['namen']].index(n); c=d[f'c{i}'].astype('f4'); h,w=c.shape[:2]; c=np.pad(c,((0,PU),(0,PR),(0,0))); a=c[...,3]/255.; L=np.zeros(a.shape,'f4'); hoch=11 if n!='t6' else 15
    for x in range(w):
        z=np.where(a[:,x]>.47)[0]
        if len(z)<30: continue
        L[int(z[-1])-30:int(z[-1])+hoch,x]=1.
    L=np.maximum(L,np.roll(cv2.erode(L,np.ones((13,1),'u1')),22,1)); s=.80*cv2.GaussianBlur(L,(0,0),sigmaX=7,sigmaY=4.5); k=a+(1-a)*s
    c[...,:3]=(c[...,:3]*a[...,None]+np.array([26.,20.,15.])*((1-a)*s)[...,None])/np.maximum(k,1e-3)[...,None]; c[...,3]=k*255; d[f'c{i}']=np.clip(c,0,255).astype('u1'); f=d[f'feld{i}']; d[f'feld{i}']=np.array([f[0],f[1],f[2]*(w+PR)/w,f[3]*(h+PU)/h],'f4')
    for m in ('q','n'):
        x=d[f'{m}{i}']; pu,pr=int(round(PU/h*x.shape[0])),int(round(PR/w*x.shape[1])); d[f'{m}{i}']=np.pad(x,((0,pu),(0,pr))+((0,0),)*(x.ndim-2),mode='edge')
sichere('reihe',d)
# truemmer: Schmutzpunkte der alten Aufnahme im freien Himmel
d=lade('truemmer'); c=d['c0'].copy(); g=c[...,:3].astype('f4').mean(2).astype('u1'); H,W=g.shape; bh=cv2.morphologyEx(cv2.GaussianBlur(g,(0,0),1.2),cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(45,45))); m=(bh>5).astype('u1'); frei=np.zeros((H,W),'u1'); frei[:600,1480:]=1; frei[520:,2300:]=0; m*=frei
for x,y,r in ((1217,160,14),(52,70,12)): cv2.circle(m,(x,y),r,1,-1)
m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13))); f=cv2.inpaint(np.ascontiguousarray(c[...,:3]),m,9,cv2.INPAINT_TELEA).astype('f4'); f=f+np.random.default_rng(3).normal(0,1.6,(H,W,1)); k=cv2.GaussianBlur(m.astype('f4'),(0,0),2.5)[...,None]; k=np.clip(k*1.6,0,1); c[...,:3]=np.clip(c[...,:3]*(1-k)+f*k,0,255).astype('u1'); d['c0']=c; print('truemmer Punkte',cv2.connectedComponents(m)[0]-1); sichere('truemmer',d)
# rohr: waagerechtes Band im ergänzten Himmel über dem Panzer
d=lade('rohr'); c=d['c0'].copy(); a=c[...,:3].astype('f4'); H,W=a.shape[:2]; y=np.arange(H,dtype='f4'); w=np.clip((y-150)/170,0,1)*np.clip((640-y)/110,0,1); w=(w*w*(3-2*w))[:,None,None]; b=cv2.GaussianBlur(a[:1100],(0,0),sigmaX=30,sigmaY=120); b=np.concatenate([b,a[1100:]]); b=b+np.random.default_rng(4).normal(0,1.2,(H,W,1)); c[...,:3]=np.clip(a*(1-w)+b*w,0,255).astype('u1'); d['c0']=c; sichere('rohr',d)
# zwei: Kratzer der alten Aufnahme auf Rohr und Turm (wurden durch die Bewegung zu Rauten)
d=lade('zwei'); i=[str(x) for x in d['namen']].index('vorn'); c=d[f'c{i}'].copy(); g=c[...,:3].astype('f4').mean(2); innen=cv2.erode((c[...,3]>200).astype('u1'),np.ones((9,9),'u1')); th=cv2.morphologyEx(np.clip(g,0,255).astype('u1'),cv2.MORPH_TOPHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))); m=((th>26)&(innen>0)).astype('u1'); m[:,:360]=0; n,lab,st,_=cv2.connectedComponentsWithStats(m); k=np.zeros_like(m)
for j in range(1,n):
    if st[j,4]<420: k[lab==j]=1
k=cv2.dilate(k,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11))); f=cv2.inpaint(np.ascontiguousarray(c[...,:3]),k,7,cv2.INPAINT_TELEA); w=np.clip(cv2.GaussianBlur(k.astype('f4'),(0,0),1.5)*1.6,0,1)[...,None]; c[...,:3]=np.clip(c[...,:3]*(1-w)+f*w,0,255).astype('u1'); d[f'c{i}']=c
nn=d[f'n{i}']; kk=cv2.dilate(cv2.resize(k,(nn.shape[1],nn.shape[0]),interpolation=cv2.INTER_NEAREST),np.ones((5,5),'u1')); nn=nn.copy(); nn[...,:3]=cv2.inpaint(np.ascontiguousarray(nn[...,:3]),kk,5,cv2.INPAINT_TELEA); d[f'n{i}']=nn; print('zwei Kratzer',n-1,[(int(st[j,0]),int(st[j,1]),int(st[j,4])) for j in range(1,n)][:20]); sichere('zwei',d)
# dorf: Punkte und Striche im freien Himmel zwischen den Scheunen
d=lade('dorf'); c=d['c0'].copy(); g=c[...,:3].astype('f4').mean(2).astype('u1'); H,W=g.shape; bh=cv2.morphologyEx(cv2.GaussianBlur(g,(0,0),1.),cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(61,61))); m=(bh>5).astype('u1'); frei=np.zeros((H,W),'u1'); frei[:470,1130:2150]=1; frei[430:,1420:]=0; m*=frei; m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))
b=c[...,:3].astype('f4'); z=(1-m).astype('f4')[...,None]; ff=cv2.GaussianBlur(b*z,(0,0),26)/np.maximum(cv2.GaussianBlur(z[...,0],(0,0),26),1e-3)[...,None]+np.random.default_rng(5).normal(0,1.3,(H,W,1)); w=np.clip(cv2.GaussianBlur(m.astype('f4'),(0,0),2.5)*1.6,0,1)[...,None]; c[...,:3]=np.clip(b*(1-w)+ff*w,0,255).astype('u1'); d['c0']=c; sichere('dorf',d)
