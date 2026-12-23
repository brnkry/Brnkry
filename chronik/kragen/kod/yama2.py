import subprocess
P=[tuple(map(int,l.split())) for l in open('y.txt')]; subprocess.run('ffmpeg -v error -y -f concat -i l.txt -c copy v.mp4',shell=True,check=True)
S=[];c=0
for a,b in P: S+=[(0,c,a),(a,a,b)]; c=b
S.append((0,c,2160)); f=[];inp=['-i','v.mp4'];k=1;n=len(P)+1;f.append(f'[0:v]split={n}'+''.join(f'[q{i}]' for i in range(n)));j=0
for i,(src,a,b) in enumerate(S):
    if i%2==0: f.append(f'[q{j}]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[s{i}]');j+=1
    else: inp+=['-i',f'y/{src}.mp4'];f.append(f'[{k}:v]setpts=PTS-STARTPTS[s{i}]');k+=1
subprocess.run(['ffmpeg','-v','error','-y',*inp,'-i','ses.wav','-filter_complex',';'.join(f)+';'+''.join(f'[s{i}]' for i in range(len(S)))+f'concat=n={len(S)}:v=1,setpts=N/25/TB[v]','-map','[v]','-map',f'{k}:a','-r','25','-c:v','libx264','-preset','medium','-crf','20','-maxrate','18M','-bufsize','30M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','kragen_teil2_v1.mp4'],check=True)
import numpy as np
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','kragen_teil2_v1.mp4','-vf','scale=160:90,format=gray','-f','rawvideo','-'],capture_output=True).stdout,np.uint8).reshape(-1,90,160).astype(float)
d=np.abs(np.diff(a,axis=0)).mean((1,2)); m=np.array([np.median(d[max(0,i-6):i+7]) for i in range(len(d))]); print(len(a),'sicrama',[(round((i+1)/25,2),float(round(d[i],1))) for i in range(len(d)) if d[i]>3 and d[i]>2.2*m[i]])
