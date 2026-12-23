# Kısım 2 dokuları: python3 hazirla2.py IMG V3D HB26.png
import sys,json,numpy as np,cv2; from concurrent.futures import ProcessPoolExecutor as PE
HB=sys.argv[3]; import hazirla3d as H; from pathlib import Path
G=str(Path(__file__).resolve().parent.parent/'gorsel')+'/'; A=H.A
H.P.update(kaiser=(G+'loc/loc_kaiser_piyade_teftis_1915.jpg',(190,190,3080,1720),1900,0), hind=(G+'loc/loc_hindenburg_masa_larisch.jpg',(100,235,2215,2300),2400,0),
 rw28=(G+'fotothek/reichswehr_parade_1928_a.jpg',(6,6,1494,1006),1700,0), hb26=(HB,(12,12,3120,5007),2900,1))
def norm(ht,k=3.):
    gx=cv2.Sobel(ht,cv2.CV_32F,1,0,ksize=3)*k; gy=cv2.Sobel(ht,cv2.CV_32F,0,1,ksize=3)*k
    n=np.dstack([-gx,gy,np.ones_like(gx)*.8]); n/=np.linalg.norm(n,axis=2,keepdims=True); return np.clip((n[...,::-1]*.5+.5)*255,0,255).astype(np.uint8)
def wool(h,w,rng,n=22000):
    z=np.zeros((h,w),np.float32)
    for _ in range(n):
        a=rng.normal(0,3.2); L=rng.uniform(18,46); p=np.array([rng.uniform(0,w),rng.uniform(0,h)]); q=p+np.array([np.cos(a),np.sin(a)])*L/2; r=q+np.array([np.cos(a+rng.normal(0,.8)),np.sin(a+rng.normal(0,.8))])*L/2
        cv2.polylines(z,[np.round(np.array([p,q,r])*8).astype(np.int32)],False,float(rng.uniform(.4,1)),1,cv2.LINE_AA,3)
    s=cv2.GaussianBlur(rng.random((h,w)).astype(np.float32),(0,0),3); return (s-s.mean())/s.std()*.06+cv2.GaussianBlur(z,(0,0),.8)*.42+cv2.GaussianBlur(rng.random((h,w)).astype(np.float32)-.5,(0,0),22)*3
def save(nm,al,ht,k=3.): cv2.imwrite(A+nm+'.png',np.clip(np.clip(al,0,1)[...,::-1]**(1/2.2)*255,0,255).astype(np.uint8)); cv2.imwrite(A+nm+'_n.png',norm(cv2.GaussianBlur(ht,(0,0),.9),k)); return nm,dict(w=al.shape[1],h=al.shape[0])
def ziegel(h,w,rng,z=(.082,.086,.090)):   # feldgrau zemin (tek renk gri)
    q=wool(h,w,rng); a=np.zeros((h,w,3),np.float32); a[:]=z; return a*(.55+1.1*np.clip(q+.35,0,1.4))[...,None], .16+.10*q
def garde(nm='pg',col=(.30,.016,.018),mk=0,zem=(.082,.086,.090),met=(.70,.69,.655),orta=(.50,.14)):
    """Garde yaka parçası: kırmızı çuha üstünde iki beyaz şerit; altında gri üniforma kumaşı."""
    rng=np.random.default_rng(4); h,w=1200,2400; y,x=np.mgrid[0:h,0:w].astype(np.float32); al,ht=ziegel(h,w,rng,zem); q=wool(h,w,rng)
    X0,X1,Y0,Y1=300,2090,120,1080; pat=((x>X0)&(x<X1)&(y>Y0)&(y<Y1)).astype(np.float32); pat=cv2.GaussianBlur(pat,(0,0),2.2)
    sh=np.roll(cv2.GaussianBlur(pat,(0,0),20),(16,10),(0,1)); al*=(1-.6*sh*(1-pat))[...,None]
    red=np.zeros_like(al); red[:]=col; red*=(.55+1.1*np.clip(q+.35,0,1.4))[...,None]; e=np.minimum(np.minimum(x-X0,X1-x),np.minimum(y-Y0,Y1-y))
    red*=(1-.35*np.exp(-(np.clip(e,0,99)/12)**2))[...,None]; al=al*(1-pat[...,None])+red*pat[...,None]; ht=ht*(1-pat)+(.34+.10*q+.03*np.clip(e/14,0,1))*pat
    def thr(u,v): p=(u+v*.85)/15.; c=np.abs(((p%1)-.5)*2); return np.sqrt(np.clip(1-c**2,0,1))*(.72+.28*np.sin(np.pi*((v/11.+np.floor(p)*.5)%1))),np.floor(p)
    x0=430; bh=148; cs=30; MK=np.zeros((h,w),np.float32)
    for cy in(392,808):
        v=y-cy; dx=np.maximum(x0+70-x,0); ins=((np.abs(v)<bh)&(x>x0)&(x<X1-3)&((dx<=0)|((dx/70)**2.6+(np.abs(v)/bh)**5<1))).astype(np.float32); ins=cv2.GaussianBlur(ins,(0,0),2.)
        t,pid=thr(x,np.abs(v)); endc=x<x0+128; t2,_=thr(y,x-x0); t=np.where(endc&(np.abs(v)<cs*2),t2,t); rnd=(np.sin(pid*12.9898)*43758.5453)%1
        dome=np.sqrt(np.clip(1-((np.abs(v)-(bh+cs)/2)/((bh-cs)/2+6))**2,0,1)); dome=np.where(endc&(np.abs(v)<cs+8),.9,dome)
        hb=.62+.16*dome+.115*t; m=np.stack([c*np.ones_like(t) for c in met],-1)*(.34+.68*t[...,None])*(.88+.18*rnd[...,None])
        s2=cv2.GaussianBlur(((np.abs(v)<cs)&(x>x0+128)).astype(np.float32),(0,0),2.2); tw=.5+.5*np.sin((x*.9+v*1.5)/3.6)
        cst=np.stack([orta[0]+orta[1]*tw]*3,-1) if mk else np.stack([.24+.12*tw,.016+.01*tw,.018+.01*tw],-1); MK=np.maximum(MK,s2*ins); hb=hb*(1-s2)+(.59+.06*tw)*s2; m=m*(1-s2[...,None])+cst*s2[...,None]
        s=np.roll(cv2.GaussianBlur(ins,(0,0),16),(14,8),(0,1)); al*=(1-.55*s*(1-ins))[...,None]; ht=ht*(1-ins)+hb*ins; al=al*(1-ins[...,None])+m*ins[...,None]
    if mk: cv2.imwrite(A+nm+'_m.png',np.clip(MK*255,0,255).astype(np.uint8))
    return save(nm,al,ht)
def linie():
    al,ht=ziegel(1200,2400,np.random.default_rng(9)); return save('pn',al,ht)
def larisch():
    """El kitabındaki çizimden kabartma tel işleme. pl.png: R=işleme maskesi, G=iplik parlaklığı, B=kumaş dokusu."""
    a=cv2.imread(HB,0)[2334:2334+302,1300:1300+654].astype(np.float32)/255; K=4; a=cv2.GaussianBlur(cv2.resize(a,None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC),(0,0),3.2)
    a=(a-np.percentile(a,2))/(np.percentile(a,97)-np.percentile(a,2)); a=cv2.copyMakeBorder(a,60,60,120,120,cv2.BORDER_CONSTANT,value=0)
    m=(cv2.GaussianBlur(a,(0,0),5)>.5).astype(np.uint8)[300:1070,530:2440]; n,l,st,_=cv2.connectedComponentsWithStats(m); m=np.isin(l,[k for k in range(1,n) if st[k,4]>900]).astype(np.float32)
    h,w=1200,2400; sc=1500/m.shape[1]; m=cv2.GaussianBlur(cv2.resize(m,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC),(0,0),4)>.5; hh,ww=m.shape; b=np.zeros((h,w),np.uint8); b[600-hh//2:600-hh//2+hh,455:455+ww]=m
    rng=np.random.default_rng(6); y,x=np.mgrid[0:h,0:w].astype(np.float32); al,ht=ziegel(h,w,rng); q=wool(h,w,rng)
    p=np.zeros((h,w),np.uint8); cv2.fillPoly(p,[np.array([[395,150],[2150,150],[2040,1050],[285,1050]],np.int32)],1,cv2.LINE_AA); e=cv2.distanceTransform(p,cv2.DIST_L2,5); pat=cv2.GaussianBlur(p.astype(np.float32),(0,0),2.2)
    sh=np.roll(cv2.GaussianBlur(pat,(0,0),20),(16,10),(0,1)); al*=(1-.6*sh*(1-pat))[...,None]; red=np.zeros_like(al); red[:]=(.34,.016,.014); red*=(.55+1.1*np.clip(q+.35,0,1.4))[...,None]*(1-.35*np.exp(-(e/12)**2))[...,None]
    al=al*(1-pat[...,None])+red*pat[...,None]; ht=ht*(1-pat)+(.30+.10*q+.03*np.clip(e/14,0,1))*pat
    d=cv2.GaussianBlur(cv2.distanceTransform(b,cv2.DIST_L2,5),(0,0),2.); em=cv2.GaussianBlur(b.astype(np.float32),(0,0),1.6); gx=cv2.Sobel(cv2.GaussianBlur(d,(0,0),7),cv2.CV_32F,1,0); gy=cv2.Sobel(cv2.GaussianBlur(d,(0,0),7),cv2.CV_32F,0,1)
    r=.5+.5*np.sin((x*.62+y+d*.5)*2*np.pi/7.); r2=.5+.5*np.sin((x*.62-y)*2*np.pi/41.)   # tel tel altın iplik
    dome=np.sqrt(np.clip(1-(1-np.clip(d/24,0,1))**2,0,1)); hb=.42+.34*dome+.022*r*em; gold=np.zeros_like(al); gold[:]=(.80,.50,.135); gold*=(.70+.26*r*(.6+.4*r2))[...,None]
    s=np.roll(cv2.GaussianBlur(em,(0,0),13),(15,9),(0,1)); al*=(1-.62*s*(1-em))[...,None]; al=al*(1-em[...,None])+gold*em[...,None]; ht=ht*(1-em)+hb*em
    return save('la',al,ht,3.4)
if __name__=='__main__':
    cv2.setNumThreads(1); M=json.load(open(A+'meta.json'))
    with PE(4) as ex: r=[ex.submit(H.one,k) for k in('kaiser','hind','rw28','hb26')]+[ex.submit(garde),ex.submit(linie),ex.submit(larisch)]; M.update(dict(q.result() for q in r))
    json.dump(M,open(A+'meta.json','w')); print(list(M))
