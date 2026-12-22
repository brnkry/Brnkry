# python3 ses3d.py JON_V5.mp3,VCUT_V4.wav MUSIK_B.mp3 OUT.wav zaman3d.json : anlatım + tek kesintisiz müzik + çok hafif efekt
# Nefesler yalnızca cümle sonundaki sessizliğe eklenir; cümle içine dokunulmaz.
import sys,json,subprocess,numpy as np
from scipy.signal import butter,sosfilt
INS=json.load(open(sys.argv[4])); ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
mp=lambda x:x+sum(a*ss(p-w,p+w,x) for p,a,w in INS)
SR=48000; END=105.3+sum(i[1] for i in INS); n=int(round(END*SR)); rng=np.random.default_rng(7); db=lambda x:10**(x/20)
def rd(f,af='anull'):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-af',af,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32); return a.reshape(-1,2).astype(np.float64)
NV,OV=[rd(f,'highpass=f=65') for f in sys.argv[1].split(',')]; lu=lambda f:float(subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr.split('I:')[-1].split()[0])
NV*=db(-16-lu(sys.argv[1].split(',')[0])); OV*=db(-16-lu(sys.argv[1].split(',')[1]))
# (kaynak, başlangıç, bitiş, sahne zamanı): hepsi cümle sonundaki sessizlikte
SEG=[(NV,0,20.91,0),(NV,20.91,25.22,23.01),(OV,15.30,25.47,27.52),(NV,25.22,30.07,37.99),(NV,30.07,33.09,43.94),(OV,29.35,62.27,50.06),(OV,62.27,72.40,84.98),(NV,67.29,75.52,95.36)]
vo=np.zeros((n,2))
for src,a,b,s0 in SEG:
    q0=a
    for p,w in [(p-s0+a,g) for p,g,_ in INS if s0<p<s0+b-a]+[(b,0)]:
        x=src[int(q0*SR):int(p*SR)].copy(); m=np.abs(src[int((p-.04)*SR):int((p+.04)*SR)]).max() if p<len(src)/SR-.05 else 0; print(f'{p:6.2f} kesim {20*np.log10(m+1e-6):.0f} dB'); f=240; x[:f]*=np.linspace(0,1,f)[:,None]; x[-f:]*=np.linspace(1,0,f)[:,None]
        i=int((q0-a+s0+sum(g for pp,g,_ in INS if pp<=q0-a+s0+.001))*SR); vo[i:i+len(x)]+=x; q0=p
t=np.arange(n)/SR; I=lambda ks:np.interp(t,[float(mp(k[0])) for k in ks],[k[1] for k in ks])
mu=rd(sys.argv[2])[int(28.3*SR):][:n]*db(1.0); sos=butter(2,[1500,4000],'band',fs=SR,output='sos'); mu-=.3*sosfilt(sos,mu,axis=0)
mu*=db(I([(0,-2),(2,-4),(7.6,-4),(8.2,0),(10.2,0),(11,-4),(20.9,-4),(21.4,0),(22.6,0),(23.2,-5),(42.8,-5),(46.9,-4),(47.4,2),(49.4,2),(50.4,-5),(82.6,-5),(83.2,-2),(84.6,-2),(85.2,-5),(97.6,-5),(98.2,-2),(100,-3),(102,-5),(105.3,-2)]))[:,None]; mu*=(1-ss(END-2.6,END-.05,t))[:,None]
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
def tock(k=1.):   # telefon alarm tekerleği: kısa, kuru, tok tıkırtı
    u=np.arange(int(.03*SR))/SR; return (np.sin(2*np.pi*1750*k*u)*np.exp(-u*420)+.8*np.sin(2*np.pi*820*k*u)*np.exp(-u*300)+.5*bp(noise(.03),2500,6500)*np.exp(-u*900))*(1-np.exp(-u*9000))
io=lambda x:np.where(x<.5,4*x**3,1-(-2*x+2)**3/2)
def rad(sahne,eski,a0,sure,y0,fark):   # her 3 yılda bir tık; hız yıl sayacıyla birebir
    g=np.linspace(0,1,4000); Y=y0-fark*io(g); last=y0; tl=-9; c=0
    for x,y in zip(g,Y):
        s_=np.interp(a0+x*sure,eski,sahne); T=float(mp(s_))
        if a0+x*sure<=eski[-1] and last-y>=3 and T-tl>.036: i=int(T*SR); a=tock(1+.03*((c%3)-1)); fx[i:i+len(a)]+=(a*(.075+.02*(c%2)))[:len(fx)-i,None]; last=y; tl=T; c+=1
    print('tik',c,'son yil',round(last))
rad((8.0,10.82),(7.92,10.78),8.2,3.1,1943,108); rad((98.0,100.2),(78.85,81.4),78.95,2.25,1943,129)
put(boom(41,3.4),46.98,.11)
for x,s_ in((28.67,1.0),(29.51,1.0),(65.73,1.1),(66.46,1.1),(68.91,.9),(70.53,1.3)): put(page(s_),x,.030)
for x,g in((32.32,.05),(60.61,.035),(61.36,.035),(71.81,.035),(90.06,.04)): put(soft(),x,g)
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
for nm,x in(('ses',vo),('müzik',mu*duck[:,None]*db(1.5)),('efekt',fx)): print(nm,[round(20*np.log10(np.sqrt((x[int(a*SR):int((a+4)*SR)]**2).mean())+1e-6),1) for a in(0,8.2,20.8,30,49,75,97)])
