import json,cv2,numpy as np,sys
cv2.setNumThreads(1)
SRC={'470':'../dl/ufa470.mkv','471':'k471/u471.mkv','472':'../dl2/u472/u472.mkv','war':'kwar/war.mp4'}
R={s:json.load(open(f'es_{s}.json')) for s in SRC}
PP=sum((json.load(open(f'fbx{i}.json')) for i in range(3)),[]);PP.sort(key=lambda p:p['a'])
out={};caps={s:cv2.VideoCapture(f) for s,f in SRC.items()};film=cv2.VideoCapture('w1.mp4')
SK=('cav','paris','evac','fr','muss','roos')
for p in PP[int(sys.argv[1])::2]:
    n=p['nm']
    if n in SK:continue
    s=max(SRC,key=lambda s:R[s][n+'_0'][0]+R[s][n+'_1'][0]);L=(p['b']-p['a']);res=[]
    for j,u in enumerate((.3,.6)):
        tf=p['a']+u*L;film.set(0,1000*tf);f=cv2.cvtColor(film.read()[1],6)[p['y']+2:p['y']+310,p['x']+3:p['x']+415]
        q=cv2.GaussianBlur(cv2.resize(f,None,fx=.5,fy=.5,interpolation=3),(0,0),.8)  # Panel 418x313 -> 209 breit
        t0=R[s][n+f'_{j}'][1];c=caps[s];fps=c.get(5);c.set(0,1000*max(0,t0-.7));best=(-1,)
        for i in range(int(1.4*fps)):
            ts=c.get(0)/1000;ok,g=c.read()
            if not ok:break
            g=cv2.cvtColor(g,6);H,W=g.shape;g=cv2.GaussianBlur(g,(0,0),1.6)
            for w in ((720,700,680,660,640,620,600) if s!='war' else (640,620,600,570,540,520,496,470,450)):
                k=209/w;z=cv2.resize(g,None,fx=k,fy=k,interpolation=3)
                if z.shape[0]<q.shape[0] or z.shape[1]<q.shape[1]:continue
                m=cv2.matchTemplate(z,q,5);_,r,_,l=cv2.minMaxLoc(m)
                if r>best[0]:best=(r,ts,w,(l[0]-1)/k,(l[1]-.75)/k)
        res.append((tf,)+best)
    out[n]=dict(src=s,r=res);print(n,s,[tuple(round(float(x),2) for x in r) for r in res],flush=True)
json.dump(out,open(f'reg{sys.argv[1]}.json','w'))
