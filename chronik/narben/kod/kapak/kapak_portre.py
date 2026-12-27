# kapak = giriş videosunun ilk karesi + yazı: python3 kapak_portre.py ILK_KARE.png Quarterback.otf CIKTIKLASORU
import sys,os
a,f,o=sys.argv[1:4]; K0=os.path.dirname(os.path.abspath(__file__)); s=open(K0+'/kapak_narben.py').read().split('# 1: Skorzeny')[0].replace('__file__','DATEI'); DATEI=K0+'/x'; sys.argv=['x','.',f,o]; exec(s)
c=cv2.resize(cv2.imread(a),(W,H),interpolation=2).astype('f4')/255
c=c*(1-.25*np.clip((760-X)/500,0,1))[...,None]; c,_,_=schrift(c,'WARUM',78,478,166,WEISS); c=balken(c,'NARBEN?',82,704,143)
c0=c.copy(); AKZ=(.24,.08,.90); globals()['AKZ']=AKZ      # Woche kapaklarının kırmızısı
ende(c0,'Kapak_Portre_ohne_Pfeil'); c=pfeil(c,(2430,1215),(2350,960),(2092,802),18,32,84); ende(c,'Kapak_Portre')
