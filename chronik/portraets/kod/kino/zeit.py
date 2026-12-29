"""Echte Zeit (Jons Stimme) -> Szenenzeit der Teile 2 bis 4. Die Szenen dort sind auf geschätzte Wortzeiten gebaut (126,8 s); W(T) führt sie glatt und streng steigend auf die gesprochenen Wörter.
Teil 1 (bis 18,36 s) ist direkt in echter Zeit geschrieben. U(t) ist die Umkehrung (für die Geräusche)."""
import numpy as np
ENDE=107.0; T1=18.36; BILDER=int(round(ENDE*30))
# (gesprochen, Szenenzeit, Gewicht): 9 = Bildwechsel oder Ereignis, muss sitzen; 1 = weicher Anhalt
K=[(18.36,21.63,9),(20.70,25.05,.5),(21.60,25.68,9),(23.40,27.91,2),(25.42,30.52,1),(27.14,32.72,9),(28.66,33.57,.5),(29.64,34.69,9),(31.27,36.52,9),(32.96,38.46,1),(34.73,40.27,9),(36.75,43.33,3),(38.78,45.45,1),(39.61,46.25,9),(41.20,48.24,2),(43.24,49.60,.5),(44.60,51.24,9),(46.22,53.07,9),(47.62,55.03,9),(48.91,56.32,9),(50.0,57.62,3),(51.40,59.86,1),(52.10,60.71,6),(52.98,61.70,9),(55.20,63.42,.5),(56.84,65.81,9),(57.70,66.80,9),(62.10,72.31,9),(64.04,74.67,9),(64.82,75.52,9),(67.32,79.06,2),(68.65,80.70,9),(69.92,82.72,1),(70.56,83.46,3),(71.56,85.07,1),(72.91,86.69,9),(74.22,88.44,1),(75.18,89.58,4),(77.40,92.36,1),(78.18,93.17,9),(79.47,94.59,9),(81.18,96.49,9),(82.80,98.52,1),(83.60,99.27,9),(85.08,101.76,.5),(86.34,103.20,3),(86.62,103.53,9),(89.90,106.87,2),(91.08,108.61,9),(93.02,111.21,9),(96.24,115.67,1),(97.40,116.93,.5),(97.96,117.87,6),(100.32,120.39,.5),(101.65,121.26,.7),(102.82,123.53,9),(104.28,124.80,.5),(107.0,126.82,3)]
def _loese(h=.05,glatt=2.4):
    G=np.arange(T1-.5,ENDE+.5+h/2,h); n=len(G); H=np.zeros((n,n)); r=np.zeros(n)
    for T,t,w in K: x=(T-G[0])/h; i=min(int(x),n-2); f=x-i; a=np.zeros(n); a[i]=1-f; a[i+1]=f; H+=np.outer(a,a)*(w*10)**2; r+=a*t*(w*10)**2
    D=np.diff(np.eye(n),2,axis=0)/h**2*glatt*np.sqrt(h)*4; return G,np.linalg.solve(H+D.T@D,r)
import os; _d=os.environ.get('ZEIT','/dev/shm/an/zeit.npy')
def _hole():
    if not os.path.exists(_d) or os.path.getmtime(_d)<os.path.getmtime(__file__): G,V=_loese(); np.save(_d+f'.{os.getpid()}.npy',np.stack([G,V])); os.replace(_d+f'.{os.getpid()}.npy',_d)
    return np.load(_d)
_G,_V=_hole()
def W(T): return float(np.interp(T,_G,_V))
def U(t): return float(np.interp(t,_V,_G))
def tempo(T): return (W(T+.03)-W(T-.03))/.06
if __name__=='__main__':
    print('Fehler ms (Szenenzeit):',[(k[1],round((W(k[0])-k[1])*1000)) for k in K if abs(W(k[0])-k[1])>(.03 if k[2]>=3 else .3)]); d=np.diff(_V)/np.diff(_G); print('Tempo min %.2f max %.2f'%(d.min(),d.max())); print(' '.join(f'{T}:{tempo(T):.2f}' for T in range(19,107,2)))
