"""Jon kaydindan yeni sira: cumleler sessizligin ortasindan kesilir. yeni.py KAYIT AUS.mp3 bitis_sn"""
import sys,subprocess,numpy as np
sr=48000;a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,'f4').copy()
e=np.sqrt(np.convolve(a**2,np.ones(960)/960,'same'))
def q(t,s=.45):
    i,j=int(max(0,t-s)*sr),int((t+.05)*sr);return i+int(np.argmin(e[i:j]))
# (cumle basi, sonraki cumle basi, ardindaki bosluk)
L=[(0,7.3,.30),(15.2,21.2,.30),(21.2,25.7,.45),(7.3,15.2,.45),(25.7,28.7,.2),(28.7,42.0,.55),(55.6,71.4,.3)]
o=[]
for x,y,g in L:
    s=a[(0 if x==0 else q(x)):q(y)].copy();f=480;s[:f]*=np.linspace(0,1,f);s[-f:]*=np.linspace(1,0,f);z=np.nonzero(np.abs(s)>.006)[0];s=s[max(0,z[0]-int(.05*sr)):z[-1]+int(.12*sr)];o+=[s,np.zeros(int(g*sr+.12*sr),'f4')];print(x,round(sum(map(len,o))/sr,1))
o=np.concatenate(o);subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-af','loudnorm=I=-16:TP=-1.5','-ar','48000','-b:a','192k',sys.argv[2]],input=o.tobytes())
