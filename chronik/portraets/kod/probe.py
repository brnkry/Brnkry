"""10-Sekunden-Probe Otto Carius: python3 probe.py D3 AUS.mp4 i0 i1 | python3 probe.py D3 blatt.jpg blatt"""
import sys,subprocess
from motor25 import *
D3,AUS=sys.argv[1:3]; NG=312
def lade(n): return cv2.imread(f'{D3}/{n}.png').astype('f4'),np.load(f'{D3}/{n}_d.npy')
def satt(i,k,mul=(1,1,1),mx=17):
    L=cv2.cvtColor((i/255).astype('f4'),cv2.COLOR_BGR2Lab); c=np.hypot(L[...,1],L[...,2])+1e-3; f=np.where(c>mx,(mx+(c-mx)*.15)/c,1); rot=np.clip((L[...,1]-L[...,2]*.8)/8,0,1)*(L[...,0]<62); f=f*(1-.7*rot); L[...,1:]*=f[...,None].astype('f4'); i=cv2.cvtColor(L,cv2.COLOR_Lab2BGR)*255
    y=cv2.cvtColor(i,6)[...,None]; return ((y+(i-y)*k)*np.float32(mul)).clip(0,255)
def dorf():
    i,d=lade('dorf'); i=satt(i,.62,(.93,1.,1.)); h,w=d.shape; o,u=860,420; m=1300; oi=np.zeros((o,w,3),'f4'); od=np.zeros((o,w),'f4'); x=np.arange(w,dtype='f4')
    for k in range(1,o+1):
        r=float(6+abs((k%104)-52)); xs=np.where(x<m,np.minimum(x+2.35*(k+r),m),np.maximum(x-1.1*(k+r),m))[None]; ys=np.full_like(xs,r); oi[o-k]=cv2.remap(i,xs,ys,1,borderMode=1)[0]; od[o-k]=cv2.remap(d,xs,ys,1,borderMode=1)[0]
    oi=cv2.GaussianBlur(oi,(0,0),1.2); un=i[::-1][3:u+3].copy(); f=np.linspace(0,1,u,dtype='f4')[:,None,None]; g2=np.clip(f*16,0,1); g2=g2*g2*(3-2*g2); un=(un*(1-g2)+cv2.GaussianBlur(un,(0,0),16)*g2)*(1-.6*f); ud=np.maximum(d[-4:-3].repeat(u,0),.0)+np.linspace(0,.22,u)[:,None]
    i=np.concatenate([oi,i[:-4],un]); d=np.concatenate([od,d[:-4],ud.astype('f4')]).clip(0,1); sky=(d<.035)[...,None]; yy=np.linspace(0,1,i.shape[0],dtype='f4')[:,None,None]; sk=np.float32((222,214,206))*(1-.42*np.clip(1-yy*2.3,0,1)); wo=cv2.resize(np.tile(cv2.GaussianBlur(RAU,(0,0),6),(4,1)),(i.shape[1],i.shape[0]))[...,None]; sk=sk*(.86+.20*wo)
    sm=cv2.GaussianBlur(cv2.erode(sky.astype('f4'),np.ones((3,3))),(0,0),2)[...,None]; i=i*(1-sm)+sk*sm
    return Foto(i,d,[.05,.30,.52,.80]),o
def alle():
    a,o=dorf(); i,d=lade('strasse'); g=cv2.GaussianBlur(i,(0,0),4); m=cv2.GaussianBlur((d<.03).astype('f4'),(0,0),2)[...,None]; i=i*(1-m)+g*m; b=Foto(satt(i,.72),d,[.05,.33,.60,.80])
    i,d=lade('turm'); y=cv2.cvtColor(i,6)[...,None]; k=satt(i,.55); st=ss((d-.70)/.08)[...,None]; k=k*(1-st)+y*np.float32((.86,.97,1.02))*st; hi=ss((.10-d)/.06)[...,None]; k=k*(1-hi)+(y*np.float32((.98,.98,.98))*.90)*hi; c=Foto(k,d,[.10,.34,.60,.78])
    i,d=lade('karte'); e=Foto(satt(i,.88),d,[.17,.38,.66]); return dict(a=a,b=b,c=c,e=e,o=o)
def wackel(t,k=1): return k*(3.2*np.sin(t*2.1)+1.7*np.sin(t*4.7+1)),k*(2.6*np.sin(t*1.7+2)+1.4*np.sin(t*5.3))
def szene(A,n,t):
    wx,wy=wackel(t)
    if n=='a': # Flug zwischen den Häusern hindurch auf den Tiger zu
        p=t/3.3; e=.45*p+.55*ss(p)**1.25; tz=mix(-.30,.70,e); tx=mix(-150,120,ss(p)); o,z=A['a'].bild(1.0,1335+wx,A['o']+175+wy+230*e,tx=tx,tz=tz,roll=mix(-.022,.008,p),fo=mix(.75,.22,ss(p*1.6)),un=mix(9,13,p),dunst=.42,t=t,dcol=(188,202,214)); return staub(o,t,tx,tz,k=.8),z
    if n=='b': # Bogen um den Panzer, dann in die Mündung
        p=t/2.95; e=ss((t-1.45)/1.5)**1.35; u0,v0=mix(1090,960,ss(p*1.4)),640; q=.03+.93*.97; mx,my=265,560; tx0=mix(230,-110,ss(t/1.9)); tz0=mix(-.10,.16,ss(t/1.9)); tz=mix(tz0,1.035,e); u=mix(u0,mx,ss((t-1.35)/1.2)); v=mix(v0,my,ss((t-1.35)/1.2)); tx=mix(tx0,0,ss((t-1.35)/1.0))
        o,z=A['b'].bild(1.50,u+wx,v+wy,tx=tx,tz=tz,roll=mix(.016,-.03,ss(p)),fo=mix(.55,.95,e),un=9,dunst=.20*(1-e),t=t); return staub(o,t,tx,tz,k=.55),z
    if n=='c': # aus dem Sehschlitz zurück und hoch zum Gesicht
        e=ss(t/1.3)**.6; g=ss((t-1.2)/1.9); S=mix(np.log(9.),np.log(1.50),e); S=S+(np.log(11)-S)*ss((t-1.55)/.75)**1.25; k=ss((t-1.5)/.6); S=np.exp(S); u=mix(1047,1010,e)+mix(0,30,g); v=mix(1208,664,ss((t-.02)/1.0)); u=mix(u,912,k); v=mix(v,312,k); tx=mix(190,-150,ss(t/3.0)); tz=mix(-.12,.22,g); tx=tx*(1-k); o,z=A['c'].bild(S,u+wx/S*1.5-tx*.42,v+wy/S*1.5,tx=tx,tz=tz,roll=mix(.03,-.008,e),fo=mix(1.,.45,ss((t-.5)/.9)),un=11,dunst=0,t=t); return staub(o,t,tx,tz,k=.45),z
    p=t/2.9; tz=mix(-.08,.05,p); tx=mix(120,-70,ss(p)*.6+p*.4); e=ss(t/1.25)**.7; S=np.exp(mix(np.log(9.),np.log(1.52),e)); u=mix(960,975,e); v=mix(452,640,e); o,z=A['e'].bild(S,u+wx/S*1.5-tx*.72*e,v+wy/S*1.5,tx=tx,tz=tz,roll=mix(-.012,.006,p),fo=mix(.42,.90,ss((t-.35)/.9)),un=14,dunst=0,t=t); return staub(o,t,tx,tz,k=.5),z
def kare(A,i):
    t=i/F; h=1.
    if t<2.55: o,_=szene(A,'a',t)
    elif t<3.3: a,z=szene(A,'a',t); b,_=szene(A,'b',t-2.55); o=tiefenblende(a,z,b,(t-2.55)/.75)
    elif t<5.5: o,_=szene(A,'b',t-2.55); h=1-ss((t-5.12)/.34)
    elif t<7.75: o,_=szene(A,'c',t-5.5); h=ss((t-5.5)/.42)
    elif t<7.95: a,_=szene(A,'c',t-5.5); b,_=szene(A,'e',t-7.75); o=mix(a,b,float(ss((t-7.75)/.2)))
    else: o,_=szene(A,'e',t-7.75)
    return film(o,i,h)
if __name__=='__main__':
    A=alle()
    if sys.argv[3]=='blatt':
        q=[float(x) for x in sys.argv[4].split(',')]; L=[cv2.resize(kare(A,int(x*F)),(360,640),interpolation=3) for x in q]; cv2.imwrite(AUS,np.vstack([np.hstack(L[a:a+5]) for a in range(0,len(L),5)]))
    else:
        i0,i1=map(int,sys.argv[3:5]); p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(F),'-i','-','-c:v','libx264','-preset','medium','-crf','14','-pix_fmt','yuv420p','-threads','1',AUS],stdin=subprocess.PIPE)
        for i in range(i0,i1): p.stdin.write(kare(A,i).tobytes())
        p.stdin.close(); p.wait()
