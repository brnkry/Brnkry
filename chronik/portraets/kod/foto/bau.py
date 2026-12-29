"""Foto -> Objektebenen für die Kino-Kulisse.
python3 bau.py name ...   nutzt plan.PLAN[name]; schreibt /dev/shm/kino/name.npz und Kontrollbild /dev/shm/an/b_name.jpg"""
import os,sys; sys.path.insert(0,'/dev/shm/f'); import platz; platz.nimm(3900) if __name__=='__main__' else None
import cv2,math,time,numpy as np
import sam,fuell; from plan import PLAN
D3='/tmp/claude-0/s/732440802147/scratchpad/cf/d3'; F='/dev/shm/f'; VOR='/dev/shm/kino'; os.makedirs(VOR,exist_ok=True)
def lab(b): return cv2.cvtColor(b.astype('f4')/255,cv2.COLOR_BGR2Lab)
def bgr(l): return (cv2.cvtColor(l.astype('f4'),cv2.COLOR_Lab2BGR).clip(0,1)*255)
def zahm(ab,g=20.,k=.30):
    """kräftige Farben sanft begrenzen (natürlicher Filmton)"""
    c=np.linalg.norm(ab,axis=2,keepdims=True)+1e-4; z=np.where(c<g,c,g+(c-g)*k); return ab*z/c
def staub(g,st=1.):
    """helle und dunkle Pünktchen/Kratzer entfernen"""
    m=cv2.medianBlur(g,7); d=g.astype('f4')-m; k=np.ones((3,3),'u1'); t=cv2.dilate((np.abs(d)>26/st).astype('u1'),k); n,l,s,_=cv2.connectedComponentsWithStats(t); gut=np.zeros(n,bool); lim=(max(g.shape)/90)**2; gut[1:]=s[1:,4]<lim*.35; t=gut[l]; return np.where(t,m,g)
def lade(n,P):
    mx=P.get('mx',2400)
    if P.get('neu',1) and os.path.exists(f'{F}/gross/{n}.png'):
        G=cv2.imread(f'{F}/gross/{n}.png',0); g=cv2.cvtColor(cv2.imread(f'{F}/roh/{n}.jpg'),6); s=mx/max(G.shape); W,H=round(G.shape[1]*s),round(G.shape[0]*s); G=cv2.resize(G,(W,H),interpolation=3 if s<1 else 4); a=cv2.resize(cv2.fastNlMeansDenoising(g,None,4,5,15),(W,H),interpolation=4); e_=P.get('esr',.74)
        if 'natur' in P: # Gesichter/Hände: Original weich vergrößert statt vom Netz nachgezeichnet
            Y_,X_=np.mgrid[0:H,0:W].astype('f4'); X_/=W; Y_/=H; m_=np.zeros((H,W),'f4')
            for x,y,rx,ry in P['natur']: m_=np.maximum(m_,np.exp(-(((X_-x)/rx)**2+((Y_-y)/ry)**2)**2))
            w_=cv2.resize(cv2.GaussianBlur(cv2.fastNlMeansDenoising(g,None,P.get('nat_h',7),5,15),(0,0),.65),(W,H),interpolation=2).astype('f4'); w_=w_+(w_-cv2.GaussianBlur(w_,(0,0),W/300))*.55; r_=cv2.GaussianBlur(np.random.default_rng(5).normal(0,1,(H,W)).astype('f4'),(0,0),1.1); w_+=r_/r_.std()*2.2; a=a*(1-m_)+w_*m_; e_=e_*(1-m_)+P.get('nat_e',.10)*m_
        L=G*e_+a*(1-e_); ab=cv2.resize(np.load(f'{F}/ab/{n}.npy'),(W,H),interpolation=1)
        if P.get('staub'): L=staub(L.clip(0,255).astype('u1'),P['staub'])
        L=L.astype('f4'); l=cv2.cvtColor(np.dstack([L/255]*3).astype('f4').clip(0,1),cv2.COLOR_BGR2Lab)[...,:1]
    else:
        i=cv2.imread(f"{D3}/{P.get('d3',n)}.png"); c=P.get('ab_rand',.006); c=int(c*max(i.shape)); i=i[c:-c,c:-c] if c else i; s=min(1.6,mx/max(i.shape)); i=cv2.resize(i,None,fx=s,fy=s,interpolation=3 if s<1 else 4)
        if P.get('bw'): i=cv2.cvtColor(cv2.cvtColor(i,6),8)
        q=lab(i); l,ab=q[...,:1],q[...,1:]
    if 'rahmen' in P: # dunklen Fotorand (oben, links) durch gespiegelte Nachbarzeilen ersetzen
        l,ab=l.copy(),ab.copy(); k=int(P['rahmen'][0]*l.shape[0]); j=int(P['rahmen'][1]*l.shape[1])
        for v in (l,ab):
            if k: v[:k]=v[k:2*k][::-1].copy()
            if j: v[:,:j]=v[:,j:2*j][:,::-1].copy()
    if 'fleck' in P: # Staub, Haare, Kratzer: [(Punkte, Breite), ...]
        h_,w_=l.shape[:2]; m_=np.zeros((h_,w_),'u1')
        for q_,b_ in P['fleck']: cv2.polylines(m_,[np.int32([(x*w_,y*h_) for x,y in q_])],False,255,max(2,int(b_*w_)))
        i_=bgr(np.dstack([l,ab])).clip(0,255).astype('u1'); r_=lab(cv2.inpaint(i_,m_,5,cv2.INPAINT_TELEA)); a_=(cv2.GaussianBlur(m_,(0,0),1.3)/255.)[...,None].astype('f4'); l=l*(1-a_)+r_[...,:1]*a_; ab=ab*(1-a_)+r_[...,1:]*a_
    if 'kopie' in P: # Teil des Fotos verkleinert an eine zweite Stelle setzen: (Vieleck, Anker, Ziel, Maßstab, Helligkeit)
        h_,w_=l.shape[:2]
        for q_,(ax,ay),(zx,zy),k_,g_ in P['kopie']:
            A_=np.float32([[k_,0,(zx-k_*ax)*w_],[0,k_,(zy-k_*ay)*h_]]); m_=np.zeros((h_,w_),'f4'); cv2.fillPoly(m_,[np.int32([(x*w_,y*h_) for x,y in q_])],1.); w2=lambda v,b:cv2.warpAffine(cv2.GaussianBlur(v,(0,0),b),A_,(w_,h_),flags=cv2.INTER_LINEAR)
            a_=w2(m_,w_/1100)[...,None]; b_=w2(np.dstack([l,ab]).astype('f4'),.8); l=l*(1-a_)+b_[...,:1]*g_*a_; ab=ab*(1-a_)+b_[...,1:]*a_
    if 'zu' in P: x0,y0,x1,y1=P['zu']; H,W=l.shape[:2]; k=(slice(int(y0*H),int(y1*H)),slice(int(x0*W),int(x1*W))); l=l[k]; ab=ab[k]; l=l if l.ndim==3 else l[...,None]
    return l,ab
def weich(l,m,r=None,eps=2e-3):
    """Kante am Foto ausrichten (guided filter)"""
    h,w=m.shape; r=r or max(3,int(w/420)); I=l[...,0]/100; a=sam.gf(I,m.astype('f4'),r,eps); u=cv2.dilate((m>.5).astype('u1'),cv2.getStructuringElement(2,(2*r+3,)*2)); return np.clip((a-.10)/.80,0,1)*cv2.GaussianBlur(u.astype('f4'),(0,0),1.5)
def aussen(b,a,grenz=.92):
    """Farbe des Objekts über die Kante nach außen ziehen (Pyramide; kein Saum des alten Hintergrunds)"""
    k=cv2.erode((a>grenz).astype('u1'),np.ones((3,3),'u1')).astype('f4')
    if k.sum()<50: return b.astype('f4')
    S=[(b.astype('f4')*k[...,None],k)]
    while min(S[-1][1].shape)>4: x,y=S[-1]; g=(max(1,x.shape[1]//2),max(1,x.shape[0]//2)); S.append((cv2.resize(x,g,interpolation=3),cv2.resize(y,g,interpolation=3)))
    F=None
    for x,y in S[::-1]:
        z=x/np.maximum(y,1e-4)[...,None]
        if F is None: F=z; continue
        u=cv2.resize(F,(x.shape[1],x.shape[0]),interpolation=1); t=np.clip(y*3,0,1)[...,None]; F=z*t+u*(1-t)
    q=cv2.GaussianBlur(k,(0,0),1.)*k; q=np.clip((q-.5)*2.4,0,1)[...,None]; return b*q+F*(1-q)
def tief_aussen(d,a,g=.85,lo=2,hi=98):
    """Tiefe des Objekts nur aus seinem sicheren Kern nehmen, Ausreißer kappen, nach außen fortsetzen"""
    w=a.shape[1]; e=max(5,int(w*.0042))|1; k=cv2.erode((a>g).astype('u1'),cv2.getStructuringElement(2,(e,e))); k=k if k.sum()>.12*(a>.5).sum() else cv2.erode((a>.6).astype('u1'),np.ones((3,3),'u1')); k=k if k.sum()>30 else (a>.5).astype('u1'); q=d[k>0]; d=np.clip(d,*np.percentile(q,(lo,hi)))
    s=max(2.,w/520); y=cv2.GaussianBlur(k.astype('f4'),(0,0),s); d2=cv2.GaussianBlur(d*k,(0,0),s)/np.maximum(y,1e-3); d=np.where(k>0,d2,d); _,L=cv2.distanceTransformWithLabels(1-k,cv2.DIST_L2,3,labelType=cv2.DIST_LABEL_PIXEL); v=np.zeros(L.max()+1,'f4'); v[L[k>0]]=d[k>0]; return np.where(k>0,d,v[L])
def ngl(q,l,fov,rel=1.):
    """Normalen aus Tiefe + Helligkeit"""
    hh,hw=q.shape; ax=math.tan(math.radians(fov)/2); X,Y=np.meshgrid(np.linspace(-ax,ax,hw),np.linspace(ax*hh/hw,-ax*hh/hw,hh)); Z=1/np.maximum(cv2.GaussianBlur(q,(0,0),max(2.,hw/350)),.02); p=np.dstack([X*Z,Y*Z,-Z]); N=np.cross(np.gradient(p,axis=1),-np.gradient(p,axis=0)); N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-9; N[(N*p).sum(2)>0]*=-1
    e=cv2.GaussianBlur(l,(0,0),.8)-cv2.GaussianBlur(l,(0,0),9); N[...,0]-=np.gradient(e,axis=1)*2.6*rel; N[...,1]+=np.gradient(e,axis=0)*2.6*rel; N[...,:2]*=.85; return N/(np.linalg.norm(N,axis=2,keepdims=True)+1e-9)
def baue(n):
    import hashlib,pickle; P=PLAN[n]; t0=time.time(); z_=lambda s:print(s,round(time.time()-t0,1),flush=True) if os.environ.get('ZEIT') else 0; l,ab=lade(n,P); ab=zahm(ab,P.get('satt',20.),P.get('satk',.30)); h,w=l.shape[:2]; kl=cv2.resize(bgr(np.dstack([l,ab])).astype('u1'),None,fx=1024/max(h,w),fy=1024/max(h,w),interpolation=3); M={}; inf=[]; key=hashlib.md5(repr((P.get('obj'),P.get('hilf'),kl.shape)).encode()).hexdigest()[:10]; mf=f'{F}/cache/{n}_{key}.npz'; k2=hashlib.md5(repr([(q_['n'],q_['p'],q_.get('l'),q_.get('nah',True)) for q_ in P.get('obj',[])+P.get('hilf',[])]+[kl.shape]).encode()).hexdigest()[:10]; m2=f'{F}/cache/{n}_{k2}.npz'; mf=m2 if os.path.exists(m2) or not os.path.exists(mf) else mf; alt=os.path.exists(mf); Z_=dict(np.load(mf)) if alt else {}; rein=lambda o:'poly' in o and not o.get('plus',1) and o.get('hart',.36)<=-1; E=None if alt or all(rein(o_) for o_ in P.get('obj',[])+P.get('hilf',[])) else sam.enc(kl[...,::-1]) # reine Handumrisse brauchen kein SAM
    # ---- Masken ----
    for o in P.get('obj',[])+P.get('hilf',[]):
        q=np.zeros(kl.shape[:2],'f4')
        for pts,lab_ in (o['p'] if isinstance(o['p'],list) and isinstance(o['p'][0],tuple) and isinstance(o['p'][0][0],list) else [(o['p'],o.get('l'))]):
            if alt or rein(o): break
            m,s=sam.maske(kl[...,::-1],pts,lab_ or [1]*len(pts),E,nah=o.get('nah',True)); q=np.maximum(q,m); inf.append((o['n'],round(s,2),round(float(m.mean()),3)))
        if rein(o): q=np.ones(kl.shape[:2],'f4')
        if alt: q=Z_[o['n']].astype('f4')/255
        else: Z_[o['n']]=(q*255).astype('u1')
        q=np.clip((q-o.get('hart',.36))/.28,0,1)
        if 'poly' in o: z=np.zeros_like(q); [cv2.fillPoly(z,[np.int32([(x*z.shape[1]*8,y*z.shape[0]*8) for x,y in p])],1.,cv2.LINE_AA,3) for p in o['poly']]; z=cv2.GaussianBlur(z,(0,0),1.2); q=np.maximum(q,z) if o.get('plus',1) else q*z
        if 'linien' in o:
            z=np.zeros_like(q)
            for p_,t_ in o['linien']: cv2.polylines(z,[np.int32([(x*z.shape[1]*8,y*z.shape[0]*8) for x,y in p_])],False,1.,max(1,round(t_*z.shape[1])),cv2.LINE_AA,3)
            q=np.maximum(q,cv2.GaussianBlur(z,(0,0),.7))
        if 'ohne' in o: z=np.zeros_like(q); [cv2.fillPoly(z,[np.int32([(x*z.shape[1]*8,y*z.shape[0]*8) for x,y in p])],1.,cv2.LINE_AA,3) for p in o['ohne']]; q=q*(1-cv2.GaussianBlur(z,(0,0),1.2))
        for x in o.get('minus',[]): q=q*(1-cv2.resize(M[x],(q.shape[1],q.shape[0]),interpolation=3))
        M[o['n']]=weich(l,cv2.resize(q,(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1),o.get('r'),o.get('eps',2e-3))
        if o.get('zu',0): k=int(o['zu']*w)|1; M[o['n']]=cv2.morphologyEx(M[o['n']],cv2.MORPH_CLOSE,np.ones((k,k),'u1'))
    if not alt: np.savez(mf,**Z_)
    if os.environ.get('NURMASKE'):
        c=np.zeros((h,w,3),'f4'); c[:]=(200,60,200); B=bgr(np.dstack([l,ab])).astype('f4')
        for o in P.get('obj',[])[::-1]: a=M[o['n']][...,None]; c=c*(1-a)+B*a
        s=430/h; cv2.imwrite(f'/dev/shm/an/m_{n}.jpg',np.hstack([cv2.resize(x.clip(0,255).astype('u1'),None,fx=s,fy=s,interpolation=3) for x in (B,c)])); print('Maske',n,inf,round(time.time()-t0),'s',flush=True); return
    sam.frei(); z_('Masken')
    # ---- Farben ----
    if 'farbe' in P: l,ab=P['farbe'](l,ab,M)
    B=bgr(np.dstack([l,ab])).astype('u1')
    # ---- Tiefe des Fotos ----
    import tiefe; d=cv2.resize(tiefe.tiefe(B),(w,h),interpolation=2); tiefe.frei(); z_('Tiefe')
    qf,qn=P.get('q',(.03,1.)); g=P.get('gam',1.); Q=lambda d:qf+(qn-qf)*np.clip(d,0,1)**g
    # ---- Ebenen von vorn nach hinten herauslösen ----
    if 'schnitt' in P:
        s_=P['schnitt']; y0,y1=s_['y']; b0=np.median(d[int(y0*h):int(y1*h)],0); b0=cv2.GaussianBlur(b0[None].astype('f4'),(0,0),w/60)[0]; m=np.clip((d-b0[None]-s_['dz'])/.025,0,1); m[:int(s_['ab']*h)]=0; e_=cv2.getStructuringElement(2,(max(3,w//400)|1,)*2); m=cv2.morphologyEx(cv2.morphologyEx(m.astype('f4'),cv2.MORPH_CLOSE,e_),cv2.MORPH_OPEN,e_); M[s_['n']]=weich(l,m); P=dict(P,obj=P.get('obj',[])+[dict(n=s_['n'],p=None,**s_.get('k',{}))])
    ob=P.get('obj',[]); R=B.copy(); EB=[]; dr=d.copy(); vorn=np.zeros((h,w),'f4')
    for i,o in enumerate(ob): # vorderstes zuerst
        a=M[o['n']]*1.; R,dr=B,d
        if o.get('ganz') and vorn.max()>.1: # hinter den vorderen Ebenen vervollständigen
            lo_=cv2.dilate((vorn>.04).astype('u1'),cv2.getStructuringElement(2,(max(5,int(w*.007))|1,)*2)); lo_=lo_*(cv2.dilate((a>.03).astype('u1'),np.ones((41,41),'u1'))); R=fuell.fuelle(B,lo_,P.get('fpx',896)); fuell.frei()
            k_=4; dk=cv2.resize(d,None,fx=1/k_,fy=1/k_,interpolation=3); lk=cv2.dilate(cv2.resize(lo_,dk.shape[::-1],interpolation=0),np.ones((5,5),'u1')); _,L_=cv2.distanceTransformWithLabels(lk,cv2.DIST_L2,3,labelType=cv2.DIST_LABEL_PIXEL); v_=np.zeros(L_.max()+1,'f4'); v_[L_[lk==0]]=dk[lk==0]; dk=np.where(lk>0,v_[L_],dk).astype('f4'); g_=cv2.GaussianBlur(dk,(0,0),max(2.,dk.shape[1]/60)); dk=np.where(lk>0,g_,dk); dr=cv2.resize(dk,(w,h),interpolation=2)
        a=a if o.get('ganz') else a*(1-vorn); f=aussen(R,a); dd=cv2.medianBlur((dr*255).clip(0,255).astype('u1'),5).astype('f4')/255; dd=tief_aussen(dd,a,lo=o.get('lo',2),hi=o.get('hi',98)); dd=cv2.GaussianBlur(dd,(0,0),w/500); 
        if 'flach' in o: md=float(np.median(d[a>.6])); dd=md+(dd-md)*o['flach']
        dd=dd+o.get('dz',0.); EB.append((o,f,a,dd)); vorn=np.maximum(vorn,M[o['n']])
    z_('Ebenen'); loch=cv2.dilate((vorn>.04).astype('u1'),cv2.getStructuringElement(2,(max(5,int(w*P.get('weit',.010)))|1,)*2)); 
    for p in P.get('weg',[]): cv2.fillPoly(loch,[np.int32([(x*w,y*h) for x,y in p])],1)
    if 'schatten' in P: 
        for p in P['schatten']: cv2.fillPoly(loch,[np.int32([(x*w,y*h) for x,y in p])],1)
    HG=fuell.fuelle(B,loch,P.get('fpx',896)) if loch.any() else B
    x=P.get('ext',(0,0,0,0)); L=O=0
    if any(x): HG,(L,O)=fuell.rahmen(HG,*x,art=P.get('extart','lama'))
    H2,W2=HG.shape[:2]; fuell.frei(); dh=cv2.resize(tiefe.tiefe(HG),(W2,H2),interpolation=2); tiefe.frei(); fr=(loch<1)&(cv2.dilate(loch,np.ones((9,9),'u1'))<1); a_=dh[O:O+h,L:L+w][fr][::37]; b_=d[fr][::37]
    for _ in range(4): c=np.polyfit(a_,b_,1); e=np.abs(np.polyval(c,a_)-b_); k=e<max(.03,1.6*np.median(e)); a_,b_=a_[k],b_[k]
    dh=np.clip(dh*c[0]+c[1],0,1); mm=(1-cv2.GaussianBlur(cv2.dilate(loch,np.ones((15,15),'u1')).astype('f4'),(0,0),w/150)); z=dh[O:O+h,L:L+w]; z[:]=z*(1-mm*.7)+d*mm*.7; dh=cv2.GaussianBlur(cv2.medianBlur((dh*255).astype('u1'),5).astype('f4')/255,(0,0),w/P.get('glatt',420))
    if 'hg' in P: HG,dh=P['hg'](HG,dh,M,(L,O))
    if 'nach' in P: HG,EB=P['nach'](HG,EB,M,(L,O))
    z_('Hintergrund')
    # ---- schreiben ----
    fov=2*math.degrees(math.atan(math.tan(math.radians(P.get('fov',48))/2)*W2/w)); Oz={'fov':np.float32(fov),'masse':np.float32([w,h,L,O,W2,H2])}; hw,hh=W2//2,H2//2
    def leg(k,f,a,dd):
        q=cv2.resize(Q(dd),(hw,hh),interpolation=3).astype('f4'); le=cv2.resize(cv2.cvtColor(f.clip(0,255).astype('u1'),6),(hw,hh),interpolation=3).astype('f4')/255; N=ngl(q,le,fov,P.get('rel',1.)); b=cv2.resize(f,(hw,hh),interpolation=3).astype('f4'); gr=np.clip((b[...,1]-np.maximum(b[...,0],b[...,2])*.985)/14,0,1)
        y_,x_=np.where(a>.01); e=int(.012*W2); X0,Y0,X1,Y1=(max(0,x_.min()-e)//2*2,max(0,y_.min()-e)//2*2,min(W2//2*2,x_.max()+e)//2*2,min(H2//2*2,y_.max()+e)//2*2) if len(x_) and k else (0,0,W2//2*2,H2//2*2); g=(slice(Y0//2,Y1//2),slice(X0//2,X1//2)); Oz[f'feld{k}']=np.float32([X0/W2,Y0/H2,(X1-X0)/W2,(Y1-Y0)/H2])
        Oz[f'c{k}']=np.dstack([f[...,::-1].clip(0,255),(a*255).clip(0,255)]).astype('u1')[Y0:Y1,X0:X1]; Oz[f'q{k}']=q.astype('f2')[g]; Oz[f'n{k}']=(np.dstack([N*.5+.5,cv2.GaussianBlur(gr,(0,0),4)])*255).clip(0,255).astype('u1')[g]
    leg(0,HG.astype('f4'),np.ones((H2,W2),'f4'),dh); K=[('hg',1.)]
    for k,(o,f,a,dd) in enumerate(EB[::-1],1):
        q=lambda v,c=0.:cv2.copyMakeBorder(v.astype('f4'),O,H2-h-O,L,W2-w-L,cv2.BORDER_REPLICATE if c is None else cv2.BORDER_CONSTANT,value=0 if c is None else c); leg(k,q(f,None),q(a),q(dd,None)); K.append((o['n'],float(a.mean())))
    if 'fluss' in P:
        for k,fl in P['fluss'](B,M,(W2,H2,L,O,w,h)).items(): Oz[f'f{k}']=fl.astype('f2')
    Oz['namen']=np.array([k_[0] for k_ in K]); np.savez(f'{VOR}/{n}.npz',**Oz)
    # ---- Kontrollbild ----
    s=620/h; V=[cv2.resize(B,None,fx=s,fy=s,interpolation=3),cv2.resize(HG,(int(W2*620/H2),620),interpolation=3),cv2.applyColorMap((cv2.resize(d,(int(w*s),620))*255).astype('u1'),cv2.COLORMAP_INFERNO)]
    c=np.zeros((h,w,3),'f4'); c[:]=(200,60,200)
    for o,f,a,dd in EB[::-1]: c=c*(1-a[...,None])+f*a[...,None]
    V.append(cv2.resize(c.clip(0,255).astype('u1'),None,fx=s,fy=s,interpolation=3)); cv2.imwrite(f'/dev/shm/an/b_{n}.jpg',np.hstack([cv2.resize(v,(v.shape[1]*620//v.shape[0],620)) for v in V])); print(n,(w,h),'->',(W2,H2),K,inf,'Tiefe',np.round(c.shape,0) if 0 else '',round(time.time()-t0),'s',flush=True)
if __name__=='__main__':
    for n in sys.argv[1:]:
        try: baue(n)
        except Exception as e: import traceback; print('FEHLER',n,traceback.format_exc()[-400:],flush=True)
