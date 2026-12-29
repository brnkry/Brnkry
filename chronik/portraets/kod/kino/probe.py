"""Kontrollblatt: SKAL=.4 python3 probe.py modul.funktion t0,t1,... aus.jpg [spalten]"""
import sys,importlib,time; from motor import *
m,f=sys.argv[1].rsplit('.',1); fn=getattr(importlib.import_module(m),f); L=[]; T0=time.time()
for x in sys.argv[2].split(','):
    a=time.time(); b=fn(float(x)); b=np.ascontiguousarray(b[...,::-1]); L.append(b); print(x,round(time.time()-a,2),'s',flush=True); cv2.putText(b,x,(6,20),0,.55,(255,255,255),1,cv2.LINE_AA)
n=int(sys.argv[4]) if len(sys.argv)>4 else 8; L+=[np.zeros_like(L[0])]*(-len(L)%n if len(L)>n else 0); n=min(n,len(L)); cv2.imwrite(sys.argv[3],np.vstack([np.hstack(L[k:k+n]) for k in range(0,len(L),n)]),[1,90])
