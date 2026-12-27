# yara takibi (ECC, yanak bölgesi) + çok kareden temiz yara dokusu
import cv2,numpy as np,os
O='/tmp/claude-0/s/732440802147/scratchpad/nb/gir'; U=[int(n) for n in open(O+'/einzel.txt').read().split() if int(n)>=8]
E=[cv2.resize(cv2.imread(f'{O}/e2/{n:02d}.png',0),(960,540),interpolation=3).astype('f4') for n in U]; b=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
def hp(x): m=b(x,14); d=b(x,.8)-m; return (d/(np.sqrt(b(d*d,18))+3)).astype('f4')
P=[hp(x) for x in E]; R=U.index(56); m=np.zeros((540,960),'u1'); cv2.fillPoly(m,[np.int32([(385,300),(440,225),(560,205),(572,330),(560,430),(470,440),(405,380)])],255)
W=[None]*len(U); W[R]=np.eye(2,3,dtype='f4'); cc=[1]*len(U); crit=(3,120,1e-6)
for rng,st in ((range(R+1,len(U)),-1),(range(R-1,-1,-1),1)):
    for i in rng:
        def ecc(w):
            try: c,w=cv2.findTransformECC(P[R],P[i],w.copy(),cv2.MOTION_AFFINE,crit,m,5); return c,w
            except cv2.error: return -1,w
        c,w=ecc(W[i+st])
        if c<.75:   # sıçrama: kaydırma + dönme + ölçek araması
            K=[]; x0,x1,y0,y1=392,560,225,400
            for sc in (.94,1.,1.06):
                for an in (-8,-4,0,4):
                    for sx in (.88,1.):
                        L=np.float32([[sx*sc*np.cos(np.radians(an)),-sc*np.sin(np.radians(an))],[sx*sc*np.sin(np.radians(an)),sc*np.cos(np.radians(an))]]); q=np.float32([476,312]); w0=np.c_[L,q-L@q].astype('f4')
                        inv=cv2.invertAffineTransform(w0); inv[:,2]+=0; T=cv2.warpAffine(P[R],inv,(960,540)); r=cv2.matchTemplate(P[i][140:470,300:640],T[y0:y1,x0:x1],cv2.TM_CCOEFF_NORMED); _,v,_,l=cv2.minMaxLoc(r); w1=w0.copy(); w1[:,2]+=np.float32([l[0]+300-x0,l[1]+140-y0]); K.append((v,w1))
            K.sort(key=lambda k:-k[0]); Z=[ecc(k[1]) for k in K[:5]]+[(c,w)]; c,w=max(Z,key=lambda z:z[0]); print('arama',U[i],round(K[0][0],2),'->',round(float(c),2),flush=True)
        W[i]=w; cc[i]=c
print('korelasyon',[round(float(c),2) for c in cc]); A=np.array(W); print('x',np.round(A[:,0,2]+A[:,0,0]*490+A[:,0,1]*310,1).tolist()); print('y',np.round(A[:,1,2]+A[:,1,0]*490+A[:,1,1]*310,1).tolist())
np.save(O+'/spur.npy',A)
al=[cv2.warpAffine(E[i],W[i],(960,540),flags=1|cv2.WARP_INVERSE_MAP) for i in range(len(U))]
cv2.imwrite(O+'/sp.jpg',np.vstack([np.hstack([cv2.resize(al[i][190:450,370:600],(460,520)) for i in r]) for r in ((0,6,14,22),(30,38,46,54))]))
