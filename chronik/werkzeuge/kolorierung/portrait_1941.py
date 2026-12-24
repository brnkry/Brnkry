# Handkolorierung des Panzeroffiziers 1941 (08): Helligkeit aus dem Foto, Farbe aus Masken (Lab). Aufruf im Arbeitsordner mit src.png + up4.png
import cv2, numpy as np
S=4; up=cv2.imread('up4.png',0); src=cv2.imread('src.png',0); H,W=up.shape
lan=cv2.resize(src,(W,H),interpolation=cv2.INTER_CUBIC)
P=lambda p:(np.array(p,np.float32)*S).astype(np.int32)
def poly(ps,f=1.0):
    m=np.zeros((H,W),np.uint8)
    for p in ps: cv2.fillPoly(m,[P(p)],255)
    return cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),f*S)
def line(ps,w,f=.4,closed=False):
    m=np.zeros((H,W),np.uint8)
    for p in ps: cv2.polylines(m,[P(p)],closed,255,int(w*S),cv2.LINE_AA)
    return cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),f*S)
# Kratzer
sc=np.zeros((H,W),np.uint8)
for p in ([(125,418),(116,488)],[(107.5,518),(107.5,540)],[(202,396),(202,410)],[(185,648),(185,665)],[(282,684),(282,708)],[(391,710),(391,732)],[(359,727),(358,748)],[(367,732),(367,745)],[(416,482),(424,481)],[(392,498),(405,499.5)],[(145,738),(145,762)]): cv2.line(sc,tuple(P(p[0])),tuple(P(p[1])),255,9)
up=cv2.inpaint(up,sc,7,cv2.INPAINT_TELEA)
bgs=np.zeros((H,W),np.uint8)
for p in ([(14,60),(14,145)],[(72,215),(72,435)],[(104,322),(110,318)],[(110,318),(115,325)],[(115,325),(125,352)],[(103,331),(106,333)]): cv2.line(bgs,tuple(P(p[0])),tuple(P(p[1])),255,13)
up=cv2.inpaint(up,bgs,9,cv2.INPAINT_TELEA)
# Abzeichen: naeher am Original als am Modell
ins=poly([[(86,490),(120,490),(120,518),(86,518)],[(352,490),(388,490),(388,520),(352,520)],[(28,680),(94,680),(94,740),(28,740)],[(242,96),(310,96),(310,144),(242,144)],[(240,752),(355,752),(355,800),(240,800)]],1.5)
L8=up*(1-.75*ins)+lan*.75*ins
L=L8.astype(np.float32)/255*100
# Person
g=cv2.cvtColor(src,cv2.COLOR_GRAY2BGR); outline=[(143,262),(141,150),(178,112),(230,92),(285,82),(330,95),(345,130),(357,185),(357,210),(364,262),(360,330),(346,400),(338,408),(368,428),(392,438),(430,442),(500,482),(512,495),(512,798),(0,798),(0,500),(8,488),(90,445),(150,415),(176,385),(177,350),(160,350),(140,310),(126,268)]
pm=(poly([outline],.5)[::S,::S]>.5).astype(np.uint8); k=lambda n:np.ones((n,n),np.uint8)
gc=np.where(cv2.erode(pm,k(9))>0,1,np.where(pm>0,3,np.where(cv2.dilate(pm,k(9))>0,2,0))).astype(np.uint8)
person=cv2.GaussianBlur(cv2.resize(pm.astype(np.float32),(W,H)),(0,0),3)
a=np.zeros((H,W),np.float32); b=a.copy()
def over(m,ca,cb):
    global a,b
    a=a*(1-m)+ca*m; b=b*(1-m)+cb*m
q=np.clip((85-L)/50,0,1); over(1-person,-8*q-2,13*q+6)
over(person,0,-1)                                              # schwarzes Tuch
skin=poly([[(143,262),(162,250),(220,238),(300,223),(358,190),(366,262),(362,330),(348,395),(318,432),(300,446),(265,470),(232,470),(205,452),(186,420),(180,390),(178,350),(160,352),(140,312),(125,268),(134,262)]],.9)*person
s=np.clip(L/60,.55,1.05); over(skin,10.5*s,14*s)
for c,r,k1,A,B in (((225,335),20,.35,18,17),((338,335),14,.3,18,17),((302,335),13,.35,18,16),((150,310),22,.35,17,16)):
    m=np.zeros((H,W),np.uint8); cv2.circle(m,tuple(P(c)),r*S,255,-1); over(cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),8*S)*k1*skin,A,B)
over(poly([[(257,375),(295,374),(328,375),(318,384),(296,389),(270,383)]],1.6)*.4,19,12)
over(poly([[(147,262),(172,250),(178,285),(170,290)]],3)*.7*skin,3,9)
shirt=poly([[(177,392),(186,420),(205,452),(232,472),(264,472),(300,446),(316,436),(306,470),(288,520),(262,552),(232,600),(222,612),(208,585),(188,540),(172,500),(164,460),(170,420)]],1)*(1-skin)
over(shirt,-.5,.8)
over(poly([[(232,473),(263,473),(270,500),(266,530),(252,580),(234,600),(243,532),(222,500)]],1),0,-1)
bright=lambda lo,hi:np.clip((L-lo)/(hi-lo),0,1)
pink=line([[(110,440),(90,458),(62,500),(42,540),(31,568),(33,577),(62,572),(110,558),(138,540),(150,525)],[(301,521),(315,525),(345,545),(385,561),(420,568),(429,566),(424,535),(405,495),(388,458),(372,432)]],11)
pink=np.maximum(pink,line([[(89,478),(130,470),(116,537),(110,540),(74,549),(72,544)],[(352,463),(367,473),(388,478),(391,545),(384,546),(350,531)]],11,closed=True))
pink=np.maximum(pink,line([[(250,221),(278,190),(296,167),(310,170),(330,193),(342,201)]],11)*(1-line([[(301,191),(301.5,191)]],35,.3)))
pink*=1-poly([[(140,505),(148,505),(148,523),(140,524)],[(304,512),(318,514),(318,520),(306,518)],[(320,200),(336,203),(332,212),(318,206)],[(386,436),(430,440),(480,458),(470,482),(420,462),(388,447)]],.3)
pink*=1-poly([[(338,204),(362,190),(362,225),(330,225)]],.4)
pw=pink*bright(38,56); over(pw,22,1)
L=L-pw*np.clip(L-64,0,30)*.55
cock=line([[(303.5,190.5),(303.8,190.5)]],9,.3); over(cock,42,24); L=L-cock*0
silver=np.maximum(ins,poly([[(5,490),(90,447),(104,447),(60,480),(8,505)],[(386,436),(430,440),(480,458),(510,488),(508,505),(470,482),(420,462)]],1))*bright(45,65)
over(silver,0,-1.5)
cloth=np.clip(person-skin-shirt,0,1)*(1-bright(38,60)); L=L*(1-cloth*.32)
L=np.clip((L-2)*1.03,0,100)
np.random.seed(1); gr=cv2.GaussianBlur(np.random.normal(0,1,(H,W)).astype(np.float32),(0,0),1.3); L=np.clip(L+gr*2.2,0,100)
o=cv2.cvtColor(np.dstack([L,a,b]).astype(np.float32),cv2.COLOR_LAB2BGR); o=(np.clip(o,0,1)*255).astype(np.uint8)
cv2.imwrite('farbe.jpg',o,[1,93]); cv2.imwrite('sw.jpg',np.clip(L8+gr*4,0,255).astype(np.uint8),[1,93])
