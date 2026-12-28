"""Farbkorrektur der automatischen Kolorierung: Falschrot und Violett dämpfen, dann je Foto von Hand gesetzte Zonen.
python3 -I farbkorrektur.py ORDNER(cf) name...   Zone: (x0,y0,x1,y1, a,b, Stärke, Lmin,Lmax) in 0..1 bzw. L 0..100"""
import sys,cv2,numpy as np
A=sys.argv[1]
Z={'is1_krad':[(.14,.28,.28,.95,-1,10,.88,0,100),(.5,.28,.83,1,-1,10,.88,0,100),(.24,.15,1,.75,-3,8,.6,0,46),(.3,.18,.42,.45,0,9,.8,0,100),(0,.4,.55,1,1,6,.75,0,55),(.8,.35,1,1,1,9,.5,0,70),(0,.12,1,1,0,7,.6,0,62)],
'is2_baltikum':[(0,.3,.4,.45,-2,6,.85,0,100),(.18,.05,.95,.95,-3,7,.4,0,55)],
'c_eichenlaub':[(0,.5,1,1,0,3,.85,58,100)],
'c_feld':[(0,0,.42,1,0,2,.8,0,52),(.75,.3,1,.9,0,2,.7,0,45),(0,0,1,1,0,8,.3,0,100)],
'german-tiger-tank-crew':[(0,.58,1,1,-1,13,.85,0,75),(0,0,1,.56,-1,1,.85,62,100)],
'tiger-tarnopol-1944-3':[(0,0,1,.62,0,1,.9,55,100),(.28,.35,1,.8,0,6,.8,0,50),(0,.6,1,1,2,8,.85,0,100),(0,.1,.33,.72,0,8,.8,0,85)],
'tiger-winter-russia':[(.2,.3,.3,.52,0,5,.95,0,60),(.15,.38,.3,.7,0,4,.7,0,60)],
'panzer-38t-russia':[(0,.0,.76,.62,3,9,.8,0,80),(.05,.2,.92,.8,0,0,.75,0,48),(.3,.62,.92,.78,1,4,.7,48,100)],
'panzer-38t-tank-8':[(.5,.08,.58,.22,5,10,.9,0,80),(.2,.5,.6,.72,2,7,.6,0,100)],
'tiger-tank-damaged':[(.33,.5,.62,.86,-2,5,.95,0,44),(.48,.0,1,.75,1,8,.75,0,60),(.37,.37,.475,.6,9,13,.85,22,100)],
'tiger-eastern-front':[(0,0,1,.5,-4,8,.85,0,75),(0,0,1,.4,0,2,.8,60,100),(0,.55,1,1,1,6,.6,0,100)],
'tiger-113-eastern-front':[(0,0,1,.35,0,1,.7,55,100),(.2,0,.45,.12,2,8,.8,0,60),(0,.1,1,1,2,8,.55,0,60)],
'tiger-winter-camo-russia-5':[(0,0,1,1,1,7,.6,0,100),(0,.6,.4,1,0,3,.6,55,100)],
'tiger-i-panzer-vi-schwere-panzer-abteilung-505':[(0,0,1,1,0,5,.65,0,100)],
'knocked-out-panzer-38t':[(.68,.3,.96,.9,-2,5,.7,0,50)]}
def bild(n):
    import os; p=f'{A}/gr/{n}.png'; g=cv2.imread(p if os.path.exists(p) else f'{A}/w/{n}.jpg',0).astype('f4')/255; h,w=g.shape
    o=cv2.resize(cv2.imread(f'{A}/w/{n}.jpg',0).astype('f4')/255,(w,h),interpolation=2)   # Struktur des Originals zurückmischen, sonst wirkt es gemalt
    if os.path.exists(p): kn=cv2.GaussianBlur(np.random.default_rng(3).normal(0,1,(h,w)).astype('f4'),(0,0),.9); g=g*.55+o*.45+(o-cv2.GaussianBlur(o,(0,0),3))*.35+kn*.022 if h/cv2.imread(f'{A}/w/{n}.jpg',0).shape[0]<3 else cv2.GaussianBlur(g,(0,0),.9)*.9+o*.1+kn*.03
    lo,hi=np.percentile(g,[.3,99.7]); g=((g-lo)/(hi-lo)).clip(0,1).astype('f4')
    c=cv2.resize(np.load(f'{A}/fb/{n}.npy'),(w,h),interpolation=2); L=cv2.cvtColor(np.dstack([g]*3),cv2.COLOR_BGR2Lab)[...,0]; a,b=c[...,0].copy(),c[...,1].copy(); s=lambda v,p,q:np.clip((v-p)/(q-p),0,1)
    a*=1-.75*s(a,11,20)*s(60-L,0,14); v=s(a,1,6)*s(4-b,0,6); a*=1-.85*v; b=np.where(b<0,b*.6,b); k=np.hypot(a,b)+1e-3; f=np.where(k>15,(15+(k-15)*.35)/k,1); a*=f; b*=f
    yy,xx=np.mgrid[0:h,0:w].astype('f4'); xx/=w; yy/=h; e=.018
    for x0,y0,x1,y1,ta,tb,st,l0,l1 in Z.get(n,[]):
        r=lambda v,p,q:(1 if p<=0 else s(v,p-e,p+e))*(1 if q>=1 else s(q-v,-e,e)); m=r(xx,x0,x1)*r(yy,y0,y1)*(1 if l0<=0 else s(L,l0-6,l0+6))*(1 if l1>=100 else s(l1-L,-6,6))*st; a+=(ta-a)*m; b+=(tb-b)*m
    return (cv2.cvtColor(np.dstack([L,a,b]).astype('f4'),cv2.COLOR_Lab2BGR).clip(0,1)*255).astype('u1')
if __name__=='__main__':
    T=[]
    for n in sys.argv[2:]:
        f=bild(n); cv2.imwrite(f'{A}/d3/{n}.png',f); k=min(520/f.shape[1],400/f.shape[0]); f=cv2.resize(f,None,fx=k,fy=k,interpolation=3); c=np.zeros((404,524,3),'u1'); c[:f.shape[0],:f.shape[1]]=f; T.append(c)
    while len(T)%4: T.append(T[0]*0)
    cv2.imwrite(A+'/m.jpg',np.vstack([np.hstack(T[i:i+4]) for i in range(0,len(T),4)]))
