"""Ehrler uzun video, yeni kapak: python3 kapak_neu.py Quarterback.otf CIKTI"""
import sys,os,glob
f,o=sys.argv[1:3]; HERE=os.path.dirname(os.path.abspath(__file__)); N=HERE+'/../panther/kod/kapak_neu.py'; sys.argv=['x',f,o,'-']
ns={'__file__':N}; exec(open(N).read(),ns); globals().update({k:v for k,v in ns.items() if not k.startswith('__') and k!='HERE'})
i=cv2.imread(glob.glob(HERE+'/foto/heinrich-ehrler-d7a06a5e*')[0]); w=i.shape[1]; h=round(w*9/16); i=i[:h]
c=cv2.resize(i,(W,H),interpolation=cv2.INTER_AREA)
# kişi maskesi (GrabCut, dörtte bir boy)
k=cv2.resize(c,(640,360),interpolation=cv2.INTER_AREA); m=np.full((360,640),cv2.GC_BGD,'u1'); m[:,360:]=cv2.GC_PR_BGD; cv2.fillPoly(m,[np.int32([(405,0),(520,0),(524,60),(512,130),(535,165),(605,180),(640,232),(640,360),(352,360),(362,240),(385,190),(425,165),(385,115),(378,0)])],cv2.GC_PR_FGD); cv2.fillPoly(m,[np.int32([(440,40),(495,25),(495,100),(490,150),(530,190),(600,215),(620,360),(385,360),(395,230),(440,190),(455,150)])],cv2.GC_FGD)
cv2.grabCut(k,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK); a=np.isin(m,(1,3)).astype('u1')
for q in ([(529,172),(537,171),(594,185),(593,193),(585,195),(533,182)],[(425,172),(440,172),(470,160),(470,200),(425,200)],[(380,12),(396,12),(396,28),(384,30)]): cv2.fillPoly(a,[np.int32(q)],1)   # apolet, fular, kasket kartalı
cv2.fillPoly(a,[np.int32([(619,208),(640,208),(640,285),(636,262),(631,235)])],0); ct,_=cv2.findContours(a,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(a,ct,-1,1,-1)
n,lb,st,_=cv2.connectedComponentsWithStats(a); a=(lb==1+np.argmax(st[1:,4])).astype('f4'); a=np.clip((blur(cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC),5)-.35)/.4,0,1)[...,None]
c=c.astype('f4')/255; g=(c@np.float32((.11,.59,.30)))[...,None]
bg=(g+(c-g)*.6)**1.35*np.float32((.50,.44,.42)); p=np.clip(c+.35*(c-blur(c,2.5)),0,1)**1.08
rim=blur(a[...,0],34)[...,None]*(1-a)      # kırmızı ışık yalnız siluetin arkasında, yüze dokunmaz
bg=1-(1-bg)*(1-rim*.95*np.float32((.12,.05,.85))); c=bg*(1-a)+p*a; cv2.imwrite(o+'/_maske.png',(a*255).astype('u1'))
c,_,_=schrift(c,'„ICH RAMME',90,150,170,WEISS,6); h2=200; c=balken(c,'JETZT!“',104,150+170+62+34,h2,4)
c=pfeil(c.clip(0,1),(985,880),(1270,880),(1535,625),22,42,104); bitir(c,'Ehrler_Neu_Ich_ramme_jetzt')
