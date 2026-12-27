"""python3 film_ab.py MODEL NB CIKTI : film parçası (F1, 56..83) ve iki fotoğraf için renk (DDColor). Üniforma alan grisi, dudak ve ten yumuşak."""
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
ref=norm(fr[56]); h,w=ref.shape; Y,X=np.mgrid[0:h,0:w].astype('f4'); dis=cv2.DISOpticalFlow_create(1); R=[]
for i in range(56,84,4):
    g=norm(fr[i]); ab=D.ab(s,g,256); f=blur(dis.calc(ref.astype('u1'),g.astype('u1'),None),4); R.append(cv2.remap(ab,X+f[...,0],Y+f[...,1],1,borderMode=1))
ab=korr(np.median(R,0).astype('f4'),ref); cv2.imwrite(OUT+'/film_c.jpg',D.farbe(ref,ab)*255)
np.savez_compressed(OUT+'/film_ab.npz',ab=cv2.resize(ab[48:334,90:599],(1280,720),interpolation=2).astype('f2'))
import shutil
def hell(n,k): p=f'{NB}/d3/{n}_e.png'; return norm(cv2.imread(p if os.path.exists(p) else f'{NB}/d3/{n}.jpg',0),k)
gr=lambda ab,g:cv2.resize(ab,g.shape[::-1],interpolation=1)
def ablegen(n,c): cv2.imwrite(f'{NB}/d3/{n}_c.jpg',c*255,[1,95]); shutil.copy(f'{NB}/d3/{n}_d.png',f'{NB}/d3/{n}_c_d.png')
g=norm(cv2.imread(f'{NB}/d3/juden06.jpg',0),.95); e=hell('juden06',.95); ablegen('juden06',D.farbe(e,gr(D.ab(s,g,256),e),1.35))
# portre: model yalnızca baş kadrajında doğal ten veriyor, perde ve kumaş nötr
p=cv2.imread(f'{NB}/d3/sk_por.jpg',0); q=blur(cv2.fastNlMeansDenoising(p,None,7,5,13),1.2).astype('f4'); A=np.zeros((*p.shape,2),'f4')+np.float32((-1,-3)); G=np.zeros(p.shape,'f4')
for (x0,y0,x1,y1) in ((170,90,820,740),(230,150,730,650)):
    c=q[y0:y1,x0:x1]; a,b=np.percentile(c,(1,99.4)); c=np.clip((c-a)/(b-a),0,1)**1.25*235; ab=korr(D.ab(s,c,256),c,(-1.,-3.)); m=np.zeros(p.shape,'f4'); m[y0+35:y1-35,x0+35:x1-35]=1; m=blur(m,14)[...,None]; t=A*0; t[y0:y1,x0:x1]=ab; A=A*(1-m*(1 if x0==170 else .6))+t*m*(1 if x0==170 else .6)
e=hell('sk_por',1.05); ablegen('sk_por',D.farbe(e,gr(A,e),1.45))
