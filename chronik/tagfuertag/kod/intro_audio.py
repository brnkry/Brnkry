import numpy as np, json, subprocess
sr=48000
v=np.fromfile('v48.raw',np.float32)
# Schnittpunkte (Stillemitte) und Pausen
cuts=[(9.68,1.2),(14.88,0.5),(18.90,1.4),(24.17,1.6),(34.25,0.8),(37.77,1.0),(40.98,0.9),(49.13,1.6),(58.81,0.6),
      (63.30,1.8),(68.24,0.8),(72.84,1.4),(78.05,0.6),(86.08,2.0),(91.91,1.0),(94.86,1.0),(100.82,0.8),(106.08,2.2)]
parts=[];prev=0
for t,p in cuts:
    parts.append(v[int(prev*sr):int(t*sr)]); parts.append(np.zeros(int(p*sr),np.float32)); prev=t
parts.append(v[int(prev*sr):])
nv=np.concatenate(parts)
json.dump(cuts,open('cuts.json','w'))
# Musik verlängern: 0..100 dann ab 70 (Überblendung 0.6 s), Feinjustage per Korrelation
m=np.fromfile('m48.raw',np.float32).reshape(-1,2)
mono=m.mean(1)
t2=100.0; best=None
for L in np.arange(28.5,31.5,0.0005):
    a=mono[int(t2*sr):int(t2*sr)+sr//2]; b=mono[int((t2-L)*sr):int((t2-L)*sr)+sr//2]
    c=(a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum())
    if best is None or c>best[0]: best=(c,L)
print('splice corr',best)
L=best[1]; i2=int(t2*sr); i1=int((t2-L)*sr); xf=int(0.6*sr)
r=np.linspace(0,1,xf)[:,None]
m2=np.concatenate([m[:i2],m[i2:i2+xf]*(1-r)+m[i1:i1+xf]*r,m[i1+xf:]])
OFF=9.5
total=OFF+len(nv)/sr+5.0
print('voice new len',len(nv)/sr,'total',total,'music',len(m2)/sr)
N=int(total*sr); m2=m2[:N]
if len(m2)<N: m2=np.concatenate([m2,np.zeros((N-len(m2),2),np.float32)])
fo=int(3*sr); m2[-fo:]*=np.linspace(1,0,fo)[:,None]
vv=np.zeros(N,np.float32); vv[int(OFF*sr):int(OFF*sr)+len(nv)]=nv
nv.tofile('voice_new.raw'); m2.astype(np.float32).tofile('music_new.raw'); vv.tofile('voice_full.raw')
