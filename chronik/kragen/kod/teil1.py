# Part 1: Kanca + Kapitel 1 "Zwei Bücher" (0:00 - 1:27). Times from words.json of vcut.wav.
import sys,json,numpy as np
from PIL import Image
sys.path.insert(0,__file__.rsplit('/',1)[0])
from kragen import page,composite,jline,asset,F_LAB
I=sys.argv[2].rstrip('/')+'/'
T_END=87.3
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
mp=json.load(open(I+'map_ritchie.png.json')); RX,RY=mp['ritchie']; WX,WY=mp['washington']
def mapimg(): return asset('map',lambda:Image.open(I+'map_ritchie.png').convert('RGBA'))
SHOTS=[
 dict(type='photo',t0=0,t1=16.45,img=fw_bw,
      cam=[(0,876,1250,1.12),(2.5,876,1300,1.15),(3.7,780,1500,1.9),(7.6,790,1500,2.0),(8.7,985,1505,2.5),(11.6,990,1505,2.6),(15.4,876,1225,1.12),(16.6,876,1220,1.11)],
      ov=FW_RING),
 dict(type='page',t0=16.3,t1=21.55,img=lambda:page(I+'r38_title.jpg'),
      cam=[(16.3,438,640,0.80),(17.6,470,360,1.2),(19.4,480,205,1.9),(21.6,480,198,2.0)],
      hl=[(20.05,0.5,(376,592,60,118))]),
 dict(type='page',t0=21.4,t1=27.45,img=lambda:page(I+'hb_cover.jpg',False),ang=0.6,
      cam=[(21.4,1083,1700,0.26),(27.5,1083,1800,0.28)],
      hl=[(23.45,0.7,(840,1350,2700,2930))]),
 dict(type='photo',t0=27.3,t1=31.5,img=fw_bw,
      cam=[(27.3,876,1300,1.12),(31.5,876,1380,1.3)],
      ov=[('num',28.85,31.5,985,1525,'1'),('num',29.2,31.5,530,1440,'2'),('num',29.55,31.5,1290,1460,'3')]),
 dict(type='card',t0=31.3,t1=33.2,n='1',title='ZWEI BÜCHER'),
 dict(type='page',t0=32.9,t1=43.45,img=lambda:page(I+'r41_title.jpg'),
      cam=[(32.9,420,1110,1.7),(35.9,420,1112,1.75),(36.9,410,240,1.45),(39.6,410,235,1.5),(40.8,410,100,2.0),(43.5,410,95,2.1)],
      hl=[(33.35,0.45,(500,720,1098,1136)),(34.2,1.2,(95,492,1098,1136)),(37.45,0.9,(85,722,148,222)),(38.4,0.35,(288,517,243,298)),(42.3,0.45,(294,518,70,112))]),
 dict(type='page',t0=43.3,t1=49.95,img=comp_titles,
      cam=[(43.3,968,668,0.72),(46.2,968,660,0.76),(46.8,500,400,1.15),(47.8,500,400,1.15),(48.3,1490,400,1.15),(50,1490,400,1.18)],
      hl=[(46.95,0.6,(316,698,330,392)),(48.5,0.7,(1238,1735,340,397))]),
 dict(type='page',t0=49.8,t1=53.0,img=lambda:page(I+'r41p-180.jpg'),
      cam=[(49.8,661,700,0.80),(53.0,661,560,0.95)]),
 dict(type='page',t0=52.85,t1=54.75,img=lambda:page(I+'r41p-139.jpg'),ang=0.7,
      cam=[(52.85,640,560,1.25),(54.8,600,470,1.45)],
      hl=[(53.95,0.5,(430,780,422,466))]),
 dict(type='page',t0=54.6,t1=63.45,img=lambda:page(I+'hb_p5.png'),
      cam=[(54.6,990,420,1.5),(56.0,990,400,1.6),(59.2,990,400,1.6),(60.2,690,500,1.3),(63.5,690,505,1.35)],
      hl=[(55.25,0.7,(728,1172,318,377)),(57.0,0.9,(742,1252,372,420)),(60.1,2.8,(180,1205,472,528))]),
 dict(type='page',t0=63.3,t1=67.9,img=lambda:page(I+'hb_fw.png'),
      cam=[(63.3,1000,FW_Y,1.0),(67.9,1000,FW_Y+10,1.12)],
      hl=[(64.0,1.0,jline(I+'hbl3.json',fwP,1,6)),(65.2,0.8,jline(I+'hbl3.json',fwP,2,0,2)),(66.4,1.0,jline(I+'hbl3.json',fwP,2,2,5))]),
 dict(type='photo',t0=67.6,t1=71.65,img=mapimg,
      cam=[(67.6,2050,1100,0.62),(71.7,2015,1100,1.25)],
      ov=[('dot',67.9,71.7,RX,RY),('mtext',68.1,71.7,RX+40,RY-40,'CAMP RITCHIE, MARYLAND'),
          ('dot',68.9,71.7,WX,WY),('mtext',69.1,71.7,WX+40,WY+20,'WASHINGTON')]),
 dict(type='page',t0=71.5,t1=74.65,img=lambda:page(I+'hbp-28.png'),
      cam=[(71.5,696,640,0.8),(74.7,700,720,0.9)],
      hl=[(72.0,0.7,jline(I+'hbl28.json',(1392,2231),3))]),
 dict(type='page',t0=74.5,t1=80.45,img=comp_books,ang=0,
      cam=[(74.5,896,668,0.60),(80.5,896,668,0.65)],
      ov=[('tag',74.8,80.5,428,-75,'BERLIN 1941'),('tag',75.3,80.5,1359,-75,'WASHINGTON 1943'),
          ('tag',76.0,80.5,428,1405,'AUSBILDUNG'),('tag',76.6,80.5,1359,1405,'FEINDERKENNUNG')]),
 dict(type='page',t0=80.3,t1=87.3,img=lambda:page(I+'hb_p4.png'),
      cam=[(80.3,1044,2400,0.95),(87.3,1044,2480,1.05)],
      hl=[(82.4,1.2,jline(I+'hbl10.json',(2088,3346),34,3,6))]),
]
SUBS=[
 (22.0,27.2,'Handbuch zur Erkennung des deutschen Heeres, 1943'),
 (33.4,36.4,'Verlag von E. S. Mittler & Sohn / Berlin 1941'),
 (37.4,39.6,'Der Dienstunterricht im Heere'),
 (46.9,48.3,'Ausgabe für den Kanonier · 1938'),
 (48.4,49.8,'Ausgabe für den Panzerjäger · 1941'),
 (55.3,59.4,'KRIEGSMINISTERIUM\nWashington, 9. April 1943'),
 (60.2,63.3,'Handbuch zur Erkennung des deutschen Heeres'),
 (63.7,67.7,'Dieses Handbuch wurde im Military Intelligence Training Center,\nCamp Ritchie, Maryland, erstellt.'),
 (72.0,74.4,'UNTEROFFIZIERE'),
 (82.5,86.9,'Unterscheidungsmerkmale: (1) Kragenspiegel'),
]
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
