# kapak = giriş videosunun ilk karesi + yazı: python3 kapak_portre.py ILK_KARE.png Quarterback.otf CIKTIKLASORU
import sys,os
a,f,o=sys.argv[1:4]; K0=os.path.dirname(os.path.abspath(__file__)); s=open(K0+'/kapak_narben.py').read().split('# 1: Skorzeny')[0].replace('__file__','DATEI'); DATEI=K0+'/x'; sys.argv=['x','.',f,o]; exec(s)
c=cv2.resize(cv2.imread(a),(W,H),interpolation=2).astype('f4')/255
c=c*(1-.25*np.clip((760-X)/500,0,1))[...,None]; c,_,_=schrift(c,'WARUM',110,430,150,WEISS); c=balken(c,'NARBEN?',110,680,128); ende(c,'Kapak_Portre')
