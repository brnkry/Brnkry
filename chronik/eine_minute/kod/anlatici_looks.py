import sys, subprocess, numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont
SRC, OUT, QB = sys.argv[1:4]
W,H=360,480
raw=subprocess.run(['ffmpeg','-v','error','-i',SRC,'-vf',f'scale={W}:{H},format=gray','-r','25','-f','rawvideo','-'],capture_output=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W).astype(np.float32)/255
n=len(fr); rng=np.random.default_rng(1)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
vig=np.clip(1-0.9*(((xx-W/2)/(W*.7))**2+((yy-H*.45)/(H*.7))**2),0,1)
def newsreel(g,i):
    g=np.clip((g-0.45)*1.35+0.45,0,1)
    g=g*(1+rng.normal(0,0.03))*vig
    g=g+rng.normal(0,0.06,g.shape)
    if rng.random()<0.15: g[:,rng.integers(W)]+=0.25   # Kratzer
    return np.clip(g,0,1)
side=np.clip((xx/W-0.15)/0.55,0,1)**1.6        # Licht von rechts
def shadow(g,i):
    b=np.asarray(Image.fromarray((g*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)))/255
    v=(b**2.6)*side*1.9
    v=np.where(v<0.10,v*0.25,v)                     # Schatten zulaufen lassen
    v=np.clip(v,0,1)*vig + rng.normal(0,0.03,g.shape)
    return np.clip(v,0,1)
lines=(np.sin((xx*0.7+yy*0.7)*0.9)*0.5+0.5)        # diagonale Strichlage
lines2=(np.sin((xx*0.7-yy*0.7)*0.9)*0.5+0.5)
def engraving(g,i):
    b=np.asarray(Image.fromarray((g*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)))/255
    b=np.clip((b-0.25)/0.6,0,1)
    out=np.where(b>lines*0.9+0.05,1.0,0.0)
    out=np.where(b<0.35, np.where(b>lines2*0.5,out,0.0), out)  # Kreuzschraffur in Schatten
    e=np.asarray(Image.fromarray((b*255).astype(np.uint8)).filter(ImageFilter.FIND_EDGES))/255
    out=np.clip(out-(e>0.12)*1.0,0,1)
    paper=np.array([0.93,0.89,0.80]); ink=np.array([0.12,0.10,0.09])
    return out[...,None]*paper+(1-out[...,None])*ink
looks=[('1937 HABER FİLMİ',newsreel),('GÖLGEDEKİ ANLATICI',shadow),('GRAVÜR',engraving)]
f=ImageFont.truetype(QB,26); S=2
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W*3*S//1+40}x{H*S//1+60}','-r','25','-i','-',
  '-i',SRC,'-map','0:v','-map','1:a','-c:v','libx264','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-shortest',OUT],stdin=subprocess.PIPE)
for i in range(n):
    can=Image.new('RGB',(W*3*S+40,H*S+60),(20,20,22)); d=ImageDraw.Draw(can)
    for k,(name,fn) in enumerate(looks):
        o=fn(fr[i],i)
        if o.ndim==2: o=np.stack([o,o*0.985,o*0.95],-1)
        im=Image.fromarray((o*255).astype(np.uint8)).resize((W*S,H*S),Image.BICUBIC)
        can.paste(im,(10+k*(W*S+10),50)); d.text((10+k*(W*S+10)+W*S/2,26),name,font=f,fill=(230,230,230),anchor='mm')
    if i==n//2: can.save(OUT.replace('.mp4','.jpg'))
    p.stdin.write(can.tobytes())
p.stdin.close(); p.wait()
