from figur import *
# 2: Der Totenkopf vom Kragenspiegel, davor ein echter Panzer
o=licht(grund(hx('2A2C30'),hx('17181B'),62,.9,21),1800,560,900,(.97,1,1.05),1.0,.35)
o=licht(grund(hx('5A6652'),hx('414B3E'),62,.9,21),1850,420,1000,(1,1,.99),.7,.45)
p=np.zeros((H,W),'u1'); P=np.int32([(1405,-80),(2420,-80),(2510,1500),(1300,1500)]); cv2.fillPoly(p,[P],255,16); p=verzug(p.astype('f4')/255,5,30,3,1.5); ueber(o,TINTE,schein(p,50,.12,5)); ueber(o,ROSA*.93,schein(p,34,.05,6)); ueber(o,TINTE,schein(p,8,.05,7)); ueber(o,licht(grund(hx('24262A'),hx('121316'),62,.9,22),1880,420,700,(1,1,1.03),.9,.25),p)
a,d=schaedel(1890,500,960,0); yy,xx=np.mgrid[0:H,0:W].astype('f4'); lv=.98-((xx-1770)/620)**2*.75-((yy-300)/760)**2*.55
for x,y,r,t in ((1735,440,175,.16),(2045,440,175,.16),(1650,620,120,.25),(2130,620,120,.25),(1890,300,60,.05)): lv-=t*np.exp(-((xx-x)**2+(yy-y)**2)/r**2)
fl=flaeche(np.clip(lv,0,1),[hx('565B5E'),hx('8A8E8C'),hx('BBB9AE'),hx('DDD6C2'),KNOCHEN],[.28,.46,.62,.76],3,62,.09)
ueber(o,TINTE,schein(np.maximum(a,d),24,.25)); ueber(o,fl,a); ueber(o,hx('0A0A0C'),np.clip(d,0,1))
f,m=panzer('09',210,60,.80,1130,870,sch=(.13,.25,.40,.58)); stelle(o,f,m,14,9); o=vignette(o,.4)
wort('WARUM',80,190,370,KNOCHEN,o,breite=960,seed=1); wort('TOTENKOPF?',80,650,390,hx('C22A22'),o,breite=1190,seed=2,dunkel=hx('8E1A16'))
speichern(o,K+'B.jpg')
