# ses3d/ses2_3d/ses3_3d içindeki yalnızca anlatım izini üretip cümle arası sessizlikleri ölçer
import sys,re,subprocess,numpy as np,json
K='/home/user/Brnkry/chronik/kragen/kod/'
def olc(f,args,end):
    s=open(K+f).read(); i=s.index('t=np.arange(n)/SR'); ns={}; sys.argv=['x']+args
    exec(compile(s[:i],f,'exec'),ns); v=np.abs(ns['vo']).max(1); e=v[:len(v)//480*480].reshape(-1,480).max(1); q=20*np.log10(e+1e-7)<-40; r=[];i=0
    while i<len(q):
        j=i
        while j<len(q) and q[j]: j+=1
        if j-i>=28 and i>0 and j<len(q): r.append((round(i/100,2),round((j-i)/100,2)))
        i=max(j,i+1)
    return r
import io,contextlib
for f,a in json.loads(sys.argv[1]):
    try:
        with contextlib.redirect_stdout(io.StringIO()): r=olc(f,a,0)
        g=[x[1] for x in r]; print(f,'adet',len(g),'ortanca',np.median(g),'uzun olanlar',r)
    except Exception as x: print(f,'HATA',repr(x))
