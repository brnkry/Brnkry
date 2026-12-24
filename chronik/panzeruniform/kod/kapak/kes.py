"""Freisteller fuer die Kapaks: python3 kes.py ARBEITSORDNER ARS_ORDNER"""
import cv2,numpy as np,glob,sys
K,A=sys.argv[1:3]; O=K+'/kd/'
f=cv2.imread(K+'/farbe.jpg'); p=np.load(K+'/mk.npz')['person']; cv2.imwrite(O+'p08.png',np.dstack([f,p]))
f=cv2.imread(glob.glob(A+'/03_*')[0]); m=cv2.imread(K+'/m03.png',0); m=np.clip((cv2.GaussianBlur(m,(0,0),1.5).astype('f4')/255-.4)*7+.5,0,1); cv2.imwrite(O+'p03.png',np.dstack([f,(m*255).astype('u1')]))
f=cv2.imread(glob.glob(A+'/Metal_skull*')[0]); r=(940,420,780,770); m=np.zeros(f.shape[:2],'u1'); cv2.grabCut(f,m,r,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_RECT); a=((m==1)|(m==3)).astype('u1')*255
a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((9,9))); c,_=cv2.findContours(a,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); a[:]=0; cv2.drawContours(a,[max(c,key=cv2.contourArea)],-1,255,-1); a=cv2.GaussianBlur(a,(0,0),2); x,y,w,h=r; cv2.imwrite(O+'schaedel.png',np.dstack([f,a])[y-10:y+h+10,x-10:x+w+10]); cv2.imwrite(O+'tuch.png',f)
