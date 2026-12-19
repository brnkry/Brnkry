import sys, runpy
from PIL import Image, ImageDraw
S='/tmp/claude-0/s/732440802147/scratchpad'
sys.argv=['x', f'{S}/dl/siege/siege.mov', f'{S}/wk/fonts/Quarterback.otf', f'{S}/geo', f'{S}/hilfe', 'Z']
g=runpy.run_path('/home/user/Brnkry/chronik/tagfuertag/thumbnails/make_thumbs_w2.py')
W,H,RED,IVORY,WHITE=g['W'],g['H'],g['RED'],g['IVORY'],g['WHITE']
tl,qb,put,plate,title,bryan,PL=g['tl'],g['qb'],g['put'],g['plate'],g['title'],g['bryan'],g['PL']
def base():
    c=bryan(574.5,0,40,720,contrast=1.08,lift=0.47); title(c,[('WO BLEIBT DIE',None),('HILFE?',PL)],size=92); return c
def badge(c,x,y,s='WOCHE 2',size=40,pad=12):
    T=tl(s,qb(size),4); d=ImageDraw.Draw(c)
    d.rectangle([x,y,x+T.width+2*pad,y+T.height+2*pad],fill=RED+(255,)); put(c,T,(x+pad,y+pad),WHITE,shadow=0); return x+T.width+2*pad, y+T.height+2*pad
# V1: rotes Feld WOCHE 2 links unten, daneben Ort und Datum
c=base(); T=tl('WARSCHAU, SEPTEMBER 1939',qb(30),4); y=H-34-T.height
x1,y1=badge(c,40,y-14,size=34,pad=10); put(c,T,(x1+18,y),IVORY,shadow=240); c.convert('RGB').save(f'{S}/hilfe/V1.jpg',quality=93)
# V2: Serienzeile + rotes Feld, ohne Ortsangabe
c=base(); T=tl('DER ZWEITE WELTKRIEG',qb(28),4); put(c,T,(40,H-40-60-T.height-10),IVORY,shadow=240)
badge(c,40,H-40-60,size=40,pad=10); c.convert('RGB').save(f'{S}/hilfe/V2.jpg',quality=93)
# V3: WOCHE 2 klein unter dem Titel, Ort links unten wie bisher
c=base(); plate(c,'WARSCHAU, SEPTEMBER 1939'); T=tl('WOCHE 2',qb(30),4); bw=T.width+20; badge(c,(W-bw)//2,128,size=30,pad=10); c.convert('RGB').save(f'{S}/hilfe/V3.jpg',quality=93)
