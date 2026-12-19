# Vorhör Woche 3: Zitat (7 s) mit Intro-Musik, Stimme direkt danach, Steigerung endet vor dem Titel,
# danach Fortsetzungsmusik B (Woche 1 B, Woche 2 A, Woche 3 B ...), kurze Lücken zwischen den Tagen.
import subprocess, numpy as np, json
sr=48000
def load(f,ch):
    b=subprocess.run(['ffmpeg','-v','0','-i',f,'-ac',str(ch),'-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(b,np.float32); return (x.reshape(-1,ch) if ch==2 else x).copy()
A='assets/audio_w3/'; parts=['w3_intro']+[f'w3_tag{d}' for d in range(15,22)]
V={p:load(A+p+'.mp3',1) for p in parts}
QUOTE_END, GAP_TITLE, GAP_DAY = 7.0, 2.6, 1.0
t=QUOTE_END+0.3; starts={}
for p in parts:
    starts[p]=t; t+=len(V[p])/sr+(GAP_TITLE if p=='w3_intro' else GAP_DAY)
DUR=t+3.0; N=int(DUR*sr)
vo=np.zeros(N,np.float32)
for p in parts: i=int(starts[p]*sr); vo[i:i+len(V[p])]+=V[p]
TITLE0=starts['w3_intro']+len(V['w3_intro'])/sr+0.3
mus=np.zeros((N,2),np.float32)
# Intro-Musik: Steigerung (endet bei 106.9 s in der Datei) endet kurz vor dem Titel
mi=load('assets/musik/intro_musik_2026-12-14.mp3',2); CL=106.9
off=CL-(TITLE0-0.3); seg=mi[int(off*sr):]; n=min(len(seg),N); mus[:n]+=seg[:n]
f1,f2=int((TITLE0-0.3)*sr),int((TITLE0+2.6)*sr); mus[f1:f2]*=np.linspace(1,0,f2-f1)[:,None]; mus[f2:]=0
# Musik B ab dem Titel, nahtlose Schleife
mb=load('assets/musik/devam_musik_B_2026-12-14.mp3',2)
C0=TITLE0+1.0; i0=int(C0*sr); need=N-i0; XF=int(1.0*sr)
seq=mb.copy()
while len(seq)<need:
    nxt=mb.copy(); seq[-XF:]=seq[-XF:]*np.linspace(1,0,XF)[:,None]+nxt[:XF]*np.linspace(0,1,XF)[:,None]; seq=np.concatenate([seq,nxt[XF:]])
seq=seq[:need]; fi=int(1.2*sr); seq[:fi]*=np.linspace(0,1,fi)[:,None]
fo=int(3.0*sr); seq[-fo:]*=np.linspace(1,0,fo)[:,None]; mus[i0:]+=seq
S='/tmp/claude-0/s/732440802147/scratchpad/'
mus.astype(np.float32).tofile(S+'w3_mus.raw'); vo.astype(np.float32).tofile(S+'w3_vo.raw')
info={p:round(starts[p],2) for p in parts}|{'TITLE0':round(TITLE0,2),'intro_musik_offset':round(off,2),'B_ab':round(C0,2),'DUR':round(DUR,2)}
json.dump(info,open('kod/w3/vorhoer_starts.json','w'),indent=1); print(info, 'B length', round(len(mb)/sr,1))
