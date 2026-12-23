# Kısım 4 dokuları: python3 hazirla4.py IMG V3D HB26.png WARSCHAU.png
import sys,json,numpy as np,cv2; from concurrent.futures import ProcessPoolExecutor as PE
import hazirla2 as Z; H=Z.H; A=Z.A; G=Z.G; GR=(.016,.047,.037); FG=(.066,.076,.056)
F='fotothek/front_'; D=dict(p1=('dag_kepi',(300,60,860,792)),p2=('dag_kepi_2',(150,280,900,1260)),p3=('motosiklet',(150,140,850,1055)),p4=('gozluklu',(430,60,1160,998)),p5=('tufekli',(180,330,800,1140)),p6=('gazete',(60,240,800,1207)),p7=('gulumseyen',(480,180,1090,976)),p8=('motorcu_portre',(620,170,1240,976)),p9=('portre_2',(130,380,890,1373)))
H.P.update({k:(G+F+f+'.jpg',c,1500,0) for k,(f,c) in D.items()})
H.P.update(pz=(G+'gelen/panzer_portre_101I-210-0124-08A.jpg',(4,4,512,796),2200,0),kn=(G+'muze/knoetel_leibhusar_1899.jpg',(30,34,1162,1562),2600,0),war=(sys.argv[4],None,1500,0),po2=(G+F+'portre_2.jpg',(6,300,983,1494),2400,0),fb=(G+'muze/feldbluse_gercek_renk.jpg',(50,8,960,1262),2600,0))
def bluse():
    """Müze ceketi: renk skalası duvarla örtülür; renk yalnızca yaka ve apolette (fbc.png, alfa = maske)."""
    x0,y0,x1,y1=H.P['fb'][1]; im=cv2.imread(H.P['fb'][0])[y0:y1,x0:x1]; W=round(2600*(x1-x0)/(y1-y0)); im=cv2.resize(im,(W,2600),interpolation=cv2.INTER_CUBIC)
    q=lambda p:np.array([((a-1749)/.4,b/.4) for a,b in p]); X=1575; Y0,Y1=405,985; w=cv2.resize(im[10:395,X:],(W-X,Y1-Y0)).astype(np.float32); lo=cv2.GaussianBlur(w,(0,0),50); u,d=[np.median(im[p:r,1700:],(0,1)) for p,r in((340,400),(1000,1080))]
    w+=np.linspace(0,1,Y1-Y0)[:,None,None]*(d-u)+u-lo; f=np.zeros((2600,W),np.uint8); cv2.fillPoly(f,[np.array([(1583,418),(W+40,418),(W+40,972),(1624,972),(1613,938),(1592,822),(1583,770)],np.int32)],255,cv2.LINE_AA)   # sağ kol çizgisi korunur
    f=(cv2.GaussianBlur(f,(0,0),2.5).astype(np.float32)/255)[...,None]; o=im.astype(np.float32).copy(); o[Y0:Y1,X:]=w; im=np.clip(im*(1-f)+o*f,0,255).astype(np.uint8)
    m=np.zeros((2600,W),np.uint8)
    for p in([(1972,75),(2012,45),(2020,95),(2015,150),(2070,215),(2075,228),(2115,165),(2118,95),(2112,50),(2160,80),(2170,130),(2165,200),(2145,264),(2130,267),(2078,234),(2025,274),(2010,270),(1978,200),(1965,130)],[(1807,212),(1885,158),(1915,150),(1930,175),(1917,197),(1872,222),(1828,250)],[(2208,143),(2235,128),(2257,133),(2280,153),(2347,180),(2310,219),(2225,187),(2207,167)]): cv2.fillPoly(m,[np.round(q(p)).astype(np.int32)],255,cv2.LINE_AA)
    al=cv2.GaussianBlur(m,(0,0),4)
    cv2.imwrite(A+'fbg.png',im); cv2.imwrite(A+'fbc.png',np.dstack([im,al.astype(np.uint8)])); H.P['fb']=(A+'fbg.png',(0,0,W,2600),2600,0); return H.one('fb')
def rosa():
    """Panzer portresi: yama ve yaka biyesi için maske (parlak ince çizgi)."""
    x0,y0,x1,y1=H.P['pz'][1]; g=cv2.imread(H.P['pz'][0],0).astype(np.float32)/255
    m=np.zeros(g.shape,np.uint8); q=lambda p:np.array([[20+a*480/1100,420+b*340/780] for a,b in p])
    for p in([(130,118),(270,112),(300,240),(312,250),(306,268),(120,330),(20,372),(28,335),(120,130)],[(150,125),(275,112),(240,300),(118,312)],[(745,92),(870,130),(872,310),(745,270)],[(640,228),(690,232),(760,292),(935,335),(925,235),(872,120),(850,60),(862,60),(930,112),(966,345),(948,362),(770,318),(668,252)]): cv2.fillPoly(m,[np.round(q(p)*8).astype(np.int32)],255,cv2.LINE_AA,3)
    W=round(2200*(x1-x0)/(y1-y0)); r=lambda a:cv2.resize(a[y0:y1,x0:x1],(W,2200),interpolation=cv2.INTER_CUBIC)
    G2=r(g); loc=G2-cv2.GaussianBlur(G2,(0,0),16); k=np.clip((loc-.025)/.07,0,1)*np.clip((G2-.30)/.12,0,1)*cv2.GaussianBlur(r(m).astype(np.float32)/255,(0,0),3)
    for a,b in((200,200),(808,200)):   # kuru kafalar metal kalır
        c=(q([(a,b)])[0]-[x0,y0])*2200/(y1-y0); y,x=np.mgrid[0:2200,0:W]; k*=1-np.exp(-(((x-c[0])/62)**2+((y-c[1])/52)**2)**3)
    n,l,st,_=cv2.connectedComponentsWithStats((k>.15).astype(np.uint8)); k*=cv2.dilate(np.isin(l,[i for i in range(1,n) if st[i,4]>900]).astype(np.uint8),np.ones((5,5)))   # tekil lekeler
    k=cv2.GaussianBlur(k,(0,0),1.6); cv2.imwrite(A+'pzr.png',np.clip(np.dstack([G2,G2,G2,k])*255,0,255).astype(np.uint8)); return 'pzr',dict(w=W,h=2200)
if __name__=='__main__':
    cv2.setNumThreads(1); M=json.load(open(A+'meta.json')); a=cv2.imread(sys.argv[4]); h,w=a.shape[:2]; H.P['war']=(sys.argv[4],(4,4,w-4,h-4),1500,0); ks=sys.argv[5:] or [*D,'pz','kn','war','po2','gz','gk','gm','gf4','bluse','rosa']
    with PE(4) as ex:
        r=[]
        for k in ks:
            if k=='gz': r.append(ex.submit(Z.garde,'gz',(.082,.086,.090),1))                                  # 1921: gri
            elif k=='gk': r.append(ex.submit(Z.garde,'gk',GR,1,GR))                                             # yeşil yaka, renkli şerit
            elif k=='gm': r.append(ex.submit(Z.garde,'gm',GR,1,GR,(.150,.156,.140),(.10,.03)))                # yeşil yaka, fare grisi Einheitslitze
            elif k=='gf4': r.append(ex.submit(Z.garde,'gf4',FG,1,FG,(.150,.156,.140),(.10,.03)))              # sahra grisi yaka
            elif k in('bluse','rosa'): r.append(ex.submit(globals()[k]))
            else: r.append(ex.submit(H.one,k))
        M.update(dict(v.result() for v in r))
    json.dump(M,open(A+'meta.json','w')); print({k:(M[k]['w'],M[k]['h']) for k in M if k in('pz','kn','war','po2','fb','gk','pzr','p1')})
