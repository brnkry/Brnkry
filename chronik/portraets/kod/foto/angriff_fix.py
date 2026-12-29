"""Angriff: beim Freistellen verlorene Gewehrläufe und Bajonette aus dem Foto zurückholen, lose Flecken entfernen, Löcher im vorderen Soldaten schließen"""
import numpy as np,cv2,os,shutil,sys
V='/dev/shm/kino/angriff.npz'; A='/dev/shm/an/angriff_alt.npz'; G='/tmp/claude-0/s/732440802147/scratchpad/cf/foto_stand/gross/angriff.png'
if not os.path.exists(A): shutil.copy2(V,A)
d=dict(np.load(A)); W,H=2100,1723; g=cv2.resize(cv2.imread(G,0),(W,H),interpolation=cv2.INTER_AREA).astype('f4'); f=W/1000.
P={'vorn':[[(498,243),(540,231),(575,223),(590,219),(592,211),(600,210),(612,217),(630,220),(660,220),(690,214),(712,214),(722,221),(718,227),(690,231),(662,238),(640,245),(618,249),(604,243),(590,239),(560,250),(505,268)]],
   'zweiter':[[(690,445),(740,446),(800,454),(803,451),(809,453),(811,462),(826,465),(828,473),(882,484),(882,489),(840,489),(800,485),(792,480),(794,472),(740,471),(690,474)]]}
def stoff(m,rgb,al):   # Ton der Ebene aus sicheren Bildpunkten: Farbe je Helligkeit
    k=al>230; y=(rgb*[.299,.587,.114]).sum(-1); T=np.zeros((256,3),'f4')
    for i in range(3):
        h=np.array([rgb[...,i][k&(np.abs(y-v)<9)].mean() if (k&(np.abs(y-v)<9)).sum()>50 else np.nan for v in range(0,256,8)]); x=np.arange(0,256,8); ok=~np.isnan(h); T[:,i]=np.interp(np.arange(256),x[ok],h[ok])
    return T
for i,n in enumerate(d['namen']):
    if n=='hg': continue
    c=d[f'c{i}'].copy(); x,y,w,h=d[f'feld{i}']; X,Y=int(round(x*W)),int(round(y*H)); hh,ww=c.shape[:2]; a=c[...,3].astype('f4'); rgb=c[...,:3].astype('f4'); gr=np.zeros((hh,ww),'f4'); t=g[Y:Y+hh,X:X+ww]; gr[:t.shape[0],:t.shape[1]]=t
    # Flecken: nur der größte zusammenhängende Teil bleibt
    z,l,s,_=cv2.connectedComponentsWithStats((a>40).astype('u1'),connectivity=8); gz=1+int(np.argmax(s[1:,4])); keep=cv2.GaussianBlur(cv2.dilate((l==gz).astype('u1'),np.ones((9,9),'u1')).astype('f4'),(0,0),2); a*=np.clip(keep*1.2,0,1)
    if n=='vorn':   # Löcher schließen (nicht zwischen Arm und Körper: die sind im Foto dunkel)
        m=cv2.morphologyEx((a>110).astype('u1'),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41))); yy=np.arange(hh)[:,None]; m=(m>0)&(gr<112)&(yy>.40*hh); a=np.maximum(a,cv2.GaussianBlur(m.astype('f4')*255,(0,0),1.6))
    T=stoff(None,rgb,a); neu=T[np.clip(gr,0,255).astype(int)]; p=np.zeros((hh,ww),'f4')
    for q in P[n]: cv2.fillPoly(p,[(np.array(q)*f-[X,Y]).astype('i4')],1.)
    p=cv2.GaussianBlur(p,(0,0),1.8); u=np.clip(p*1.15,0,1); neuteil=np.clip(np.maximum(u*255,a)-d[f'c{i}'][...,3],0,255)/255.; b=np.clip(neuteil*1.5,0,1)[...,None]; rgb=rgb*(1-b)+neu*b; a=np.maximum(a,u*255)
    d[f'c{i}']=np.dstack([np.clip(rgb,0,255),np.clip(a,0,255)]).astype('u1'); q=d[f'q{i}']
np.savez(V+'.neu.npz',**d); os.replace(V+'.neu.npz',V)
L=[]
for i,n in enumerate(d['namen']):
    if n=='hg': continue
    c=d[f'c{i}']; al=c[...,3:]/255.; o=(c[...,:3][...,::-1]*al+np.array([215,190,170])*(1-al)).astype('u1'); L.append(cv2.resize(o,(int(900*o.shape[1]/o.shape[0]),900),interpolation=cv2.INTER_AREA))
cv2.imwrite('/dev/shm/an/n/ang_l.jpg',np.hstack(L))
