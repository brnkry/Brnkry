"""Ses miksi: SES=<ses klasörü> NB=.. python3 ton.py AUS.wav. Seviyeler panzeruniform/kod/kurgu/ton.py ile aynı: ses -15 LUFS; konuşma altında müzik 17 LU, uzun boşlukta 8 LU aşağıda; bütün -14 LUFS, tepe <= -1,5 dBTP."""
import sys,os,re,subprocess,numpy as np
from scipy.signal import butter,sosfiltfilt,sosfilt
from scipy.ndimage import binary_closing
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../film4'); from film import S,SON,D      # sahneler v4
sr=48000; N=int(SON*sr); A=D+'/../../../'
def load(f,c=2): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac',str(c),'-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,c).copy()
def ff(x,af,out=True): p=subprocess.run(['ffmpeg','-hide_banner','-nostats','-f','f32le','-ar',str(sr),'-ac','2','-i','-','-af',af,'-f',*(('f32le','-') if out else ('null','-'))],input=x.astype('f4').tobytes(),capture_output=True); return np.frombuffer(p.stdout,'f4').reshape(-1,2).copy() if out else p.stderr.decode()
lufs=lambda x:float(re.findall(r'I:\s+(-?[\d.]+) LUFS',ff(x,'ebur128',False))[-1]); db=lambda d:10**(d/20); rms=lambda x:np.sqrt((x**2).mean()); rng=np.random.default_rng(4); fl=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=sr,output='sos'),x,axis=0)
def put(d,s,t,g=1.):
    i=max(0,int(t*sr)); j=min(N,i+len(s))
    if j>i: d[i:j]+=s[:j-i]*g
v=load(os.environ['SES']+'/stimme.wav',1)[:,0]; v=sosfiltfilt(butter(2,72,'high',fs=sr,output='sos'),v).astype('f4'); a=np.zeros((N,2),'f4'); put(a,np.repeat(v[:,None],2,1),0); a*=db(-15-lufs(a))
H=480; e=np.sqrt(np.convolve(a[:,0]**2,np.ones(H)/H,'same')[::H]); akt=binary_closing(np.pad(e>db(-42),200),np.ones(85))[200:-200]; z=akt.astype('f8'); y=np.zeros_like(z); q=0.
for i in range(len(z)): zi=z[min(len(z)-1,i+30)]; q+=(zi-q)*(.075 if zi>q else .013); y[i]=q
duck=np.interp(np.arange(N),np.arange(len(y))*H,y)[:,None]
M=load(A+'stahlhelm/musik/stahlhelm_musik.mp3')
def seviye(x): e=np.sqrt(np.convolve((x**2).mean(1)[::480],np.ones(900)/900,'same')+1e-9); g=np.clip((np.percentile(e,60)/e)**.7,.55,5); return x*np.interp(np.arange(len(x)),np.arange(len(g))*480,g)[:,None]
def yum(x,a,b): k=int(a*sr); x[:k]*=np.sin(np.linspace(0,np.pi/2,k))[:,None]; k=int(b*sr); x[-k:]*=np.cos(np.linspace(0,np.pi/2,k))[:,None]; return x
t2=next(q['S'] for q in S if q['c']=='So konnten')-1.; a1=seviye(M[int(63.9*sr):int((63.9+t2+3)*sr)]); a2=seviye(M[int(191.6*sr):int((191.6+SON-t2)*sr)]); assert 63.9+t2+3<178.6 and len(a2)/sr>=SON-t2-.1
m=np.zeros((N,2),'f4'); put(m,yum(a1/rms(a1),.03,3),0); put(m,yum(a2/rms(a2),4.5,3.),t2); m=ff(m,'equalizer=f=3200:t=q:w=0.8:g=-3,highpass=f=35')[:N]; m=np.pad(m,((0,N-len(m)),(0,0))); m*=db(-15-lufs(m)); mu=m*10**((-8-9*duck)/20)
amb=np.zeros((N,2),'f4')      # yalnız cephe filmlerinde, çok hafif rüzgâr ve uzak motor
for q in S:
    if q['t']=='F' and ('/pz/' in q['f'] or '111-m' in q['f'] or 'F6_Storch' in q['f']): k=int((q['E']-q['S']+.5)*sr); lf=np.interp(np.arange(k),np.linspace(0,k,8),rng.uniform(.5,1,8))[:,None]; x=fl(rng.normal(0,1,(k,2)),180,750)*lf*.5+fl(rng.normal(0,1,(k,2)),40,170)*2; put(amb,yum((x/rms(x)).astype('f4'),.3,.5),q['S']-.05)
amb*=db(-35-lufs(amb)); o=a+mu+amb; k=int(2.*sr); o[-k:]*=(np.cos(np.linspace(0,np.pi/2,k))**1.2)[:,None]
sp=np.repeat(akt,H)[:N]; sp=np.pad(sp,(0,N-len(sp))); lo=duck[:,0]<.35; print('konuşma %.1f | altında müzik %.1f | boşlukta müzik %.1f (%.0f sn) | ortam %.1f'%(lufs(a[sp]),lufs(mu[sp]),lufs(mu[~sp&lo]) if lo.sum()>sr else 0,lo.sum()/sr,lufs(amb)))
for _ in range(2): o=o*db(-14-lufs(o)); o=ff(o,f'aresample=192000,alimiter=limit={db(-1.7):.4f}:attack=4:release=60:level=0:latency=1,aresample={sr}')[:N]
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(sr),'-ac','2','-i','-','-c:a','pcm_s16le',sys.argv[1]],input=o.astype('f4').tobytes()); r=ff(o,'ebur128=peak=true',False); print('BÜTÜN',re.findall(r'I:\s+(-?[\d.]+)',r)[-1],'LUFS, tepe',re.findall(r'Peak:\s+(-?[\d.]+)',r)[-1],'dBTP',len(o)/sr,'sn')
