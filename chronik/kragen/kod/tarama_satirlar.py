import sys,json
import numpy as np
from PIL import Image,ImageDraw
im=Image.open(sys.argv[1]).convert('L');a=np.asarray(im).astype(float)
H,W=a.shape
x0,x1=int(W*0.08),int(W*0.95)
bg=np.percentile(a[:,x0:x1],90,axis=1,keepdims=True)
ink=(a[:,x0:x1]<bg-60).sum(1)
on=ink>W*0.01
lines=[];y=0
while y<H:
    if on[y]:
        s=y
        while y<H and on[y]: y+=1
        if y-s>=6: lines.append([s,y])
    y+=1
res=[]
for s,e in lines:
    cols=np.where((a[s:e,x0:x1]<bg[s:e]-60).sum(0)>0)[0]
    res.append([ (x0+cols.min())/W, s/H, (x0+cols.max())/W, e/H])
json.dump(res,open(sys.argv[2],'w'))
d=im.convert('RGB');dr=ImageDraw.Draw(d)
for i,(l,t,r,b) in enumerate(res):
    dr.rectangle([l*W,t*H,r*W,b*H],outline=(255,0,0));dr.text((5,t*H),str(i),fill=(255,0,0))
d.save(sys.argv[3])
print(len(res))
