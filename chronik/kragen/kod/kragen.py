# Kragen long video engine: documents with highlighter, photos with rings, map, chapter cards.
# usage: python3 kragen.py SPEC_MODULE IMGDIR OUTDIR part n   (renders every n-th frame starting at part)
import sys,math,json,importlib.util
import numpy as np
from PIL import Image,ImageFilter,ImageDraw,ImageFont
W,H,FPS=1920,1080,25
FONTS='/home/user/Brnkry/chronik/fonts/'
TYPE='/usr/share/fonts/X11/Type1/c0419bt_.pfb'; TYPEB='/usr/share/fonts/X11/Type1/c0583bt_.pfb'
def font(p,s): return ImageFont.truetype(p,s)
OSW=FONTS+'saira-condensed-latin-{}-normal.woff'
F_SUB=font(OSW.format(500),44)
F_LAB=font(OSW.format(600),34); F_TAG=font(OSW.format(600),50); F_CRED=font(OSW.format(500),24)
F_CARDN=font(OSW.format(700),200); F_CARDT=font(OSW.format(600),70)
F_MAP=font(OSW.format(600),40)
import os
# palette: KRAGEN_PAL="hl_r,hl_g,hl_b;acc_r,acc_g,acc_b" (highlighter colour; accent for rings, bars, card numbers)
_pal=os.environ.get('KRAGEN_PAL','128,162,204;196,212,228').split(';')
YEL=np.array([float(v) for v in _pal[0].split(',')]); YELc=tuple(int(v) for v in _pal[1].split(','))
INK=np.array([38,32,28],float); PAPER=np.array([242,233,212],float)
def ease(p): p=max(0.,min(1.,p)); return p*p*(3-2*p)
def lerp(a,b,p): return a+(b-a)*p
# ---------- assets ----------
_cache={}
def tone(im):
    a=np.asarray(im.convert('L')).astype(float)
    lo,hi=np.percentile(a,1.5),np.percentile(a,97.5)
    a=np.clip((a-lo)/(hi-lo),0,1)**1.1
    return Image.fromarray((INK+(PAPER-INK)*a[...,None]).astype(np.uint8))
def asset(key,fn):
    if key not in _cache: _cache[key]=fn()
    return _cache[key]
def page(path,toned=True,crop=None):
    def f():
        im=Image.open(path).convert('RGB')
        if crop: im=im.crop(crop)
        return (tone(im) if toned else im).convert('RGBA')
    return asset(('p',path,toned,crop),f)
def composite(items,gap=70):
    # items: [(RGBA image, height)] side by side, transparent gap; returns image + x offsets/scales
    sc=[];ims=[]
    for im,h in items:
        s=h/im.height; ims.append(im.resize((round(im.width*s),h),Image.LANCZOS)); sc.append(s)
    Wt=sum(i.width for i in ims)+gap*(len(ims)-1); Ht=max(i.height for i in ims)
    out=Image.new('RGBA',(Wt,Ht),(0,0,0,0)); x=0; offs=[]
    for i in ims: out.paste(i,(x,(Ht-i.height)//2)); offs.append((x,(Ht-i.height)//2)); x+=i.width+gap
    return out,offs,sc
def jline(jpath,size,li,w0=0,w1=None,pad=0.25):
    L=json.load(open(jpath))[li]; ws=L[w0:w1]
    x0=min(w[0] for w in ws)*size[0]; x1=max(w[2] for w in ws)*size[0]
    y0=min(w[1] for w in ws)*size[1]; y1=max(w[3] for w in ws)*size[1]; h=y1-y0
    return (x0-h*0.15,x1+h*0.15,y0-h*pad,y1+h*pad)
# ---------- background ----------
rng=np.random.default_rng(1)
yy,xx=np.mgrid[0:H,0:W]
D=np.sqrt(((xx-W/2)/(W*0.7))**2+((yy-H/2)/(H*0.7))**2)
bg=np.zeros((H,W,3)); bg[:]=np.array([44,40,35],float); bg*=(1-0.55*np.clip(D,0,1)**1.6)[...,None]
bg+=rng.normal(0,3,(H,W,1))
BG=Image.fromarray(np.clip(bg,0,255).astype(np.uint8))
VIG=(1-0.38*np.clip(D,0,1)**2)[...,None].astype(np.float32)
# ---------- camera ----------
def cam_at(keys,t):
    if t<=keys[0][0]: return keys[0][1:]
    for a,b in zip(keys,keys[1:]):
        if t<=b[0]:
            p=ease((t-a[0])/(b[0]-a[0])) if b[0]>a[0] else 1
            return tuple(lerp(a[i],b[i],p) for i in (1,2,3))
    return keys[-1][1:]
def affine(cx,cy,z,ang):
    ang=math.radians(ang); ca,sa=math.cos(ang),math.sin(ang)
    a=ca/z; b=sa/z; c=-sa/z; d=ca/z
    ox=cx-(a*W/2+b*H/2); oy=cy-(c*W/2+d*H/2)
    return (a,b,ox,c,d,oy)
def to_screen(x,y,cx,cy,z,ang):
    ang=math.radians(ang); ca,sa=math.cos(ang),math.sin(ang)
    dx,dy=(x-cx)*z,(y-cy)*z
    # inverse of page = R^-1 * screen/z  ->  screen = R*(page-c)*z
    return (W/2+ca*dx-sa*dy, H/2+sa*dx+ca*dy)
# ---------- highlighter ----------
def rough_mask(w,h,seed):
    r=np.random.default_rng(seed)
    k=max(8,w//25)
    top=np.convolve(r.normal(0,1,w+2*k),np.ones(k)/k,'same')[k:k+w]*h*0.10+h*0.07
    bot=h-(np.convolve(r.normal(0,1,w+2*k),np.ones(k)/k,'same')[k:k+w]*h*0.10+h*0.07)
    ys=np.arange(h)[:,None]
    m=((ys>=top[None,:])&(ys<=bot[None,:])).astype(float)
    m*=0.86+0.14*r.random((1,w))
    xs=np.arange(w); m*=np.clip(np.minimum(xs+1,w-xs)/(h*0.25),0,1)[None,:]
    return m
def with_hl(pg,hls,t):
    out=None
    for i,(ts,dur,(x0,x1,y0,y1)) in enumerate(hls):
        if t<ts: continue
        p=ease((t-ts)/dur) if dur>0 else 1
        X0,X1,Y0,Y1=int(x0),int(x1),int(y0),int(y1)
        xe=int(X0+(X1-X0)*p)
        if xe<=X0+2: continue
        if out is None: out=pg.copy()
        reg=np.asarray(out.crop((X0,Y0,xe,Y1))).astype(float)
        m=asset(('m',X1-X0,Y1-Y0,i),lambda:rough_mask(X1-X0,Y1-Y0,i+7))[:,:xe-X0]
        a=(0.80*m)[...,None]
        rgb=reg[...,:3]*(1-a)+reg[...,:3]*(YEL/255)*a
        reg[...,:3]=rgb
        out.paste(Image.fromarray(reg.astype(np.uint8),'RGBA'),(X0,Y0))
    return pg if out is None else out
# ---------- overlays ----------
def alpha_t(t,t0,t1,fi=0.25,fo=0.25):
    if t<t0 or t>t1: return 0
    return min(1,(t-t0)/fi if fi>0 else 1,(t1-t)/fo if fo>0 else 1)
def draw_text_center(dr,x,y,txt,f,fill):
    b=dr.textbbox((0,0),txt,font=f); dr.text((x-(b[2]-b[0])/2-b[0],y-(b[3]-b[1])/2-b[1]),txt,font=f,fill=fill)
def subtitle(fr,txt,a):
    if a<=0: return
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); dr=ImageDraw.Draw(lay)
    lines=txt.split('\n'); lh=56
    wmax=max(dr.textbbox((0,0),l,font=F_SUB)[2] for l in lines)
    hh=lh*len(lines)+34; y0=H-70-hh
    dr.rounded_rectangle((W/2-wmax/2-36,y0,W/2+wmax/2+36,y0+hh),12,fill=(14,13,12,int(185*a)))
    dr.rectangle((W/2-wmax/2-36,y0,W/2-wmax/2-30,y0+hh),fill=YELc+(int(230*a),))
    for i,l in enumerate(lines): draw_text_center(dr,W/2,y0+17+lh*i+lh/2,l,F_SUB,(245,240,228,int(255*a)))
    fr.alpha_composite(lay)
def label(fr,txt,t,t0,t1,pos='tl'):
    a=alpha_t(t,t0,t1,0.15,0.3)
    if a<=0: return
    n=int(len(txt)*min(1,(t-t0)/0.7))
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); dr=ImageDraw.Draw(lay)
    s=txt[:n]
    if pos=='tl':
        b=dr.textbbox((92,74),txt,font=F_LAB)
        dr.rectangle((70,64,b[2]+18,128),fill=(14,13,12,int(205*a)))
        dr.rectangle((70,64,76,128),fill=YELc+(int(220*a),)); dr.text((92,78),s,font=F_LAB,fill=(236,226,204,int(240*a)))
    fr.alpha_composite(lay)
def credit(fr,txt,a):
    if a<=0: return
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); dr=ImageDraw.Draw(lay)
    b=dr.textbbox((0,0),txt,font=F_CRED); dr.text((W-60-b[2],H-48),txt,font=F_CRED,fill=(225,215,195,int(150*a)))
    fr.alpha_composite(lay)
def ring(dr,x,y,r,p,a,width=6):
    if p<=0: return
    ext=360*p
    for g,al in ((width+8,0.25),(width,1.0)):
        dr.arc((x-r,y-r,x+r,y+r),-90,-90+ext,fill=YELc+(int(255*a*al),),width=g)
def num_marker(dr,x,y,n,a,s=1.0):
    r=30*s
    dr.ellipse((x-r,y-r,x+r,y+r),fill=(18,16,14,int(210*a)),outline=YELc+(int(255*a),),width=4)
    draw_text_center(dr,x,y+2,n,F_LAB,YELc+(int(255*a),))
# ---------- shots ----------
def render_page(sh,t):
    pg=sh['img']() if callable(sh['img']) else sh['img']
    pg=with_hl(pg,sh.get('hl',[]),t)
    cx,cy,z=cam_at(sh['cam'],t); ang=sh.get('ang',-0.8)
    out=pg.transform((W,H),Image.AFFINE,affine(cx,cy,z,ang),resample=Image.BICUBIC,fillcolor=(0,0,0,0))
    al=out.split()[3]
    sd=Image.new('RGBA',(W,H),(0,0,0,0)); sd.putalpha(al.filter(ImageFilter.GaussianBlur(20)).point(lambda v:int(v*0.65)))
    fr=BG.copy().convert('RGBA'); fr.alpha_composite(sd,(16,20)); fr.alpha_composite(out)
    if z>1.15: fr=fr.filter(ImageFilter.UnsharpMask(radius=1.6,percent=55,threshold=2))
    for tr in sh.get('tr',[]):
        fr=interlinear(fr,tr,t,cx,cy,z,ang)
    overlays(fr,sh,t,cx,cy,z,ang)
    return fr
F_TR={}
def interlinear(fr,tr,t,cx,cy,z,ang):
    # tr=(t0,t1,(x0,x1,y0,y1) page box, German text): only the highlighted line stays sharp,
    # the German translation is written large in dark ink [in brackets] over the blurred page below it
    t0,t1,(x0,x1,y0,y1),txt=tr
    a=alpha_t(t,t0,t1,0.4,0.4)
    if a<=0: return fr
    p0=to_screen(x0,y0,cx,cy,z,ang); p1=to_screen(x1,y1,cx,cy,z,ang)
    sx0,sy0,sx1,sy1=min(p0[0],p1[0]),min(p0[1],p1[1]),max(p0[0],p1[0]),max(p0[1],p1[1])
    lh=sy1-sy0; fs=int(max(54,min(82,lh*1.25)))
    f=F_TR.get(fs) or F_TR.setdefault(fs,font(OSW.format(600),fs))
    lines=txt.split('\n'); lines=['[ '+lines[0]]+lines[1:]; lines[-1]+=' ]'
    m=Image.new('L',(W//4,H//4),0); md=ImageDraw.Draw(m)
    md.rounded_rectangle(((sx0-18)/4,(sy0-10)/4,(sx1+18)/4,(sy1+8)/4),4,fill=255)
    m=m.filter(ImageFilter.GaussianBlur(3)).resize((W,H),Image.BILINEAR).point(lambda v:int(v*a+255*(1-a)))
    bl=fr.filter(ImageFilter.GaussianBlur(10))
    bl=Image.blend(bl,Image.new('RGBA',(W,H),(236,230,214,255)),0.35)
    fr=Image.composite(fr,bl,m)
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); dr=ImageDraw.Draw(lay)
    tw=max(dr.textbbox((0,0),l,font=f)[2] for l in lines)
    x=max(60,min(sx0,W-90-tw)); y=sy1+max(14,lh*0.35)
    n=sum(len(l) for l in lines); k_=int(n*min(1,(t-t0-0.15)/max(0.6,0.022*n)))
    for l in lines:
        s=l[:max(0,k_)]; k_-=len(l)
        dr.text((x,y),s,font=f,fill=(22,42,84,int(255*a)),stroke_width=3,stroke_fill=(240,234,220,int(200*a))); y+=int(fs*1.22)
    fr.alpha_composite(lay)
    return fr
def render_photo(sh,t):
    im=sh['img']() if callable(sh['img']) else sh['img']
    cx,cy,z=cam_at(sh['cam'],t)
    fr=im.transform((W,H),Image.AFFINE,affine(cx,cy,z,0),resample=Image.BICUBIC,fillcolor=(0,0,0,255)).convert('RGBA')
    overlays(fr,sh,t,cx,cy,z,0)
    return fr
def render_card(sh,t):
    fr=BG.copy().convert('RGBA'); a=alpha_t(t,sh['t0'],sh['t1'],0.3,0.3)
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); dr=ImageDraw.Draw(lay)
    p=ease((t-sh['t0'])/0.6)
    draw_text_center(dr,W/2,H/2-95,sh['n'],F_CARDN,YELc+(int(255*a),))
    lw=int(520*p); dr.rectangle((W/2-lw/2,H/2+40,W/2+lw/2,H/2+44),fill=(236,226,204,int(200*a)))
    draw_text_center(dr,W/2,H/2+110,sh['title'],F_CARDT,(236,226,204,int(255*a)))
    fr.alpha_composite(lay); return fr
def overlays(fr,sh,t,cx,cy,z,ang):
    lay=None
    for o in sh.get('ov',[]):
        kind=o[0]; t0,t1=o[1],o[2]
        if t<t0 or t>t1: continue
        if lay is None: lay=Image.new('RGBA',(W,H),(0,0,0,0)); dr=ImageDraw.Draw(lay)
        a=alpha_t(t,t0,t1,0.2,0.35)
        if kind=='ring':
            x,y=to_screen(o[3],o[4],cx,cy,z,ang); ring(dr,x,y,o[5]*z,ease((t-t0)/0.6),a)
        elif kind=='num':
            x,y=to_screen(o[3],o[4],cx,cy,z,ang); num_marker(dr,x,y,o[5],a*ease((t-t0)/0.3),1.45)
        elif kind=='dot':
            x,y=to_screen(o[3],o[4],cx,cy,z,ang); pr=(t-t0)%1.6/1.6
            dr.ellipse((x-14,y-14,x+14,y+14),fill=YELc+(int(255*a),))
            rr=14+60*pr; dr.ellipse((x-rr,y-rr,x+rr,y+rr),outline=YELc+(int(200*a*(1-pr)),),width=4)
        elif kind=='mtext':
            x,y=to_screen(o[3],o[4],cx,cy,z,ang); f=o[6] if len(o)>6 else F_LAB
            n=int(len(o[5])*min(1,(t-t0)/0.5))
            dr.text((x,y-20),o[5][:n],font=f,fill=(240,232,214,int(250*a)),stroke_width=3,stroke_fill=(12,11,10,int(200*a)))
        elif kind=='pline':  # pencil line drawn progressively: o[3]=points, o[4]=rgb, o[5]=width
            pts=[to_screen(x,y,cx,cy,z,ang) for x,y in o[3]]; p=ease((t-t0)/o[6]) if len(o)>6 else ease((t-t0)/1.2)
            L=[math.dist(pts[i],pts[i+1]) for i in range(len(pts)-1)]; tot=sum(L)*p; acc=[pts[0]]
            for i,l in enumerate(L):
                if tot<=0: break
                q=min(1,tot/l) if l>0 else 1; acc.append((pts[i][0]+(pts[i+1][0]-pts[i][0])*q,pts[i][1]+(pts[i+1][1]-pts[i][1])*q)); tot-=l
            if len(acc)>1: dr.line(acc,fill=o[4]+(int(235*a),),width=o[5],joint='curve')
        elif kind=='pcircle':  # hand drawn red pencil ellipse: o[3],o[4] centre, o[5] radius (page px)
            x,y=to_screen(o[3],o[4],cx,cy,z,ang); r=o[5]*z; p=ease((t-t0)/0.9)
            pts=[]
            for i in range(int(90*p*1.12)+1):
                th=-1.9+i/90*2*math.pi; rr=r*(1+0.06*math.sin(3*th)+0.02*i/90)
                pts.append((x+rr*1.18*math.cos(th),y+rr*0.9*math.sin(th)))
            if len(pts)>1:
                for w_,al in ((9,0.35),(5,0.95)): dr.line(pts,fill=(178,40,32,int(255*a*al)),width=w_,joint='curve')
        elif kind=='ptext':  # ink text on map paper: o[3],o[4] page pos, o[5] text
            x,y=to_screen(o[3],o[4],cx,cy,z,ang); n=int(len(o[5])*min(1,(t-t0)/0.5))
            dr.text((x,y),o[5][:n],font=o[6] if len(o)>6 else F_MAP,fill=(52,40,30,int(250*a)))
        elif kind=='tag':  # centred typewriter tag in page coords
            x,y=to_screen(o[3],o[4],cx,cy,z,ang); n=int(len(o[5])*min(1,(t-t0)/0.6))
            b=dr.textbbox((0,0),o[5],font=F_TAG); s=o[5][:n]
            dr.text((x-(b[2]-b[0])/2,y-(b[3]-b[1])/2),s,font=F_TAG,fill=(240,232,214,int(250*a)))
    if lay is not None: fr.alpha_composite(lay)
RENDER={'page':render_page,'photo':render_photo,'card':render_card}
def shot_frame(sh,t): return RENDER[sh['type']](sh,t)
def frame(spec,t):
    act=[s for s in spec.SHOTS if s['t0']<=t<s['t1']]
    if not act: im=BG.copy().convert('RGBA')
    elif len(act)==1: im=shot_frame(act[0],t)
    else:
        A,B=act[0],act[-1]; p=ease((t-B['t0'])/(A['t1']-B['t0']))
        im=Image.blend(shot_frame(A,t),shot_frame(B,t),p)
    for s in getattr(spec,'SUBS',[]): subtitle(im,s[2],alpha_t(t,s[0],s[1],0.25,0.25))
    for s in getattr(spec,'LABELS',[]): label(im,s[2],t,s[0],s[1])
    for s in getattr(spec,'CREDITS',[]): credit(im,s[2],alpha_t(t,s[0],s[1],0.4,0.4))
    arr=np.asarray(im.convert('RGB')).astype(np.float32)
    r=np.random.default_rng(int(t*1000)+7)
    fl=1+0.018*math.sin(t*23.0)+0.012*r.standard_normal()
    arr=arr*VIG*fl
    arr+=r.normal(0,5,(H//2,W//2,1)).astype(np.float32).repeat(2,0).repeat(2,1)
    f=min(1,t/0.4,(spec.T_END-t)/0.6) if getattr(spec,'FADE',True) else 1
    return Image.fromarray(np.clip(arr*max(0,f),0,255).astype(np.uint8))
if __name__=='__main__':
    sp=importlib.util.spec_from_file_location('spec',sys.argv[1]); spec=importlib.util.module_from_spec(sp)
    sys.argv_img=sys.argv[2]; sp.loader.exec_module(spec)
    outd,part,n=sys.argv[3],int(sys.argv[4]),int(sys.argv[5])
    only=[float(x) for x in sys.argv[6].split(',')] if len(sys.argv)>6 else None
    if only:
        for tt in only: frame(spec,tt).save(f'{outd}/t{tt:07.2f}.jpg',quality=92)
    else:
        N=int(round(spec.T_END*FPS))
        for i in range(part,N,n): frame(spec,i/FPS).save(f'{outd}/{i:05d}.jpg',quality=93)
