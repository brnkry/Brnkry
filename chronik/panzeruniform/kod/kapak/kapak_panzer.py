# Panzeruniform-Kapaks im Stil der Stahlhelm-Kapaks: python3 kapak_panzer.py KD Quarterback.otf OUT 1|2 [weiss|kasten|rosa]
import sys,os,numpy as np,cv2
KD0,FN0,OD0,NR0=sys.argv[1:5]; VAR=(sys.argv[5:] or ['weiss'])[0]; H0=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../stahlhelm/kod/kapak/kapak_helm.py')
sys.argv=[H0,KD0,KD0,FN0,OD0,'0']; exec(open(H0).read())     # Werkzeuge: figur, schrift, pfeil, lichtkante, vig, ende
def zemin(ad,sx=0,sy=0,z=1.,w=5.,hell=.8,ayna=False):
    """Standbild aus dem eigenen Panzerfilm: unscharf, kalt, dunkel"""
    y=cv2.imread(f'{KD}/{ad}',0).astype('f4')/255; y=y[:,::-1] if ayna else y; k=W/y.shape[1]*z; y=cv2.warpAffine(y,np.float32([[k,0,-sx*k],[0,k,-sy*k]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT); y=blur(y,w); a,b=np.percentile(y,(1,99)); y=np.clip((y-a)/(b-a),0,1)**1.15*.62+.03; n=gur(1000,520,3); return np.clip((y*(1-.35*n)+.08*n)[...,None]*np.float32((1.,.97,.94))*1.15*hell,0,1)
def lampe(c,cx,cy,a=900,b=700,u=.5,v=.75): return c*(u+v*np.exp(-(((X-cx)/a)**2+((Y-cy)/b)**2)))[...,None]
def leucht(c,m,k=1.):
    """gelber Schein um eine Maske"""
    for s,v in ((60,3.2),(24,1.6),(8,.8)): c=1-(1-c.clip(0,1))*(1-(blur(m,s)*v*k).clip(0,.8)[...,None]*HALO)
    return c
def umriss(m,d): e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*d+1,2*d+1)); return blur((cv2.dilate(m,e)-m).clip(0,1),.9)
def leg(ad,sc,win,cx,cy,spiegel=False):
    k=cv2.imread(f'{KD}/{ad}',-1).astype('f4')/255; k=k[:,::-1] if spiegel else k; h,w=k.shape[:2]; M=cv2.getRotationMatrix2D((w/2,h/2),win,sc); M[0,2]+=cx-w/2; M[1,2]+=cy-h/2; s=blur(k,max(.01,.42/sc)) if sc<1 else k; q=cv2.warpAffine(s,M,(W,H),flags=cv2.INTER_AREA); return q[...,:3],q[...,3]
ROSA=np.float32([168,156,207])/255     # Paspel, im Foto gemessen: RGB 207,156,168
AKZ={'weiss':WEISS,'kasten':(.06,.05,.05),'rosa':ROSA}[VAR]; PF=WEISS if VAR!='rosa' else ROSA
_schrift=schrift
def schrift(c,t,x,y,hm,fg,sp=6):
    """'kasten': zweites Wort schwarz auf hellem Balken"""
    if VAR!='kasten' or fg is WEISS: return _schrift(c,t,x,y,hm,fg,sp)
    _,x1,_=_schrift(np.zeros((H,W,3),'f4'),t,x,y,hm,WEISS,sp); r=np.zeros((H,W),'f4'); p=int(hm*.17); cv2.rectangle(r,(x-p,y-p),(int(x1)-sp+p,y+hm+p),1,-1); s=blur(np.roll(r,(12,8),(0,1)),18); c=c*(1-.8*s)[...,None]; c=c*(1-r[...,None])+np.float32(WEISS)*r[...,None]
    m=(_schrift(np.zeros((H,W,3),'f4'),t,x,y,hm,(1,1,1),sp)[0][...,:1]).clip(0,1); return c*(1-m)+np.float32(fg)*m,x1,y+hm
SILBER=np.float32([1.,.97,.92])
_pfeil=pfeil
def pfeil(*a):
    global AKZ
    v,AKZ=AKZ,PF; r=_pfeil(*a); AKZ=v; return r
def glut(c,m,halo,kern=None,k=1.,r=((60,3.2),(24,1.7),(8,1.))):
    """eigene Farbe des Teils leuchtet: weicher Schein, heller Kern"""
    for q,v in r: c=1-(1-c.clip(0,1))*(1-(blur(m,q)*v*k).clip(0,.85)[...,None]*halo)
    return c if kern is None else c*(1-m[...,None])+kern*m[...,None]
HK=(25,33,24)
if NR0=='1':
    sc,dx,dy=.735,1140,-195; c=lampe(zemin('bg_2_6.png',90,190,1.,4,1.35),1200,560,1300,800,.6,.6)
    p=lambda q,ox,oy:[((ox+x*.4667)*sc+dx,(oy+y*.4667)*sc+dy) for x,y in q]
    L=p([(515,195),(338,232),(300,380),(190,800),(215,835),(540,740),(572,700),(698,180),(680,160),(515,195)],200,1810); R=p([(270,390),(264,110),(300,86),(410,160),(600,218),(622,480),(640,790),(610,806),(290,690),(248,660),(270,390)],1270,1810)
    k8=cv2.imread(f'{KD}/p08.png',-1); f8=k8[...,:3].astype('f4')/255; l8=f8.mean(2,keepdims=True); dk=np.clip((.42-l8)/.16,0,1)*np.clip((.22-(f8.max(2,keepdims=True)-f8.min(2,keepdims=True)))/.06,0,1); f8=f8*(1-.42*dk); a8=k8[...,3]*np.clip(np.arange(2048)/170,0,1)[None]; cv2.imwrite(f'{KD}/p08d_{VAR}.png',np.dstack([(f8*255).clip(0,255).astype('u1'),a8.astype('u1')])); c,_=figur(c,f'p08d_{VAR}.png',sc,dx,dy,0,.98,1.18,knack=.55,glanz=.22)
    kr=np.zeros((H,W),'f4'); cv2.circle(kr,(int(1140*sc+dx+HK[0]),int(478*sc+dy+HK[1])),HK[2],1,-1,16); kr=blur(kr,4)[...,None]; c=c*(1-kr)+blur(c,10)*kr
    m=blur(cv2.warpAffine(np.clip(cv2.imread(f'{KD}/rosa08.png',0).astype('f4')/255*2.2-.3,0,1),np.float32([[sc,0,dx],[0,sc,dy]]),(W,H),flags=cv2.INTER_AREA),1.2); c=glut(c,m,ROSA,ROSA*1.03,.5)
    for q,win,sp in ((L,8,False),(R,-14,False)):
        u=np.float64(q).mean(0); s,a=leg('schaedel.png',.235,win,u[0],u[1]); c=glut(c,a,SILBER,None,.55,((30,1.),(10,.8))); c=c*(1-.6*blur(np.roll(a,(4,3),(0,1)),4))[...,None]; s=np.clip(s*1.55+.06,0,1); c=c*(1-a[...,None])+s*a[...,None]
    c=vig(c); c,_,y=schrift(c,'WARUM',84,190,190,WEISS); c,_,y=schrift(c,'SCHWARZ?',84,y+(62 if VAR!='kasten' else 84),190,AKZ)
    c=pfeil(c,(560,1010),(900,1270),(1362,1175),20,38,100); ende(c,'Panzer_1_Warum_schwarz_'+VAR)
if NR0=='2':
    sc,dx,dy=1.17,215,-285; t=cv2.imread(f'{KD}/tuch.png').astype('f4')/255; t=cv2.warpAffine(t,np.float32([[sc,0,dx],[0,sc,dy]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    g=t.mean(2,keepdims=True); rosa=np.clip((t[...,2]-t[...,1]-.10)/.08,0,1); rosa=blur(rosa,3)[...,None]; c=(g*np.float32((1.03,1.,.97))*2.0)*(1-rosa)+np.clip(t*1.35,0,1)*rosa
    k=cv2.imread(f'{KD}/schaedel.png',-1); full=np.zeros((1512,2688),'f4'); full[410:410+k.shape[0],930:930+k.shape[1]]=k[...,3]/255; a=cv2.warpAffine(full,np.float32([[sc,0,dx],[0,sc,dy]]),(W,H))
    b=zemin('bg_5_2.png',0,250,1.,5,.9); u=np.clip((X-(1330-(Y-700)*.42))/60,0,1)
    m=blur(cv2.warpAffine(np.uint8(rosa[...,0]>.45),np.float32([[1,0,0],[0,1,0]]),(W,H)).astype('f4'),2); g3=g; n,lb,st,_=cv2.connectedComponentsWithStats((m>.3).astype('u1')); m=m*np.isin(cv2.dilate(lb.astype('u2'),np.ones((9,9))),[i for i in range(1,n) if st[i,4]>9000])
    c=c*np.clip((X-60)/520,.12,1)[...,None]
    c=lampe(c,1760,640,820,640,.45,.8); c=vig(c*(1-.55*np.clip((1400-X)/700,0,1))[...,None])
    kord=np.clip((g3*1.9)[...,0],0,1)[...,None]; c=glut(c,m,ROSA,None,.26); c=c*(1-m[...,None])+(ROSA*(.62+.50*kord).clip(0,1.06)).clip(0,1)*m[...,None]
    c=glut(c,a,SILBER,None,.45,((26,1.2),(9,1.))); s=np.clip(t*1.30,0,1); s=s+(s-blur(s,3))*.5; s=s*.45+s.mean(2,keepdims=True)*np.float32([1.03,1.,.97])*.55; c=c*(1-a[...,None])+s*a[...,None]; e=umriss(a,5); c=c*(1-e[...,None])+np.float32([1.,.99,.97])*e[...,None]
    c,_,y=schrift(c,'WARUM',84,240,205,WEISS); c,_,y=schrift(c,'TOTENKOPF?',84,y+(62 if VAR!='kasten' else 84),156 if VAR!='kasten' else 146,AKZ,sp=2)
    c=pfeil(c,(770,800),(960,985),(1296,868),20,38,100); ende(c,'Panzer_2_Totenkopf_'+VAR)
