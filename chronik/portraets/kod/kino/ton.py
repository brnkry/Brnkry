"""Ton des Carius-Films in echter Zeit (Stimme): Stimme vorn, eigene Musik, leise natürliche Geräusche.
python3 ton.py stimme.(mp3|wav) ziel.wav      Geräusche und Musik werden einmal gebaut und zwischengespeichert ($KG/klang.npy), je Sprache wird nur neu gemischt."""
import sys,os,re,numpy as np,subprocess; from scipy import signal as sg; from scipy.ndimage import binary_closing; import zeit as zz
SR=48000; D=zz.ENDE; N=int(D*SR)+SR; rng=np.random.default_rng(11); BUS={k:np.zeros((2,N),'f4') for k in 'bh'}   # b = Klangbett, h = einzelne Schläge
KG=os.environ.get('KG','/dev/shm/an/ton'); os.makedirs(KG,exist_ok=True); ZT=lambda t:t
def bp(x,a,b,o=2): return sg.sosfilt(sg.butter(o,[a,b],'bandpass',fs=SR,output='sos'),x).astype('f4')
def lp(x,a,o=2): return sg.sosfilt(sg.butter(o,a,'lowpass',fs=SR,output='sos'),x).astype('f4')
def hp(x,a,o=2): return sg.sosfilt(sg.butter(o,a,'highpass',fs=SR,output='sos'),x).astype('f4')
def rau(s): return rng.normal(0,1,int(s*SR)).astype('f4')
def braun(s): x=np.cumsum(rau(s)); return norm(hp(x,18,1))
def norm(x,p=1.): return (x/(np.abs(x).max()+1e-9)*p).astype('f4')
def zeit(n): return np.arange(n)/SR
def db(v): return 10**(v/20)
def hall(x,rt=1.8,dunkel=2600,nass=.35,vor=.012):
    n=int(rt*1.2*SR); e=np.exp(-6.9*zeit(n)/rt); y=np.stack([sg.fftconvolve(x,norm(lp(rng.normal(0,1,n).astype('f4')*e,dunkel,1),1.))[:len(x)+n] for _ in range(2)]); y/=np.abs(y).max()+1e-9; v=int(vor*SR); o=np.zeros((2,len(x)+n+v),'f4'); o[:,:len(x)]+=x; o[:,v:v+y.shape[1]]+=y*nass*np.abs(x).max(); return o
def setze(x,t,g=0.,pan=0.,bus='h',echt=False):
    """x mono/stereo ab t Sekunden (Szenenzeit, ZT rechnet um), g in dB, pan -1..1"""
    L,R=BUS[bus]; t=t if echt else ZT(t); x=np.atleast_2d(np.asarray(x,'f4')); a,b=(x[0],x[0]) if len(x)==1 else x; i=int(t*SR); 
    if i<0: a,b=a[-i:],b[-i:]; i=0
    n=min(len(a),N-i); 
    if n<=0: return
    l,r=np.cos((pan+1)*np.pi/4)*1.414,np.sin((pan+1)*np.pi/4)*1.414; L[i:i+n]+=a[:n]*db(g)*l; R[i:i+n]+=b[:n]*db(g)*r
def huell(n,ein,aus_,kr=1.):
    e=np.ones(n,'f4'); a,b=int(ein*SR),int(aus_*SR); a=min(a,n); b=min(b,n)
    if a: e[:a]=np.linspace(0,1,a)**kr
    if b: e[-b:]*=np.linspace(1,0,b)**kr
    return e
def langsam(n,f=.4,saat=0):
    """ruhig schwankende Hülle 0..1"""
    r=np.random.default_rng(saat); k=max(4,int(n/SR*f)+4); x=np.interp(np.linspace(0,k-1,n),np.arange(k),r.random(k)); return x.astype('f4')
def wind(d,hell=700,saat=1):
    n=int(d*SR); a=bp(rau(d),90,hell); b=bp(rau(d),300,hell*2.2); m=langsam(n,.5,saat); return norm(a*(.55+.45*m)+b*.35*m*m)
def bum(f0=62,d=1.6,rausch=.5,dun=420):
    """tiefer Schlag"""
    n=int(d*SR); t=zeit(n); f=f0*(1+1.6*np.exp(-t*26)); k=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*4.2); r=lp(rau(d),dun)*np.exp(-t*7); return norm(k+norm(r)*rausch*np.minimum(1,t*900))
def schuss(gross=0.,weit=0.):
    """Knall: kurzer Riss, Mitten, Druckstoß, Hall. gross 0 Pistole .. 1 Kanone"""
    d=1.2+1.6*gross; n=int(d*SR); t=zeit(n); a=rau(d)*np.exp(-t*(420-300*gross)); m=bp(rau(d),350-200*gross,3200-1800*gross)*np.exp(-t*(46-34*gross)); u=np.sin(2*np.pi*np.cumsum((95-45*gross)*(1+1.8*np.exp(-t*40)))/SR)*np.exp(-t*(20-14.5*gross)); x=norm(norm(a)*.8+norm(m)*.9+u*(.7+.7*gross)); x=np.tanh(x*1.8)
    if weit: x=lp(x,2600-1900*weit)
    return hall(norm(x),rt=1.3+1.7*gross,dunkel=2400-900*weit,nass=.55+.3*weit)
def motor(d,f=24.,rau_=.5,last=.5,saat=3):
    """schwerer Motor: unregelmäßige Zündstöße durch Resonanzen, dazu Rollen"""
    n=int(d*SR); r=np.random.default_rng(saat); j=np.interp(np.arange(n),np.linspace(0,n,int(d*7)+2),r.normal(0,1,int(d*7)+2)); ph=np.cumsum(f*(1+.012*j))/SR; p=ph%1; z=np.exp(-p*9.)*(1+.25*np.interp(ph,np.arange(int(ph[-1])+3),r.normal(0,1,int(ph[-1])+3))); z=hp(z.astype('f4'),16); a=lp(z,190); b=bp(z,60,520); c=lp(rau(d),260)*(.6+.4*z/np.abs(z).max()); return norm(norm(a)+norm(b)*.45*last+norm(c)*rau_)
def zisch(d=.5,a=300,b=2600,spitze=.6,saat=1):
    """Luftzug: Bandpass wandert, Lautstärke schwillt"""
    n=int(d*SR); x=rau(d); t=np.linspace(0,1,n); K=24; o=np.zeros(n,'f4'); F=np.geomspace(a,b,K); s=np.interp(t,[0,spitze,1],[0,1,.35])*(K-1)
    for k in range(K): w=np.clip(1-np.abs(s-k)/1.5,0,1); o+=bp(x,F[k]*.8,min(F[k]*1.25,SR*.45),1)*w if w.max()>0 else 0
    e=np.interp(t,[0,spitze,1],[0,1,0])**1.7; return norm(o*e)
def knistern(d,dichte=26,saat=4):
    n=int(d*SR); r=np.random.default_rng(saat); x=np.zeros(n,'f4'); k=r.integers(0,n,int(d*dichte)); x[k]=r.normal(0,1,len(k))*r.random(len(k))**2; y=bp(x,900,5200,1); return norm(y+norm(lp(rau(d),240))*.10*np.abs(y).max())
def lang(x,n):
    """auf n Werte verlängern: Schleife mit weicher Überblendung"""
    f=min(int(.25*SR),len(x)//4); 
    while len(x)<n: k=np.linspace(0,1,f,dtype='f4'); x=np.concatenate([x[:-f],x[-f:]*np.sqrt(1-k)+x[f:2*f]*np.sqrt(k),x[2*f:]])
    return x[:n]
def zug(d,a,b,sp,t,g,pan=0.,saat=1):
    """Luftzug, dessen Höhepunkt genau auf t liegt"""
    setze(zisch(d,a,b,sp,saat),ZT(t)-sp*d,g,pan,echt=True)
def datei(p):
    b=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout; return np.frombuffer(b,'f4').reshape(-1,2).T.copy()
def lage(x,t0,t1,g,ein=.4,aus_=.5,pan=0.):
    t0,t1=ZT(t0),ZT(t1); x=lang(np.asarray(x,'f4'),int((t1-t0)*SR)); setze(x*huell(len(x),ein,aus_),t0,g,pan,'b',True)
def baue():
    global ZT
    # ---- Teil 1, echte Zeit: Offizier, Schuss, Turm, Treffer ----
    lage(wind(2.2,600,1),0,1.75,-23,.02,.12); lage(braun(2.2),0,1.7,-27,.02,.15); setze(schuss(0.),1.50,-3,-.2); zug(.5,160,1500,.35,1.66,-20); lage(motor(2.6,17,.4,.4),1.62,3.95,-22,.25,.5); lage(wind(2.6,700,31),1.62,3.95,-27,.2,.5)
    setze(bum(58,2.0,.8),3.42,-4); setze(hall(norm(lp(rau(.25),900)*np.exp(-zeit(int(.25*SR))*30)),1.6,1500,.8),3.42,-12); lage(braun(2.2),3.46,5.3,-30,.02,1.3)
    # ---- Zimmer, Name, Reißschwenk, Tor ----
    lage(lp(rau(4.4),300),4.6,8.55,-43,.8,.2); setze(bum(50,1.8,.2,260),7.06,-16); zug(.90,110,1500,.50,8.70,-17,.25); lage(wind(3.2,420,2),8.72,11.55,-28,.25,.15)
    # ---- Musterung, Einzug ----
    lage(lp(rau(3.2),300),11.50,14.45,-41,.1,.1); lage(lp(menge(3.2),700),11.50,14.5,-34,.2,.2); zug(.42,200,2000,.55,14.42,-22); lage(wind(4.2,800,3),14.42,18.42,-26,.2,.25); lage(menge(4.2),14.50,18.42,-30,.5,.25)
    # ---- ab hier Szenenzeit: Vater, Mündung, Lauf ----
    ZT=zz.U; zug(.62,120,900,.45,21.80,-22); lage(wind(4.4,500,4),21.7,25.66,-31,.4,.05); setze(bum(46,2.6,.55),25.68,-5); lage(wind(3.6,1500,5),25.68,29.1,-20,.06,.25); zug(.8,90,2600,.9,29.02,-14); lage(tunnel(1.5),29.05,30.35,-17,.12,.6)
    # ---- Mannschaft, 38(t), Treffer, Loch, Wrack ----
    lage(wind(3.,700,6),29.8,32.8,-29,.4,.3); lage(motor(2.6,23,.7,.8,5),32.70,34.69,-15,.2,.02); setze(schuss(1.),34.69,-1.5); lage(braun(2.6),34.75,36.9,-21,.02,1.2); zug(.6,120,700,.7,36.45,-22); lage(wind(4.,650,7),36.45,40.35,-23,.5,.4)
    # ---- Wald, im Tiger ----
    lage(wind(3.4,1200,8),40.2,43.45,-28,.3,.3); lage(motor(3.3,20,.6,.5,6),40.3,43.4,-25,.8,.2); lage(motor(3.2,15,.5,.35,7),43.25,46.3,-18,.25,.25)
    # ---- Fernglas, Panzer ----
    lage(wind(5.2,800,9),46.2,51.3,-26,.3,.3); zug(.35,260,1400,.5,48.35,-24); lage(motor(2.2,20,.8,.7,8),51.1,53.15,-17,.35,.3); lage(knistern(2.2),52.85,55.1,-24,.3,.25); lage(motor(2.2,17,.7,.7,9),53.0,55.1,-18,.3,.3); lage(motor(1.6,19,.8,.8,10),55.0,56.4,-15,.2,.1)
    lage(motor(1.3,25,1.,1.,11),56.30,57.42,-12,.03,.1); setze(schuss(1.),57.62,-1.); setze(schuss(1.,1.),58.46,-15,.4); setze(schuss(1.,1.),59.0,-19,-.5); lage(knistern(1.6,20,6),58.45,60.0,-28,.1,.5); lage(wind(8.,520,10),59.7,66.85,-26,.5,.4); lage(braun(6.2),60.6,66.7,-31,.6,.6); setze(bum(52,1.8,.3,300),61.68,-14); setze(bum(46,2.,.25,260),65.72,-13)
    # ---- die Neuen, Carius, Krad ----
    lage(wind(5.8,900,12),66.7,72.33,-28,.4,.03); lage(motor(5.6,15.5,.7,.5,12),66.75,72.33,-21,1.0,.03); zug(.9,80,1500,.93,72.30,-14); lage(tunnel(.9),71.55,72.34,-18,.3,.02)
    lage(lp(rau(3.6),240),72.4,75.5,-41,.5,.1); setze(bum(40,2.6,.2,200),74.67,-13); lage(krad_(3.9),75.50,79.20,-14,.04,.45); lage(wind(3.9,1100,13),75.50,79.25,-20,.05,.5); zug(.60,1400,160,.35,78.95,-16,-.3); lage(wind(4.6,340,23),78.9,83.4,-31,.5,.6)
    for x,g in [(79.30,-12),(79.56,-16),(80.12,-11),(80.37,-15)]: setze(bum(42,.55,.10,150),x,g)
    # ---- sechs Treffer, die Tiger kommen ----
    for n,x in enumerate([80.70,80.93,81.17,81.40,81.66,81.92]): setze(schuss(.12),x,-6-.4*n,[-.4,.3,-.2,.4,-.3,.2][n]); setze(bum(64,.7,.5,500),x,-13)
    for n,x in enumerate([80.76,80.99,81.23,81.46,81.72]): setze(vorbei(),x,-19,[.6,-.6,.5,-.4,.6][n])
    setze(bum(52,1.1,.8,600),82.95,-6); lage(knistern(.9,60,9),82.93,83.8,-20,.01,.6)
    lage(braun(2.4),81.9,84.0,-27,.3,.8); d=ZT(86.75)-ZT(83.1); x=motor(d,16,1.,.8,14); n=len(x); e=np.linspace(.02,1,n)**1.7; m=np.linspace(0,1,n); x=lp(x,130)*(1-m)+x*m; setze(x*e*huell(n,.2,.12),83.1,-9,0,'b'); setze(norm(lp(rau(d),70))[:n]*e*huell(n,.2,.12),83.1,-12,0,'b')
    # ---- zwei laufen, der Offizier: drei Schüsse, zwei gehen vorbei; dann derselbe Moment gedehnt ----
    lage(wind(3.2,1300,15),86.65,89.7,-23,.1,.4); schritte(ZT(86.75),ZT(89.5)); zug(.7,140,900,.5,89.50,-22); lage(wind(7.4,420,16),89.4,96.4,-25,.5,.05); setze(klack(1),92.36,-18)
    for n,x in enumerate(S3): setze(schuss(0.),x,-4.5,-.2)
    for x,p in zip(S3,(.7,-.7)): setze(vorbei(),x+.05,-15,p)
    lage(braun(2.6),94.2,96.35,-31,.4,.3); setze(schuss(.35),T3,-2); setze(bum(44,2.2,.4,300),T3+.02,-7); lage(lp(wind(3.2,1700,17),700),96.9,99.45,-24,.9,.4)
    for x,g in [(97.62,-10),(97.88,-14),(98.60,-10),(98.88,-14),(99.62,-12),(99.88,-16)]: setze(bum(41,.6,.10,150),x,g)
    # ---- seine Männer, 150, 100 ----
    lage(motor(2.4,17,.6,.5,18),99.35,101.5,-21,.6,.4); lage(lp(menge(2.2),650),99.45,101.5,-27,.6,.4); lage(lp(rau(2.2),400),101.2,103.2,-37,.3,.3); lage(wind(8.3,900,19),103.05,111.3,-26,.4,.8); setze(bum(50,2.2,.3,300),103.45,-12); setze(bum(44,1.8,.2,240),108.61,-16)
    # ---- Apotheke, letzter Blick: die Wanduhr bleibt am Ende stehen ----
    lage(lp(rau(15.8),260),111.1,126.6,-44,1.0,.6); uhr(ZT(112.2),104.6)
S3=[93.17,93.62,94.08]; T3=96.40   # wie in f4.py
def klack(art=0):
    n=int(.12*SR); t=zeit(n); x=bp(rau(.12),900,4200)*np.exp(-t*90)+np.sin(2*np.pi*(1450 if art else 620)*t)*np.exp(-t*110)*.25
    if art: k=int(.055*SR); y=np.zeros(n,'f4'); y[k:]=x[:n-k]*.8; x=x+y
    return hall(norm(x),.5,2600,.25)
def menge(d):
    """ferne Menschenmenge: viele schwankende Formantbänder, nicht verständlich"""
    n=int(d*SR); o=np.zeros(n,'f4')
    for k in range(16): f=rng.uniform(220,1100); o+=bp(rau(d),f*.86,f*1.16,1)*langsam(n,rng.uniform(3,6),100+k)**2.2
    return norm(lp(o,1500))
def tunnel(d):
    n=int(d*SR); t=np.linspace(0,1,n); x=rau(d); return norm(bp(x,70,420)*(1-t*.5)+bp(x,300,1800)*t**2*.7)
def krad_(d):
    n=int(d*SR); f=np.interp(np.linspace(0,1,n),[0,.35,.8,1],[27,33,34,25]); r=np.random.default_rng(21); ph=np.cumsum(f*(1+.01*np.interp(np.arange(n),np.linspace(0,n,40),r.normal(0,1,40))))/SR; p=ph%1; z=np.exp(-p*13)*(1+.3*np.interp(ph,np.arange(int(ph[-1])+3),r.normal(0,1,int(ph[-1])+3))); z=hp(z.astype('f4'),25); return norm(norm(bp(z,45,210))+norm(bp(z,210,900))*.42+norm(bp(rau(d),500,2400))*.05*(1+z))
def schritte(a,b):
    t=a; k=0
    while t<b: n=int(.16*SR); x=bp(rau(.16),160,1500)*np.exp(-zeit(n)*34); setze(norm(x),t,-25-(k%2)*2,.25 if k%2 else -.25,echt=True); t+=.185+.02*rng.random(); k+=1
def vorbei():
    d=.34; n=int(d*SR); t=np.linspace(0,1,n); f=np.interp(t,[0,.45,.55,1],[2600,2300,1250,1000]); x=np.sin(2*np.pi*np.cumsum(f*(1+.05*lp(rau(d),400)*3))/SR)*.10+bp(rau(d),900,4200)*.9; return norm(x*np.exp(-((t-.48)/.13)**2))
def uhr(a,b):
    t=a; k=0
    while t<b:
        n=int(.05*SR); z=zeit(n); x=bp(rau(.05),1100 if k%2 else 1500,5200)*np.exp(-z*190)+np.sin(2*np.pi*(510 if k%2 else 600)*z)*np.exp(-z*150)*.4; setze(hall(norm(x),.6,2200,.22),t,-33,.15,echt=True); t+=.5; k+=1
MUSIK=os.path.dirname(os.path.abspath(__file__))+'/../../../stahlhelm/musik/stahlhelm_musik.mp3'
def ff(x,af,out=True): p=subprocess.run(['ffmpeg','-hide_banner','-nostats','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af',af,'-f',*(('f32le','-') if out else ('null','-'))],input=np.ascontiguousarray(x.T).astype('f4').tobytes(),capture_output=True); return np.frombuffer(p.stdout,'f4').reshape(-1,2).T.copy() if out else p.stderr.decode()
def lufs(x): return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',ff(x,'ebur128',False))[-1])
def musik():
    """eigenes Stück ab 40,05 s, geglättet; nach dem Treffer gedämpft, am Hinterhalt und nach dem dritten Schuss fast weg"""
    m=datei(MUSIK)[:,int(40.05*SR):]; m=ff(m[:,:N],'acompressor=threshold=-24dB:ratio=2.2:attack=30:release=600:makeup=2,equalizer=f=3000:t=q:w=0.9:g=-3,highpass=f=34'); M=np.zeros((2,N),'f4'); n=min(N,m.shape[1]); M[:,:n]=m[:,:n]; M*=db(-15-lufs(M)); U=zz.U; T=np.arange(N)/SR
    g=np.interp(T,[0,3.38,3.44,4.2,5.4,U(78.8),U(79.3),U(80.6),U(83.4),U(84.6),U(96.30),U(96.42),U(98.8),U(99.7),104.6,106.75,108],[1,1,.22,.35,1,1,.16,.14,.45,.9,.9,.06,.22,1,1,0,0]).astype('f4'); d=np.interp(T,[3.40,3.46,4.3,5.4,U(78.8),U(79.4),U(80.7),U(83.8),U(96.35),U(96.45),U(99.0),U(99.9)],[0,1,1,0,0,1,1,0,0,1,1,0]).astype('f4'); return (M*(1-d)+np.stack([lp(x,420) for x in M])*d)*g
if __name__=='__main__':
    q,ziel=sys.argv[1:3]; c=KG+'/klang.npy'
    if not os.path.exists(c) or os.path.getmtime(c)<max(os.path.getmtime(f) for f in (__file__,zz.__file__)): baue(); np.save(c,np.stack([BUS['b'],BUS['h'],musik()]))
    B,H_,M=np.load(c)
    v=np.zeros((2,N),'f4'); x=datei(q); x=np.stack([sg.sosfiltfilt(sg.butter(2,75,'high',fs=SR,output='sos'),y) for y in x]).astype('f4'); n=min(N,x.shape[1]); v[:,:n]=x[:,:n]; v=ff(v,'acompressor=threshold=-20dB:ratio=2:attack=6:release=140:knee=6')[:,:N]; v*=db(-15-lufs(v))
    k=480; e=np.sqrt(np.convolve((v[0]**2),np.ones(k)/k,'same')[::k]); akt=binary_closing(np.pad(e>db(-42),200),np.ones(60))[200:-200]; y=np.zeros(len(akt)); s=0.
    for i in range(len(y)): zi=float(akt[min(len(y)-1,i+14)]); s+=(zi-s)*(.13 if zi>s else .022); y[i]=s      # weich: 14 Blöcke Vorlauf, langsam zurück
    du=np.interp(np.arange(N),np.arange(len(y))*k,y).astype('f4'); mu=M*db(-8-9*du); be=B*db(-4-8*du); hi=H_*db(-5-4*du); o=(v+mu+be+hi)[:,:int(D*SR)]
    sp=np.interp(np.arange(N),np.arange(len(akt))*k,akt.astype('f4'))>.5; print('Stimme %.1f | Musik darunter %.1f | Geräusche darunter %.1f | Lücken: Musik %.1f Geräusche %.1f LUFS'%(lufs(v[:,sp]),lufs(mu[:,sp]),lufs((be+hi)[:,sp]),lufs(mu[:,~sp]),lufs((be+hi)[:,~sp])))
    for _ in range(2): o=o*db(-14-lufs(o)); o=ff(o,f'aresample=192000,alimiter=limit={db(-1.7):.4f}:attack=4:release=60:level=0:latency=1,aresample={SR}')[:,:int(D*SR)]
    subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s16le',ziel],input=np.ascontiguousarray(o.T).tobytes()); r_=ff(o,'ebur128=peak=true',False); print('gesamt',re.findall(r'I:\s+(-?[\d.]+)',r_)[-1],'LUFS, Spitze',re.findall(r'Peak:\s+(-?[\d.]+)',r_)[-1],'dBTP,',round(o.shape[1]/SR,2),'s',ziel)
