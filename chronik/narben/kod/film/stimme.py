"""python3 stimme.py SES_KLASORU SCRIPT : bölüm başlarında kısa nefes ekler -> SES/stimme.wav + zaman.json (metindeki karakter sırası -> saniye)"""
import json,re,sys,subprocess,os,numpy as np
K,TXF=sys.argv[1:3]; TX=open(TXF).read().strip(); z=json.load(open(K+'/roh.json')); D=os.path.dirname(os.path.abspath(__file__)); sr=48000
A=['Der Schriftsteller Mark','Der Verleger','So konnten','Deutlich zu sehen','Auch Fritz','Nicht jede','Auch das Alter','Auch bei der NASA','Die Mensur gibt','Wenn ihr mehr']; P=.6; V=.25
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',K+'/stimme.mp3','-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,'f4'); E=np.convolve(x**2,np.ones(2400)/2400,'same')
# whisper cümle başını bazen önceki kelimenin içine koyar: gerçek ses başlangıcına al (57. saniyede 'Wunden' bu yüzden bölünmüştü)
h=480; n=len(x)//h; q=10*np.log10((x[:n*h].reshape(n,h)**2).mean(1)+1e-12)<-55; b=np.flatnonzero(np.diff(np.r_[0,q,0])); R=[(b[i]/100,b[i+1]/100) for i in range(0,len(b),2) if b[i+1]-b[i]>=20]
for m in re.finditer(r'(?<=[.!?] )[A-ZÄÖÜ]\S*',TX):
    if m.start() not in z['i']: continue
    k=z['i'].index(m.start()); t=z['t'][k]; c=[e for a,e in R if .3<e-t<.6]
    if c and not re.search(r'\d\. $',TX[:m.start()]): print('cümle başı',TX[m.start():][:30],t,'->',c[0]); z['t'][k]=c[0]
z['t']=[float(v) for v in np.maximum.accumulate(z['t'])]
sch=[]
for a in A: t=float(np.interp(TX.index(a),z['i'],z['t'])); q=slice(int((t-.9)*sr),int((t+.1)*sr)); sch.append((q.start+int(np.argmin(E[q])))/sr)      # en sessiz an
o=[np.zeros(int(V*sr),'f4')]; p=0
for s in sch: i=int(s*sr); o+=[x[p:i],np.zeros(int(P*sr),'f4')]; p=i
o=np.concatenate(o+[x[p:]]); f=lambda t:t+V+P*sum(t>s for s in sch)
subprocess.run(f'ffmpeg -v error -y -f f32le -ar {sr} -ac 1 -i - {K}/stimme.wav'.split(),input=o.tobytes()); ende=f(z['ende']); json.dump(dict(i=z['i'],t=[round(f(t),3) for t in z['t']],son=round(ende+3.2,2)),open(D+'/zaman.json','w')); print([round(s,2) for s in sch],'son',ende+3.2)
