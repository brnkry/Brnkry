import subprocess,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor as X
V=sys.argv[1]; T=float(sys.argv[2]); k=8
def f(i):
    a=i*T/k; r=subprocess.run(['ffmpeg','-v','error','-threads','1','-ss',f'{a:.3f}','-t',f'{T/k+.04:.3f}','-i',V,'-an','-vf','scale=160:90:flags=fast_bilinear,format=gray','-f','rawvideo','-'],capture_output=True); a=np.frombuffer(r.stdout,np.uint8).reshape(-1,90,160).astype(np.float32); return r.stderr.decode()[:200],len(a),np.abs(np.diff(a,axis=0)).mean((1,2)),a.mean((1,2))
with X(4) as ex: R=list(ex.map(f,range(k)))
print('hata',[r[0] for r in R if r[0]],'kare',sum(r[1] for r in R)-(k-1))
d=np.concatenate([r[2] for r in R]); br=np.concatenate([r[3][:len(r[2])] for r in R]); m=np.array([np.median(d[max(0,i-6):i+7]) for i in range(len(d))])
print('sicrama',[(round((i+1)/25,2),round(float(d[i]),1)) for i in range(len(d)) if d[i]>3 and d[i]>2.2*m[i]])
z=[i for i in range(len(d)) if d[i]<.03]; g=[]
for i in z:
    if g and i-g[-1][1]<=1: g[-1][1]=i
    else: g.append([i,i])
print('donuk (>3 kare)',[(round(a/25,2),b-a+1,round(float(br[a]),1)) for a,b in g if b-a>=3])
z=[i for i in range(len(br)) if br[i]<2]; g=[]
for i in z:
    if g and i-g[-1][1]<=1: g[-1][1]=i
    else: g.append([i,i])
print('siyah',[(round(a/25,2),round((b-a+1)/25,2)) for a,b in g])
