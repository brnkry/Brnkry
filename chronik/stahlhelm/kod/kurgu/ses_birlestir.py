"""Jon'un beş parçasını cümle nefesleri ve bölüm boşluklarıyla birleştirir -> stimme.wav + zaman.json"""
import json,subprocess,numpy as np
sr=48000;W=json.load(open('w.json'))
A=[np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{i}.mp3','-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,'f4').copy() for i in range(5)]
KAP=['Als der Erste Weltkrieg begann,','Den Anfang machte Frankreich.','Was der Nackenschirm bewirkt,','Im Sommer 1935 bekam','Nach dem Krieg wurden']
env=lambda x:np.sqrt(np.convolve(x**2,np.ones(960)/960,'same'))
out=[np.zeros(int(.5*sr),'f4')];pos=.5;Z=[]
for i,(a,w) in enumerate(zip(A,W)):
    e=env(a);t0=max(0,w[0][1]-.0);k=int(t0*sr);   # Beginn: erste Energie nach dem Stil-Tag
    s=np.nonzero(e[:int((w[0][2]+.4)*sr)]>.012)[0];k=max(0,s[0]-int(.06*sr));cut=[k];g=[]
    for j in range(len(w)-1):
        if w[j][0][-1] in '.!' and not w[j][0][:-1].isdigit() or (w[j][0][-1]=='.' and w[j][0][:-1].isdigit() and len(w[j][0])>=5 and w[j+1][0][0].isupper()):
            x0,x1=int((w[j][1]+.12)*sr),int((w[j+1][2]-.02)*sr);x0=max(x0,int((w[j][2]-.45)*sr));q=x0+int(np.argmin(e[x0:x1]));cut.append(q);ph=' '.join(v[0] for v in w[j+1:j+6]);g.append(1.5 if any(ph.startswith(c) for c in KAP) else .30)
    cut.append(len(a));off=[]
    for n in range(len(cut)-1):
        seg=a[cut[n]:cut[n+1]].copy();f=240;seg[:f]*=np.linspace(0,1,f);seg[-f:]*=np.linspace(1,0,f);off.append((cut[n]/sr,cut[n+1]/sr,pos));out.append(seg);pos+=len(seg)/sr
        if n<len(g):out.append(np.zeros(int(g[n]*sr),'f4'));pos+=int(g[n]*sr)/sr
    for v,b,c in w:
        o=[o for o in off if b<o[1]-.005][0];Z.append([v,round(max(b,o[0])-o[0]+o[2],3)])
    if i<4:out.append(np.zeros(int(1.5*sr),'f4'));pos+=1.5
o=np.concatenate(out);print(len(o)/sr,len(Z),len(open('/home/user/Brnkry/chronik/stahlhelm/script_de.txt').read().split()));assert all(b[1]>=a[1] for a,b in zip(Z,Z[1:]))
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(sr),'-ac','1','-i','-','stimme.wav'],input=o.tobytes());json.dump(Z,open('/home/user/Brnkry/chronik/stahlhelm/kod/kurgu/zaman.json','w'),ensure_ascii=False)
json.dump(len(o)/sr,open('dauer.json','w'))
