"""Tiger innen: Schläfe, Wange und Kiefer des Mannes waren grau geblieben; Hautton des Gesichts weich bis zum Ohr weiterführen (nur Farbe, Helligkeit bleibt)"""
import numpy as np,cv2,os,sys
p='/dev/shm/kino/innen.npz'; d=dict(np.load('/dev/shm/an/innen_alt.npz' if os.path.exists('/dev/shm/an/innen_alt.npz') else p)); c=d['c1'].copy(); x,y,bw,bh=d['feld1']; H=918; W=1500   # Ansicht 1500 x 918
fx=c.shape[1]/(bw*W); fy=c.shape[0]/(bh*H/float(d['feld0'][3])); X=lambda P:np.array([[(a-x*W)*fx,(b-y*H/float(d['feld0'][3]))*fy] for a,b in P],'f4')
lab=cv2.cvtColor(c[...,:3][...,::-1].copy(),cv2.COLOR_BGR2LAB).astype('f4')
s=np.zeros(c.shape[:2],'u1'); cv2.fillPoly(s,[X([(935,285),(1000,300),(1010,360),(965,400),(925,400),(920,330)]).astype('i4')],1); a0,b0=[np.median(lab[...,k][s>0]) for k in (1,2)]; print('Hautton a,b',a0-128,b0-128)
m=np.zeros(c.shape[:2],'f4'); cv2.fillPoly(m,[X([(925,252),(893,275),(868,300),(843,322),(822,328),(812,345),(822,385),(842,420),(872,455),(905,482),(935,470),(945,400),(938,320),(945,265)]).astype('i4')],1.); m=cv2.GaussianBlur(m,(0,0),13*fx)
X0,Xe=X([(812,300)])[0][0],X([(925,300)])[0][0]; g=np.clip((np.arange(c.shape[1])-X0)/(Xe-X0),0,1); m*=(.55+.45*g)[None]      # zum Ohr hin schwächer: Gegenlicht
sat=np.clip(np.hypot(lab[...,1]-128,lab[...,2]-128)/np.hypot(a0-128,b0-128),0,1); w=m*(1-sat)*float(sys.argv[1]) if len(sys.argv)>1 else m*(1-sat)*.85
lab[...,1]+=(a0-lab[...,1])*w; lab[...,2]+=(b0-lab[...,2])*w; lab[...,0]*=1-.04*w; o=cv2.cvtColor(np.clip(lab,0,255).astype('u1'),cv2.COLOR_LAB2BGR)[...,::-1]; c[...,:3]=o; d['c1']=c
np.savez(p+'.neu.npz',**d); os.replace(p+'.neu.npz',p); print('ok')
