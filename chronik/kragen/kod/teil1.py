# Part 1: Kanca + Kapitel 1 "Zwei Bücher" (0:00 - 1:27). Times from words.json of vcut.wav.
import sys,json,numpy as np
from PIL import Image
sys.path.insert(0,__file__.rsplit('/',1)[0])
from kragen import page,composite,jline,asset,F_LAB
I=sys.argv[2].rstrip('/')+'/'
T_END=87.3  # old timeline; remapped to the new voice at the end of this file
def fw_bw():
    def f():
        im=Image.open(I+'fw_col.jpg').convert('L')
        a=np.asarray(im).astype(float)/255
        a=np.clip((a-0.04)/0.94,0,1)**1.05
        rgb=np.stack([a*248,a*240,a*226],-1)+np.array([10,9,8])
        return Image.fromarray(np.clip(rgb,0,255).astype(np.uint8)).convert('RGBA')
    return asset('fwbw',f)
FW_RING=[('ring',2.95,7.6,565,1515,95),('ring',3.2,7.6,990,1515,95)]
def comp_titles():
    return asset('c38_41',lambda:composite([(page(I+'r38_title.jpg'),1337),(page(I+'r41_title.jpg'),1337)],160))[0]
def comp_books():
    return asset('c41_hb',lambda:composite([(page(I+'r41_title.jpg'),1337),(page(I+'hb_cover.jpg',False),1337)]))[0]
fwP=(2013,3305); l1=json.load(open(I+'hbl3.json'))
FW_Y=(l1[1][0][1]+l1[2][0][3])/2*fwP[1]
mp=json.load(open(I+'map_ordu.png.json')); RX,RY=mp['ritchie']; WX,WY=mp['washington']
def mapimg(): return asset('map',lambda:Image.open(I+'map_ordu.png').convert('RGBA'))
_l=json.load(open(I+'hbl10.json'))[34]; _b=list(jline(I+'hbl10.json',(2088,3346),34,3,6))
_b[1]-= (_l[5][2]-_l[5][0])*2088*0.31   # drop '.\u2014(a)' after (Kragenspiegel)
CP=tuple(_b)
SHOTS=[
 dict(type='photo',t0=0,t1=16.45,img=fw_bw,
      cam=[(0,876,1250,1.12),(2.5,876,1300,1.15),(3.7,780,1500,1.9),(7.6,790,1500,2.0),(8.7,985,1505,2.5),(11.6,990,1505,2.6),(15.4,876,1225,1.12),(16.6,876,1220,1.11)],
      ov=FW_RING),
 dict(type='page',t0=16.3,t1=21.55,img=lambda:page(I+'r38_title.jpg'),
      cam=[(16.3,438,640,0.80),(17.6,470,360,1.2),(19.4,480,205,1.9),(21.6,480,198,2.0)],
      hl=[(20.05,0.5,(376,592,60,118))]),
 dict(type='page',t0=21.4,t1=27.45,img=lambda:page(I+'hb_cover.jpg',False),ang=0.6,
      cam=[(21.4,1083,1700,0.26),(27.5,1083,1800,0.28)],
      hl=[(23.45,0.7,(820,1360,2745,3010))]),
 dict(type='photo',t0=27.3,t1=31.5,img=fw_bw,
      cam=[(27.3,876,1300,1.12),(31.5,876,1380,1.3)],
      ov=[('num',28.85,31.5,985,1525,'1'),('num',29.2,31.5,530,1440,'2'),('num',29.55,31.5,1290,1460,'3')]),
 dict(type='card',t0=31.3,t1=33.2,n='1',title='ZWEI BÜCHER'),
 dict(type='page',t0=32.9,t1=43.45,img=lambda:page(I+'r41_title.jpg'),
      cam=[(32.9,420,1110,1.7),(35.9,420,1112,1.75),(36.9,410,240,1.45),(39.6,410,235,1.5),(40.8,410,100,2.0),(43.5,410,95,2.1)],
      hl=[(33.35,0.45,(552,722,1098,1136)),(34.2,1.2,(95,542,1098,1136)),(37.45,0.9,(85,722,148,222)),(38.4,0.35,(288,517,243,298)),(42.3,0.45,(294,518,70,112))]),
 dict(type='page',t0=43.3,t1=49.95,img=comp_titles,
      cam=[(43.3,968,668,0.72),(46.2,968,660,0.76),(46.8,500,400,1.15),(47.8,500,400,1.15),(48.3,1490,400,1.15),(50,1490,400,1.18)],
      hl=[(46.95,0.6,(316,698,330,392)),(48.5,0.7,(1238,1735,340,397))]),
 dict(type='page',t0=49.8,t1=53.0,img=lambda:page(I+'r41p-180.jpg'),
      cam=[(49.8,661,700,0.80),(53.0,661,560,0.95)]),
 dict(type='page',t0=52.85,t1=54.75,img=lambda:page(I+'r41p-139.jpg'),ang=0.7,
      cam=[(52.85,640,560,1.25),(54.8,600,470,1.45)],
      hl=[(53.95,0.5,(510,808,420,466))]),
 dict(type='page',t0=54.6,t1=63.45,img=lambda:page(I+'hb_p5.png'),
      cam=[(54.6,990,420,1.5),(56.0,990,400,1.6),(59.2,990,400,1.6),(60.2,690,500,1.3),(63.5,690,505,1.35)],
      hl=[(55.25,0.7,(728,1172,318,377)),(57.0,0.9,(742,1252,372,420)),(60.1,2.8,(180,1205,472,528))],
      tr=[(57.0,59.4,(728,1252,318,420),'KRIEGSMINISTERIUM, Washington, 9. April 1943'),(60.4,63.3,(180,1205,472,528),'Handbuch zur Erkennung des deutschen Heeres')]),
 dict(type='page',t0=63.3,t1=67.9,img=lambda:page(I+'hb_fw.png'),
      cam=[(63.3,1000,FW_Y,1.0),(67.9,1000,FW_Y+10,1.12)],
      hl=[(64.0,1.0,jline(I+'hbl3.json',fwP,1,6)),(65.2,0.8,jline(I+'hbl3.json',fwP,2,0,2)),(66.4,1.0,jline(I+'hbl3.json',fwP,2,2,5))],
      tr=[(64.3,67.8,(jline(I+'hbl3.json',fwP,1)[0],jline(I+'hbl3.json',fwP,2)[1],jline(I+'hbl3.json',fwP,1)[2],jline(I+'hbl3.json',fwP,2)[3]),'Dieses Handbuch wurde im Military Intelligence\nTraining Center, Camp Ritchie, Maryland, erstellt.')]),
 dict(type='photo',t0=67.6,t1=71.65,img=mapimg,
      cam=[(67.6,1920,1080,0.52),(69.0,1820,1080,0.78),(71.7,1800,1080,0.84)],
      ov=[('pcircle',67.9,71.7,RX,RY,60),('ptext',68.3,71.7,RX+95,RY-75,'CAMP RITCHIE'),
          ('dot',68.9,71.7,WX,WY),('ptext',69.0,71.7,WX+40,WY-10,'WASHINGTON'),
          ('pline',69.3,71.7,[(WX,WY),(RX+25,RY+50)],(60,52,46),5,1.3),('ptext',70.4,71.7,(WX+RX)/2-330,(WY+RY)/2-10,'ca. 100 km')]),
 dict(type='page',t0=71.5,t1=74.65,img=lambda:page(I+'hbp-28.png'),
      cam=[(71.5,696,640,0.8),(74.7,700,720,0.9)],
      hl=[(72.0,0.7,jline(I+'hbl28.json',(1392,2231),3))],
      tr=[(72.3,74.5,jline(I+'hbl28.json',(1392,2231),3),'Unteroffiziere')]),
 dict(type='page',t0=74.5,t1=80.45,img=comp_books,ang=0,
      cam=[(74.5,896,668,0.60),(80.5,896,668,0.65)],
      ov=[('tag',74.8,80.5,428,-75,'BERLIN 1941'),('tag',75.3,80.5,1359,-75,'WASHINGTON 1943'),
          ('tag',76.0,80.5,428,1405,'AUSBILDUNG'),('tag',76.6,80.5,1359,1405,'FEINDERKENNUNG')]),
 dict(type='page',t0=80.3,t1=87.3,img=lambda:page(I+'hb_p4.png'),
      cam=[(80.3,1044,2400,0.95),(87.3,1044,2480,1.05)],
      hl=[(82.4,1.2,CP)],
      tr=[(82.7,87.0,CP,'Kragenspiegel')]),
]
SUBS=[]
LABELS=[
 (16.6,21.3,'REIBERT · AUSGABE 1938'),
 (21.7,27.2,'US WAR DEPARTMENT · 1943'),
 (33.1,43.2,'REIBERT · AUSGABE 1941'),
 (43.5,49.7,'REIBERT · 1938 / 1941'),
 (50.0,54.5,'REIBERT · 1941'),
 (54.8,63.2,'HANDBOOK · 1943'),
 (63.5,67.6,'HANDBOOK · VORWORT'),
 (71.7,74.4,'HANDBOOK · S. 22'),
 (80.5,87.0,'HANDBOOK · S. 4'),
]
CREDITS=[(0.6,16.0,'Foto: SLUB / Deutsche Fotothek'),(27.5,31.2,'Foto: SLUB / Deutsche Fotothek')]

# ---- remap the old timeline (first voice) onto the current voice by word starts ----
_o=[w[1] for w in json.load(open(I+'words_old.json'))[:202]]+[87.3]
_n=[w[1] for w in json.load(open(I+'words_new.json'))]
_n=_n+[_n[-1]+(87.3-_o[-2])]
def RM(t): return float(np.interp(t,_o,_n))
for sh in SHOTS:
    sh['t0'],sh['t1']=RM(sh['t0']),RM(sh['t1'])
    if 'cam' in sh: sh['cam']=[(RM(k[0]),)+tuple(k[1:]) for k in sh['cam']]
    if 'hl' in sh: sh['hl']=[(RM(a),max(0.15,RM(a+d)-RM(a)),b) for a,d,b in sh['hl']]
    if 'tr' in sh: sh['tr']=[(RM(a),RM(b))+tuple(r) for a,b,*r in sh['tr']]
    if 'ov' in sh: sh['ov']=[(o[0],RM(o[1]),RM(o[2]))+tuple(o[3:]) for o in sh['ov']]
LABELS=[(RM(a),RM(b),c) for a,b,c in LABELS]
CREDITS=[(RM(a),RM(b),c) for a,b,c in CREDITS]
T_END=RM(87.3)
