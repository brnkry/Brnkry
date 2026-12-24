from stil import *
import sys
K='/tmp/claude-0/s/732440802147/scratchpad/pz/kap/'
g=cv2.imread('/home/user/Brnkry/chronik/panzeruniform/gorsel/renkli/08_Offizier_Portraet_1941_sw_hd.jpg',0); m=cv2.imread(K+'m08.png',0)
g=g[100:2700]; m=m[100:2700].astype('f4')/255; q=g.copy()
for _ in range(3): q=cv2.bilateralFilter(q,15,28,14)
q=q.astype('f4')/255
o=flaeche(q,[hx('17131C'),hx('5A4632'),hx('A87B45'),hx('E0A95C'),hx('F6D18E')],[.27,.42,.56,.70],1)
ueber(o,TINTE,linien(q,3.5,.018,1.8,2,42)); bg=grund(hx('4C5A48'),hx('38443A'),h=o.shape[0],w=o.shape[1]); mm=(m>.5).astype('f4'); ueber(bg,TINTE,schein(mm,26,.15)); ueber(bg,o,mm); cv2.imwrite(K+'t.jpg',cv2.resize((papier(bg).clip(0,1)[...,::-1]*255).astype('u1'),None,fx=.6,fy=.6,interpolation=3))
