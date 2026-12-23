"""Sound for the 30 s teaser. Every effect is synthesised here; music beds are the channel's own tracks."""
import numpy as np, re, sys
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
S=sys.argv[1]+'/'; R=48000; D=30.0; N=int(R*D); rng=np.random.default_rng(8)
BE=[float(x) for x in re.search(r'BEATS=\[(.*?)\]',open('film.js').read()).group(1).split(',')]
def load(f): r,x=wavfile.read(S+f+'.wav'); return x.astype(float)/32768
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[max(lo,18)/(R/2),min(hi,R*.49)/(R/2)],'band',output='sos'),x,axis=0)
db=lambda v:10**(v/20)
dry=np.zeros((N+R*4,2)); wet=np.zeros((N+R*4,2)); mus=np.zeros((N+R*4,2))
def put(b,x,t,g=0,pan=0,send=None):
    if x.ndim==1: x=np.c_[x*np.sqrt((1-pan)/2),x*np.sqrt((1+pan)/2)]*1.2
    i=int(t*R); x=x[:max(0,len(b)-i)]; b[i:i+len(x)]+=x*db(g)
    if send is not None: wet[i:i+len(x)]+=x*db(g+send)
T=lambda d:np.arange(int(d*R))/R
nz=lambda d:rng.standard_normal(int(d*R))
def boom(d=3.2,f0=95,f1=30,k=5): t=T(d); f=f1+(f0-f1)*np.exp(-t*k); return np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-t*1.7)*np.minimum(t*400,1)+bp(nz(d),40,320)*np.exp(-t*9)*.8
def glass(d,n,lo,hi,spread,dec):
    x=np.zeros((int(d*R),2))
    for _ in range(n):
        s=rng.random()**2*spread; f=np.exp(rng.uniform(np.log(lo),np.log(hi))); t=T(min(d-s,.9)); p=rng.uniform(-.9,.9)
        g=np.sin(2*np.pi*f*t+rng.random()*6)*np.exp(-t*dec*rng.uniform(.6,2.2))+.5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*dec*2.4); g*=rng.random()**1.5
        i=int(s*R); x[i:i+len(t)]+=np.c_[g*(1-p),g*(1+p)]*.5
    return x/np.abs(x).max()
def crack(a):
    d=.9; x=bp(nz(d),900,9000)*np.exp(-T(d)*38)
    for _ in range(int(14*a)):
        i=int(rng.random()**2*.55*R); b=bp(nz(.05),1500,11000)*np.exp(-T(.05)*130)*rng.random(); x[i:i+len(b)]+=b*1.3
    return x/np.abs(x).max()+.7*boom(d,150,48,16)
def whoosh(d,lo,hi,peak=.6):
    t=T(d)/d; e=np.where(t<peak,(t/peak)**3,np.exp(-(t-peak)*7)); x=nz(d); a=bp(x,lo,lo*3); b=bp(x,hi,hi*3); return (a+b*e)*e
# ---- music
def bed(f,off,t0,t1,g,fi,fo):
    x=load(f)[int(off*R):int((off+t1-t0)*R)].copy(); n=len(x); a=np.ones(n); i=int(fi*R); o=int(fo*R)
    if i: a[:i]=np.linspace(0,1,i)**1.5
    if o: a[-o:]*=np.linspace(1,0,o)**1.5
    put(mus,x*a[:,None],t0,g)
bed('muzik_mistik',8.0,0,6.84,2,1.2,.05)
bed('muzik_karanlik',28.1+7.3,7.3,13.2,2.5,1.2,.02)
bed('muzik_savas',36.02,19.95,29.75,-1.0,0,.9)
c=load('muzik_savas')[int(36*R):int(46*R)].mean(1); F=np.abs(np.fft.rfft(c)); fr=np.fft.rfftfreq(len(c),1/R); ch=np.zeros(12)
for a,f in zip(F,fr):
    if 60<f<1200: ch[int(round(12*np.log2(f/440)+69))%12]+=a*a
root=max(range(12),key=lambda k:ch[k]+.8*ch[(k+7)%12]+.6*max(ch[(k+3)%12],ch[(k+4)%12])); third=3 if ch[(root+3)%12]>=ch[(root+4)%12] else 4
print('key',root,'minor' if third==3 else 'major',np.round(ch/ch.max(),2))
# ---- summit
w=np.zeros(N+1); t=np.arange(N+1)/R
wind=lambda s,lo,hi:np.c_[bp(np.random.default_rng(s).standard_normal(N),lo,hi),bp(np.random.default_rng(s+1).standard_normal(N),lo,hi)]
tt=np.arange(N)/R; gust=.6+.4*np.sin(tt*.9)*np.sin(tt*.37+1)
env=np.interp(tt,[0,1.5,6.4,6.86,6.9,8.2,12.9,13.19,13.2,13.9,14.6,16,19,20.5,25.7,29,29.6,30],[0,.5,.55,.05,.35,.5,2.6,3.2,0,.0,.28,.45,.40,.3,.45,.45,0,0])
put(dry,wind(1,180,900)*(env*gust)[:,None],0,-31); put(dry,wind(5,900,3800)*(env**1.5*gust)[:,None],0,-39)
hum=(np.sin(2*np.pi*tt*55)+.5*np.sin(2*np.pi*tt*110.3)+.25*np.sin(2*np.pi*tt*165.2+np.sin(tt*2)))*np.interp(tt,[0,.6,3,6.5,6.86,6.9],[0,0,.5,1,.15,0]); put(dry,hum,0,-27)
sh=glass(2.2,90,2200,7600,1.7,5); put(dry,sh*np.linspace(.1,1,len(sh))[::-1,None],1.3,-30,send=6)
for q,a in ((4.62,.8),(5.42,1.2),(6.12,2.0)): put(dry,crack(a),q,-12+a*2,rng.uniform(-.3,.3),send=-3)
put(dry,whoosh(.45,300,2500,.97)[::1],6.42,-19)
put(dry,glass(2.6,420,1500,11000,1.1,9),6.9,-7,send=-2); put(dry,bp(nz(.7),1200,14000)*np.exp(-T(.7)*13),6.9,-19,send=0); put(dry,boom(3.4,120,34,6),6.9,-7,send=-9)
# ---- the fall: same timing as film.js
q=lambda x:1-.955*min(max(x,0),1)**1.42
import json; ro=json.load(open('route.json')); M=len(ro['path'])
for k in range(8,0,-1):
    u=ro['st'][k]/(M-1); x=next(x for x in np.arange(0,1.004,.004) if q(x)+.02<=u+.055); b=8.2+x*5.0; p=.6 if k%2 else -.6
    wd=.62-.03*(8-k); put(dry,whoosh(wd,240,1700,.72),b-wd*.72,-13+(8-k)*.4,p,send=-8); put(dry,glass(1.1,110,1300,9000,.35,15),b,-13,p*.7,send=-4); put(dry,boom(.8,170,55,14),b,-13)
fall=whoosh(5.0,90,700,.999)*np.linspace(.05,1,int(5.0*R))**2; put(dry,fall,8.2,-13)
put(dry,load('impact_1')[:int(6*R)],13.2,-5); put(dry,boom(4.5,80,24,3),13.2,-3,send=-6)
deb=np.zeros(int(3.4*R))
for _ in range(70):
    s=.15+rng.random()**1.6*2.9; b=bp(nz(.09),200,rng.uniform(900,4200))*np.exp(-T(.09)*rng.uniform(45,120))*rng.random()*np.exp(-s*.7); i=int(s*R); deb[i:i+len(b)]+=b[:len(deb)-i]
put(dry,deb,13.3,-16,send=-3)
# ---- iron in the dust
gr=T(3.0); g=sum(np.sin(2*np.pi*np.cumsum(f*(1+.02*np.sin(gr*2.1+f)+.012*np.sin(gr*7)))/R)*a for f,a in ((71,1),(149,.6),(223,.45),(317,.3),(431,.2)))*np.sin(np.pi*gr/3)**2; put(dry,g,14.9,-26,-.3,send=0)
for b in (15.7,17.0,18.3): put(dry,boom(1.6,62,33,9),b,-13,send=-10)
em=np.zeros(N)
for _ in range(120):
    i=int((14.6+rng.random()*15)*R); b=bp(nz(.02),2500,9000)*np.exp(-T(.02)*330)*rng.random()**2; em[i:i+len(b)]+=b[:N-i]
put(dry,em,0,-24)
r2=load('riser_2'); put(dry,r2[:int(.86*R)]*np.linspace(1,1,int(.86*R))[:,None],19.95-.80,-9)
# ---- the climb: one note of the scale for every rank
sc=[0,third,5,7,10 if third==3 else 9,12,12+third,17,19,24]; f0=440*2**((root-69+48-0)/12)
while f0<196: f0*=2
while f0>=392: f0/=2
for k,b in enumerate(BE):
    f=f0*2**(sc[k]/12); t=T(3.4 if k==9 else 1.9); x=sum(np.sin(2*np.pi*f*m*t+m)*np.exp(-t*d)*a for m,a,d in ((1,1,2.2),(2,.6,3.4),(2.99,.35,5),(4.1,.22,8),(5.43,.14,12),(.5,.7,2.0)))
    x*=np.minimum(t*900,1); put(dry,x,b,-19+k*.35,(-.35 if k%2 else .35)*(k<9),send=-1)
    put(dry,boom(1.2,130+k*7,42,12),b,-13+k*.35); put(dry,bp(nz(.5),2500,9000)*np.exp(-T(.5)*18),b,-29+k*.4,send=2)
    if 0<k: put(dry,whoosh(BE[k]-BE[k-1],500+90*k,2200+260*k,.95),BE[k-1],-24+k*.4,send=-6)
put(dry,load('impact_2')[:int(4*R)],BE[9],-6); put(dry,boom(4,110,27,4),BE[9],-4,send=-5); put(dry,glass(3.6,160,2600,9500,2.6,4),BE[9],-24,send=4)
tt2=T(3.9); choir=sum(np.sin(2*np.pi*f0*2**(s/12)*o*tt2*(1+.0012*j)+j*1.7+.6*np.sin(tt2*5.1+j))*a for j in range(-2,3) for s,o,a in ((0,1,1),(7,1,.8),(12,1,.8),(12+third,1,.6),(19,1,.4))); put(dry,choir*np.minimum(tt2/.5,1)*np.minimum((3.9-tt2)/.7,1),BE[9],-43,send=6)
# ---- space, glue
L=int(3.6*R); ir=np.c_[bp(np.random.default_rng(21).standard_normal(L),180,7000),bp(np.random.default_rng(22).standard_normal(L),180,7000)]*(np.exp(-np.arange(L)/R*2.1)*np.minimum(np.arange(L)/(R*.02),1))[:,None]; ir/=np.sqrt((ir**2).sum(0))
cut=np.interp(np.arange(len(wet))/R,[0,6.84,6.86,6.9,13.18,13.2,13.21],[1,1,.15,1,1,0,1])[:,None]
rev=np.c_[fftconvolve(wet[:,0],ir[:,0]),fftconvolve(wet[:,1],ir[:,1])][:len(wet)]*.5
hit=np.zeros(len(mus)); 
for b,a in [(BE[9],.5)]+[(x,.18) for x in BE[:9]]: i=int(b*R); e=a*np.exp(-np.arange(int(.6*R))/R*8); hit[i:i+len(e)]=np.maximum(hit[i:i+len(e)],e)
mix=mus*(1-hit)[:,None]*db(-1)+dry+rev; mix=(mix*np.where(np.arange(len(mix))[:,None]<int(13.2*R),cut,1))[:N]
mix[int(29.6*R):]*=np.linspace(1,0,N-int(29.6*R))[:,None]; mix=bp(mix,24,19500)
mix/=np.percentile(np.abs(mix),99.9)*1.15; mix=np.tanh(mix*1.1)/np.tanh(1.1)*.92
wavfile.write(S+'mix.wav',R,(mix*32767).astype('i2'))
n=R//2; print(' '.join(f'{20*np.log10(np.sqrt((mix[i:i+n]**2).mean())+1e-6):.0f}' for i in range(0,N,n)))
