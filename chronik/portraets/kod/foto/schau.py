"""Bewegungstest: python3 schau.py name [x y b dx dy dz ebene ...] -> /dev/shm/an/s_name.jpg (6 Kamerastände)"""
import sys,os; sys.path.insert(0,'/home/user/Brnkry/chronik/portraets/kod/kino'); os.environ.setdefault('SKAL','.4'); from foto import *
def test(n,L,aus=None,**k):
    F=Foto(n); V=[]
    for (x,y,b,p,e) in L: K=F.blick(x,y,b,p,e); kamera(K,1.); start(A,(1,0,1)); F(**k); linse(A,blende=0,mblur=0); V.append(film(A,3,glanz=.0,strich=0,vig=0)[...,::-1].copy())
    cv2.imwrite(aus or f'/dev/shm/an/s_{n}.jpg',np.hstack(V),[1,88])
if __name__=='__main__':
    n=sys.argv[1]; x,y,b,d=[float(v) for v in(sys.argv[2:6] if len(sys.argv)>5 else(.5,.5,1.,.15))]; e=sys.argv[6] if len(sys.argv)>6 else 'hg'
    test(n,[(x,y,b,(0,0,0),e),(x,y,b,(-d,0,0),e),(x,y,b,(d,0,0),e),(x,y,b,(0,d*.6,0),e),(x,y,b,(0,0,-d*1.6),e),(x,y,b*.62,(d*.7,0,-d),e)])
