"""Açılış denemesi: haça yavaş yaklaşma, haç öne çıkar, haçın içinden sonraki sahneye dalış.
python3 giris.py KARELER_KLASORU SONRAKI.mp4 CIKTI.mp4"""
import sys,cv2,numpy as np,subprocess
D,N,OUT=sys.argv[1:4]; W,H=1920,1080; cv2.setNumThreads(4)
fr=lambda i:cv2.imread(f'{D}/{i+1:03d}.png')
KX=[0,29,59,89,109,124]; X=[453,472,488,515,529,532]; Y=[588,467,403,436,470,500]
def spur(i):                       # beyaz haçın ağırlık merkezi
    x,y=np.interp(i,KX,X),np.interp(i,KX,Y); im=fr(i).astype(int); x0,y0=int(x)-48,int(y)-42
    c=im[y0:y0+84,x0:x0+96]; m=((c.min(2)>165)).astype(np.uint8); n,l,s,z=cv2.connectedComponentsWithStats(m)
    k=[j for j in range(1,n) if s[j,4]>250]
    if not k: return x,y
    j=min(k,key=lambda j:np.hypot(z[j][0]-48,z[j][1]-42)); return x0+z[j][0],y0+z[j][1]
P=np.array([spur(i) for i in range(130)]); g=cv2.getGaussianKernel(9,2)[:,0]
Q=np.stack([np.convolve(np.pad(P[:,k],4,'edge'),g,'valid') for k in(0,1)],1)
poly=np.array([(126.5,7.5),(142,7.5),(141.7,24.2),(162.5,24),(161.5,36.5),(140,36),(139.2,52.5),(126.5,52.5),(126.6,35.5),(105.8,35.5),(105.8,23.5),(126.5,23.5)])-(134.0,30.0)
cap=cv2.VideoCapture(N); nx=[]
while 1:
    o,f=cap.read()
    if not o: break
    nx.append(cv2.resize(f,(W,H),interpolation=cv2.INTER_CUBIC))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); T=104; TD=26
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
sm=lambda t:t*t*(3-2*t)
for i in range(T+TD+len(nx)-TD+4):
    j=i-T-4
    if i>=T+TD: ff.stdin.write(nx[min(j,len(nx)-1)].tobytes()); continue
    p=min(1,i/T); e=sm(p); z0=1.5*1.035*(1.72**e); d=max(0,(i-T)/TD)
    z=z0*(np.exp(5.1*d**1.6)); cx,cy=Q[i]; w=sm(min(1,p*1.05))
    # odak ekranın ortasına yavaşça kayar
    tx,ty=cx*w+640*(1-w),cy*w+360*(1-w)
    hw,hh=W/2/z,H/2/z
    tx=np.clip(tx,hw+8,1280-hw-8); ty=np.clip(ty,hh+8,720-hh-8)
    M=np.float32([[z,0,W/2-tx*z],[0,z,H/2-ty*z]])
    o=cv2.warpAffine(fr(i),M,(W,H),flags=cv2.INTER_CUBIC,borderMode=1).astype(np.float32)
    # yeşil çimeni sakinleştir
    h=cv2.cvtColor(o.clip(0,255).astype(np.uint8),cv2.COLOR_BGR2HSV); gr=cv2.GaussianBlur(((h[...,0]>32)&(h[...,0]<85)&(h[...,1]>60)).astype(np.float32),(0,0),6)[...,None]
    lu=o.mean(2,keepdims=True); o=o*(1-.55*gr)+(lu*np.float32([.80,1.0,1.06]))*(.55*gr)
    sx,sy=(cx-tx)*z+W/2,(cy-ty)*z+H/2; s=z*np.interp(i,[0,29,59,89,109,130],[1.18,1.12,1.06,1.03,1,.98])
    pts=((poly*s+(sx,sy))*16).round().astype(np.int32); mk=np.zeros((H,W),np.uint8); cv2.fillPoly(mk,[pts],255,cv2.LINE_AA,4); mk=mk.astype(np.float32)/255
    k=sm(np.clip((p-.25)/.6,0,1))
    r=np.sqrt((xx-sx)**2+((yy-sy)*1.25)**2)/(330*z/z0*1.25+120)
    o*=(1-.52*k*np.clip((r-.55)/1.5,0,1)**1)[...,None]
    glow=cv2.resize(cv2.GaussianBlur(cv2.resize(mk,(W//4,H//4)),(0,0),9),(W,H)); o+=(glow*(1-mk)*34*k)[...,None]
    o=o*(1-mk[...,None]*.0)+ (mk*26*k)[...,None]
    if d>0:
        a=sm(np.clip((d-.12)/.55,0,1)); inn=nx[max(0,j)].astype(np.float32)*a+245*(1-a)
        m=mk[...,None]*np.clip(d/.15,0,1); o=o*(1-m)+inn*m
    ff.stdin.write(o.clip(0,255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait()
