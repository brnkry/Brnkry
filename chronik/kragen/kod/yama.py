# python3 yama.py "0-116,116-160" TOPLAM ses.wav cikti.mp4 : p<A>.mp4 parçalarını seg listesine (l.txt) yerleştirir
import subprocess,sys
P=[tuple(map(int,x.split('-'))) for x in sys.argv[1].split(',')]; N=int(sys.argv[2]); subprocess.run('ffmpeg -v error -y -f concat -i l.txt -c copy v.mp4',shell=True,check=True)
inp=['-i','v.mp4']; f=[]; lab=''; c=j=0
def seg(a,b):
    global j,lab
    if b>a: f.append(f'[0:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[s{j}]'); lab+=f'[s{j}]'; j+=1
for i,(a,b) in enumerate(P): seg(c,a); inp+=['-i',f'p{a}.mp4']; f.append(f'[{i+1}:v]setpts=PTS-STARTPTS[s{j}]'); lab+=f'[s{j}]'; j+=1; c=b
seg(c,N)
subprocess.run(['ffmpeg','-v','error','-y',*inp,'-i',sys.argv[3],'-filter_complex',';'.join(f)+f';{lab}concat=n={j}:v=1,setpts=N/25/TB[v]','-map','[v]','-map',f'{len(P)+1}:a','-r','25','-c:v','libx264','-preset','medium','-crf','20','-maxrate','18M','-bufsize','30M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',sys.argv[4]],check=True)
