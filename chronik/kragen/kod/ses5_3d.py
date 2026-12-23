# python3 ses5_3d.py jon_teil5.mp3 - MUSIK_B.mp3 OUT.wav tik5.json ofs5.json MUSIK_A.mp3 : Kısım 5 sesi
import sys,json,subprocess,numpy as np
from scipy.signal import butter,sosfilt
SR=48000; END=76.8; n=int(END*SR); rng=np.random.default_rng(7); db=lambda x:10**(x/20); ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def rd(f,af='anull'):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-af',af,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32); return a.reshape(-1,2).astype(np.float64)
lu=lambda f:float(subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr.split('I:')[-1].split()[0])
A=rd(sys.argv[1],'highpass=f=65')*db(-16-lu(sys.argv[1])); OF=json.load(open(sys.argv[6])); C=[o[0] for o in OF]+[69.3]; OS=lambda a:a+[o[1] for o in OF if a>=o[0]-.001][-1]
vo=np.zeros((n,2))
for a,b,(_,d) in zip(C,C[1:],OF):
    x=A[int(a*SR):int(b*SR)].copy(); f=240; print(f'{a+d:6.2f}-{b+d:6.2f} kesim dB',[round(20*np.log10(np.abs(A[max(0,int((q-.03)*SR)):int((q+.03)*SR)]).max()+1e-6)) for q in(a,b-.04)])
    x[:f]*=np.linspace(0,1,f)[:,None]; x[-f:]*=np.linspace(1,0,f)[:,None]; i=int((a+d)*SR); vo[i:i+len(x)]+=x
t=np.arange(n)/SR; XF=OS(51.55)
# müzik: B ile başlar (Kısım 4 B'de bitti), "Offiziere..." ile A'ya 3,2 sn'lik eşit güçte geçiş
mb,ma=[rd(f)*db(-27.3-lu(f)) for f in(sys.argv[3],sys.argv[7])]; tb=int((XF+2.2)*SR); ta=int((XF-1.0)*SR); mu=np.zeros((n,2)); xb=mb[int(74*SR):int(74*SR)+tb]; mu[:len(xb)]+=xb*np.cos(ss(XF-1,XF+2.2,t[:len(xb)])*np.pi/2)[:,None]
xa=ma[int(78*SR):int(78*SR)+n-ta]; mu[ta:ta+len(xa)]+=xa*np.sin(ss(XF-1,XF+2.2,t[ta:ta+len(xa)])*np.pi/2)[:,None]*db(-.6)
mu*=db(1.); mu-=.3*sosfilt(butter(2,[1500,4000],'band',fs=SR,output='sos'),mu,axis=0)
mu*=db(np.interp(t,[0,.6,1.2,XF-.8,XF,XF+1.4,74.9,75.7],[-1,-2,-5,-5,-3.5,-5,-5,-1]))[:,None]; mu*=(ss(0,.5,t)*(1-ss(END-2.2,END-.05,t)))[:,None]
fx=np.zeros((n,2))
def put(a,t0,g): i=int(t0*SR); a=a[:max(0,n-i)]; fx[i:i+len(a)]+=(a*g)[:,None]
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

for q in json.load(open(sys.argv[5])):
    for c,(f,y) in enumerate(q[1:]): put(tock(1+.02*(c%2)),f/25,.10)
put(page(1.0),OS(11.0),.03)
for x,g in((OS(2.75),.03),(OS(16.1),.03),(OS(18.9),.04),(OS(21.8),.045),(OS(24.1),.045),(OS(26.0),.045),(OS(33.7),.045),(OS(35.98),.03),(OS(37.72),.03),(OS(40.4),.04),(OS(41.45),.04),(OS(44.9),.03),(OS(45.6),.03),(OS(62.05),.03)): put(soft(),x,g)   # teil5_3d.js'teki işaretlerle aynı an
wet=np.zeros_like(fx)
for dl,g in((.031,.28),(.047,.22),(.071,.16),(.113,.11),(.167,.07)): j=int(dl*SR); wet[j:]+=fx[:-j,::-1]*g
fx+=wet
env=np.sqrt(np.convolve((vo[::48]**2).mean(1),np.ones(120)/120,'same')); duck=1-.30*np.clip(np.interp(np.arange(n),np.arange(len(env))*48,env)/.06,0,1); mu*=duck[:,None]*db(1.5); mix=vo+mu+fx; mix[-int(.3*SR):]*=np.linspace(1,0,int(.3*SR))[:,None]
def out(g,f):
    p=subprocess.Popen(['ffmpeg','-hide_banner','-nostats','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af',f'volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=80:level=0:latency=1,ebur128=peak=true','-c:a','pcm_s16le',f],stdin=subprocess.PIPE,stderr=subprocess.PIPE); e=p.communicate(mix.astype(np.float32).tobytes())[1].decode(); return float(e[e.rindex('I:'):].split()[1])
g=0.
for _ in range(3): g+=-14-out(g,sys.argv[4])
print('LUFS',out(g,sys.argv[4]))
for nm,x in(('ses',vo),('müzik',mu),('efekt',fx)): print(nm,[float(round(20*np.log10(np.sqrt((x[int(a*SR):int((a+4)*SR)]**2).mean())+1e-6),1)) for a in(1,12,21,30,42,55,68)])
