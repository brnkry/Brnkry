"""mann8: rechter Arm des Mannes reicht hinter das Mantelbündel (gleiche Tiefe an der Berührung, Ärmel nach unten verlängert); Mantelärmel gehört zum Bündel, nicht zum Kopf davor"""
import cv2,numpy as np,shutil,os
V='/dev/shm/kino/mann8.npz'; A='/dev/shm/an/mann8_alt.npz'
if not os.path.exists(A): shutil.copy(V,A)
z=dict(np.load(A)); W2,H2=2400,1526
b=cv2.imread('/tmp/claude-0/s/732440802147/scratchpad/cf/d3/panzer-38t-tank-8.png'); 
def lage(k): f=z[f'feld{k}']; return int(round(f[0]*W2)),int(round(f[1]*H2))
def poly(k,p,s=1.2):
    c=z[f'c{k}']; x0,y0=lage(k); m=np.zeros(c.shape[:2],'f4'); cv2.fillPoly(m,[np.int32([((x-x0)*16,(y-y0)*16) for x,y in p])],1.,shift=4); return cv2.GaussianBlur(m,(0,0),s)
ss=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# Farbquelle: Bild wie in der Ebene l3/panzer (gleicher Farbton): Ebenenfarben selbst benutzen
P,M,L=[z[f'c{k}'].astype('f4') for k in (1,2,5)]
# 1) Mantelärmel: aus l3 in panzer
aer=[(1255,812),(1238,822),(1220,849),(1199,896),(1180,946),(1177,990),(1185,1034),(1202,1077),(1233,1118),(1240,1100),(1249,1081),(1267,1070),(1305,1064),(1328,1060),(1311,996),(1297,934),(1308,884),(1292,849),(1270,820)]
unten=[(1190,1040),(1202,1077),(1236,1124),(1262,1160),(1345,1160),(1330,1064),(1322,1040)]
q=z['c5']; x5,y5=lage(5); x1,y1=lage(1)
foto=cv2.resize(b,(2424,1552))[12:-12,12:-12][...,::-1].astype('f4')
# Farbton der Ebene angleichen: Mittel im Ärmel
m5=poly(5,aer); g=(m5>.9)&(z['c5'][...,3]>200); f5=foto[y5:y5+m5.shape[0],x5:x5+m5.shape[1]]; h=min(f5.shape[0],m5.shape[0]); gg=g[:h]; fak=(z['c5'][:h][gg][:,:3].astype('f4').mean(0)+1)/(f5[:h][gg].mean(0)+1); print('Farbfaktor',fak,gg.sum())
R=np.clip(foto*fak,0,255); Y=1058; R2=R.copy(); k=np.arange(Y,1170); R2[k]=R[2*Y-k]
m1=poly(1,aer); h1,w1=m1.shape; h1=min(h1,H2-y1); w1=min(w1,W2-x1); src=R[y1:y1+h1,x1:x1+w1]; src2=R2[y1:y1+h1,x1:x1+w1]
u1=poly(1,unten,2.)[:h1,:w1]; m1=m1[:h1,:w1]
C=P[:h1,:w1,:3]; al=P[:h1,:w1,3]
ov=m1*(1-u1); C=C*(1-u1[...,None])+src2*u1[...,None]; C=C*(1-ov[...,None])+src*ov[...,None]; al=np.maximum(al,255*np.maximum(m1,u1)); P[:h1,:w1,:3]=C; P[:h1,:w1,3]=al
L[...,3]*=1-poly(5,aer,1.0)
# 2) Arm verlängern
x2,y2=lage(2); Y=596-y2; k=np.arange(Y,min(Y+120,M.shape[0])); sp=M[...,:3].copy(); sp[k]=M[np.maximum(2*Y-k,0)][...,:3]; dx=np.round((k-Y)*.17).astype(int)
for r,d in zip(k,dx): sp[r]=np.roll(sp[r],d,0)
arm=[(1306,590),(1386,590),(1404,700),(1326,700)]; a=poly(2,arm,1.5); M[...,:3]=M[...,:3]*(1-a[...,None])+sp*a[...,None]; M[...,3]=np.maximum(M[...,3],255*a)
# 3) Tiefe des Arms zur Berührung führen
Q=z['q2'].astype('f4'); hh,ww=Q.shape; yy,xx=np.mgrid[0:hh,0:ww]; yy=yy*2+y2; xx=xx*2+x2; w=ss(400,600,yy)*ss(1225,1262,xx); Q=Q*(1-w)+.574*w; z['q2']=Q.astype(z['q2'].dtype)
for k,v in ((1,P),(2,M),(5,L)): z[f'c{k}']=v.clip(0,255).astype('u1')
np.savez(V+'.neu.npz',**z); os.replace(V+'.neu.npz',V); print('ok',os.path.getsize(V)/1e6,os.path.getsize(A)/1e6)
