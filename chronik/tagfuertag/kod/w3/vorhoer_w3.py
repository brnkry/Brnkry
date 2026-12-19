# Vorhör Woche 3: Stimmen mit kurzen Lücken, Musik abwechselnd A/B pro Tag, -14 LUFS
import subprocess, numpy as np, json
sr=48000
def load(f,ch):
    b=subprocess.run(['ffmpeg','-v','0','-i',f,'-ac',str(ch),'-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(b,np.float32); return x.reshape(-1,ch) if ch==2 else x
A='assets/audio_w3/'; parts=['w3_intro']+[f'w3_tag{d}' for d in range(15,22)]
V={p:load(A+p+'.mp3',1) for p in parts}
GAP_TITLE, GAP_DAY, LEAD = 2.4, 1.0, 0.5
t=LEAD; starts={}
for p in parts:
    starts[p]=t; t+=len(V[p])/sr+(GAP_TITLE if p=='w3_intro' else GAP_DAY)
DUR=t+2.5; N=int(DUR*sr)
vo=np.zeros(N,np.float32)
for p in parts: i=int(starts[p]*sr); vo[i:i+len(V[p])]+=V[p]
ma=load('assets/musik/devam_musik_A_2026-12-14.mp3',2); mb=load('assets/musik/devam_musik_B_2026-12-14.mp3',2)
def loop(m,n,off):
    m=m[int(off*sr):]; r=np.tile(m,(n//len(m)+1,1)); return r[:n]
mus=np.zeros((N,2),np.float32); XF=int(1.5*sr)
# Intro: Musik A von Anfang an; dann pro Tag abwechselnd B, A, B ...
segs=[(0,starts['w3_tag15'],'A')]
for k,d in enumerate(range(15,22)):
    s=starts[f'w3_tag{d}']-0.6; e=starts[f'w3_tag{d+1}']-0.6 if d<21 else DUR
    segs.append((s,e,'B' if k%2==0 else 'A'))
posA=posB=0.0
for s,e,w in segs:
    i0=max(0,int(s*sr)-XF//2); i1=min(N,int(e*sr)+XF//2); n=i1-i0
    src=ma if w=='A' else mb
    pos=posA if w=='A' else posB
    seg=loop(src,n,19.0+pos if w=='A' else pos)
    env=np.ones(n,np.float32); f=min(XF,n//2)
    if i0>0: env[:f]=np.linspace(0,1,f)
    if i1<N: env[-f:]=np.linspace(1,0,f)
    mus[i0:i1]+=seg*env[:,None]
    if w=='A': posA=(posA+n/sr)%60
    else: posB=(posB+n/sr)%60
fo=int(2.5*sr); mus[-fo:]*=np.linspace(1,0,fo)[:,None]
mus.astype(np.float32).tofile('/tmp/claude-0/s/732440802147/scratchpad/w3_mus.raw')
vo.astype(np.float32).tofile('/tmp/claude-0/s/732440802147/scratchpad/w3_vo.raw')
json.dump({p:round(starts[p],2) for p in parts}|{'DUR':round(DUR,2),'segs':segs},open('kod/w3/vorhoer_starts.json','w'),indent=1)
print({p:round(starts[p],2) for p in parts}, 'DUR', round(DUR,2))
