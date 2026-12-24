"""Sound for the 30 s teaser, version 2: recorded-style effects from ../ses (ElevenLabs), no synthesis.
   python3 audio2.py SCRATCH_DIR  ->  SCRATCH_DIR/mix2.wav"""
import numpy as np, re, sys, json, subprocess
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
S=sys.argv[1]+'/'; R=48000; D=30.0; N=int(R*D); db=lambda v:10**(v/20)
BE=[float(x) for x in re.search(r'BEATS=\[(.*?)\]',open('film.js').read()).group(1).split(',')]
def load(f): r,x=wavfile.read(S+f+'.wav'); return x.astype(float)/32768
def fx(f):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','../ses/'+f+'.mp3','-ac','2','-ar',str(R),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').reshape(-1,2).astype(float); return x/np.abs(x).max()
F={k:fx(k) for k in 'buz cam gecis dusus carpma taslar metal alev ruzgar can'.split()}
def filt(x,lo,hi): return sosfilt(butter(2,[lo/(R/2),hi/(R/2)],'band',output='sos'),x,axis=0)
def cut(x,a=0,b=None,fi=.005,fo=.05,sp=1.0):
    """slice a..b seconds, play at speed sp, fade both ends"""
    x=x[int(a*R):None if b is None else int(b*R)]
    if sp!=1: i=np.arange(0,len(x)-1,sp); x=np.c_[np.interp(i,np.arange(len(x)),x[:,0]),np.interp(i,np.arange(len(x)),x[:,1])]
    x=x.copy(); n=int(fi*R); m=min(int(fo*R),len(x)); x[:n]*=np.linspace(0,1,n)[:,None]; x[len(x)-m:]*=np.linspace(1,0,m)[:,None]**1.5; return x
dry=np.zeros((N+R*4,2)); wet=np.zeros_like(dry); mus=np.zeros_like(dry)
def put(b,x,t,g=0,pan=0,send=None):
    x=x*[min(1,1-pan),min(1,1+pan)]; i=int(t*R); x=x[:len(b)-i]; b[i:i+len(x)]+=x*db(g)
    if send is not None: wet[i:i+len(x)]+=x*db(g+send)
def bed(f,off,t0,t1,g,fi,fo): put(mus,cut(load(f),off,off+t1-t0,max(fi,.002),max(fo,.002)),t0,g)
bed('muzik_mistik',8.0,0,6.84,2,1.2,.05); bed('muzik_karanlik',35.4,7.3,13.2,2.5,1.2,.02); bed('muzik_savas',36.02,19.95,29.75,-1,0,.9)
# wind: one long take, looped with a crossfade, ridden by hand
w=F['ruzgar']; L=len(w)-R; loop=np.zeros((N,2)); loop[:len(w)]=cut(w,0,None,.5,1.5)[:N]; r=cut(w,2,2+D-23.4,1.5,.5); i=int(23.4*R); loop[i:i+len(r)]+=r[:N-i]
tt=np.arange(N)/R; put(dry,loop*np.interp(tt,[0,1.2,6.4,6.86,7,8.2,13.19,13.2,14.4,16.5,19.5,20.5,25.7,29,29.6,30],[0,.8,.9,.05,.6,.7,.5,0,.25,.9,.9,.45,.5,.6,0,0])[:,None],0,-9)
# three cracks, then the break
ice=F['buz']; pk=np.abs(ice).max(1).argmax()/R
for q,g,sp,p in ((4.62,-9,1.12,-.25),(5.42,-6,1,.25),(6.12,-2,.86,0)): put(dry,cut(ice,max(0,pk-.22),None,.02,.3,sp),q-.22/sp,g,p,send=-9)
gp=np.abs(F['cam']).max(1).argmax()/R; print('glass peak',gp)
put(dry,cut(F['cam'],0,5.5,.001,1.5),6.9,0,send=-12); put(dry,cut(F['carpma'],.18,2.6,.004,1.4,1.15),6.9,-7)
# the fall
put(dry,cut(F['dusus'],.6,5.6,.3,.004)*np.linspace(.45,1.25,int(5*R))[:len(cut(F['dusus'],.6,5.6)),None],8.2,-3)
wp=np.abs(F['gecis']).max(1).argmax()/R; q=lambda x:1-.955*min(max(x,0),1)**1.42; ro=json.load(open('route.json')); M=len(ro['path'])
for k in range(8,0,-1):
    u=ro['st'][k]/(M-1); x=next(x for x in np.arange(0,1.004,.004) if q(x)+.02<=u+.055); b=8.2+x*5; n=8-k; p=.5 if k%2 else -.5; sp=.82+.06*n
    put(dry,cut(F['gecis'],max(0,wp-.45),wp+.5,.02,.3,sp),b-min(wp,.45)/sp,-3+n*.4,p,send=-12)
    put(dry,cut(F['cam'],0,1.5,.001,1.2,1.1+.05*(n%3)),b,-6+n*.3,p*.6,send=-14); put(dry,cut(F['carpma'],.18,1.2,.004,.9,1.5),b,-10)
# impact, silence, dust
put(dry,cut(F['carpma'],.18,None,.002,1.5,.85),13.2,2); put(dry,cut(load('impact_1'),0,6,.001,1),13.2,-7)
put(dry,cut(F['taslar'],5.0,None,.5,2),13.45,-7,send=-12)
# iron
put(dry,cut(F['metal'],2.2,6.8,.4,1.0),14.9,-10,-.25,send=-6); put(dry,cut(F['metal'],7.4,11.2,.2,.6),18.0,-12,.15,send=-6)
rs=load('riser_2'); put(dry,cut(rs,0,.86,.01,.01),19.09,-10)
# climb: every rank catches fire, a little higher and lighter each time
ap=np.abs(F['alev']).max(1).argmax()/R
for k,b in enumerate(BE):
    sp=.9+.05*k; pre=min(ap,.12); put(dry,cut(F['alev'],ap-pre,None,.02,.6,sp),b-pre/sp,-2+k*.35,(-.3 if k%2 else .3)*(k<9),send=-10)
    if k: put(dry,cut(F['gecis'],max(0,wp-.45),wp+.4,.03,.3,1.0+.05*k),b-.45/(1+.05*k),-15+k*.3,(.3 if k%2 else -.3)*(k<9),send=-10)
# summit: bell tuned to the music, plus the hit
c=F['can'].mean(1); cp=np.abs(c).argmax()/R; X=np.abs(np.fft.rfft(c[int((cp+.3)*R):int((cp+3.3)*R)]*np.hanning(3*R))); fr=np.fft.rfftfreq(3*R,1/R); m=(fr>50)&(fr<1500); f=fr[m][X[m].argmax()]
st=min(((12*np.log2(f/293.665)-n0+6)%12-6 for n0 in (0,3,7)),key=abs)  # nearest note of D minor
sp=2**(-st/12); print('bell %.1f Hz, shift %.2f semitones'%(f,-st))
put(dry,cut(F['can'],max(0,cp-.03),None,.005,1.5,sp),BE[9],-6,send=-8); put(dry,cut(load('impact_2'),0,4,.001,1),BE[9],-6); put(dry,cut(F['carpma'],.18,4,.004,2),BE[9],-5)
# space and glue
n=int(2.6*R); g=np.random.default_rng(21).standard_normal((n,2)); ir=filt(g,200,5500)*(np.exp(-np.arange(n)/R*2.6)*np.minimum(np.arange(n)/(R*.02),1))[:,None]; ir/=np.sqrt((ir**2).sum(0))
rev=np.c_[fftconvolve(wet[:,0],ir[:,0]),fftconvolve(wet[:,1],ir[:,1])][:len(wet)]
hit=np.zeros(len(mus))
for b,a in [(BE[9],.5)]+[(x,.2) for x in BE[:9]]: i=int(b*R); e=a*np.exp(-np.arange(int(.6*R))/R*8); hit[i:i+len(e)]=np.maximum(hit[i:i+len(e)],e)
pre=np.interp(np.arange(len(mus))/R,[0,6.84,6.86,6.9,13.18,13.2,13.201],[1,1,.15,1,1,.3,1])[:,None]
mix=((mus*(1-hit)[:,None]*db(-1)+dry+rev)*pre)[:N]; mix[int(29.6*R):]*=np.linspace(1,0,N-int(29.6*R))[:,None]; mix=filt(mix,24,19500)
def lv(x): return ' '.join('%3.0f'%(20*np.log10(np.sqrt((x[i:i+R]**2).mean())+1e-5)) for i in range(0,N,R))
print('music',lv(mus)); print('fx   ',lv(dry+rev)); mix/=np.percentile(np.abs(mix),99.9)*1.15; mix=np.tanh(mix*1.1)/np.tanh(1.1)*.92; print('mix  ',lv(mix))
wavfile.write(S+'mix2.wav',R,(mix*32767).astype('i2'))

on=lambda x:np.argmax(np.abs(x).max(1)>.25)/R
print('onset cam %.3f carpma(.18) %.3f'%(on(F['cam']),on(F['carpma'][int(.18*R):]))); h=np.abs(F['can']).max(1); print('bell decay',[round(float(h[int(t*R):int((t+.2)*R)].max()),2) for t in (0,.5,1,2,4,6)])
X=np.abs(np.fft.rfft(c[int((cp+.3)*R):int((cp+3.3)*R)]*np.hanning(3*R))); print('partials',sorted([(round(float(fr[i])),round(float(X[i]/X.max()),2)) for i in range(60,6000) if X[i]==X[i-15:i+16].max() and X[i]>.12*X.max()])[:12])
