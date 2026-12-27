# yazılı kapak taslağı: python3 kapak_taslak.py A_ilk_kare.png B_ilk_kare.png Quarterback.otf CIKTI
import sys,os
a,b,f,o=sys.argv[1:5]; K0=os.path.dirname(os.path.abspath(__file__)); s=open(K0+'/kapak_narben.py').read().split('# 1: Skorzeny')[0].replace('__file__','DATEI'); DATEI=K0+'/x'; sys.argv=['x','.',f,o]; exec(s)
lade=lambda p:cv2.resize(cv2.imread(p),(W,H),interpolation=2).astype('f4')/255
c=lade(a); c=c*(1-.62*np.clip((X-1500)/500,0,1))[...,None]; c,_,_=schrift(c,'WARUM',1690,440,150,WEISS); c=balken(c,'NARBEN?',1690,690,128); ende(c,'Kapak_Taslak_A')
c=lade(b); c,_,_=schrift(c,'WARUM',84,430,190,WEISS); c=balken(c,'NARBEN?',84,712,165); ende(c,'Kapak_Taslak_B')
