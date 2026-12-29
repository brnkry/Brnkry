"""python3 probe.py modul funktion t1,t2,... aus.jpg [spalten] : Bilder einer Szene als Bogen"""
import sys,os,importlib,time; sys.path.insert(0,'/home/user/Brnkry/chronik/portraets/kod/kino'); os.environ.setdefault('SKAL','.4'); from hilf import *
m=importlib.import_module(sys.argv[1]); f=getattr(m,sys.argv[2]); T=[float(x) for x in sys.argv[3].split(',')]; V=[]; t0=time.time()
for t in T: b=f(t)[...,::-1].copy(); cv2.putText(b,f'{t:.2f}',(8,BH-10),0,.6,(0,255,255),2); V.append(b)
s=int(sys.argv[5]) if len(sys.argv)>5 else 6
while len(V)%s: V.append(np.zeros_like(V[0]))
cv2.imwrite(sys.argv[4],np.vstack([np.hstack(V[i:i+s]) for i in range(0,len(V),s)]),[1,90]); print(len(T),'Bilder',round(time.time()-t0,1),'s')
