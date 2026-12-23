import json,cv2,numpy as np,sys
v=cv2.VideoCapture('w1.mp4');out=[]
PP=[p for p in json.load(open('pan.json')) if p['k']=='clip']
for p in PP[int(sys.argv[1])::3]:
    if p['k']!='clip':continue
    a,b=p['a']+.55,p['b']-.5
    def fr(t):
        v.set(0,1000*t);return cv2.cvtColor(v.read()[1],6)
    T=[fr(a+(b-a)*u).astype(np.float32) for u in(.1,.5,.9)];best=[]
    for x in(131,731,74,788):
        s=0
        for g in T:
            for c in(x-9,x+418+9):
                col=g[185:505,c-3:c+4];s+=float((col.max(1)-np.minimum(col[:,0],col[:,-1])).mean()-col.max(1).std())
        best.append((s,x))
    best.sort(reverse=True);x=best[0][1];p['x']=x
    yb=[]
    for y in(188,130,245):
        s=0
        for g in T:
            r=g[y-13:y-5,x:x+418];s+=float((r.max(0)-np.minimum(r[0],r[-1])).mean()-r.max(0).std())
        yb.append((s,y))
    y=max(yb)[1];p['y']=y
    n=int((p['b']-p['a'])*25);F=np.memmap(f"../w1d/arch/{p['nm']}.raw",np.uint8,'w+',shape=(n,540,720));last=None
    v.set(0,1000*a);pos=a;cur=v.read()[1]
    for i in range(n):
        t=min(max(p['a']+i/25,a),b)
        while pos<t-1/60:
            ok,c=v.read();pos+=1/30
            if ok:cur=c
        F[i]=cv2.resize(cv2.cvtColor(cur,6)[y:y+312,x+1:x+417],(720,540),interpolation=cv2.INTER_CUBIC)
    out.append(p);print(p['nm'],x,y,[round(q[0]) for q in best[:2]],flush=True)
json.dump(out,open(f'fbx{sys.argv[1]}.json','w'))
S=[np.memmap(f"../w1d/arch/{p['nm']}.raw",np.uint8,'r').reshape(-1,540,720)[40][::3,::3] for p in out]
S=[cv2.putText(s.copy(),p['nm'],(4,14),0,.5,255,1) for s,p in zip(S,out)]
while len(S)%5:S.append(S[0]*0)
cv2.imwrite(f'fb{sys.argv[1]}.jpg',np.vstack([np.hstack(S[i:i+5]) for i in range(0,len(S),5)]))
