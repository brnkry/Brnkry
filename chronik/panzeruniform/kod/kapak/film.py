"""Filmlook der Kapaks: gleiche Schrift (Saira Condensed) und gleicher Leuchteffekt wie im Video, Foto statt reiner Zeichnung"""
from figur import *
SAIRA='/home/user/Brnkry/chronik/fonts/saira-condensed-latin-700-normal.woff'; EIS=np.array([.80,.90,1.0],'f4')
_f=cv2.imread(K+'farbe.jpg')
def mann_film(x0,y0,b,bw,hw,anteil=.72):
    """Foto (koloriert) mit einem Rest Schraffur; Rueckgabe Bild, Maske, Masken"""
    f,m=mann(x0,y0,b,bw,hw); k=bw/b; M=np.float32([[k,0,-x0*k],[0,k,-y0*k]]); p=cv2.warpAffine(_f,M,(bw,hw),flags=cv2.INTER_AREA)[...,::-1].astype('f4')/255
    p=np.clip(p+.6*(p-cv2.GaussianBlur(p,(0,0),2)),0,1); p=np.clip((p-.03)*1.10,0,1)**1.02; o=f*(1-anteil)+p*anteil; return o,m,ausschnitt(x0,y0,b,bw,hw)[1]
def text(o,txt,x,y,hoehe,farbe,breite=None,sp=.02,fett=5,dunkel=None,schatten=True):
    """klare Videoschrift: leichte Verstaerkung, weicher Schatten, feine Koernung in der Farbe"""
    f=ImageFont.truetype(SAIRA,600); H0=f.getbbox('H'); hh=H0[3]-H0[1]; cx=20; im=Image.new('L',(6000,900)); dr=ImageDraw.Draw(im)
    for c in txt: dr.text((cx,100),c,255,f,stroke_width=fett,stroke_fill=255); cx+=f.getlength(c)+600*sp
    a=np.array(im).astype('f4')/255; ky=hoehe/hh; kx=breite/(cx-20-600*sp) if breite else ky; m=cv2.warpAffine(a,np.float32([[kx,0,x-20*kx],[0,ky,y-(100+H0[1])*ky]]),(o.shape[1],o.shape[0]),flags=cv2.INTER_AREA)
    if schatten: ueber(o,np.zeros(3,'f4'),np.clip(cv2.GaussianBlur(m,(0,0),34)*1.5,0,.85)); ueber(o,np.zeros(3,'f4'),np.clip(cv2.GaussianBlur(np.roll(m,(9,7),(0,1)),(0,0),7)*1.4,0,.95))
    if farbe is not None:
        yy=np.mgrid[0:o.shape[0],0:1][0].astype('f4'); v=np.clip((yy-y)/hoehe,0,1)[...,None]; dk=farbe*.80 if dunkel is None else dunkel; fl=farbe*(1-v*.8)+dk*v*.8; fl=np.broadcast_to(fl,o.shape)*(1+.05*rausch(o.shape[0],o.shape[1],2.4,3)[...,None]); ueber(o,fl,m)
    return m
def leuchten(o,m,farbe=EIS,k=1.,r=(8,26,80)):
    """additiver Schein wie im Film"""
    for i,s in enumerate(r): o+=cv2.GaussianBlur(m,(0,0),s)[...,None]*farbe*k*(1.0,.95,.9)[i]
    return o
def pfeil(o,pts,b=30,farbe=hx('D42A20'),kopf=86,rand=KNOCHEN):
    """geschwungener Pfeil (Bezier) mit wachsender Breite, heller Rand, Schatten"""
    p=np.float32(pts); t=np.linspace(0,1,90)[:,None]; c=(1-t)**2*p[0]+2*(1-t)*t*p[1]+t*t*p[2]; d=np.gradient(c,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.stack([-d[:,1],d[:,0]],1); w=(b*(.35+.65*t)); e=c[-1]; g=d[-1]; q=n[-1]; poly=np.vstack([c+n*w,[e+q*kopf,e+g*kopf*1.55,e-q*kopf],(c-n*w)[::-1]])
    m=np.zeros(o.shape[:2],'u1'); cv2.fillPoly(m,[np.int32(poly*16)],255,16,4); m=m.astype('f4')/255; r=np.clip((1-cv2.distanceTransform((m<.5).astype('u1'),cv2.DIST_L2,5)/12)*4+.5,0,1); ueber(o,np.zeros(3,'f4'),np.clip(cv2.GaussianBlur(np.roll(r,(14,10),(0,1)),(0,0),14)*1.2,0,.85)); ueber(o,rand,r); ueber(o,farbe,m)
def relief(m,d,tief=60,licht=(-.5,-.62,.6),seed=0):
    """Metallrelief aus einer Maske: gewoelbte Form, Glanz, dunkle Vertiefungen; Grau 0..1"""
    a=np.clip(m-d,0,1); D=cv2.distanceTransform((a>.5).astype('u1'),cv2.DIST_L2,5); h=np.sqrt(np.clip(1-(1-np.clip(D/tief,0,1))**2,0,1))*tief; D2=cv2.distanceTransform((m>.5).astype('u1'),cv2.DIST_L2,5); h+=np.sqrt(np.clip(D2/260,0,1))*150; h=cv2.GaussianBlur(h,(0,0),5)+rausch(*m.shape,26,seed)*.9+rausch(*m.shape,5,seed+1)*.14
    gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/8; n=np.stack([-gx,-gy,np.ones_like(h)],-1); n/=np.linalg.norm(n,axis=2,keepdims=True); L=np.float32(licht); L/=np.linalg.norm(L); df=np.clip(n@L,0,1); hv=L+np.float32([0,0,1]); hv/=np.linalg.norm(hv); sp=np.clip(n@hv,0,1)**26; r2=np.float32([.8,.3,.35]); r2/=np.linalg.norm(r2); return .10+.50*df+.62*sp+.16*np.clip(n@r2,0,1)**3
def stoff(c,seed=1,h=H,w=W,s=.10):
    """Uniformtuch: feines Gewebe"""
    yy,xx=np.mgrid[0:h,0:w].astype('f4'); g=np.sin((xx+yy)*.62)*.35+np.sin((xx-yy)*.21)*.12+rausch(h,w,2.2,seed)*.55+rausch(h,w,120,seed+1)*.7; return np.broadcast_to(c,(h,w,3))*(1+s*g[...,None])
def rauch(seed=4,h=H,w=W): return sum(rausch(h,w,s,seed+i)*g for i,(s,g) in enumerate(((620,1),(310,.55),(150,.3),(70,.15))))
