# Kısım 6 ve 7 dokuları: python3 hazirla6.py IMG V3D HB26.png [adlar]
import sys,json,numpy as np,cv2; from concurrent.futures import ProcessPoolExecutor as PE
import hazirla5 as Y; Z=Y.Z; H=Y.H; A=Y.A; G=Y.G; sm=Y.sm; cloth=Y.cloth; over=Y.over; N=G+'nara/'
H.P.update(ard=(N+'nara_esir_ardennes.jpg',(4,4,641,796),1800,0),pal=(N+'nara_esir_palto.jpg',(175,165,3035,2430),1800,0),pst=(N+'nara_esirler_rutbe_posteri.jpg',(415,425,2330,2750),2300,0),gap=(N+'nara_german_army_poster_renkli.jpg',(45,40,2285,2960),2800,0),
 bw=(N+'nara_bundeswehr_2004_a.jpg',(4,4,1724,1148),1700,0),bra=(N+'nara_nva_brandenburger_tor_1961.jpg',(36,56,1356,984),1700,0),krp=(G+'muze/krammer_palto.jpg',(34,172,706,1257),2400,0))
def luft():
    """lw: Luftwaffe Kragenspiegel (gelbes Tuch), mv: eine Schwinge (şeffaf)."""
    h,w=1100,1500; y,x=np.mgrid[0:h,0:w].astype(np.float32); rng=np.random.default_rng(71); al,ht,_=cloth(h,w,rng,(.070,.078,.092)); c,_,q=cloth(h,w,rng,(.50,.30,.018))
    p=np.zeros((h,w),np.uint8); cv2.fillPoly(p,[np.array([[235,210],[1355,210],[1265,890],[145,890]],np.int32)],1); e=cv2.GaussianBlur(cv2.distanceTransform(p,cv2.DIST_L2,5),(0,0),1.5); m=cv2.GaussianBlur(p.astype(np.float32),(0,0),2.)
    al,ht=over(al,ht,m,c*(1-.35*np.exp(-(e/12)**2))[...,None],.36+.10*q+.04*np.clip(e/14,0,1),20,.65); Z.save('lw',al,ht,1.3)
    K=4; W2,H2=460,240; b=np.zeros((H2*K,W2*K),np.uint8); L=np.zeros_like(b)
    r=[(0,-22),(26,-40),(70,-60),(130,-78),(205,-88),(196,-70),(168,-52),(172,-42),(140,-26),(144,-16),(108,0),(110,10),(70,26),(38,44),(0,62)]
    for s in(1,-1):
        P=lambda a:np.round((np.array([(s*u+W2/2,v+H2/2+8) for u,v in a]))*K).astype(np.int32)
        cv2.fillPoly(b,[P(r)],1); [cv2.polylines(L,[P(l)],False,1,K*4,cv2.LINE_AA) for l in([(168,-52),(110,-48),(46,-18)],[(140,-26),(92,-20),(34,4)],[(108,0),(66,8),(20,28)])]
    f=lambda a:cv2.resize(a.astype(np.float32),(W2,H2),interpolation=cv2.INTER_AREA); m=f(b); d=f(cv2.GaussianBlur(cv2.distanceTransform(b,cv2.DIST_L2,5)/K,(0,0),K)); g=cv2.GaussianBlur(f(L),(0,0),1.)
    ht=(.30+.42*np.sqrt(np.clip(1-(1-np.clip(d/13,0,1))**2,0,1))-.16*g)*m; to=(.46+.34*np.clip(d/12,0,1))*(1-.55*g); a=np.stack([k*to for k in(.86,.87,.85)],-1)*m[...,None]; s=np.roll(cv2.GaussianBlur(m,(0,0),8),(8,5),(0,1))*.75
    Z.save('mv',a,ht,3.); im=cv2.imread(A+'mv.png'); cv2.imwrite(A+'mv.png',np.dstack([im,(np.maximum(m,s*(1-m))*255).astype(np.uint8)])); return 'lw',dict(w=w,h=h),'mv',dict(w=W2,h=H2)
def tarn():
    """tb1-tb3: Ärmelabzeichen ab 1942 (Unteroffizier, Unterfeldwebel, Feldwebel): grüne Balken auf Schwarz."""
    h=w=1500; y,x=np.mgrid[0:h,0:w].astype(np.float32); o=[]
    for n in(1,2,3):
        rng=np.random.default_rng(80+n); al,ht,_=cloth(h,w,rng,(.095,.099,.102)); hh=(70+n*150)/2; e=np.minimum(520-np.abs(x-750),hh-np.abs(y-750)); wv=.5+.5*np.sin(x*2*np.pi/6.)*np.sin(y*2*np.pi/6.)
        st=np.exp(-((e-13)/3.)**2)*(np.sin((x+y)*2*np.pi/22.)>-.3); al,ht=over(al,ht,sm(e),(.010+.010*wv+.03*st)[...,None]*np.float32([1,1,1.05]),.38+.03*wv-.04*st,18,.6)
        for i in range(n):
            yc=750+(i-(n-1)/2)*150; b=np.minimum(440-np.abs(x-750),42-np.abs(y-yc)); r=.5+.5*np.sin((x+(y-yc)*.35)*2*np.pi/8.); al,ht=over(al,ht,sm(b),(.55+.5*r)[...,None]*np.float32([.075,.27,.060]),.47+.05*r+.05*np.sqrt(np.clip(b/12,0,1)),6,.5)
        Z.save(f'tb{n}',al,ht); o+=[f'tb{n}',dict(w=w,h=h)]
    return tuple(o)
def nva(): return Z.garde('nv',(.105,.108,.104),1,(.075,.079,.080),(.66,.67,.66))   # steingrauer Grund
def bund(): return Z.garde('bk',(.018,.120,.040),1,(.115,.120,.124),(.62,.63,.62))   # Jägergrün, grauer Dienstanzug
def marine():
    """mk: Matrosenkragen der Kriegsmarine: blaues Tuch, drei weiße Streifen laufen um die Ecke."""
    h,w=1200,2400; y,x=np.mgrid[0:h,0:w].astype(np.float32); rng=np.random.default_rng(91); al,ht,_=cloth(h,w,rng,(.012,.017,.034)); c,_,q=cloth(h,w,rng,(.020,.075,.27))
    r=70; dx=1960-x; dy=930-y; e=np.where((dx<r)&(dy<r),r-np.hypot(r-dx,r-dy),np.minimum(dx,dy)); al,ht=over(al,ht,sm(e),c*(1-.4*np.exp(-(e/10)**2))[...,None],.42+.09*q+.05*np.sqrt(np.clip(e/16,0,1)),26,.7)
    st=np.exp(-((e-30)/3.5)**2)*(np.sin((x+y)*2*np.pi/20.)>-.3); al=al*(1-.45*st)[...,None]; ht=ht-.06*st
    for a in(110,200,290):
        d=np.abs(e-a); u=np.where(dx<dy,y,x); rb=.5+.5*np.sin((u+e*.4)*2*np.pi/9.); al,ht=over(al,ht,sm(25-d),(.62+.22*rb)[...,None]*np.float32([.97,1,1.02]),.55+.05*rb+.05*np.sqrt(np.clip((25-d)/8,0,1)),7,.5)
    Z.save('mk',al,ht,1.6); return 'mk',dict(w=w,h=h)
def runen():
    """rn: Kragenspiegel der Waffen-SS (Mannschaften): schwarzes Tuch, Runen in silbergrauer Stickerei, dokumentarisch."""
    h,w=1200,2400; y,x=np.mgrid[0:h,0:w].astype(np.float32); rng=np.random.default_rng(92); al,ht,_=cloth(h,w,rng,(.105,.112,.104)); c,_,q=cloth(h,w,rng,(.0075,.0078,.0085))
    p=np.zeros((h,w),np.uint8); cv2.fillPoly(p,[np.array([[560,170],[1930,170],[1830,1030],[460,1030]],np.int32)],1); e=cv2.GaussianBlur(cv2.distanceTransform(p,cv2.DIST_L2,5),(0,0),1.5); m=cv2.GaussianBlur(p.astype(np.float32),(0,0),2.)
    al,ht=over(al,ht,m,c,.40+.08*q+.05*np.clip(e/14,0,1),22,.65)
    R=[(.50,0),(.78,0),(.50,.42),(.92,.42),(.50,1.),(.22,1.),(.50,.58),(.10,.58)]; b=np.zeros((h*2,w*2),np.uint8)
    for x0 in(800,1215): cv2.fillPoly(b,[np.round(np.array([(x0+u*400,300+v*600) for u,v in R])*2).astype(np.int32)],1)
    f=cv2.resize(b.astype(np.float32),(w,h),interpolation=cv2.INTER_AREA); d=cv2.resize(cv2.GaussianBlur(cv2.distanceTransform(b,cv2.DIST_L2,5)/2,(0,0),2),(w,h)); r=.5+.5*np.sin((y+x*.55)*2*np.pi/9.+.6*np.sin(x/23.))
    al,ht=over(al,ht,cv2.GaussianBlur(f,(0,0),1.),(.42+.34*r)[...,None]*np.float32([1,1.01,1.0]),.56+.05*r+.10*np.sqrt(np.clip(d/18,0,1)),8,.6); Z.save('rn',al,ht,1.8); return 'rn',dict(w=w,h=h)
if __name__=='__main__':
    cv2.setNumThreads(1); M=json.load(open(A+'meta.json')); ks=sys.argv[4:] or ['ard','pal','pst','gap','bw','bra','krp','luft','tarn','nva','bund','marine','runen']
    with PE(4) as ex: r=[ex.submit(globals()[k]) if k in globals() else ex.submit(H.one,k) for k in ks]; r=[v.result() for v in r]
    for q in r: M.update(zip(q[::2],q[1::2]))
    json.dump(M,open(A+'meta.json','w')); print([q[0] for q in r])
