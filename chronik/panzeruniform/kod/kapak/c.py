from figur import *
# 3: Die Besatzung in Schwarz auf ihrem Panzer IV
KOPF=[(158,650,62),(330,405,62),(420,375,75),(530,375,62),(835,410,62),(935,405,62)]; k=1.25; o=licht(strahlen(hx('6B7278'),hx('565D63'),1000,620),900,420,1500,(.98,1,1.03),.5,.55)
f,m=panzer('03',0,275,k,0,0,[hx('0B0B0D'),hx('1D1F1F'),hx('485044'),hx('75806C'),hx('A7AE96')],(.17,.30,.48,.68),5,haut=(0,0,[(0,560),(250,300),(1000,300),(1010,560),(1130,900),(1240,1020),(1100,1030),(930,740),(700,640),(520,640),(490,900),(200,1010),(0,1010)],KOPF))
stelle(o,f,m,15,12); yy,xx=np.mgrid[0:H,0:W].astype('f4'); st=np.clip((xx-1650)/420+(rausch(H,W,70,8)*.22),0,1)*np.clip((yy-800)/260,0,1); ueber(o,grund(hx('1B1E20'),hx('2A2E30')),st); o=vignette(o,.35)
wort('NUR IM',1590,110,330,KNOCHEN,o,breite=880,seed=5); wort('PANZER',1590,520,330,hx('C22A22'),o,breite=900,seed=6,dunkel=hx('8E1A16'))
speichern(o,K+'C.jpg')
