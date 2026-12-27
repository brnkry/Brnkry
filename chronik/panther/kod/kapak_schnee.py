"""Panther uzun video kapağı, karlı fotoğraf (NARA 111-SC-198588, Grandménil, Ocak 1945; renkli hâli Boran'da, repoda yok):
python3 kapak_schnee.py Quarterback.otf CIKTI FOTO.jpg"""
import sys,os
f,o,foto_=sys.argv[1:4]; HERE=os.path.dirname(os.path.abspath(__file__)); sys.argv=["x",f,o,"-"]
ns={'__file__':HERE+'/kapak_neu.py'}; exec(open(HERE+'/kapak_neu.py').read(),ns); globals().update({k:v for k,v in ns.items() if not k.startswith('__')})   # yalnız işlevler ('-': kapak üretme)
i=cv2.imread(foto_)
# gökyüzündeki çizik ve lekeler: yalnızca ağaçsız sol gökyüzü
s8=cv2.GaussianBlur(cv2.medianBlur(i,31),(0,0),9); him=np.zeros(i.shape[:2],'f4'); cv2.fillPoly(him,[np.int32([(75,0),(850,0),(850,90),(800,200),(800,430),(650,520),(430,540),(330,520),(215,440),(110,450),(75,440)])],1); him=cv2.GaussianBlur(him,(0,0),12)[...,None]
i=i*(1-him)+(s8+np.random.default_rng(3).normal(0,1.5,i.shape))*him
c=cv2.resize(i.astype('f4'),(W,H),interpolation=cv2.INTER_LANCZOS4)/255; c=np.clip(c+.35*(c-blur(c,2.5)),0,1)
# ışık: gökyüzü ve kenarlar koyu ve soğuk, tank öne çıkar
def pol(p,s): m=np.zeros((H,W),'f4'); cv2.fillPoly(m,[np.int32(p)],1,cv2.LINE_AA); return blur(m,s)
tk=pol([(500,1080),(900,640),(1120,560),(1500,600),(2230,60),(2360,120),(1620,740),(2250,900),(2250,1330),(900,1330),(520,1200)],70)[...,None]
g=(c@np.float32((.11,.59,.30)))[...,None]; k=(g+(c-g)*.75)**1.35*np.float32((.62,.56,.52)); c=k*(1-tk)+np.clip(g+(c-g)*1.12,0,1)**1.12*.92*tk
c=c*(1-.35*np.clip((Y-1200)/300,0,1))[...,None]
RAD=pol([(1290,953),(1262,965),(1240,1000),(1226,1050),(1221,1110),(1229,1165),(1247,1210),(1275,1240),(1300,1234),(1320,1205),(1335,1160),(1333,1100),(1331,1040),(1327,990),(1314,960)],3)
KET=pol([(1330,945),(1500,945),(1550,1000),(1568,1110),(1540,1205),(1480,1270),(1330,1262),(1300,1240),(1335,1160),(1327,990)],10)*(1-RAD)
c0=c; g=(c0@np.float32((.11,.59,.30)))[...,None]
def rot(q,m,v): L=np.clip(g*v,0,1.35); r=L**.95*np.float32((.17,.10,1.))+np.clip(L-.85,0,1)*np.float32((.7,.7,.25)); return q*(1-m[...,None])+r*m[...,None]
c=rot(c,RAD,2.1); c=rot(c,KET*.55,1.6)
for s_,v in ((20,.42),(85,.62)): c=1-(1-c)*(1-(blur(RAD,s_)*(1-.8*RAD)*v)[...,None]*np.float32((.14,.05,1.)))
c=pfeil(c.clip(0,1),(655,735),(1010,740),(1200,1005),22,42,104)
ZG=c
for t1,t2,h2,ad in (('SEINE','SCHWACHSTELLE',130,'Panther_Schnee_1_Schwachstelle'),('WARUM','DEFEKT?',180,'Panther_Schnee_2_Defekt')):
    p=int(h2*.17); c,_,_=schrift(ZG,t1,100,96,196,WEISS,8); c=balken(c,t2,104,96+196+52+p,h2,4); bitir(c,ad)
