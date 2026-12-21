# Kragen voice: two ElevenLabs parts joined with 0.6 s, pauses longer than 0.55 s shortened to 0.45 s
import numpy as np, subprocess, re, sys
import wave
class wavfile:
    @staticmethod
    def read(f):
        w=wave.open(f);n=w.getnframes();d=np.frombuffer(w.readframes(n),np.int16);return w.getframerate(),d
    @staticmethod
    def write(f,sr,d):
        w=wave.open(f,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(d.tobytes());w.close()
SR=48000; D=sys.argv[1]
def load(f):
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'{D}/{f}','-ac','1','-ar',str(SR),f'{D}/_p.wav'])
    sr,x=wavfile.read(f'{D}/_p.wav'); x=x.astype(np.float32)/32768
    e=np.abs(x)>0.01; i0=max(0,np.argmax(e)-int(0.04*SR)); i1=len(x)-max(0,np.argmax(e[::-1])-int(0.12*SR))
    return x[i0:i1]
x=np.concatenate([load('a.mp3'),np.zeros(int(0.6*SR),np.float32),load('b.mp3')])
wavfile.write(f'{D}/vjoin.wav',SR,(x*32767).astype(np.int16))
log=subprocess.run(['ffmpeg','-i',f'{D}/vjoin.wav','-af','silencedetect=noise=-38dB:d=0.55','-f','null','-'],capture_output=True,text=True).stderr
st=[float(v) for v in re.findall(r'silence_start: ([0-9.]+)',log)]; en=[float(v) for v in re.findall(r'silence_end: ([0-9.]+)',log)]
KEEP=0.45; out=[]; pos=0.0; rem=0.0; n=0
for a,b in zip(st,en):
    ca,cb=a+KEEP/2,b-KEEP/2
    if cb<=ca: continue
    out.append(x[int(pos*SR):int(ca*SR)]); pos=cb; rem+=cb-ca; n+=1
out.append(x[int(pos*SR):]); y=np.concatenate(out)
wavfile.write(f'{D}/vcut.wav',SR,(y*32767).astype(np.int16))
print('joined %.2f s -> %.2f s, %d pauses, %.2f s removed'%(len(x)/SR,len(y)/SR,n,rem))
