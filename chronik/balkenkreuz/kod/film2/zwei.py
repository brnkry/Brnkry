import sys,cv2,numpy as np
sys.path.insert(0,'/home/user/Brnkry/chronik/balkenkreuz/kod/film')
from foto import Foto
rng=np.random.default_rng(2)
def grade(o,vig=.34,lift=1.):
    o=o.astype('f4'); g=o.mean(2,keepdims=True); o=g+(o-g)*.92; o=np.clip(o,0,1); o=o*(.90+.10*o)*np.array([1.02,1.,.985],'f4')
    Y,X=np.mgrid[-1:1:1080j,-1:1:1920j]; o=o*np.clip(1-vig*np.clip(np.hypot(X*.95,Y*.85)-.5,0,1)**1.3,0,1)[...,None]
    return (np.clip(o+cv2.GaussianBlur(rng.standard_normal((1080,1920)).astype('f4'),(0,0),.7)[...,None]*.010,0,1)*255).astype('u1')
v=cv2.VideoCapture('/tmp/claude-0/s/732440802147/scratchpad/bk_mat/up1/05_neues_Kreuz_114_renkli.mp4'); v.set(1,92); a=v.read()[1].astype('f4')/255
cv2.imwrite('1_klip.png',grade(a,.25))
F=Foto('T34',(.46,.46,.92),(.40,.38,.66),tx=(90,-90),dol=(-.05,.20),fo=.5,un=(9,9),li=.15)
B=[grade(F.bild(p)[0]) for p in (0,.75,1)]
cv2.imwrite('2_foto3d.png',B[1]); cv2.imwrite('p.jpg',np.hstack([cv2.resize(b,(960,540),interpolation=3) for b in (B[0],B[2])]))
