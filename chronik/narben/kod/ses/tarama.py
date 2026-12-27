"""python3 tarama.py ses.wav.. : sessizlikler arasında tek başına kalan kısa sesler, çıtlar, uzun boşluklar, sert kesimler"""
import sys,subprocess,numpy as np
sr=48000
for f in sys.argv[1:]:
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,'f4'); h=480; n=len(x)//h
    e=10*np.log10((x[:n*h].reshape(n,h)**2).mean(1)+1e-12); a=e>-52; b=np.flatnonzero(np.diff(np.r_[0,a,0])); seg=[(b[i],b[i+1]) for i in range(0,len(b),2)]
    m=[list(seg[0])]
    for s,t in seg[1:]:
        if s-m[-1][1]<8: m[-1][1]=t
        else: m.append([s,t])
    print('==',f,round(len(x)/sr,2))
    print(' kısa tek ses:',[(round(s/100,2),round((t-s)/100,2),int(e[s:t].max())) for s,t in m if t-s<26])
    print(' boşluk>1.0:',[(round(p[1]/100,2),round((q[0]-p[1])/100,2)) for p,q in zip(m,m[1:]) if q[0]-p[1]>100])
    print(' sert kesim:',[(round(t/100,2)) for s,t in m if e[max(s,t-2):t].max()>-30 and e[min(t,n-1)]<-75],[(round(s/100,2)) for s,t in m if s>0 and e[s-1]<-100 and e[s]>-25])
    d=np.abs(np.diff(x,2)); k=np.array([d[i*h:(i+1)*h].max() for i in range(n-1)]); r=np.array([np.median(k[max(0,i-6):i+7]) for i in range(len(k))]); print(' çıt:',[(round(i/100,2),round(float(k[i]),2)) for i in np.flatnonzero((k>12*r)&(k>.05))])
