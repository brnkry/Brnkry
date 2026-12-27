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
# 2 ve 3: doğrudan bakan yakın yüz (Hauptmann_Heinrich_Ehrler), sol taraf karanlık
q=cv2.imread(glob.glob(HERE+'/foto/Hauptmann_Heinrich_Ehrler*')[0]).astype('f4')/255; z=.90; PX=W-int(q.shape[1]*z)+70; PY=-20
def yer(q,z,x,y): return cv2.warpAffine(q,np.float32([[z,0,x],[0,z,y]]),(W,H),flags=cv2.INTER_AREA if z<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
yuz=yer(q,z,PX,PY); yuz=np.clip(yuz+.35*(yuz-blur(yuz,3))+.08*(yuz-blur(yuz,45)),0,1); g=(yuz@np.float32((.11,.59,.30)))[...,None]; yuz=(g+(yuz-g)*.78)**1.22*np.float32((1.02,1.,1.))
kafa=np.zeros((H,W),'f4'); cv2.fillPoly(kafa,[np.int32([(1370,300),(1500,60),(1800,-60),(2150,40),(2360,300),(2420,700),(2280,1060),(2230,1500),(1480,1500),(1420,1050),(1290,800),(1300,620)])],1); yuz=yuz*(.30+.70*blur(kafa,55))[...,None]   # yüzün arkası karanlık
KEN=np.clip((X-(PX+10))/330,0,1)[...,None]**1.3
def grund(kirmizi): 
    d=duman(4)[...,None]; b=.05+.10*d**1.5*np.float32((1.1,1.,.95)); r=np.exp(-(((X-1500)/760)**2+((Y-760)/620)**2))[...,None]*d*kirmizi; return b+r*np.float32((.10,.05,.95))
if __name__=='__main__':
    c=grund(.75)*(1-KEN)+yuz*KEN; c,_,_=schrift(c,'SEINE LETZTEN',90,330,128,WEISS,6); h2=230; c=balken(c,'WORTE',106,330+128+66+39,h2,6)
    c=pfeil(c.clip(0,1),(800,1160),(1120,1300),(1500,1232),24,46,112); bitir(c,'Ehrler_Neu_2_Letzte_Worte')
    # 4: yakın yüz + söz
    c=grund(.75)*(1-KEN)+yuz*KEN; c,_,_=schrift(c,'„ICH RAMME',84,330,146,WEISS,5); c=balken(c,'JETZT!“',104,330+146+62+36,212,5)
    c=pfeil(c.clip(0,1),(800,1160),(1120,1300),(1500,1232),24,46,112); bitir(c,'Ehrler_Neu_4_Ich_ramme_jetzt')
    # 3: Me 262 solda, yüz sağda
    m=cv2.imread(glob.glob(HERE+'/foto/Messerschmitt_Me_262_-_The*')[0]).astype('f4')/255; k=np.zeros(m.shape[:2],'f4'); cv2.circle(k,(890,832),62,1,-1); k=blur(k,10)[...,None]; m=m*(1-k)+blur(m,26)*k   # kuyruktaki gamalı haç
    m=yer(m,.66,-190,330); g=(m@np.float32((.11,.59,.30)))[...,None]; m=(g+(m-g)*.8)**1.5*np.float32((.52,.46,.46)); n_=(1200,985); r=np.exp(-(((X-n_[0])/230)**2+((Y-n_[1])/150)**2))[...,None]
    m=m*(1-r*.75)+np.clip(g*1.5,0,1)*np.float32((.14,.08,1.))*r*.75; m=m*(1-.5*np.clip((Y-1200)/240,0,1))[...,None]
    c=m*(1-KEN)+yuz*KEN; c,_,_=schrift(c,'RAMMTE ER',90,110,180,WEISS,8); c=balken(c,'EINEN BOMBER?',104,110+180+58+21,122,3)
    c=pfeil(c.clip(0,1),(560,700),(900,680),(1105,905),22,42,104); bitir(c,'Ehrler_Neu_3_Rammte_er')
