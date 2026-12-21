# Cümle aralarına nefes: sessiz noktaları bulur, zaman.json yazar. python3 zaman3d.py VCUT.wav CIKTI.json
import sys,json,subprocess,numpy as np
SR=48000; a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
# (v3 zamanı, eklenen süre, yayılma)
P=[(4.60,.40,.45),(5.90,.28,.40),(7.75,.25,.3),(10.65,.30,.3),(15.2,.45,.35),(19.6,.40,.35),(25.25,.40,.35),(29.0,1.0,.02),(33.42,.0,.1),(39.6,.30,.4),(42.75,.40,.35),(46.98,.35,.4),(48.4,.35,.35),(53.05,.45,.35),(57.2,.35,.35),(65.6,.55,.4),(70.2,.40,.35),(73.3,.20,.3),(75.6,.35,.35),(78.55,.30,.3)]
o=[]
for p,d,w in P:
    if not d: continue
    if p==29.0: o.append([p,d,w]); continue
    v=p-(3.6 if p>29 else 0); c=np.arange(v-.32,v+.32,.01); e=[np.sqrt((a[int((x-.035)*SR):int((x+.035)*SR)]**2).mean()) for x in c]; i=int(np.argmin(np.array(e)+np.abs(c-v)*.002)); q=c[i]+(3.6 if p>29 else 0)
    db=20*np.log10(e[i]+1e-7); print(p,'->',round(q,2),round(db,1),'dB'); 
    if db<-42: o.append([round(q,3),d,w])
json.dump(o,open(sys.argv[2],'w')); print('ek',round(sum(x[1] for x in o),2))
