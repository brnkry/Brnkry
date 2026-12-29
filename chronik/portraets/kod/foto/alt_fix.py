"""Alt (Carius zu Hause): Wand über dem Foto weiterführen; beim Zurückfahren war die Oberkante mit einer gespiegelten Rahmenleiste zu sehen"""
import numpy as np,cv2,os,shutil
V='/dev/shm/kino/alt.npz'; A='/dev/shm/an/alt_alt.npz'
if not os.path.exists(A): shutil.copy2(V,A)
d=dict(np.load(A)); c=d['c0']; H,W=c.shape[:2]; P=400; z=c[2:14,:,:3].astype('f4').mean(0)
a,b=1235,1335; z[a:b]=z[a]+(z[b]-z[a])*np.linspace(0,1,b-a)[:,None]      # Antenne des Modellpanzers nicht nach oben ziehen
z=cv2.GaussianBlur(z[None],(0,1) if False else (9,1),1.6)[0]; o=np.repeat(z[None],P,0); r=np.random.RandomState(3).normal(0,1,(P,W)).astype('f4'); r=cv2.GaussianBlur(r,(0,0),1.1); u=c[20:200,300:900,:3].astype('f4'); st=float((u-cv2.GaussianBlur(u,(0,0),4)).std()); o+=(r/r.std()*st)[...,None]; print('Korn',round(st,2))
g=c[:,:,:3].astype('f4'); t=np.clip(np.arange(26)/26.,0,1)[:,None,None]; g[:26]=z[None]*(1-t)+g[:26]*t
d['c0']=np.dstack([np.clip(np.vstack([o,g]),0,255).astype('u1'),np.vstack([np.full((P,W),255,'u1'),c[...,3]])]); f=d['feld0']; d['feld0']=np.array([f[0],f[1]-P/H*f[3],f[2],f[3]*(1+P/H)],'f4')
for n in('q0','n0','f0'):
    if n in d: x=d[n]; p=int(round(P/H*x.shape[0])); d[n]=np.concatenate([np.repeat(x[3:4],p,0),x],0)
np.savez(V+'.neu.npz',**d); os.replace(V+'.neu.npz',V); print(d['c0'].shape,d['feld0'],d['q0'].shape)
# turm: Himmel über dem Foto gespiegelt weiterführen; kurz nach dem Schuss war die Oberkante als heller Streifen zu sehen
V='/dev/shm/kino/turm.npz'; A='/dev/shm/an/turm_alt.npz'
if not os.path.exists(A): shutil.copy2(V,A)
d=dict(np.load(A)); H=d['c0'].shape[0]; P=220
for n in ('c0','q0','n0','f0'):
    if n in d: x=d[n]; p=int(round(P/H*x.shape[0])); d[n]=np.pad(x,((p,0),)+((0,0),)*(x.ndim-1),mode='reflect' if n in('c0','n0') else 'edge')
f=d['feld0']; d['feld0']=np.array([f[0],f[1]-P/H*f[3],f[2],f[3]*(1+P/H)],'f4'); np.savez(V+'.neu.npz',**d); os.replace(V+'.neu.npz',V); print('turm',d['c0'].shape,d['feld0'])
# osten: unter dem Tiger endete die dunkle Unterseite mit harter Schnittkante; weicher Schatten nach unten, in der Ebene des Panzers (fährt mit)
V='/dev/shm/kino/osten.npz'; A='/dev/shm/an/osten_vor_schatten.npz'
if not os.path.exists(A): shutil.copy2(V,A)
d=dict(np.load(A)); i=[str(x) for x in d['namen']].index('panzer'); P=110; c=np.pad(d[f'c{i}'].astype('f4'),((0,P),(0,0),(0,0))); h,w=c.shape[:2]; a=c[...,3]/255.; u=np.full(w,np.nan)
for x in range(w):
    z=np.where(a[:,x]>.5)[0]
    if len(z)>60: u[x]=z[-1]
ok=np.where(~np.isnan(u))[0]; u=np.interp(np.arange(w),ok,u[ok]); u=cv2.GaussianBlur(u[None].astype('f4'),(0,0),9)[0]; y=np.arange(h)[:,None]; s=np.clip((y-(u[None]-26))/26.,0,1)*(1-np.clip((y-(u[None]-2))/88.,0,1))**1.7
x=np.arange(w)[None]; r=np.clip((x-(ok[0]-4))/60.,0,1)*np.clip((ok[-1]+4-x)/60.,0,1); s=cv2.GaussianBlur((s*r*r*(3-2*r)).astype('f4'),(0,0),3)
e=np.clip((y-(u[None]-34))/34.,0,1)*a; c[...,:3]*=(1-.62*e*e*r)[...,None]      # letzte Reihen der Ketten laufen ins Dunkel
k=a+(1-a)*s; c[...,:3]=(c[...,:3]*a[...,None]+np.array([13.,11.,10.])*((1-a)*s)[...,None])/np.maximum(k,1e-3)[...,None]; c[...,3]=k*255; d[f'c{i}']=np.clip(c,0,255).astype('u1'); f=d[f'feld{i}']; d[f'feld{i}']=np.array([f[0],f[1],f[2],f[3]*h/(h-P)],'f4')
for m in ('q','n','f'):
    if f'{m}{i}' in d: x=d[f'{m}{i}']; p=int(round(P/(h-P)*x.shape[0])); d[f'{m}{i}']=np.pad(x,((0,p),)+((0,0),)*(x.ndim-1),mode='edge')
np.savez(V+'.neu.npz',**d); os.replace(V+'.neu.npz',V); print('osten',d[f'c{i}'].shape,d[f'feld{i}'],d[f'q{i}'].shape)
