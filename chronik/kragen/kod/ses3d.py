# python3 ses3d.py VCUT.wav MUSIK_DIR OUT.wav zaman3d.json : anlatım + müzik + efektler (kredisiz, sentez)
import sys,subprocess,numpy as np
from scipy.signal import butter,sosfilt,resample_poly
INS=__import__('json').load(open(sys.argv[4])); ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
mp=lambda x:x+sum(a*ss(p-w,p+w,x) for p,a,w in INS)   # sahne zamanı -> yeni zaman
SR=48000; END=83.0+sum(i[1] for i in INS); CUT=28.98; D=3.6; n=int(END*SR); rng=np.random.default_rng(7)
def rd(f,ss=0,af='anull'): 
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-i',f,'-af',af,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32); return a.reshape(-1,2).astype(np.float64)
V=rd(sys.argv[1],0,'highpass=f=70,loudnorm=I=-16:TP=-2:LRA=9,aresample=48000'); vo=np.zeros((n,2)); q0=0.; sh=0.
for p,a,w in INS+[[None,0,0]]:   # sesi sessiz noktalardan böl, araya nefes koy
    e=len(V)/SR if p is None else (CUT if p==29.0 else p-(D if p>29 else 0)); x=V[int(q0*SR):int(e*SR)].copy(); f=min(240,len(x)//2); x[:f]*=np.linspace(0,1,f)[:,None]; x[-f:]*=np.linspace(1,0,f)[:,None]
    i=int((q0+sh)*SR); x=x[:max(0,n-i)]; vo[i:i+len(x)]+=x; q0=e; sh+=a+(D if p==29.0 else 0)
M=sys.argv[2].rstrip('/')+'/'; A=rd(M+'devam_musik_A_2026-12-14.mp3',19,'loudnorm=I=-22,aresample=48000'); B=rd(M+'devam_musik_B_2026-12-14.mp3',26,'loudnorm=I=-22,aresample=48000')
t=np.arange(n)/SR; I=lambda ks:np.interp(t,[k[0] for k in ks],[k[1] for k in ks]); db=lambda x:10**(x/20)
T0=float(mp(29.05)); mpl=lambda ks:[(float(mp(k)),v) for k,v in ks]
mb=B[:n]*db(I(mpl([(0,-4),(.6,-6),(2,-9),(24,-8),(27.5,-6),(29.0,-1),(29.6,-60)])))[:len(B[:n]),None]
ma=np.zeros((n,2)); k=int(T0*SR); q=A[:n-k]; ma[k:k+len(q)]=q; ma*=db(I(mpl([(29.0,-60),(29.1,4),(32.0,3),(33.1,-8),(69,-8),(75.8,-6),(81.45,0),(81.5,0)])))[:,None]
mu=mb+ma; sos=butter(2,[1800,4200],'band',fs=SR,output='sos'); mu-=.35*sosfilt(sos,mu,axis=0)*(np.abs(t-mp(30.9))>2)[:,None]
mu*=np.where(t<mp(81.5),1,np.exp(-(t-mp(81.5))*2.2))[:,None]
fx=np.zeros((n,2))
def put(a,t0,g,pan=0.):
    i=int(float(mp(t0))*SR); a=a[:max(0,n-i)]; fx[i:i+len(a),0]+=a*g*(1-max(0,pan)); fx[i:i+len(a),1]+=a*g*(1+min(0,pan))
def bp(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def noise(s): return rng.standard_normal(int(s*SR))
def whoosh(s,a=250,b=1800): x=noise(s); u=np.linspace(0,1,len(x)); y=bp(x,a,b)*(1-u)+bp(x,a*2,b*2.4)*u; return y*np.sin(np.pi*u**.8)**2*1.4
def boom(f=46,s=2.6): u=np.arange(int(s*SR))/SR; return np.sin(2*np.pi*(f*u+14*(1-np.exp(-u*16))/16*2))*np.exp(-u*2.0)*(1-np.exp(-u*400))+bp(noise(s),40,220)*np.exp(-u*9)*.9
def thud(): u=np.arange(int(.5*SR))/SR; return np.sin(2*np.pi*78*u)*np.exp(-u*17)+bp(noise(.5),120,900)*np.exp(-u*32)*1.3
def paper(s=.42): u=np.linspace(0,1,int(s*SR)); x=noise(s); e=np.interp(u,[0,.12,.35,.6,.82,1],[0,.7,.35,.55,1,0]); cr=np.abs(np.interp(np.arange(len(x)),np.arange(0,len(x),60),rng.random(len(np.arange(0,len(x),60)))))**3*2.4; return bp(x,900,7500)*e*(.4+cr)
def marker(s): u=np.linspace(0,1,int(s*SR)); x=bp(noise(s),1700,5200)+.7*bp(noise(s),500,1100); w=np.interp(np.arange(len(x)),np.arange(0,len(x),900),.6+.5*rng.random(len(np.arange(0,len(x),900)))); return x*w*np.minimum(1,np.minimum(u/.05,(1-u)/.08))
def tick(f=2600): u=np.arange(int(.05*SR))/SR; return np.sin(2*np.pi*f*u)*np.exp(-u*190)+bp(noise(.05),2000,8000)*np.exp(-u*260)*.8
def shim(s=1.8): u=np.arange(int(s*SR))/SR; return sum(np.sin(2*np.pi*f*u+i)*np.exp(-u*(2.2+i)) for i,f in enumerate((293.7,440,587.3)))/3*(1-np.exp(-u*14))
def page(s=1.0):   # yumuşak kâğıt hışırtısı: tek nefes, tiz yok, çıtırtı yok
    u=np.linspace(0,1,int(s*SR)); x=noise(s); return (bp(x,260,1100)+.35*bp(x,1100,2600))*np.sin(np.pi*u**.75)**3
def soft(): u=np.arange(int(.6*SR))/SR; return (np.sin(2*np.pi*62*u)*np.exp(-u*11)+bp(noise(.6),70,320)*np.exp(-u*16)*.8)*(1-np.exp(-u*220))
# fosfor, kalem ve sayaç sesi yok (Boran). Kalanlar müziğin altında, belli belirsiz.
for x in(2.85,5.08,6.42,27.28,27.9,28.38): put(shim(),x,.012)
for x,s_ in((16.45,1.0),(17.29,1.0),(48.62,1.1),(49.35,1.1),(51.8,.9),(53.42,1.3)): put(page(s_),x,.030)
for x,g in((20.1,.05),(43.5,.035),(44.25,.035),(54.7,.035),(70.95,.04)): put(soft(),x,g)
put(whoosh(1.4,120,600),19.4,.02); put(boom(41,4.2),29.05,.20); put(boom(38,3.),81.48,.16)
wet=np.zeros_like(fx)   # küçük oda
for dl,g in((.031,.28),(.047,.22),(.071,.16),(.113,.11),(.167,.07)): j=int(dl*SR); wet[j:]+=fx[:-j,::-1]*g
fx=fx+wet
env=np.sqrt(np.convolve((vo[::48]**2).mean(1),np.ones(120)/120,'same')); duck=1-.30*np.clip(np.interp(np.arange(n),np.arange(len(env))*48,env)/.06,0,1)
mix=vo+mu*duck[:,None]*db(1.5)+fx
mix[-int(.3*SR):]*=np.linspace(1,0,int(.3*SR))[:,None]
def out(g,f):
    p=subprocess.Popen(['ffmpeg','-hide_banner','-nostats','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af',f'volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=80:level=0:latency=1,ebur128=peak=true','-c:a','pcm_s16le',f],stdin=subprocess.PIPE,stderr=subprocess.PIPE)
    e=p.communicate(mix.astype(np.float32).tobytes())[1].decode(); return float(e[e.rindex('I:'):].split()[1])
g=0.
for _ in range(3): g+=-14-out(g,sys.argv[3])
print('LUFS',out(g,sys.argv[3]))
for nm,x in(('ses',vo),('müzik',mu*duck[:,None]*db(1.5)),('efekt',fx)): print(nm,[round(20*np.log10(np.sqrt((x[int(a*SR):int((a+4)*SR)]**2).mean())+1e-6),1) for a in(0,8,20,29,40,60,76)])
