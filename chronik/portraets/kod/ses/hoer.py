# Verständlichkeit der fertigen Mischung: Erkennung gegen Text
import sys,json,re,difflib,unicodedata,numpy as np,subprocess
from faster_whisper import WhisperModel
KG='/dev/shm/an/ton/'; R=[x.strip().split('|') for x in open('/home/user/Brnkry/chronik/portraets/carius/zeilen.txt') if x.strip()]; n=lambda s:re.sub(r'[^\w]','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode())
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=1); NR=dict(de=0,en=1,es=2,pt=3)
for l in sys.argv[1:]:
    A=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',KG+l+'.wav','-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,'<i2').astype('f4')/32768
    s,_=m.transcribe(A,language=l,word_timestamps=True,beam_size=1,condition_on_previous_text=False); W=[[w.word.strip(),float(w.start),float(w.end)] for q in s for w in q.words if n(w.word)]; json.dump(W,open(KG+f'mix_{l}.json','w'),ensure_ascii=False)
    T=[w for r in R for w in r[NR[l]].split()]; sm=difflib.SequenceMatcher(None,[n(x) for x in T],[n(w[0]) for w in W],autojunk=False)
    print(l,len(T),len(W),[(' '.join(T[a:b]),' '.join(w[0] for w in W[c:d]),round(W[min(c,len(W)-1)][1],1)) for o,a,b,c,d in sm.get_opcodes() if o!='equal'],flush=True)
