import sys,json,subprocess,cv2,numpy as np
cv2.setNumThreads(1)
src,nm,crop=sys.argv[1:4]
P=sum((json.load(open(f'fbx{i}.json')) for i in range(3)),[])
TP={}
for p in P:
    F=np.memmap(f"../w1d/arch/{p['nm']}.raw",np.uint8,'r').reshape(-1,540,720)
    for j,u in enumerate((.3,.6)):
        q=cv2.resize(F[int(len(F)*u)],(96,72),interpolation=cv2.INTER_AREA);q=cv2.GaussianBlur(q,(3,3),0)[12:60,14:82];TP[p['nm'],j]=q
R={k:[-1,0,0] for k in TP};fps=3
pr=subprocess.Popen(['ffmpeg','-v','error','-threads','1','-i',src,'-vf',f'{crop}fps={fps},scale=112:84,format=gray','-f','rawvideo','-'],stdout=subprocess.PIPE)
i=0
while True:
    b=pr.stdout.read(112*84)
    if len(b)<112*84:break
    g=cv2.GaussianBlur(np.frombuffer(b,np.uint8).reshape(84,112),(3,3),0)
    if g.std()>8:
        for sc in(72,78,84):
            u=g if sc==84 else cv2.resize(g,(round(sc*4/3),sc),interpolation=cv2.INTER_AREA)
            for k,q in TP.items():
                r=float(cv2.matchTemplate(u,q,5).max())
                if r>R[k][0]:R[k]=[round(r,3),round(i/fps,2),sc]
    i+=1
json.dump({f'{k[0]}_{k[1]}':v for k,v in R.items()},open(f'es_{nm}.json','w'));print(nm,i)
