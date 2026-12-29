"""Rosastich entfernen (Wand als Weiß): python3 -I weissabgleich.py EIN AUS x y w h"""
import sys,cv2,numpy as np
i=cv2.imread(sys.argv[1]).astype('f4')/255; x,y,w,h=map(int,sys.argv[3:7]); L=cv2.cvtColor(i,cv2.COLOR_BGR2Lab); a,b=[np.median(L[y:y+h,x:x+w,c]) for c in (1,2)]; print(a,b); L[...,1]-=a*.85; L[...,2]-=(b-3)*.85; cv2.imwrite(sys.argv[2],(cv2.cvtColor(L,cv2.COLOR_Lab2BGR)*255).clip(0,255))
