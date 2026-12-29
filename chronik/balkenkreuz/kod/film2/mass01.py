"""Misst das weisse Kreuz in Klip 01 genau (Mitte, Breite, Hoehe) und glaettet: mass01.json"""
import cv2,json,numpy as np
from scipy.signal import savgol_filter
v=cv2.VideoCapture('/root/.claude/uploads/20fcd4ae-a45e-586b-9e5a-d5e860e017bc/9b3cf513-download.mp4'); S=json.load(open('spur01.json'))['1']; R=[]
def kante(p,lo,hi):                                       # Kanten eines Profils auf halber Hoehe, unter Pixelgenauigkeit
    m=(p.max()+np.percentile(p,20))/2; i=np.where(p>m)[0]; a,b=i[0],i[-1]; f=lambda i,j:i+(m-p[i])/(p[j]-p[i]+1e-9)*(j-i); return lo+(f(a-1,a) if a else 0.), lo+(f(b+1,b) if b<len(p)-1 else b)
for i in range(145):
    f=v.read()[1].astype('f4').min(2); x,y,w=S[i]; g=cv2.GaussianBlur(f,(0,0),.7); q=w*.78; X0,Y0=int(x-q),int(y-w*.62)
    # Laengsbalken: Spalten um die Mitte; Querbalken: Zeilen um die Mitte
    c=int(round(x)); r=int(round(y)); u0,u1=kante(g[Y0:int(y+w*.62)+1,c-4:c+4].mean(1),Y0,0); m=(u0+u1)/2; s=int(round(m)); a,b=kante(np.sort(g[s-3:s+4,X0:int(x+q)+1],0)[3:].mean(0),X0,0); R.append([(a+b)/2,m,b-a,u1-u0])
R=np.array(R); 
from scipy.ndimage import median_filter
t=np.arange(145.); G=np.zeros_like(R)                     # gleitende Ausgleichskurve, Ausreisser zaehlen nicht
gut=(R[:,2]>46)&(R[:,3]>36)&(R[:,3]/R[:,2]<.90)
for c in range(4):
    g=gut.copy()
    for _ in range(3):
        for k in range(145):
            w=np.exp(-((t-t[k])/8)**2)*g; G[k,c]=np.polyval(np.polyfit(t[w>1e-3]-t[k],R[w>1e-3,c],2,w=np.sqrt(w[w>1e-3])),0)
        g=gut&(np.abs(R[:,c]-G[:,c])<1.2)
json.dump(np.round(G,2).tolist(),open('mass01.json','w'))
for i in (0,14,30,42,48,56,66,72,100,120,136,142,144): print(i,R[i].round(1),G[i].round(1))
