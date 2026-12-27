"""film_echt.py sonrası: python3 spur_echt.py GIR_ESKI GIR_YENI   yara takibini yeni karelerde yoğun akışla zincirler (tene yapışık), derinlik ve rengi taşır"""
import cv2,numpy as np,sys,shutil
G1,G2=sys.argv[1:3]; b=lambda a,s:cv2.GaussianBlur(a,(0,0),s); A0=[int(n) for n in open(G1+'/einzel.txt').read().split() if int(n)>=8]; SP=np.load(G1+'/spur.npy'); TI=np.load(G1+'/tiefe.npy',mmap_mode='r'); Z=np.load(G1+'/film_ab2.npz')
ID=[int(n) for n in open(G2+'/einzel.txt').read().split()]; Q=np.load(G2+'/quelle.npy'); ix={n:i for i,n in enumerate(A0)}; L=lambda q,g:g(int(q[0]))*(1-q[2])+g(int(q[1]))*q[2]
I0=np.array([L(q,lambda n:SP[ix[n]]) for q in Q]); np.save(G2+'/tiefe.npy',np.array([L(q,lambda n:np.asarray(TI[ix[n]],'f4')) for q in Q]).astype(TI.dtype))
ab=np.array([L(q,lambda n:Z[str(n)].astype('f4')) for q in Q]); np.savez(G2+'/film_ab2.npz',**{str(n):ab[i] for i,n in enumerate(ID)}); shutil.copy(G1+'/kapak_e.png',G2)
E=[cv2.resize(cv2.imread(f'{G2}/e2/{n:02d}.png',0),(960,540),interpolation=3) for n in ID]; hp=lambda x:np.clip((b(x.astype('f4'),1)-b(x.astype('f4'),12))*5+128,0,255).astype('u1'); P=[hp(x) for x in E]
R=ID.index(56); m=np.zeros((540,960),'u1'); cv2.fillPoly(m,[np.int32([(385,300),(440,225),(560,205),(600,250),(600,340),(560,430),(470,440),(405,380)])],255); h=lambda a:np.vstack([a,[0,0,1]]); D=cv2.DISOpticalFlow_create(2)
def schritt(i,j,A):   # benzeşim i->j, yanak maskesi içinde binlerce noktadan
    f=D.calc(P[i],P[j],None); g=D.calc(P[j],P[i],None); M=cv2.warpAffine(m,A,(960,540)); y,x=np.where(M>128); y,x=y[::7],x[::7]; p=np.float32(np.c_[x,y]); q=p+f[y,x]; r=cv2.remap(g,q[:,0],q[:,1],1).reshape(-1,2); k=np.hypot(*(r+f[y,x]).T)<.8; T,inl=cv2.estimateAffine2D(p[k],q[k],ransacReprojThreshold=1.2); return T,inl.mean(),k.mean()
C=[None]*len(E); C[R]=I0[R].astype('f8')
for rng,st in ((range(R+1,len(E)),-1),(range(R-1,-1,-1),1)):
    for i in rng: T,a,k=schritt(i+st,i,C[i+st]); C[i]=(h(T)@h(C[i+st]))[:2]; print(ID[i],round(float(a),2),round(float(k),2),end=' | ')
C=np.array(C); B=np.float64([(424,334),(534,295),(480,400)]); pt=lambda A:np.array([B@a[:,:2].T+a[:,2] for a in A]); dc,di=pt(C),pt(I0); d=di-dc; print('\nzincir-ECC fark (px, 1920)',np.round(np.abs(d*2).max((1,2)),1).tolist())
n=np.arange(len(E)); g=np.array([np.exp(-.5*((n-i)/7)**2) for i in n]); g/=g.sum(1,keepdims=True); F=dc+np.einsum('ij,jkl->ikl',g,d); F-= (F[R]-B); A=np.array([cv2.getAffineTransform(B.astype('f4'),F[i].astype('f4')) for i in n]); np.save(G2+'/spur.npy',A); print('ivme',np.round(np.abs(np.diff(F.mean(1)*2,2,axis=0)).max(1),1).tolist())
al=[cv2.warpAffine(E[i],A[i],(960,540),flags=1|cv2.WARP_INVERSE_MAP) for i in n]; ref=b(al[R].astype('f4'),1)[m>0]; print('korelasyon',[round(float(np.corrcoef(b(x.astype('f4'),1)[m>0],ref)[0,1]),3) for x in al])
# renk: her karenin rengi komşularından akışla taşınıp ortalanır (ara kareler yalnızca komşudan): dudak ve ten renk değiştirmez
h2,w2=ab.shape[1:3]; Y,X=np.mgrid[0:540,0:960].astype('f4'); AF=[cv2.resize(a,(960,540)) for a in ab]; aus={}
for i in n:
    J=[j for j in range(i-4,i+5) if 0<=j<len(E) and (ID[j]<100 or len(E)<3)]; s=0; g_=0
    for j in J:
        f=b(D.calc(P[i],P[j],None),2) if j!=i else np.zeros((540,960,2),'f4'); x=cv2.remap(E[j],X+f[...,0],Y+f[...,1],1,borderMode=1); k=(np.exp(-.5*((j-i)/2.2)**2)*(.05+np.exp(-(b(np.abs(x.astype('f4')-E[i]),2)/14)**2)))[...,None]; s=s+cv2.remap(AF[j],X+f[...,0],Y+f[...,1],1,borderMode=1)*k; g_=g_+k
    aus[str(ID[i])]=cv2.resize(s/g_,(w2,h2),interpolation=3)
np.savez(G2+'/film_ab2.npz',**aus)
