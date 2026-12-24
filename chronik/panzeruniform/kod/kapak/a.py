from figur import *
# 1: Das Oel macht das Wort schwarz
o=licht(grund(hx('6E7A66'),hx('4E5949'),62,.9,11),1000,620,1500,(1,1,.99),.45,.30)
f,m=mann(0,270,2048,1330,1440,seed=1); schaedel_an(f,0,270,1330/2048,0,0,gr=200); F=np.zeros((H,W,3),'f4'); M=np.zeros((H,W),'f4'); F[45:,1230:]=f[:1395]; M[45:,1230:]=m[:1395]
stelle(o,F,M,17,13); o=vignette(o,.35)
wort('WARUM',100,130,330,KNOCHEN,o,breite=1130,seed=1)
t=o.copy(); w=wort('SCHWARZ?',85,560,400,hx('08080A'),t,breite=1360,seed=2,sp=.06,dreh=1.2); d=oel(o,w,7,9,520,xb=(60,1020)); g=np.maximum(w,d); ueber(o,KNOCHEN,schein(g,17,.22,4)); nass(o,g)
speichern(o,K+'A.jpg')
