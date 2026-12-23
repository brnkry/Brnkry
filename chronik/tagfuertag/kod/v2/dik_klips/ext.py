import json,subprocess,cv2,numpy as np,os
SRC={'470':'../dl/ufa470.mkv','471':'k471/u471.mkv','472':'../dl2/u472/u472.mkv','war':'kwar/war.mp4'}
R={**json.load(open('reg0.json')),**json.load(open('reg1.json'))}
PP={p['nm']:p for p in sum((json.load(open(f'fbx{i}.json')) for i in range(3)),[])}
o=[]
import sys
for n,d in list(R.items())[int(sys.argv[1])::3]:
    if min(r[1] for r in d['r'])<.9:continue
    p=PP[n];s=d['src'];st=np.mean([r[2]-(r[0]-p['a']) for r in d['r']])
    cr={'470':'700:525:10:10','471':'720:540:0:2','472':'720:540:0:2','war':'496:372:179:0'}[s]
    if n=='pz5':cr='720:540:0:2'
    if n in('bigben','cham2','athenia') : st=d['r'][0][2]-(d['r'][0][0]-p['a'])
    M=1.2;t0=max(0,st-M)
    raw=subprocess.run(['ffmpeg','-v','error','-ss',f'{t0:.3f}','-i',SRC[s],'-t',f"{p['b']-p['a']+2*M:.3f}",'-vf',f'crop={cr},fps=25,scale=720:540:flags=lanczos,format=gray','-f','rawvideo','-'],check=True,stdout=-1).stdout
    A0=np.frombuffer(raw,np.uint8).reshape(-1,540,720);B=np.memmap(f'../w1d/arch_film/{n}.raw',np.uint8,'r').reshape(-1,540,720)
    sm=lambda x:cv2.resize(x,(180,135),interpolation=3).astype(float).ravel()
    I=[int(len(B)*u) for u in(.18,.35,.5,.65,.82)];Bs=[sm(B[i]) for i in I];As=[sm(x) for x in A0]
    sc=[np.mean([np.corrcoef(b,As[i+k])[0,1] for i,b in zip(I,Bs)]) for k in range(0,len(A0)-len(B)+1)];k=int(np.argmax(sc))
    x=np.concatenate([As[i+k] for i in I]);y=(np.concatenate(Bs)/255-.5)/1.12*255+127.5
    pa,pb=np.percentile(x,(3,50,97)),np.percentile(y,(3,50,97));g=(pb[2]-pb[0])/max(1,pa[2]-pa[0]);A=np.clip((A0[k:k+len(B)].astype(np.float32)-pa[0])*g+pb[0],0,255).astype(np.uint8)
    A.tofile(f'../w1d/arch/{n}.raw');print(n,s,k-30,round(sc[k],3),round(g,2),flush=True)
    i=len(B)//2;o.append(np.hstack([B[i][::2,::2],A[min(i,len(A)-1)][::2,::2]]))
while len(o)%4:o.append(o[0]*0)
cv2.imwrite(f'ext{sys.argv[1]}.jpg',np.vstack([np.hstack(o[i:i+4]) for i in range(0,len(o),4)]))

# aus dem Film genommene Klips: Kontrast des Renderers vorab zurückrechnen
if sys.argv[1]=='0':
    for n in('cav','london','paris','evac','muss','fr','navy','roos','reich','frs'):
        B=np.fromfile(f'../w1d/arch_film/{n}.raw',np.uint8);((B.astype(np.float32)-127.5)/1.12+127.5).astype(np.uint8).tofile(f'../w1d/arch/{n}.raw')
