# Kısım 3 dokuları: python3 hazirla3.py IMG V3D HB26.png R41_S79.png PORTRE_RENKLI.jpg TABLETT.jpg
import sys,json,numpy as np,cv2; from concurrent.futures import ProcessPoolExecutor as PE
import hazirla2 as Z; H=Z.H; A=Z.A; G=Z.G; GR=(.016,.047,.037)
H.P.update(rw28b=(G+'fotothek/reichswehr_parade_1928_b.jpg',(6,6,1494,973),1700,0), kram=(sys.argv[5],(132,424,1326,2196),2600,0), tab=(sys.argv[6],(102,106,1944,1880),2000,0),
 pow=(G+'nara/nara_esir_kimlik_kaydi.jpg',(125,130,3060,2490),2000,0), r79=(sys.argv[4],(86,20,1990,3000),2900,1), hb20=(G+'hb1943_s20_omuz_numaralari.jpg',(10,10,1382,2221),2900,1))
def klappe():
    """Omuz apoleti: koyu yeşil, sınıf renginde biye ve işlenmiş 75. sk = numaralı, sk0 = numarasız; _m = renk maskesi."""
    rng=np.random.default_rng(11); h,w=2000,1600; y,x=np.mgrid[0:h,0:w].astype(np.float32); al0,ht0=Z.ziegel(h,w,rng); q=Z.wool(h,w,rng); cx,R,top=800,330,300
    d=np.where(y<top+R,R-np.hypot(x-cx,y-top-R),R-np.abs(x-cx)); pat=np.clip(d/3+.5,0,1); sh=np.roll(cv2.GaussianBlur(pat,(0,0),22),(18,14),(0,1)); al0*=(1-.7*sh*(1-pat))[...,None]
    c=np.zeros_like(al0); c[:]=GR; c*=(.55+1.1*np.clip(q+.35,0,1.4))[...,None]*(1-.45*np.exp(-(np.clip(d-46,0,99)/14)**2))[...,None]
    pi=np.clip((46-d)/3+.5,0,1)*pat; tw=.5+.5*np.sin((x+y)*2*np.pi/9.); dm=np.sqrt(np.clip(1-((d-23)/25)**2,0,1))
    al=al0*(1-pat[...,None])+c*pat[...,None]; ht=ht0*(1-pat)+(.40+.10*q)*pat; al=al*(1-pi[...,None])+(.42+.14*tw)[...,None]*(.7+.3*dm)[...,None]*pi[...,None]; ht=ht*(1-pi)+(.40+.20*dm+.02*tw)*pi
    by=top+R-20; r=np.hypot(x-cx,y-by); b=np.clip((92-r)/3+.5,0,1); bs=np.roll(cv2.GaussianBlur(b,(0,0),12),(14,10),(0,1)); al*=(1-.7*bs*(1-b))[...,None]
    gz=cv2.GaussianBlur(rng.random((h,w)).astype(np.float32),(0,0),3.2); gz=(gz-gz.mean())/gz.std(); al=al*(1-b[...,None])+(.40+.03*gz)[...,None]*b[...,None]; ht=ht*(1-b)+(.62+.34*np.sqrt(np.clip(1-(r/96)**2,0,1))+.012*gz*(r<74)-.05*np.exp(-((r-78)/5)**2))*b
    # 7 ve 5: zincir dikişi
    n=np.zeros((h,w),np.uint8); X7,X5,Y,wd,hg=590,840,1010,170,330; P=lambda p:cv2.polylines(n,[np.round(np.array(p)*8).astype(np.int32)],False,1,40,cv2.LINE_8,3)
    P([(X7,Y),(X7+wd,Y),(X7+.62*wd,Y+.45*hg),(X7+.42*wd,Y+hg)]); a=np.linspace(-2.35,2.55,40); P([(X5+wd*.95,Y),(X5+.18*wd,Y),(X5+.10*wd,Y+.45*hg)]+[(X5+.42*wd+np.cos(k)*.55*wd,Y+.68*hg+np.sin(k)*.32*hg) for k in a])
    e=cv2.distanceTransform(n,cv2.DIST_L2,5); m=cv2.GaussianBlur(n.astype(np.float32),(0,0),1.6); st=.5+.5*np.sin((x*.5+y)*2*np.pi/15.+e*.5); do=np.sqrt(np.clip(1-(1-np.clip(e/20,0,1))**2,0,1)); s=np.roll(cv2.GaussianBlur(m,(0,0),10),(12,8),(0,1))
    aN=al*(1-.6*s*(1-m))[...,None]; aN=aN*(1-m[...,None])+(.44+.20*st*do)[...,None]*m[...,None]; hN=ht*(1-m)+(.52+.17*do+.07*st)*m
    cv2.imwrite(A+'sk0_m.png',np.clip(pi*255,0,255).astype(np.uint8)); cv2.imwrite(A+'sk_m.png',np.clip(np.maximum(pi,m)*255,0,255).astype(np.uint8)); Z.save('sk0',al,ht); return Z.save('sk',aN,hN)
def yaka():
    """Portrede yalnızca yaka ve apoletler renkli: krc.png (alfa = maske)."""
    im=cv2.imread(sys.argv[5]); m=np.zeros(im.shape[:2],np.uint8)
    for p in([(882,1246),(908,1262),(918,1300),(950,1340),(952,1370),(938,1420),(905,1480),(800,1604),(772,1606),(740,1560),(684,1505),(700,1475),(780,1420),(860,1345),(884,1300)],[(575,1352),(592,1385),(612,1435),(650,1485),(655,1510),(570,1592),(562,1590),(564,1500),(568,1400)],
             [(1004,1424),(1022,1414),(1042,1416),(1110,1460),(1200,1520),(1258,1576),(1256,1586),(1218,1626),(1195,1620),(1130,1570),(1020,1505),(996,1470),(994,1440)],[(383,1540),(400,1512),(450,1470),(500,1434),(558,1406),(560,1412),(536,1458),(505,1482),(440,1500)]): cv2.fillPoly(m,[np.array(p,np.int32)],255,cv2.LINE_AA)
    x0,y0,x1,y1=H.P['kram'][1]; W=round(2600*(x1-x0)/(y1-y0)); r=lambda a:cv2.resize(a[y0:y1,x0:x1],(W,2600),interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(A+'krc.png',np.dstack([r(im),cv2.GaussianBlur(r(m),(0,0),2.2)])); return 'krc',dict(w=W,h=2600)
if __name__=='__main__':
    cv2.setNumThreads(1); M=json.load(open(A+'meta.json'))
    with PE(4) as ex: r=[ex.submit(H.one,k) for k in('rw28b','kram','tab','pow','r79','hb20')]+[ex.submit(Z.garde,'wf',GR,1),ex.submit(klappe),ex.submit(yaka)]; M.update(dict(v.result() for v in r))
    json.dump(M,open(A+'meta.json','w')); print({k:(v['w'],v['h']) for k,v in M.items() if k in('rw28b','kram','pow','r79','hb20','wf','sk')})
