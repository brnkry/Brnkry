"""Zeichenstil (nach Borans Vorlage): Kreide-Schraffur, dicke raue Kontur, gerissene Buchstaben. Arbeitsbild 2560x1440, RGB float 0..1"""
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
W,H=2560,1440; rng=np.random.default_rng(7)
FONT='/home/user/Brnkry/chronik/fonts/Anton.ttf'
hx=lambda s:np.array([int(s[i:i+2],16) for i in (0,2,4)],'f4')/255
TINTE,KNOCHEN,GELB,ROT,ROSA=hx('15121A'),hx('F3EAD3'),hx('FFC21A'),hx('D6301F'),hx('F08CA6')
def rausch(h,w,s,seed=0):
    r=np.random.default_rng(seed); n=r.normal(0,1,(int(h/s)+4,int(w/s)+4)).astype('f4'); n=cv2.resize(n,(int((int(w/s)+4)*s),int((int(h/s)+4)*s)),interpolation=cv2.INTER_CUBIC)[:h,:w]; return n/n.std()
def strich(h,w,win=68,lang=60,dick=3.2,seed=0):
    """gerichtete Kreidestriche, Mittel 0, Streuung 1"""
    d=int(np.hypot(h,w))+20; r=np.random.default_rng(seed); n=r.normal(0,1,(int(d/dick),int(d/lang*3)+4)).astype('f4'); n=cv2.resize(n,(d,d),interpolation=cv2.INTER_LINEAR); n+=.45*rausch(d,d,2.2,seed+1)
    M=cv2.getRotationMatrix2D((d/2,d/2),win,1); n=cv2.warpAffine(n,M,(d,d),borderMode=cv2.BORDER_REFLECT); y,x=(d-h)//2,(d-w)//2; n=n[y:y+h,x:x+w]; return n/n.std()
def verzug(m,a=5,s=26,seed=0,fein=1.6):
    h,w=m.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype('f4'); dx=rausch(h,w,s,seed)*a+rausch(h,w,5,seed+2)*fein; dy=rausch(h,w,s,seed+5)*a+rausch(h,w,5,seed+7)*fein
    return cv2.remap(m,xx+dx,yy+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
def ueber(o,c,m):
    m=m[...,None] if m.ndim==2 else m; o[:]=o*(1-m)+c*m
def papier(o,k=.030,seed=3): h,w=o.shape[:2]; o+=(rausch(h,w,1.6,seed)*k+rausch(h,w,90,seed+1)*k*.5)[...,None]; return o
def grund(c0,c1,win=68,k=.5,seed=11,h=H,w=W):
    s=np.clip(strich(h,w,win,90,4.5,seed)*.5+.5,0,1)[...,None]*k; return c0*(1-s)+c1*s
def flaeche(g,pal,sch,seed=0,win=62,am=.055):
    """Graubild -> flache Farbtoene, Grenzen als Schraffur"""
    h,w=g.shape; g=g+strich(h,w,win,46,3.0,seed)*am+rausch(h,w,1.5,seed+9)*am*.35; o=np.empty((h,w,3),'f4'); o[:]=pal[0]
    for t,c in zip(sch,pal[1:]): m=np.clip((g-t)/.018+.5,0,1); ueber(o,c,m)
    return o
def linien(g,s=3.2,t=.045,k=1.6,seed=0,p=18):
    """Tuschelinien (XDoG)"""
    a=cv2.GaussianBlur(g,(0,0),s); b=cv2.GaussianBlur(g,(0,0),s*k); d=(b-a); m=np.clip((d-t)*p+.5,0,1); m=verzug(m.astype('f4'),1.4,14,seed,.8); return cv2.GaussianBlur(m,(0,0),1.1)
def schein(m,r,rau=.35,seed=0):
    """Maske um r Pixel erweitert, Rand koernig zersprueht"""
    d=cv2.distanceTransform((m<.5).astype('u1'),cv2.DIST_L2,5); h,w=m.shape; q=d/r+rausch(h,w,2.6,seed)*rau*.45+rausch(h,w,16,seed+1)*rau*.25; return np.clip((1-q)*5+.5,0,1)
def wort(txt,x,y,hoehe,farbe,o,breite=None,dunkel=None,rand=26,seed=0,rand2=None,sp=.035,dreh=2.0,stauch=1.0):
    """Buchstaben einzeln ausgeschnitten, leicht gedreht, Kreidefuellung, raue dunkle Kontur"""
    f=ImageFont.truetype(FONT,700); r=np.random.default_rng(seed+40); Ls=[]; cx=0
    ref=f.getbbox('H'); hh=ref[3]-ref[1]
    for c in txt:
        if c==' ': cx+=150; continue
        bb=f.getbbox(c); im=Image.new('L',(bb[2]-bb[0]+160,1100)); ImageDraw.Draw(im).text((80-bb[0],100),c,255,f); im=im.rotate(r.uniform(-dreh,dreh),Image.BICUBIC); Ls.append((im,cx-80,r.uniform(-9,9))); cx+=bb[2]-bb[0]+int(700*sp)+14
    k=hoehe/hh; kx=k*stauch
    if breite: kx=breite/cx
    m=np.zeros((o.shape[0],o.shape[1]),'f4'); y0=y-(100+ref[1])*k
    for im,lx,ly in Ls:
        a=np.array(im).astype('f4')/255; M=np.float32([[kx,0,x+lx*kx],[0,k,y0+ly*k]]); m=np.maximum(m,cv2.warpAffine(a,M,(m.shape[1],m.shape[0]),flags=cv2.INTER_AREA))
    m=np.clip((verzug(m,4.6*hoehe/360,46,seed,1.7)-.5)*4+.5,0,1)
    h,w=m.shape
    if rand2 is not None: ueber(o,rand2,schein(m,rand*1.45,.30,seed+3)); 
    ueber(o,TINTE,schein(m,rand,.55,seed+3)); ueber(o,TINTE,schein(m,rand*.62,.08,seed+4))
    dk=dunkel if dunkel is not None else farbe*.80; s=strich(h,w,64,80,6,seed+8); fl=np.empty((h,w,3),'f4'); fl[:]=farbe; ueber(fl,dk,np.clip((s-.75)*2.2,0,1)*.75); ueber(fl,np.minimum(farbe*1.12+.05,1),np.clip((-s-1.1)*2.5,0,1)*.8); ueber(o,fl,m); return m
def speichern(o,p,b=1920):
    o=np.clip(papier(o),0,1); im=cv2.resize((o[...,::-1]*255).astype('u1'),(b,b*o.shape[0]//o.shape[1]),interpolation=cv2.INTER_AREA); cv2.imwrite(p,im,[1,93])
