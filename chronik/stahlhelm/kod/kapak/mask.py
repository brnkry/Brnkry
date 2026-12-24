import cv2, numpy as np, sys
k=sys.argv[1]; p=cv2.imread(f'{k}.png',-1); im=p[...,:3]; a=p[...,3]/255.; h,w=a.shape; S=768
s=cv2.resize(im,(S,S),interpolation=cv2.INTER_AREA); b=cv2.resize(a.astype('f4'),(S,S)); L=cv2.GaussianBlur(s,(0,0),1.5).max(2)
z=np.full((S,S),cv2.GC_PR_BGD,'u1'); z[L>38]=cv2.GC_PR_FGD; z[(b>.85)&(L>25)]=cv2.GC_FGD
d=(L<30).astype('u1'); n,lb=cv2.connectedComponents(d); kenar=set(lb[0,:])|set(lb[:420,-1])|set(lb[:420,0]); kenar.discard(0); z[np.isin(lb,list(kenar))&(cv2.erode(d,np.ones((9,9)))>0)&(b<.5)]=cv2.GC_BGD
cv2.grabCut(s,z,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); m=((z==1)|(z==3)).astype('u1')
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((13,13))); n,lb,st,_=cv2.connectedComponentsWithStats(m); m=(lb==1+st[1:,4].argmax()).astype('u1')
q=cv2.copyMakeBorder(m,1,1,1,1,cv2.BORDER_CONSTANT); q=1-q; n,lb=cv2.connectedComponents(q); m=1-(lb[1:-1,1:-1]==lb[0,0]).astype('u1')*(1); m=(m>0).astype('f4')
M=cv2.resize(cv2.GaussianBlur(m,(0,0),1.6),(w,h),interpolation=cv2.INTER_CUBIC); M=np.clip((M-.42)/.35,0,1)
cv2.imwrite(f'{k}m.png',np.dstack([im,(M*255).astype('u1')]))
