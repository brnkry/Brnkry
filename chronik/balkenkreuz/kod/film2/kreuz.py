import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
rng=np.random.default_rng(4); W,H=3840,2880
def fbm(f,o,s,a=1.):
    r=np.random.default_rng(s); out=np.zeros((H,W),'f4'); g=1.
    for k in range(o):
        n=r.standard_normal((max(2,int(f*2**k*H/W/a))+3,int(f*2**k)+3)).astype('f4'); out+=g*cv2.resize(n,(W,H),interpolation=2); g*=.55
    return out/out.std()
G=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
yy,xx=np.mgrid[0:H,0:W].astype('f4')
cx,cy=1920.,1440.; L_=620.; B=165.                      # halbe Laenge/Breite des Kreuzes; 40 cm = 2L
u,v=np.abs(xx-cx),np.abs(yy-cy)
def kasten(a,b): qx,qy=u-a,v-b; return np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)
d=np.minimum(kasten(L_,B),kasten(B,L_))
rand=fbm(140,4,1)*1.1+fbm(26,3,2)*1.3
paint=sm(2.5,-2.5,d+rand)
chip=fbm(70,5,3); kante=np.exp(-np.abs(d)/28)
ab=sm(3.0,3.2,chip+.9*kante); paint*=1-ab
# Hoehe
h=fbm(9,3,7)*1.3+fbm(260,3,8)*.17
kr=np.zeros((H,W),'f4'); s8=8
im=np.zeros((H,W),'u1')
for _ in range(260):
    x,y=rng.uniform(0,W),rng.uniform(0,H); a=rng.normal(.25,.35); l=rng.uniform(40,420); cv2.line(im,(int(x),int(y)),(int(x+l*np.cos(a)),int(y+l*np.sin(a))),int(rng.uniform(60,220)),1,cv2.LINE_AA)
kr=G(im.astype('f4')/255,.9); h-=kr*1.6
strich=fbm(5,3,11,a=.02)                                  # Pinselstriche quer
h+=paint*(5.0+strich*.8)
# Nieten und Plattenstoss
niet=[(x,y) for y in (330,2550) for x in range(180,W,435)]
for x,y in niet:
    r=np.hypot(xx-x,yy-y); h+=np.where(r<62,34*np.sqrt(np.clip(1-(r/62)**2,0,1)),0)-5*np.exp(-((r-68)/7)**2)
for y in (180,2700): h+=-16*np.exp(-((yy-y)/9)**2)
h=h.astype('f4')
gx,gy=cv2.Sobel(h,5,1,0,ksize=3)/8,cv2.Sobel(h,5,0,1,ksize=3)/8
n=np.dstack([-gx,-gy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
ao=np.clip(1-(G(h,14)-h)*.035,.45,1.12)*np.clip(1-(G(h,60)-h)*.012,.6,1.1)
# Licht: Lampe links oben, nah
P=np.dstack([xx,yy,np.zeros_like(xx)]); lp=np.array([700,150,1500],'f4'); l=lp-P; dist=np.linalg.norm(l,axis=2,keepdims=True); l/=dist
fall=(1700/dist[...,0])**2.; nl=np.clip((n*l).sum(2),0,1)
ve=np.array([1900,4200,3000],'f4')-P; ve/=np.linalg.norm(ve,axis=2,keepdims=True); hv=l+ve; hv/=np.linalg.norm(hv,axis=2,keepdims=True); nh=np.clip((n*hv).sum(2),0,1)
grau=np.array([.098,.086,.078],'f4'); weiss=np.array([.86,.87,.86],'f4'); metall=np.array([.30,.29,.28],'f4'); rost=np.array([.055,.085,.17],'f4')
var=1+.10*fbm(5,5,13)+.05*fbm(180,2,14)
schmutz=np.clip(fbm(4,6,15,a=2.5)*.5+.2,0,1)*.42+np.exp(-((cy+L_-yy)/260)**2)*.10
A=grau*var[...,None]; ro=.55*sm(2.2,3.0,fbm(45,5,16)+.5*fbm(6,2,17))[...,None]; A=A*(1-.6*ro)+rost*.6*ro
A=A*(1-.55*kr[...,None])+metall*.55*kr[...,None]
Wf=weiss*(1-schmutz[...,None]*np.array([.75,.62,.55],'f4'))*(1+.02*strich)[...,None]*(1-.35*kr[...,None])
A=A*(1-paint[...,None])+Wf*paint[...,None]
rough=np.where(paint>.5,18,42); spec=(nh**rough*(rough+8)/25)*(.055+.25*kr+.02*(1-paint))
amb=np.array([.40,.33,.28],'f4')*.42
C=A*((nl*fall*1.6*ao)[...,None]*np.array([.90,.98,1.05],'f4')+amb*ao[...,None])+(spec*fall)[...,None]*np.array([.92,.97,1.],'f4')
# Mass: duenne helle Linien, liegen auf der Platte
def text(img,s,x,y,g,rot=0):
    f=ImageFont.truetype(F,g); w=f.getbbox(s); t=Image.new('L',(w[2]+20,w[3]+20)); ImageDraw.Draw(t).text((10,5),s,font=f,fill=255); t=np.array(t.rotate(rot,expand=True)); a,b=int(y-t.shape[0]/2),int(x-t.shape[1]/2); img[a:a+t.shape[0],b:b+t.shape[1]]=np.maximum(img[a:a+t.shape[0],b:b+t.shape[1]],t)
from fontTools.ttLib import TTFont
F='/tmp/claude-0/s/732440802147/scratchpad/bk/neu/saira.ttf'; tt=TTFont('/home/user/Brnkry/chronik/fonts/saira-condensed-latin-600-normal.woff'); tt.flavor=None; tt.save(F)
m=np.zeros((H,W),'u1'); x0,x1,y0,y1=int(cx-L_),int(cx+L_),int(cy-L_),int(cy+L_); q=110
def li(a,b): cv2.line(m,a,b,255,6,cv2.LINE_AA)
li((x0,y1+q),(x1,y1+q)); li((x1+q,y0),(x1+q,y1))
for x in (x0,x1): li((x,y1+q-34),(x,y1+q+34))
for y in (y0,y1): li((x1+q-34,y),(x1+q+34,y))
text(m,'40 cm',cx,y1+q+100,150); text(m,'40 cm',x1+q+230,cy,150)
mf=m.astype('f4')/255; C=C*(1-.35*G(mf,12)[...,None])
C=C*(1-mf[...,None])+np.array([.95,.93,.90],'f4')*mf[...,None]
# Kamera: leicht von rechts unten, Ausschnitt 1920x1080 mit doppelter Aufloesung
O=np.float32([[620,420],[3420,330],[3560,2560],[430,2620]]); w,hh=3840,2160
f=np.array([[4400,0,w/2],[0,4400,hh/2],[0,0,1]],'f8')
def R(ax,ay,az):
    c,s=np.cos,np.sin; X=np.array([[1,0,0],[0,c(ax),-s(ax)],[0,s(ax),c(ax)]]);Y=np.array([[c(ay),0,s(ay)],[0,1,0],[-s(ay),0,c(ay)]]);Z=np.array([[c(az),-s(az),0],[s(az),c(az),0],[0,0,1]]);return X@Y@Z
r=R(-.30,.42,-.035); T=np.array([60,20,4300.])
Hm=f@np.column_stack([r[:,0],r[:,1],T])@np.array([[1,0,-cx-140],[0,1,-cy-60],[0,0,1.]])
o=cv2.warpPerspective(C.astype('f4'),Hm,(w,hh),flags=cv2.INTER_AREA if 0 else 1,borderMode=cv2.BORDER_REFLECT)
g=np.linalg.inv(Hm); Y,X=np.mgrid[0:hh,0:w].astype('f4'); den=g[2,0]*X+g[2,1]*Y+g[2,2]; px=(g[0,0]*X+g[0,1]*Y+g[0,2])/den; py=(g[1,0]*X+g[1,1]*Y+g[1,2])/den
z=r[2,0]*(px-cx-140)+r[2,1]*(py-cy-60)+T[2]; un=np.clip((np.abs(z-T[2])-330)/900,0,1)
lv=[o,G(o,4),G(o,9),G(o,18)]; k=un*3; res=np.zeros_like(o)
for i in range(4): res+=lv[i]*np.clip(1-np.abs(k-i),0,1)[...,None]
o=cv2.resize(res,(1920,1080),interpolation=3)
hell=np.clip(o-.75,0,1); o=o+.35*G(hell,14)+.10*G(hell,60)
o=np.clip(o,0,None); o=o*1.25/(1+.32*o); o=np.clip(o,0,1)**(1/2.2)
Y,X=np.mgrid[-1:1:1080j,-1:1:1920j]; o*=np.clip(1-.42*np.clip(np.hypot(X*.95,Y*.85)-.45,0,1)**1.4,0,1)[...,None]
o+=G(rng.standard_normal((1080,1920,1)).astype('f4'),.7)[...,None]*.012
cv2.imwrite('/tmp/claude-0/s/732440802147/scratchpad/bk/neu/3_animasyon.png',(np.clip(o,0,1)*255).astype('u1'))
