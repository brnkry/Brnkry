"""python3 film_ab.py MODEL NB CIKTI : film parçası (F1, 56..83) için renk (DDColor); fotoğrafları Boran renklendirir. Üniforma alan grisi, dudak ve ten yumuşak."""
import sys,cv2,numpy as np,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import ddcolor as D
MO,NB,OUT=sys.argv[1:4]; s=D.netz(MO); blur=lambda a,q:cv2.GaussianBlur(a,(0,0),q)
def norm(g,k=.88): a,b=np.percentile(g,(1,99.4)); return np.clip((g.astype('f4')-a)/(b-a),0,1)**k*255
def korr(ab,g,feld=(-3.,5.)):   # mor/mavi koyu kumaş -> alan grisi; ten ve dudak sınırlanır
    a,b=ab[...,0],ab[...,1]; L=blur(g/255.,2); w=np.clip((7-b)/7,0,1)*np.clip((.72-L)/.12,0,1); w=blur(w,2.5)[...,None]; ab=ab*(1-w)+np.float32(feld)*w*np.clip(L*3,.25,1)[...,None]
    a=ab[...,0]; a=np.where(a>13,13+7*np.tanh((a-13)/14),a); return np.dstack([a*.92,ab[...,1]*.95])
v=cv2.VideoCapture(NB+'/PAKET/film/F1_Skorzeny_nah1.mp4'); fr=[]
while 1:
    ok,x=v.read()
    if not ok: break
    fr.append(cv2.cvtColor(x,6))
U=[int(n) for n in open(OUT+'/einzel.txt').read().split()]; G=[norm(fr[i]) for i in U]; h,w=G[0].shape; Y,X=np.mgrid[0:h,0:w].astype('f4'); dis=cv2.DISOpticalFlow_create(1)
C=[korr(D.ab(s,g,256),g) for g in G]; B={}   # her kare kendi rengini alır, komşularla hareket boyunca ortalanır (titreme olmaz)
for i,n in enumerate(U):
    R=[]
    for j in range(max(0,i-5),min(len(U),i+6)):
        if j==i: R.append(C[i]); continue
        f=blur(dis.calc(G[i].astype('u1'),G[j].astype('u1'),None),3); R.append(cv2.remap(C[j],X+f[...,0],Y+f[...,1],1,borderMode=1))
    B[str(n)]=blur(.5*np.median(R,0).astype('f4')+.5*np.mean(R,0).astype('f4'),1.)[48:334,90:599].astype('f2')
np.savez_compressed(OUT+'/film_ab2.npz',**B); cv2.imwrite(OUT+'/film_c.jpg',np.hstack([D.farbe(G[i][48:334,90:599],B[str(U[i])]) for i in (0,8,20)])*255)
