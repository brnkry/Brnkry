# Fotos aus dem fertigen Film: viele Bilder des langsamen Zooms deckungsgleich legen und mitteln (Überauflösung)
import cv2,numpy as np,json
P={p['nm']:p for p in json.load(open('pan.json')) if p['k']=='photo'}
FX={'mrs.jpg':(.27,640),'pact.jpg':(.25,640),'mussolini.jpg':(.76,640),'wielun2.jpg':(None,490),'shipfire2.jpg':(None,490),'wp_kap.jpg':(None,490)}
v=cv2.VideoCapture('w1.mp4');k=2/3;o=[]
def e(t):t=min(max(t,0),1);return t*t*(3-2*t)
for nm,(fx,ch) in FX.items():
    p=P[nm];a,b=p['a'],p['b'];v.set(0,1000*(a+.6));F=[]
    while True:
        t=v.get(0)/1000;ok,f=v.read()
        if t>b-.55:break
        F.append((t,f))
    g=cv2.cvtColor(F[len(F)//2][1],6).astype(np.float32);cy=(540-26)*k
    band=g[int(cy-ch*k/2+30):int(cy+ch*k/2-30)]
    # dunkler Rahmen innen (14 px, Wert ~14): Spalten mit sehr kleiner Streuung und Helligkeit
    dk=(band.mean(0)<24)&(band.std(0)<7);xs=np.where(dk)[0]
    grp=np.split(xs,np.where(np.diff(xs)>1)[0]+1);grp=[q for q in grp if len(q)>=6]
    best=None
    for i in range(len(grp)):
        for j in range(i+1,len(grp)):
            L,Rr=grp[i][-1]+1,grp[j][0];w=Rr-L;c=(L+Rr)/2/1280
            for f0 in([fx] if fx else(.265,.735,.22,.78)):
                if abs(c-f0)<.004 and w>150 and(best is None or w>best[0]):best=(w,L,Rr,f0)
    print(nm,best,len(F),flush=True)
    w,L,Rr,f0=best;cx=f0*1280;cwp=w;chp=ch*k;Z=3
    acc=0;n=0;T=b-a
    for t,f in F[::2]:
        z=1+.06*e((t-a)/T);M=np.float32([[z/Z,0,cx-z*cwp/2+z/Z/2-.5],[0,z/Z,cy-z*chp/2+z/Z/2-.5]])
        acc=acc+cv2.warpAffine(f,M,(int(cwp*Z),int(chp*Z)),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=1).astype(np.float32);n+=1
    im=acc/n;zc=1.06;H,W=im.shape[:2];c0=.030   # Rand, der im Zoom nicht immer sichtbar war
    im=im[int(H*c0):int(H*(1-c0)),int(W*c0):int(W*(1-c0))]
    bl=cv2.GaussianBlur(im,(0,0),2.6);im=np.clip(im+(im-bl)*1.3,0,255)
    cv2.imwrite('../w1d/med/'+nm,im,[1,95]);o.append(cv2.resize(im,(int(500*im.shape[1]/im.shape[0]),500)))
cv2.imwrite('sr.jpg',np.hstack(o))
