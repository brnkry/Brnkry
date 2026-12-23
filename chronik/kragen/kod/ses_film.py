# python3 ses_film.py VCUT.wav (../musik/jon_teil1_vcut.flac) OUT.wav : yedi kısmın anlatım + efekt sesleri, altında baştan sona tek müzik miksi (A/B dönüşümlü, geçişler kısım başlarında)
import sys,json,subprocess,numpy as np
from concurrent.futures import ProcessPoolExecutor as PE
SR=48000; Q='../musik/'; M='/home/user/Brnkry/chronik/tagfuertag/assets/musik/devam_musik_%s_2026-12-14.mp3'; MA,MB=M%'A',M%'B'
N=[2665,2160,2225,1830,1920,1480,1900]
ARG=[('ses3d.py',[Q+'jon_teil1_v5.mp3,'+sys.argv[1],MB,'-','zaman3d.json'])]+[(f'ses{k}_3d.py',[Q+f'jon_teil{k}.mp3',Q+'jon_teil2b.mp3' if k==2 else '-',MB,'-',f'tik{k}.json',f'ofs{k}.json',MA]) for k in range(2,8)]
def stem(i):
    f,a=ARG[i]; s=open(f).read(); s=s[:s.index('\nenv=')+1]; sys.argv=[f]+a; g={'print':lambda *_:None}; exec(compile(s,f,'exec'),g); m=N[i]*SR//25; o=[]
    for x in(g['vo'],g['fx']): y=np.zeros((m,2)); y[:min(m,len(x))]=x[:m]; o.append(y)
    return o
ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1)); db=lambda x:10**(x/20)
if __name__=='__main__':
    from scipy.signal import butter,sosfilt
    with PE(4) as ex: R=list(ex.map(stem,range(7)))
    vo=np.concatenate([r[0] for r in R]); fx=np.concatenate([r[1] for r in R]); np.save(sys.argv[2]+'.vo.npy',vo[::48].mean(1).astype(np.float32)); n=len(vo); t=np.arange(n)/SR; E=np.cumsum([0]+N)/25; END=E[-1]
    def rd(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(np.float64)
    lu=lambda f:float(subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr.split('I:')[-1].split()[0])
    T={k:rd(f)*db(-27.3-lu(f)) for k,f in(('A',MA),('B',MB))}; mu=np.zeros((n,2))
    P=[('B',0,E[1],28.3),('A',E[1],E[2],60.),('B',E[2],E[3],58.),('A',E[3],E[5],2.),('B',E[5],END,19.)]; X=1.7   # yarı geçiş süresi
    for k,a,b,s in P:
        a0,b0=max(0,a-X),min(END,b+X); i,j=int(a0*SR),int(b0*SR); q=int((s-(a-a0))*SR); x=T[k][q:q+j-i]; j=i+len(x); u=t[i:j]
        w=(np.sin(ss(a-X,a+X,u)*np.pi/2) if a>0 else 1.)*(np.cos(ss(b-X,b+X,u)*np.pi/2) if b<END else 1.); mu[i:j]+=x*np.reshape(w*db(-.6 if k=='A' else 0),(-1,1)); print(k,round(a,1),round(b,1),'parça',s,round(s+b-a,1))
    mu*=db(1.); mu-=.3*sosfilt(butter(2,[1500,4000],'band',fs=SR,output='sos'),mu,axis=0)
    e=np.sqrt(np.convolve((vo[::480]**2).mean(1),np.ones(12)/12,'same')); on=e>.006; lift=np.full(len(e),-5.); i=0   # müzik, 1,2 sn'den uzun boşlukta yumuşakça yükselir
    while i<len(on):
        if on[i]: i+=1; continue
        j=i
        while j<len(on) and not on[j]: j+=1
        if j-i>120: lift[i+15:max(i+16,j-35)]=-1.5
        i=j
    lift=np.convolve(np.pad(lift,40,'edge'),np.hanning(81)/np.hanning(81).sum(),'valid'); mu*=db(np.interp(t,np.arange(len(e))*.01,lift))[:,None]; mu*=(ss(0,.3,t)*.4+.6)[:,None]*(1-ss(END-2.6,END-.05,t))[:,None]
    env=np.sqrt(np.convolve((vo[::48]**2).mean(1),np.ones(120)/120,'same')); duck=1-.30*np.clip(np.interp(np.arange(n),np.arange(len(env))*48,env)/.06,0,1); mu*=duck[:,None]*db(1.5); mix=(vo+mu+fx).astype(np.float32)
    def out(g,f):
        p=subprocess.Popen(['ffmpeg','-hide_banner','-nostats','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af',f'volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=80:level=0:latency=1,ebur128=peak=true','-c:a','pcm_s16le',f],stdin=subprocess.PIPE,stderr=subprocess.PIPE); r=p.communicate(mix.tobytes())[1].decode(); return float(r[r.rindex('I:'):].split()[1])
    g=0.
    for _ in range(2): g+=-14-out(g,sys.argv[2])
    print('LUFS',out(g,sys.argv[2]),'uzunluk',END)
    r=lambda x,a,b:float(round(20*np.log10(np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())+1e-6),1))
    for i in range(7): print(i+1,'ses',r(vo,E[i],E[i+1]),'müzik',r(mu,E[i],E[i+1]),'efekt',r(fx,E[i],E[i+1]))
    for x in E[1:-1]: z=np.where(on)[0]*.01; print(f'{x:.1f} kısım arası sessizlik {z[z>x][0]-z[z<x][-1]:.2f} sn')
