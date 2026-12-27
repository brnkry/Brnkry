import cv2,numpy as np,subprocess
from PIL import Image,ImageDraw,ImageFont
import glob
W,H,F=1920,1080,25; bg=np.full((H,W,3),15,'u1'); cv2.setNumThreads(4)
f=[x for x in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if ('DejaVuSans-Bold' in x or 'LiberationSans-Bold' in x) and 'talic' not in x and 'blique' not in x and 'Mono' not in x][0]; f2=f
im=Image.fromarray(bg); d=ImageDraw.Draw(im); X0,Y0,w,h=330,90,1260,709
def karte(x,y,w,h):
    d.rounded_rectangle((x,y,x+w,y+h),18,(38,38,38)); d.rounded_rectangle((x+60,y+h+22,x+w*.8,y+h+44),8,(38,38,38)); d.ellipse((x,y+h+20,x+44,y+h+64),(38,38,38))
for x in (-960,1620): karte(x,Y0,w,h)
karte(X0,940,w,h); d.ellipse((X0,Y0+h+20,X0+52,Y0+h+72),(70,70,70))
d.text((X0+70,Y0+h+18),'Warum hatten deutsche Offiziere diese Narben?',(241,241,241),ImageFont.truetype(f,30)); d.text((X0+70,Y0+h+60),'Vorschau',(150,150,150),ImageFont.truetype(f2,22)); bg=np.array(im)
M=Image.new('L',(w*2,h*2)); ImageDraw.Draw(M).rounded_rectangle((0,0,w*2-1,h*2-1),36,255); M=(np.array(M.resize((w,h)),'f4')/255)[...,None]
kap=cv2.resize(cv2.imread('gir3/Kapak_Portre.jpg'),(w,h),interpolation=3).astype('f4'); v=cv2.VideoCapture('gir3/Giris_Portre.mp4'); V=[]
while 1:
    o,x=v.read()
    if not o: break
    V.append(cv2.resize(x,(w,h),interpolation=3).astype('f4'))
ss=lambda a,b,t:(lambda q:q*q*(3-2*q))(min(1.,max(0.,(t-a)/(b-a))))
cur=np.float32([(0,0),(0,34),(8,27),(14,40),(20,37),(14,25),(25,25)])
p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - -c:v libx264 -crf 17 -preset fast -pix_fmt yuv420p -movflags +faststart gir3/Maus_Vorschau.mp4'.split(),stdin=-1)
T0=2.2; N=int((T0+5+1.4)*F)
for i in range(N):
    t=i/F; k=i-int(T0*F); a=ss(T0,T0+.24,t)*(1-ss(T0+4.96,T0+5.2,t)); vf=V[min(max(k,0),len(V)-1)]; o=bg.copy(); c=kap*(1-a)+vf*a
    if a>0: c[h-8:h]=c[h-8:h]*(1-a*.6)+90*a*.6; q=int(w*min(1,k/F/5*.0145+0.002)); c[h-8:h,:max(6,q)]=c[h-8:h,:max(6,q)]*(1-a)+np.float32((0,0,255))*a
    o[Y0:Y0+h,X0:X0+w]=(c*M+o[Y0:Y0+h,X0:X0+w]*(1-M)).clip(0,255)
    u=ss(.7,T0,t); r=ss(T0+4.7,T0+5.6,t); x=1760-u*620+r*640; y=1000-u*430+r*420+30*np.sin(np.pi*u)
    P=np.int32((cur*1.1+(x,y))*8); cv2.fillPoly(o,[P],(255,255,255),cv2.LINE_AA,3); cv2.polylines(o,[P],True,(20,20,20),2,cv2.LINE_AA,3); p.stdin.write(o.tobytes())
p.stdin.close(); p.wait()
