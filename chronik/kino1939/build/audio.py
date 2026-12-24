"""Ton zum 30-s-Film: Musik aus Woche 1/2 (Intro + Fortsetzung A), Effekte synthetisch. python3 audio.py ORDNER"""
import numpy as np, sys
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
S=sys.argv[1]+'/'; SR=48000; D=30.; N=int(SR*D); rng=np.random.default_rng(39)
F,V,WA,O,LI,TI=11.667,15.,18.333,21.667,25.,26.667
def load(f): r,x=wavfile.read(S+f+'.wav'); return x.astype(float)/32768
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[max(lo,18)/(SR/2),min(hi,SR*.49)/(SR/2)],'band',output='sos'),x,axis=0)
db=lambda v:10**(v/20); T=lambda d:np.arange(int(d*SR))/SR; nz=lambda d:rng.standard_normal(int(d*SR))
dry,wet,mus=[np.zeros((N+SR*5,2)) for _ in range(3)]
def put(b,x,t,g=0,pan=0,send=None):
    if x.ndim==1: x=np.c_[x*np.sqrt((1-pan)/2),x*np.sqrt((1+pan)/2)]*1.2
    i=int(t*SR); x=x[:max(0,len(b)-i)]; b[i:i+len(x)]+=x*db(g)
    if send is not None: wet[i:i+len(x)]+=x*db(g+send)
def bed(f,off,t0,t1,g,fi,fo):
    x=load(f)[int(off*SR):int((off+t1-t0)*SR)].copy(); n=len(x); a=np.ones(n); i,o=int(fi*SR),int(fo*SR)
    if i: a[:i]=np.linspace(0,1,i)**1.5
    if o: a[-o:]*=np.linspace(1,0,o)**1.5
    put(mus,x*a[:,None],t0,g)
def boom(d=3.2,f0=95,f1=30,k=5): t=T(d); f=f1+(f0-f1)*np.exp(-t*k); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*1.7)*np.minimum(t*400,1)+bp(nz(d),40,320)*np.exp(-t*9)*.8
def whoosh(d,lo,hi,peak=.6): t=T(d)/d; e=np.where(t<peak,(t/peak)**3,np.exp(-(t-peak)*7)); x=nz(d); return (bp(x,lo,lo*3)+bp(x,hi,hi*3)*e)*e
def shell(far):      # ferner Einschlag: dumpfer Schlag, dann rollender Nachhall
    d=2.4; t=T(d); x=boom(d,rng.uniform(60,95),rng.uniform(26,36),7)*.8+bp(nz(d),30,150)*np.exp(-t*2.2)*.7*np.minimum(t*30,1)+bp(nz(d),200,1400*(1-far)+300)*np.exp(-t*16)*(1-far)*.9
    return x/np.abs(x).max()
# ---- Musik: Taktraster 1.667 s in beiden Stuecken
bed('m_intro',1.62,.0,F-.42,-1.5,.6,.35)
bed('m_devam',20.0-.012,F,29.95,0,0,1.5)
# ---- All: tiefes Summen, Sonne
tt=np.arange(N)/SR; ip=lambda *p:np.interp(tt,[a for a,_ in p],[b for _,b in p])
hum=(np.sin(2*np.pi*tt*36.7)+.6*np.sin(2*np.pi*tt*73.4+.4*np.sin(tt*.7))+.3*np.sin(2*np.pi*tt*110.1))*ip((0,0),(1.5,.8),(4,1),(6.5,.6),(9,.15),(11.2,0),(30,0)); put(dry,hum,0,-24)
sh=sum(np.sin(2*np.pi*f*T(5)+k)*np.exp(-((T(5)-2.0)/1.0)**2)*a for k,(f,a) in enumerate(((587.3,1),(880,.7),(1174.7,.5),(1760,.3)))); put(dry,sh,1.0,-37,send=8)
# ---- Eintauchen, Wind
st=np.random.default_rng(5); W2=np.c_[bp(st.standard_normal(N),140,800),bp(st.standard_normal(N),140,800)]; H2=np.c_[bp(st.standard_normal(N),900,4200),bp(st.standard_normal(N),900,4200)]
gu=.65+.35*np.sin(tt*1.1)*np.sin(tt*.43+1); e=ip((0,0),(4.2,0),(6.3,1.25),(7.4,1.7),(8.6,.8),(10.5,.45),(F-.4,.35),(F-.3,.0),(F,0),(F+1,.35),(21,.4),(25,.35),(29,.3),(29.9,0),(30,0))
put(dry,W2*(e*gu)[:,None],0,-27); put(dry,H2*(e**1.6*gu)[:,None],0,-38); put(dry,whoosh(3.0,70,420,.72),4.9,-16,send=-8); put(dry,whoosh(1.6,120,900,.6),7.4,-21,.2,send=-8)
r=load('riser_2'); L=int(1.3*SR); put(dry,r[-L:]*np.linspace(0,1,L)[:,None]**1.2 if len(r)>=L else r,F-1.62,-15)
# ---- 4.45 Uhr
put(dry,load('impact_1')[:int(5*SR)],F,-6); put(dry,boom(5,92,25,3),F,-3,send=-6); put(dry,bp(nz(1.6),300,5000)*np.exp(-T(1.6)*4),F,-24,send=0)
for t,g in ((V,-9),(WA,-9),(O,-8)): put(dry,boom(3,84,30,5),t,g,send=-8); put(dry,whoosh(.7,200,1500,.97),t-.68,-23)
# Artillerie
for a,b,n,g in ((F+.5,V,15,-13),(V,WA,17,-13),(WA,O,26,-9.5),(O,LI-.5,9,-20)):
    for t in np.sort(rng.uniform(a,b,n)): far=rng.uniform(.2,1); put(dry,shell(far),t,g-far*7-rng.random()*3,rng.uniform(-.8,.8),send=-5+far*4)
fi=ip((0,0),(F,0),(F+.15,1.6),(F+1,.7),(V,.7),(WA-.05,.6),(WA,1.3),(O,1.1),(O+.1,.4),(LI-.4,.25),(LI+.3,0),(30,0)); st=np.random.default_rng(8)
put(dry,np.c_[bp(st.standard_normal(N),55,340),bp(st.standard_normal(N),55,340)]*(fi*(.75+.25*np.sin(tt*5.3)*np.sin(tt*3.1)))[:,None],0,-25)
cr=np.zeros(N)
for _ in range(900):
    t=rng.uniform(F,LI); 
    if rng.random()<fi[int(t*SR)]: i=int(t*SR); b=bp(nz(.02),1600,8000)*np.exp(-T(.02)*320)*rng.random()**3; cr[i:i+len(b)]+=b[:N-i]
put(dry,cr,0,-21,send=-8)
# ---- Teilung, Titel
put(dry,load('impact_2')[:int(4*SR)],LI,-9); put(dry,boom(4,100,27,4),LI,-6,send=-5)
d=1.35; t=T(d); cut=bp(nz(d),1800,7000)*np.minimum(t*30,1)*np.exp(-t*2.4)*(.6+.4*np.sin(2*np.pi*27*t)); put(dry,cut,LI-.05,-31,send=4)
put(dry,boom(4.2,78,24,3.2),TI,-5,send=-4); put(dry,sum(np.sin(2*np.pi*f*T(3.2)*(1+.0012*j)+j)*a for j in (-1,0,1) for f,a in ((87.3,1),(130.8,.7),(174.6,.6),(261.6,.3)))*np.minimum(T(3.2)/.4,1)*np.exp(-T(3.2)*.8),TI,-33,send=6)
# ---- Raum, Summe
L=int(4*SR); ir=np.c_[bp(np.random.default_rng(21).standard_normal(L),110,5200),bp(np.random.default_rng(22).standard_normal(L),110,5200)]*(np.exp(-np.arange(L)/SR*1.8)*np.minimum(np.arange(L)/(SR*.02),1))[:,None]; ir/=np.sqrt((ir**2).sum(0))
rev=np.c_[fftconvolve(wet[:,0],ir[:,0]),fftconvolve(wet[:,1],ir[:,1])][:len(wet)]*.5
duck=np.zeros(len(mus))
for b,a in ((F,.35),(LI,.3),(TI,.3)): i=int(b*SR); x=a*np.exp(-np.arange(int(.7*SR))/SR*7); duck[i:i+len(x)]=np.maximum(duck[i:i+len(x)],x)
sil=np.interp(np.arange(len(mus))/SR,[0,F-.33,F-.27,F-.004,F],[1,1,0,0,1])[:,None]      # kurze Stille vor dem Einschlag
print('LU mus/dry',[round(20*np.log10(np.sqrt((x[:N]**2).mean())),1) for x in (mus,dry+rev)])
mix=((mus*(1-duck)[:,None]*db(8)+(dry+rev)*db(-2))*sil)[:N]; k=int(29.3*SR); mix[k:]*=np.linspace(1,0,N-k)[:,None]; mix=bp(mix,24,19500); mix/=np.percentile(np.abs(mix),99.9)*1.15; mix=np.tanh(mix*1.1)/np.tanh(1.1)*.9
wavfile.write(S+'mix.wav',SR,(mix*32767).astype('i2')); h=SR//2; print(' '.join(f'{20*np.log10(np.sqrt((mix[i:i+h]**2).mean())+1e-6):.0f}' for i in range(0,N,h)))
for nme,x in (('mus',mus),('fx',dry+rev)): print(nme,' '.join(f'{20*np.log10(np.sqrt((x[i:i+h]**2).mean())+1e-6):.0f}' for i in range(0,N,h)))
