"""Foto mit Raster zum Ablesen: netz.py name x0 y0 x1 y1 schritt breite [gamma]"""
import sys,cv2,numpy as np; sys.path.insert(0,'/dev/shm/f'); import plan
n=sys.argv[1]; x0,y0,x1,y1,st=map(float,sys.argv[2:7]); br=int(sys.argv[7]); ga=float(sys.argv[8]) if len(sys.argv)>8 else 1.
P=plan.PLAN[n]; import bau; l,ab=bau.lade(n,P); i=bau.bgr(np.dstack([l,ab])).astype('u1'); h,w=i.shape[:2]; k=i[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]; k=(255*(k/255.)**ga).astype('u1'); s=br/k.shape[1]; k=cv2.resize(k,None,fx=s,fy=s,interpolation=3 if s<1 else 2)
a=np.ceil(x0/st)*st
while a<x1: x=int((a-x0)*w*s); cv2.line(k,(x,0),(x,k.shape[0]),(0,200,200),1); cv2.putText(k,f'{a:.3f}'.rstrip('0'),(x+2,13),0,.42,(0,255,255),1); a+=st
a=np.ceil(y0/st)*st
while a<y1: y=int((a-y0)*h*s); cv2.line(k,(0,y),(k.shape[1],y),(0,200,200),1); cv2.putText(k,f'{a:.3f}'.rstrip('0'),(2,y+13),0,.42,(0,255,255),1); a+=st
cv2.imwrite('/dev/shm/an/n.jpg',k); print(n,(w,h),k.shape)
