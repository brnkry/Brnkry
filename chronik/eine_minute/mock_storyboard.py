import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FR, QB, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
W,H=1080,1920; IV=(236,232,222); RED=(178,22,34); GR=(150,148,142)
def F(s): return ImageFont.truetype(QB, s)
def plate(t, zoom=1.0, cx=0.5, cy=0.5):
    im=Image.open(f'{FR}/f{t}.png').convert('L')
    h=int(1380*zoom); w=int(im.width*h/im.height)
    im=im.resize((w,h),Image.LANCZOS)
    x=int((w-W)*cx); y=int((h-1380)*cy)
    im=im.crop((x,y,x+W,y+1380))
    a=np.asarray(im).astype(np.float32)
    a=(a-a.mean())*1.12+a.mean()-6
    rng=np.random.default_rng(t); a+=rng.normal(0,7,a.shape)
    can=np.zeros((H,W),np.float32); can[540:540+1380]=a
    yy=np.arange(H)[:,None]; xx=np.arange(W)[None,:]
    fade=np.clip((yy-540)/300,0,1)**1.4
    vig=1-0.45*(((xx-W/2)/(W*0.75))**2+((yy-1150)/(H*0.6))**2)
    can=can*fade*np.clip(vig,0,1)
    rgb=np.stack([can*1.0,can*0.985,can*0.95],-1)  # leicht warmes Silber, kein Orange
    return Image.fromarray(np.clip(rgb,0,255).astype(np.uint8))
def counter(im, sec, frac):
    d=ImageDraw.Draw(im); col=RED if sec<=10 else IV
    d.text((W/2,150),'EINE MINUTE VOR',font=F(38),fill=GR,anchor='mm')
    txt='01:00' if sec==60 else f'00:{sec:02d}'
    d.text((W/2,300),txt,font=F(210),fill=col,anchor='mm')
    # Sekundenleiste: 60 Striche, abgelaufene grau
    x0,x1,y=150,930,440
    for i in range(60):
        x=x0+(x1-x0)*i/59; on=i< sec
        d.line([(x,y-(14 if i%10==0 else 8)),(x,y+(14 if i%10==0 else 8))],
               fill=(col if on else (60,60,60)),width=4 if i%10==0 else 3)
def label(im, lines, y, sizes, cols):
    d=ImageDraw.Draw(im)
    prev=None
    for l,s,c in zip(lines,sizes,cols):
        if prev: y+=prev*0.62+s*0.62
        d.text((W/2,y),l,font=F(s),fill=c,anchor='mm'); prev=s
def shadowbox(im,y0,y1):
    a=np.asarray(im).astype(np.float32); yy=np.arange(H)[:,None]
    m=np.clip(1-np.abs(yy-(y0+y1)/2)/((y1-y0)/2+120),0,1)**1.5*0.7
    return Image.fromarray((a*(1-m[...,None])).astype(np.uint8))
fr=[]
# 1 Opening 0:60
im=plate(201,1.0,0.55); im=shadowbox(im,1180,1500); counter(im,60,0)
label(im,['LAKEHURST, NEW JERSEY','6. MAI 1937','19:24 UHR'],1230,[62,110,62],[IV,IV,GR])
d=ImageDraw.Draw(im); d.rectangle([742,1388,754,1436],fill=IV)  # Schreibmaschinen-Cursor
fr.append(('0:00  Açılış: daktilo kartı',im))
# 2 Fakt 0:41
im=plate(66,1.15,0.35,0.3); im=shadowbox(im,1300,1520); counter(im,41,0)
label(im,['245 METER'],1360,[150],[IV]); label(im,['FAST SO LANG WIE DIE TITANIC'],1470,[48],[GR])
fr.append(('0:19  Bilgi yazısı',im))
# 3 Feuer 0:07
im=plate(219,1.0,0.5); counter(im,7,0)
fr.append(('0:53  Son 10 saniye: kırmızı',im))
# 4 Ende 0:00
im=plate(267,1.05,0.5); im=shadowbox(im,1150,1560); counter(im,0,0)
label(im,['36 TOTE','62 ÜBERLEBENDE'],1240,[150,80],[IV,GR])
label(im,['DAS ENDE DER LUFTSCHIFFE'],1470,[46],[GR])
fr.append(('1:00+  Sonuç kartı',im))
for i,(c,im) in enumerate(fr): im.save(f'{OUT}/kare{i+1}.jpg',quality=92)
sc=0.45; w=int(W*sc); h=int(H*sc)
sh=Image.new('RGB',(w*4+50,h+90),(24,24,26)); d=ImageDraw.Draw(sh)
for i,(c,im) in enumerate(fr):
    sh.paste(im.resize((w,h),Image.LANCZOS),(10+i*(w+10),10))
    d.text((10+i*(w+10)+w/2,h+50),c,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',26),fill=(220,220,220),anchor='mm')
sh.save(f'{OUT}/storyboard.jpg',quality=92)
