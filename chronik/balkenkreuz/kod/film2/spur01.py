"""Kreuze in der Kolonne (Klip 01) verfolgen -> spur01.json: Panzer 1 und 2, je Bild x, y, Breite (Quellpixel)"""
import cv2,json,numpy as np
v=cv2.VideoCapture('/root/.claude/uploads/20fcd4ae-a45e-586b-9e5a-d5e860e017bc/9b3cf513-download.mp4'); F=[]
while 1:
    ok,f=v.read()
    if not ok: break
    F.append(f)
K={1:([0,30,60,90,120,144],[.355,.368,.383,.374,.416,.42],[.82,.65,.563,.64,.68,.78]),2:([0,60,90,120,144],[.449,.48,.457,.457,.453],[.09,.03,.16,.307,.437])}
R={}
for k,(a,x,y) in K.items():
    P=[]
    for i,f in enumerate(F):
        X,Y=np.interp(i,a,x)*1280,np.interp(i,a,y)*720; r=62 if k==1 else 34; x0,y0=int(max(0,X-r)),int(max(0,Y-r)); g=f[y0:int(Y+r),x0:int(X+r)].min(2)
        n,lb,st,ce=cv2.connectedComponentsWithStats((g>165).astype('u1')); best=None
        for j in range(1,n):
            w,h,ar=st[j,2],st[j,3],st[j,4]
            if ar>40 and .6<w/h<1.7 and .25<ar/(w*h)<.72:
                d=np.hypot(ce[j,0]+x0-X,ce[j,1]+y0-Y)-ar**.5
                if best is None or d<best[0]: best=(d,st[j,0]+w/2+x0,st[j,1]+h/2+y0,(w+h)/2)
        P.append(best[1:] if best else (np.nan,)*3)
    P=np.array(P,float); ok=~np.isnan(P[:,0]); print(k,ok.sum(),'von',len(P))
    P=np.array([np.interp(range(len(P)),np.flatnonzero(ok),P[ok,c]) for c in range(3)]).T
    from numpy import convolve as cv
    P=np.pad(P,((3,3),(0,0)),'edge'); P=np.array([cv(np.median(np.stack([np.roll(P[:,c],s) for s in(-1,0,1)]),0),np.ones(5)/5,'same') for c in range(3)]).T[3:-3]
    R[k]=np.round(P,2).tolist(); print(P[::24].round(1).tolist())
json.dump(R,open('spur01.json','w'))
