"""Kasernentor: Kratzer und Staubpunkte im Hintergrund, die der Vergrößerer zu "Insekten" gemacht hat, übermalen"""
import numpy as np,cv2,os
p='/dev/shm/kino/tor.npz'; d=dict(np.load(p)); c=d['c0'].copy(); h,w=c.shape[:2]; f=w/1987
P=[(1032,867,17),(673,893,10),(700,888,10),(800,930,9),(1216,906,10),(522,863,9),(625,409,10),(177,617,9),(916,807,8),(1028,103,14),(1130,50,12),(1642,1203,11),(1683,1546,9),(1706,987,9),(1813,944,8)]
m=np.zeros((h,w),'u1')
for x,y,r in P: cv2.circle(m,(int(x*f),int(y*f)),int(r*f),255,-1)
t=cv2.inpaint(c[:,:,:3],m,7,cv2.INPAINT_TELEA); k=cv2.GaussianBlur(m.astype('f4')/255,(0,0),2)[...,None]; c[:,:,:3]=np.clip(c[:,:,:3]*(1-k)+t*k,0,255).astype('u1'); d['c0']=c
np.savez(p+'.neu.npz',**d); os.replace(p+'.neu.npz',p); print(os.path.getsize(p))
