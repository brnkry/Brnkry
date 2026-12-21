# python3 ses3d.py VCUT.wav MUSIK_DIR OUT.wav : anlatım + müzik + efektler (kredisiz, sentez)
import sys,subprocess,numpy as np
from scipy.signal import butter,sosfilt,resample_poly
SR=48000; END=83.0; CUT=28.98; D=3.6; n=int(END*SR); rng=np.random.default_rng(7)
def rd(f,ss=0,af='anull'): 
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-i',f,'-af',af,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32); return a.reshape(-1,2).astype(np.float64)
V=rd(sys.argv[1],0,'highpass=f=70,loudnorm=I=-16:TP=-2:LRA=9,aresample=48000'); c=int(CUT*SR); d=int(D*SR); vo=np.zeros((n,2)); vo[:c]=V[:c]; r=V[c:]; m=min(len(r),n-c-d); vo[c+d:c+d+m]=r[:m]
M=sys.argv[2].rstrip('/')+'/'; A=rd(M+'devam_musik_A_2026-12-14.mp3',19,'loudnorm=I=-22,aresample=48000'); B=rd(M+'devam_musik_B_2026-12-14.mp3',26,'loudnorm=I=-22,aresample=48000')
t=np.arange(n)/SR; I=lambda ks:np.interp(t,[k[0] for k in ks],[k[1] for k in ks]); db=lambda x:10**(x/20)
T0=29.05
mb=B[:n]*db(I([(0,-4),(.6,-6),(2,-9),(24,-8),(27.5,-6),(29.0,-1),(29.6,-60)]))[:len(B[:n]),None]
ma=np.zeros((n,2)); k=int(T0*SR); q=A[:n-k]; ma[k:k+len(q)]=q; ma*=db(I([(29.0,-60),(29.1,4),(32.0,3),(33.1,-8),(69,-8),(75.8,-6),(81.45,0),(81.5,0)]))[:,None]
mu=mb+ma; sos=butter(2,[1800,4200],'band',fs=SR,output='sos'); mu-=.35*sosfilt(sos,mu,axis=0)*(np.abs(t-30.9)>2)[:,None]
mu*=np.where(t<81.5,1,np.exp(-(t-81.5)*7))[:,None]
fx=np.zeros((n,2))
def put(a,t0,g,pan=0.):
    i=int(t0*SR); a=a[:max(0,n-i)]; fx[i:i+len(a),0]+=a*g*(1-max(0,pan)); fx[i:i+len(a),1]+=a*g*(1+min(0,pan))
def bp(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def noise(s): return rng.standard_normal(int(s*SR))
def whoosh(s,a=250,b=1800): x=noise(s); u=np.linspace(0,1,len(x)); y=bp(x,a,b)*(1-u)+bp(x,a*2,b*2.4)*u; return y*np.sin(np.pi*u**.8)**2*1.4
def boom(f=46,s=2.6): u=np.arange(int(s*SR))/SR; return np.sin(2*np.pi*(f*u+14*(1-np.exp(-u*16))/16*2))*np.exp(-u*2.0)*(1-np.exp(-u*400))+bp(noise(s),40,220)*np.exp(-u*9)*.9
def thud(): u=np.arange(int(.5*SR))/SR; return np.sin(2*np.pi*78*u)*np.exp(-u*17)+bp(noise(.5),120,900)*np.exp(-u*32)*1.3
def paper(s=.42): u=np.linspace(0,1,int(s*SR)); x=noise(s); e=np.interp(u,[0,.12,.35,.6,.82,1],[0,.7,.35,.55,1,0]); cr=np.abs(np.interp(np.arange(len(x)),np.arange(0,len(x),60),rng.random(len(np.arange(0,len(x),60)))))**3*2.4; return bp(x,900,7500)*e*(.4+cr)
def marker(s): u=np.linspace(0,1,int(s*SR)); x=bp(noise(s),1700,5200)+.7*bp(noise(s),500,1100); w=np.interp(np.arange(len(x)),np.arange(0,len(x),900),.6+.5*rng.random(len(np.arange(0,len(x),900)))); return x*w*np.minimum(1,np.minimum(u/.05,(1-u)/.08))
def tick(f=2600): u=np.arange(int(.05*SR))/SR; return np.sin(2*np.pi*f*u)*np.exp(-u*190)+bp(noise(.05),2000,8000)*np.exp(-u*260)*.8
def shim(s=1.3): u=np.arange(int(s*SR))/SR; return sum(np.sin(2*np.pi*f*u+i)*np.exp(-u*(3+i)) for i,f in enumerate((587.3,880,1174.7,1760)))/4*(1-np.exp(-u*60))
for x,p in((2.0,.2),(4.62,.3),(6.08,-.3),(10.62,0),(25.25,-.2),(37.0,0),(47.1,.3),(65.1,-.2),(70.45,.2),(74.4,0)): put(whoosh(.62),x,.10,p)
for x in(2.85,5.08,6.42,27.28,27.9,28.38): put(shim(),x,.050); put(boom(52,1.2),x,.16)
put(boom(41,4.2),29.05,.62); put(whoosh(1.5,120,900)[::-1],27.6,.10); put(boom(60,1.4),33.0,.15); put(boom(38,3.),81.48,.55)
for i in range(5): put(paper(.40),16.62+i*.23,.20,-.2+.1*i)
for x,s in((48.65,.8),(49.4,.8),(51.93,.55),(53.5,1.1),(61.0,.5)): put(paper(s),x,.20)
for x,g in((20.15,.34),(43.45,.24),(44.2,.24),(54.72,.24),(70.95,.26),(71.0,.26),(75.3,.22)): put(thud(),x,g)
put(whoosh(.9,150,900),19.55,.16); put(whoosh(.6,150,900),42.95,.10,-.4); put(whoosh(.6,150,900),43.7,.10,.4)
for x,s in((18.55,.6),(21.5,.75),(34.15,.7),(35.05,1.5),(37.45,1.25),(38.85,.55),(41.6,.9),(46.1,.95),(47.45,.9),(51.2,.6),(52.35,.55),(55,.6),(55.75,1.15),(57.65,2.3),(61.3,.95),(62.3,.65),(63.25,1.3),(68.3,.45),(75.95,1.),(77.35,.85)): put(marker(s),x,.050)
for i in range(4): put(marker(.3),68.85+i*.2,.05)
put(marker(.55),65.42,.07); 
for i in range(11): put(marker(.075),66.02+i*.103,.07)
io=lambda x:np.where(x<.5,4*x**3,1-(-2*x+2)**3/2)
for a,dur,span in((8.2,3.1,108),(78.95,2.25,129)):
    u=np.linspace(0,1,6000); yr=span*io(u); last=0
    for uu,y in zip(u,yr):
        if y-last>=4: last=y; x=a+uu*dur; (x<10.75 or x>70) and put(tick(2300+rng.integers(-150,150)),x,.045)
for i,x in enumerate((11.95,12.55,13.15)): put(tick(1500),x,.10); put(whoosh(.3,400,2500),x+.1,.05)
wet=np.zeros_like(fx)   # küçük oda
for dl,g in((.031,.28),(.047,.22),(.071,.16),(.113,.11),(.167,.07)): j=int(dl*SR); wet[j:]+=fx[:-j,::-1]*g
fx=fx+wet
env=np.sqrt(np.convolve((vo[::48]**2).mean(1),np.ones(120)/120,'same')); duck=1-.30*np.clip(np.interp(np.arange(n),np.arange(len(env))*48,env)/.06,0,1)
mix=vo+mu*duck[:,None]*db(1.5)+fx
mix[int(82.9*SR):]*=np.linspace(1,0,n-int(82.9*SR))[:,None]
def out(g,f):
    p=subprocess.Popen(['ffmpeg','-hide_banner','-nostats','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af',f'volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=80:level=0:latency=1,ebur128=peak=true','-c:a','pcm_s16le',f],stdin=subprocess.PIPE,stderr=subprocess.PIPE)
    e=p.communicate(mix.astype(np.float32).tobytes())[1].decode(); return float(e[e.rindex('I:'):].split()[1])
g=0.
for _ in range(3): g+=-14-out(g,sys.argv[3])
print('LUFS',out(g,sys.argv[3]))
for nm,x in(('ses',vo),('müzik',mu*duck[:,None]*db(1.5)),('efekt',fx)): print(nm,[round(20*np.log10(np.sqrt((x[int(a*SR):int((a+4)*SR)]**2).mean())+1e-6),1) for a in(0,8,20,29,40,60,76)])
