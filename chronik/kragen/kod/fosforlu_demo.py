import sys,math,numpy as np
from PIL import Image,ImageFilter,ImageDraw,ImageChops
W,H,FPS=1920,1080,25
def ease(p): p=max(0,min(1,p)); return p*p*(3-2*p)
def lerp(a,b,p): return a+(b-a)*p
YEL=np.array([255,220,30],float)
def load(f,tone=True):
    a=np.asarray(Image.open(f).convert('L')).astype(float)
    lo,hi=np.percentile(a,1.5),np.percentile(a,97)
    a=np.clip((a-lo)/(hi-lo),0,1)**1.1
    paper=np.array([242,233,212],float); ink=np.array([38,32,28],float)
    rgb=ink+(paper-ink)*a[...,None]
    return Image.fromarray(rgb.astype(np.uint8))
PAGES={'hb':load('hb10-10.png'),'r101':load('rb101-000.jpg'),'r79':load('rb79-000.jpg')}
# normalise handbook box coords to px
hbW,hbH=PAGES['hb'].size
def hb(x0,x1,y0,y1): return (x0*hbW,x1*hbW,y0*hbH-6,y1*hbH+6)
# shots: page, t0,t1, camera keys [(t,cx,cy,zoom)], highlights [(t_start,dur,(x0,x1,y0,y1))]
SHOTS=[
 ('hb',0,6.2,[(0,1044,1700,0.31),(0.4,1044,1700,0.31),(1.9,1200,2610,0.95),(6.2,1215,2640,1.02)],
   [(2.2,0.7,hb(.205,.94,.739,.751)),(2.9,0.25,hb(.255,.365,.759,.771)),
    (4.1,0.45,hb(.676,.94,.799,.811)),(4.55,0.5,hb(.255,.614,.819,.831))]),
 ('r101',5.8,12.0,[(5.8,550,720,1.25),(7.0,560,725,1.9),(9.2,560,735,1.9),(10.2,555,1140,1.9),(12.0,555,1150,1.95)],
   [(7.4,0.8,(428,980,712,744)),(10.5,0.7,(182,980,1104,1136)),(11.2,0.2,(128,254,1131,1161))]),
 ('r79',11.6,19.0,[(11.6,545,330,1.5),(12.4,545,320,1.8),(13.9,545,320,1.8),(15.0,390,912,1.82),(19.0,392,918,1.86)],
   [(12.6,0.9,(172,765,268,295)),
    (15.2,0.45,(122,648,627,646)),(15.65,0.45,(122,648,891,910)),(16.1,0.45,(122,648,996,1015)),
    (16.55,0.45,(122,648,821,840)),(17.0,0.45,(122,648,1155,1173)),(17.45,0.45,(122,648,1137,1155)),
    (17.9,0.25,(122,485,645,664)),(18.1,0.25,(500,565,696,715)),(18.4,0.45,(122,648,1188,1207))]),
]
T_END=19.0
rng=np.random.default_rng(1)
# background desk
yy,xx=np.mgrid[0:H,0:W]
d=np.sqrt(((xx-W/2)/(W*0.7))**2+((yy-H/2)/(H*0.7))**2)
bg=np.zeros((H,W,3));base=np.array([46,41,36],float)
bg[:]=base; bg*= (1-0.55*np.clip(d,0,1)**1.6)[...,None]
bg+=rng.normal(0,3,(H,W,1))
BG=Image.fromarray(np.clip(bg,0,255).astype(np.uint8))
VIG=(1-0.35*np.clip(d,0,1)**2)[...,None]
def cam_at(keys,t):
    if t<=keys[0][0]: return keys[0][1:]
    for a,b in zip(keys,keys[1:]):
        if t<=b[0]:
            p=ease((t-a[0])/(b[0]-a[0])); return tuple(lerp(a[i],b[i],p) for i in (1,2,3))
    return keys[-1][1:]
def rough_mask(w,h,seed):
    r=np.random.default_rng(seed)
    m=np.ones((h,w))
    # ragged top/bottom edges
    top=np.convolve(r.normal(0,1,w+40),np.ones(40)/40,'same')[20:20+w]*h*0.12+h*0.06
    bot=h-(np.convolve(r.normal(0,1,w+40),np.ones(40)/40,'same')[20:20+w]*h*0.12+h*0.06)
    ys=np.arange(h)[:,None]
    m=((ys>=top[None,:])&(ys<=bot[None,:])).astype(float)
    m*=0.85+0.15*r.random((1,w))  # streaks
    return m
def page_with_hl(name,hls,t):
    pg=PAGES[name]; arr=None
    for i,(ts,dur,(x0,x1,y0,y1)) in enumerate(hls):
        if t<ts: continue
        p=ease((t-ts)/dur) if dur>0 else 1
        if p<=0: continue
        if arr is None: arr=np.asarray(pg).astype(float).copy()
        X0,X1,Y0,Y1=int(x0),int(x1),int(y0),int(y1)
        xe=int(X0+(X1-X0)*p)
        if xe<=X0+1: continue
        m=rough_mask(X1-X0,Y1-Y0,i+7)[:, :xe-X0]
        reg=arr[Y0:Y1,X0:xe]
        a=(0.74*m)[...,None]
        arr[Y0:Y1,X0:xe]=reg*(1-a)+reg*(YEL/255)*a
    return pg if arr is None else Image.fromarray(arr.astype(np.uint8))
def render_shot(sh,t):
    name,t0,t1,keys,hls=sh
    pg=page_with_hl(name,hls,t)
    cx,cy,z=cam_at(keys,t)
    ang=math.radians(-0.8)
    # screen = R*z*(page-c)+center  -> page = R^-1 (screen-center)/z + c
    ca,sa=math.cos(ang),math.sin(ang)
    a=ca/z; b=sa/z; c=-sa/z; d_=ca/z
    ox=cx-(a*W/2+b*H/2); oy=cy-(c*W/2+d_*H/2)
    pa=pg.convert('RGBA')
    out=pa.transform((W,H),Image.AFFINE,(a,b,ox,c,d_,oy),resample=Image.BICUBIC,fillcolor=(0,0,0,0))
    # shadow
    al=out.split()[3]
    sh_=Image.new('RGBA',(W,H),(0,0,0,0)); sh_.putalpha(al.filter(ImageFilter.GaussianBlur(18)).point(lambda v:int(v*0.6)))
    fr=BG.copy().convert('RGBA'); fr.alpha_composite(sh_,(14,18)); fr.alpha_composite(out)
    if z>1.2: fr=fr.filter(ImageFilter.UnsharpMask(radius=1.6,percent=60,threshold=2))
    return fr.convert('RGB')
def frame(t):
    act=[s for s in SHOTS if s[1]<=t<s[2]+1e-6]
    if len(act)==1: im=render_shot(act[0],t)
    else:
        A,B=act[0],act[-1]; p=(t-B[1])/(A[2]-B[1])
        dark=BG
        im=Image.blend(render_shot(A,t),dark,ease(p*2)) if p<0.5 else Image.blend(dark,render_shot(B,t),ease((p-0.5)*2))
    arr=np.asarray(im).astype(float)
    arr=arr*VIG+np.random.default_rng(int(t*1000)).normal(0,4,(H,W,1))
    # fade in/out
    f=min(1,t/0.5,(T_END-t)/0.6)
    return Image.fromarray(np.clip(arr*f,0,255).astype(np.uint8))
if __name__=='__main__':
    part,n=int(sys.argv[1]),int(sys.argv[2])
    N=int(T_END*FPS)
    for i in range(part,N,n):
        frame(i/FPS).save(f'fr/{i:05d}.jpg',quality=93)
