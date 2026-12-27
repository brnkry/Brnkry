# kapak = giriş videosunun ilk karesi + yazı: python3 kapak_giris.py ILK_KARE.png Quarterback.otf CIKTIKLASORU
import sys,os
a,f,o=sys.argv[1:4]; K0=os.path.dirname(os.path.abspath(__file__)); s=open(K0+'/kapak_narben.py').read().split('# 1: Skorzeny')[0].replace('__file__','DATEI'); DATEI=K0+'/x'; sys.argv=['x','.',f,o]; exec(s)
c=cv2.resize(cv2.imread(a),(W,H),interpolation=2).astype('f4')/255
c=c*(1-.62*np.clip((X-1500)/500,0,1))[...,None]; c,_,_=schrift(c,'WARUM',1720,440,150,WEISS); c=balken(c,'NARBEN?',1720,690,128); ende(c,'Kapak_Giris')
