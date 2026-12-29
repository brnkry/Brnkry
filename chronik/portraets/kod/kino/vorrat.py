"""Vorrat für die Kulissen: python3 vorrat.py CF name...  (d3/name.png + _d.npy -> KINO_VOR/name.npz mit Farb-, Tiefen- und Normalenebenen)"""
import sys,os,math,cv2,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from motor25 import Foto,ss
CF=sys.argv[1]; VOR=os.environ.get('KINO_VOR','/dev/shm/kino'); os.makedirs(VOR,exist_ok=True)
P20='panzer-38-t-20th-panzer-division-and-infanterie-eastern-front'
# Kurzname: (Datei, Ebenengrenzen, Höchstkante, Sättigung, Reliefstärke)
Q={'turm':('turm',[.10,.34,.60,.78],1800,.8,1.),'strasse':('strasse',[.05,.33,.60,.80],1800,.8,1.),'karte':('karte',[.17,.38,.66],1600,.88,1.),'wald':(P20+'-2',[.07,.32,.55,.78],2000,.9,1.),'marsch':(P20,[.07,.32,.55,.78],2000,.9,1.),
 'mann8':('panzer-38t-tank-8',[.12,.36,.60],1700,.85,1.),'haus38':('panzer-38t-russia',[.10,.40,.66],1180,.85,1.),'wrack':('knocked-out-panzer-38t',[.08,.35,.62],1700,.8,1.),'winter5':('tiger-winter-camo-russia-5',[.08,.32,.58],1600,.5,1.),
 'is2':('is2_baltikum',[.12,.40,.66],1360,.85,1.),'is1':('is1_krad',[.12,.40,.66],1356,.8,1.),'dorf':('dorf',[.06,.30,.55],2000,.85,1.),'schaden':('tiger-tank-damaged',[.12,.45,.7],1600,.75,1.),'feld':('c_feld',[.12,.45],1200,.8,.8),'crew':('c_besatzung',[.10,.40,.66],948,.8,1.),
 'eichen':('c_eichenlaub',[.12,.45],1600,.8,.7),'alt':('c_alt',[.12,.45],1264,.85,.8),'c91':('c_91',[.12,.45],1200,.85,.7),'tarnopol':('tiger-tarnopol-1944-3',[.08,.35,.6],1580,.6,1.),'graben':('tiger-winter-russia',[.10,.38,.62],1600,.7,1.),'osten':('tiger-eastern-front',[.10,.38,.62],1500,.7,1.),'t217':('t217',[.10,.40,.66],1422,.8,1.),'t113':('tiger-113-eastern-front',[.10,.38,.62],1900,.75,1.)}
for n in sys.argv[2:]:
    dat,G,mx,sa,rel=Q[n]; i=cv2.imread(f'{CF}/d3/{dat}.png'); d=np.load(f'{CF}/d3/{dat}_d.npy').astype('f4'); c=max(4,int(.008*max(d.shape))); i=i[c:-c,c:-c]; d=d[c:-c,c:-c]; s=min(1.,mx/max(d.shape))
    if n=='wald':
        hh_,ww_=d.shape; m=np.zeros_like(d); cv2.fillPoly(m,[np.int32([(x*ww_,y*hh_) for x,y in ((.118,.62),(.135,.53),(.150,.47),(.165,.435),(.205,.435),(.222,.48),(.250,.56),(.255,.74),(.225,.80),(.205,1.),(.140,1.),(.140,.80),(.115,.76))])],1.); m=cv2.GaussianBlur(m,(0,0),4); v=np.median(d[int(.6*hh_):int(.75*hh_),int(.16*ww_):int(.21*ww_)]); d=d*(1-m)+v*m; print('Soldat',v)
    if n=='turm':
        hh_,ww_=d.shape; y_=cv2.cvtColor(i,6)[...,None].astype('f4'); m=np.zeros_like(d); cv2.ellipse(m,(int(.545*ww_),int(.55*hh_)),(int(.030*ww_),int(.085*hh_)),0,0,360,1.,-1); m=cv2.GaussianBlur(m,(0,0),9)[...,None]*.85; i=(i*(1-m)+y_*np.float32((.80,.92,1.0))*.8*m).astype('u1')
    if s<1: i=cv2.resize(i,None,fx=s,fy=s,interpolation=3); d=cv2.resize(d,(i.shape[1],i.shape[0]),interpolation=3)
    y=cv2.cvtColor(i,6)[...,None].astype('f4'); f=np.clip(y+(i-y)*sa,0,255); F=Foto(f,d,G); O={}; h,w=d.shape; hw,hh=w//2,h//2; ax=math.tan(math.radians(48)/2); X,Y=np.meshgrid(np.linspace(-ax,ax,hw),np.linspace(ax*h/w,-ax*h/w,hh))
    for k,(rgba,q,_) in enumerate(F.E):
        q2=cv2.GaussianBlur(cv2.resize(q,(hw,hh),interpolation=3),(0,0),max(2.,w/700)); Zt=1/np.maximum(q2,.02); P=np.dstack([X*Zt,Y*Zt,-Zt]); N=np.cross(np.gradient(P,axis=1),-np.gradient(P,axis=0)); N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-9; N[N[...,2]<0]*=-1
        l=cv2.resize(cv2.cvtColor(rgba[...,:3],6),(hw,hh),interpolation=3).astype('f4')/255; l=cv2.GaussianBlur(l,(0,0),.8)-cv2.GaussianBlur(l,(0,0),9); N[...,0]-=np.gradient(l,axis=1)*2.6*rel; N[...,1]+=np.gradient(l,axis=0)*2.6*rel; N[...,:2]*=.85; N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-9
        b=cv2.resize(rgba[...,:3],(hw,hh),interpolation=3).astype('f4'); gr=np.clip((b[...,1]-np.maximum(b[...,0],b[...,2])*.985)/14,0,1); gr=cv2.GaussianBlur(gr,(0,0),5)
        O[f'c{k}']=cv2.cvtColor(rgba,cv2.COLOR_BGRA2RGBA); O[f'q{k}']=cv2.resize(q,(hw,hh),interpolation=3).astype('f2'); O[f'n{k}']=(np.dstack([(N*.5+.5),gr])*255).clip(0,255).astype('u1')
    np.savez(f'{VOR}/{n}.npz',**O); print(n,w,h,len(F.E),flush=True)
