"""Narben filmi, son kurgu. NB=<nb> python3 film.py k | t AUS.jpg [no..] | r AUS_KLASORU
Kamera kuralı: her sahnede TEK yön, SABİT hız, yön değişmez. Kadraj fotoğrafın en az yarısı; hiçbir foto 1,35 kattan fazla büyütülmez. Toz yok (yalnız girişte)."""
import os,sys,json,subprocess,cv2,numpy as np
from multiprocessing import get_context
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1); D=os.path.dirname(os.path.abspath(__file__)); NB=os.environ['NB']; SP=NB+'/..'; W=int(os.environ.get('W',1920)); H=W*9//16; F=25; K=W/1920; UB=9   # UB: yumuşak geçiş karesi
TX=open(D+'/../../script_de.txt').read().strip(); Z=json.load(open(D+'/zaman.json')); zeit=lambda i:float(np.interp(i,Z['i'],Z['t'])); SON=Z['son']
ss=lambda a,b,t:(lambda q:q*q*(3-2*q))(min(1.,max(0.,(t-a)/(b-a)))); PF=NB+'/PAKET/film/'; NEU=NB+'/neu/'; PZ=SP+'/pz/f3/k/'; S=[]; AP=(.15,.05,.85,.97)
def P(c,n,u,v,b0,b1,u1=None,v1=None,**k): S.append(dict(c=c,t='P',n=n,a=(u,v,b0),b=(u if u1 is None else u1,v if v1 is None else v1,b1),**k))   # u,v: merkez, b: görünen genişlik oranı
def FI(c,f,s=0,**k): S.append(dict(c=c,t='F',f=f,s=s,**k))
FI('Diese Narben',NB+'/gir3/Giris_Film.mp4',0,roh=1)
P('hatten sie schon','muetze_c',.5,.36,1,.90)
P('und zwar in einem','m25_c',.5,.60,1,.84,v1=.64)
P('Eine solche Narbe','bruns_c',.5,.37,.97,.86,u1=.49,tx='SCHMISS')
FI('Zwei Studenten stellten',NB+'/v2/a2.mp4',.3,roh=1)
P('und schlugen mit','mens64',.47,.60,.92,.78,v1=.62)
P('Augen, Hals','schutz_c',.5,.31,1,.93)
P('die Wangen und','profil_c',.5,.44,.92,1)
P('Wer zurückwich','hirsch',.44,.60,.76,.76,u1=.56)
P('Es ging also','saal83_c',.5,.57,1,.86,v1=.64)
P('Die meisten Schmisse','muetze_c',.50,.42,.92,.84,u1=.49)
FI('Der Grund ist einfach',NB+'/v2/a2.mp4',4.2,roh=1)
P('Seit der Mitte','mens46',.5,.55,1,.88,v1=.58)
P('Die Verbindungen bestimmten','vor',.5,.52,.90,.80)
P('und ein Arzt','arzt_c',.56,.5,.88,.76,u1=.60)
P('Der Schriftsteller','hgasse',.5,.44,1,.86,v1=.42,tx='HEIDELBERG 1878')
P('Er schrieb, dass','nach86_c',.5,.42,.92,.74,v1=.46)
P('Vor dem Ersten','clo',.45,.55,.88,.88,u1=.55,tx='RUND 12.000 IM JAHR')
P('Twain hörte','arzt_c',.36,.5,.72,.72,u1=.46)
P('Es kam aber','bruns_c',.48,.42,.84,.95)
P('und viele Verbindungen verboten','albia_c',.5,.28,1,.94)
P('Denn der Schmiss','sk_por_c',.5,.33,1,.95)
P('Er zeigte jedem','haus_r',.5,.40,1,1,v1=.60)
P('Der Verleger Franz','burda31_c',.5,.22,1,.91)
P('Auf seinem Hochzeitsfoto','burda31_c',.5,.17,.80,.72)
P('Auch jüdische','publikum_c',.5,.42,.92,1)
P('Viele katholische','haus_l',.5,.60,1,1,v1=.48)
FI('So konnten',PZ+'F2_Panzer_III_mit_Infanterie.mp4',4.85)
FI('Wer Berufsoffizier',PZ+'F3_Blick_vom_Turm.mp4',.2)
FI('Reserveoffiziere dagegen',PZ+'F4_Turm_nah.mp4',3.62)
P('Wer von ihnen','m25_c',.55,.66,.74,.84)
FI('Wie viele Offiziere',PZ+'F6_Zwei_Panzer.mp4',9.8,e=12.45)
P('Nach einer Verbindung','albia_c',.5,.34,.94,1)
FI('Der Panzerkommandeur',PZ+'F2_Panzer_III_mit_Infanterie.mp4',0,e=4.4)
FI('Würzburger',PZ+'F7_Halt_im_Gelaende.mp4',5.0,e=9.95)
FI('Deutlich zu sehen',NEU+'F2_Skorzeny_nah2_zl.mp4',0,hq=1,p=(.5,.42))
P('Er studierte in Wien','sk43_c',.5,.25,1,.88,v1=.27)
P('Aus dieser Zeit','sk_por_c',.5,.35,.88,.78,u1=.52,v1=.36)
FI('Im Krieg diente',PF+'F4_Skorzeny_Truppe.mp4',0,hq=1,p=(.5,.42))
FI('Im September 1943',PF+'F6_Storch_Start.mp4',4.2,hq=1,p=(.5,.5),tx='SEPTEMBER 1943')
FI('Geplant und',PF+'F6_Storch_Start.mp4',.78,e=3.4,hq=1,p=(.5,.5))
FI('Die Propaganda',NEU+'F3_Skorzeny_nah3_zl.mp4',0,hq=1,p=(.5,.42))
P('Die Alliierten','sk45_c',.5,.27,1,.86,u1=.53)
P('Auch Fritz-Dietlof','schul_c',.5,.24,1,.90,u1=.52,v1=.23)
P('Er studierte ab 1920','clo',.60,.54,.80,.80,u1=.52)
P('Sein Biograf','schul_c',.56,.20,.80,.72,u1=.58)
P('Bei einigen Kämpfen','mens64',.40,.62,.76,.76,u1=.48)
P('Der wollte ihn','hirsch',.55,.62,.72,.84,v1=.60)
FI('Schulenburg trat 1932',PF+'F8_Heidelberg_Strasse.mp4',16.04,hq=1,p=(.5,.42))
FI('1940 meldete',PZ+'F1_Panzerspaehwagen.mp4',3.4,tx='OSTFRONT')
FI('Dort wurde',PZ+'F7_Halt_im_Gelaende.mp4',0)
P('Am 20. Juli','schul_c',.5,.24,.86,1,v1=.27,tx='20. JULI 1944')
FI('Am 10. August',NEU+'V_5197.mp4',0,hq=1,p=(.5,.42),tx='10. AUGUST 1944')
FI('und er wurde am selben',NEU+'V_56.mp4',5,hq=1,p=(.5,.42))
P('Nicht jede Narbe','profil_c',.5,.43,1,.90,u1=.48)
P('Ernst Röhm','rh_w',.5,.285,1,.94,u1=.53,v1=.28)
FI('Im September 1914',SP+'/ana/film/111-m-59-r3.mp4',440,cr=(.125,.02,.875,.98),tx='SEPTEMBER 1914')
P('und die Ärzte','roehm_w',.5,.5,.95,.88)
P('Ein Schmiss ist','muetze_c',.48,.44,.82,.92,v1=.40)
FI('Splitter und',SP+'/ana/film/111-m-59-r3.mp4',352,e=355.0,cr=(.125,.02,.875,.98))
P('Sicher ist man','tweed_c',.5,.31,1,.88)
P('Auch das Alter','saal83_c',.5,.62,.80,.80,u1=.55)
P('Lange behandelten','razzia',.5,.62,1,.86,v1=.66)
P('doch bestraft wurde','karzer',.5,.52,1,.90)
FI('Im Mai 1933',PF+'F8_Heidelberg_Strasse.mp4',12.6,e=15.88,hq=1,p=(.5,.42),tx='MAI 1933')
P('Wenig später','hgasse',.54,.42,.80,.92)
P('und bis 1936 waren','haus_r',.5,.58,1,1,v1=.42)
FI('Wer 1944',PZ+'F6_Zwei_Panzer.mp4',12.9,e=19.5)
P('Der Schmiss gehört','nach86_c',.44,.48,.72,.84,u1=.48)
FI('Auch bei der NASA',NEU+'N_raum.mp4',.5,cr=AP,renk=1)
P('Kurt Debus','debus_u',.5,.33,1,.90)
P('Im Krieg arbeitete','debus_u',.54,.36,.82,.76)
FI('Danach ging',NEU+'N_start.mp4',5.4,cr=AP)
FI('Als Apollo 11',NEU+'N_start.mp4',30.6,cr=AP,renk=1,tx='16. JULI 1969')
P('eine Narbe auf der Wange, die','debus_u',.55,.38,.72,.80)
FI('Die Mensur gibt',NB+'/v2/a2.mp4',1.6,roh=1)
P('1953 entschied','mens64',.5,.57,.80,.94,tx='1953')
P('Sichtbare Narben','tweed_c',.52,.33,.86,.95)
P('Wenn ihr mehr','m25_c',.5,.62,.82,1,v1=.57)
pos=0
for q in S: i=TX.index(q['c'],pos); pos=i+1; q['S']=0. if i==0 else zeit(i)-.10
for q,n in zip(S,S[1:]+[dict(S=SON)]): q['E']=n['S']
for j,q in enumerate(S): q['j']=j; q['f0'],q['f1']=round(q['S']*F),round(q['E']*F)
glatt=lambda q:f"{NB}/glatt/{q['j']:02d}.mp4"      # ruhig.py çıktısı: 25 kare/sn, eşit hareket
hqname=lambda q:f"{NB}/up/{os.path.basename(q['f'])[:-4]}_{q['s']}.mp4"
def tempo(q,v,n): sf=v.get(5); av=min(v.get(7)-1,round(q.get('e',1e9)*sf))-round(q['s']*sf); return (min(sf/F,av/n) if sf<59 else min(1.,av/n)),sf
_T={}
def schrift(s,sz,tr=.04):
    if (s,sz) not in _T:
        f=ImageFont.truetype(SP+'/v3d/fonts/saira-condensed-latin-700-normal.woff',sz*2); x=12; im=Image.new('L',(int(f.getlength(s)+len(s)*sz*2*tr+40),sz*3)); d=ImageDraw.Draw(im)
        for c in s: d.text((x,sz*.3),c,255,f); x+=f.getlength(c)+sz*2*tr
        _T[s,sz]=cv2.resize(np.array(im),None,fx=.5,fy=.5,interpolation=3).astype('f4')/255
    return _T[s,sz]
YY,XX=np.mgrid[0:H,0:W].astype('f4'); VG=np.clip(1.06-.30*(((XX-W/2)/(1150*K))**2+((YY-H*.48)/(760*K))**2),.45,1)[...,None]; GR=[np.random.default_rng(i).normal(0,2.1,(H,W)).astype('f4') for i in range(5)]
def text(o,q,t):
    if not q.get('tx'): return o
    d=q['E']-q['S']; e=min(d-.1,4.2); k=ss(.25,.75,t)*(1-ss(e-.5,e,t))
    if k<=0: return o
    g=np.clip((YY-H*.60)/(H*.32),0,1)[...,None]*np.clip(1.3-XX/(W*.62),0,1)[...,None]; o=o*(1-.5*g*k); a=schrift(q['tx'],int(74*K)); h,w=a.shape; x,y=int(110*K),int(H-205*K); r=o[y:y+h,x:x+w]; m=(a*k)[...,None]; r[:]=r*(1-m)+np.array((250,243,238),'f4')*m; return o
VG3=np.repeat(VG,3,2).astype('f4'); GR3=[np.repeat(g[...,None],3,2) for g in GR]
fin=lambda o,f:cv2.convertScaleAbs(cv2.max(cv2.add(cv2.multiply(o.astype('f4'),VG3),GR3[f%5]),0.))
class Foto:
    def __init__(s,q):
        n=q['n']; im=cv2.imread(f'{NB}/d3/{n}.jpg'); d=cv2.imread(f'{NB}/d3/{n}_d.png',0).astype('f4')/255; b=min(q['a'][2],q['b'][2]); k=min(1.,W*1.12/(b*im.shape[1])); im=cv2.resize(im,None,fx=k,fy=k,interpolation=3) if k<.97 else im
        s.h,s.w=im.shape[:2]; g=cv2.GaussianBlur(im,(0,0),1.3).astype('f4'); im=im.astype('f4'); im=np.clip(im+.35*(im-g),0,255)      # hafif netlik
        if n in SW: y=cv2.cvtColor(im,6); lo,hi=np.percentile(y,(.6,99.6)); y=np.clip((y-lo)/(hi-lo),0,1); im=np.dstack([y*.95+.022,y*.975+.02,y*1.+.018])*np.float32(SW[n]*255)
        s.im=im; r=int(s.w/60)|1; d=cv2.dilate(cv2.resize(d,(s.w//4,s.h//4)),np.ones((max(3,r//4|1),)*2)); d=cv2.GaussianBlur(d,(0,0),s.w/4/85); s.d=cv2.resize(d,(s.w,s.h)); s.dm=float(np.median(s.d))
        s.q=q; f=lambda k:(lambda u,v,b:(min(max(u,b/2),1-b/2),min(max(v,b*s.w*9/16/s.h/2),1-b*s.w*9/16/s.h/2),b))(*k); s.a,s.b=f(q['a']),f(q['b'])      # sınır yalnız uçlarda: arada düz çizgi, ani dönüş olmaz
    def bild(s,f,n):
        p=f/(n+UB); b=s.a[2]*(s.b[2]/s.a[2])**p; r=(b-s.a[2])/(s.b[2]-s.a[2]) if abs(s.b[2]-s.a[2])>1e-4 else p; u,v=[s.a[i]+(s.b[i]-s.a[i])*r for i in(0,1)]; c=b*s.w/W; c=float(c); u,v=float(u),float(v); mx,my=u*s.w+(XX-W/2)*c,v*s.h+(YY-H/2)*c
        z=cv2.remap(s.d,mx,my,1,borderMode=1)-s.dm; zoom=float(np.sign(s.a[2]-s.b[2])); w=p-.5
        if zoom: e=1-.050*zoom*w*z; mx,my=u*s.w+(mx-u*s.w)*e,v*s.h+(my-v*s.h)*e; mx=mx-16*K*c*w*z      # ileri: ön plan daha hızlı büyür
        else: mx=mx+float(np.sign(s.b[0]-s.a[0]))*46*K*c*w*z
        return cv2.remap(s.im,mx.astype('f4'),my.astype('f4'),cv2.INTER_CUBIC if c<1.2 else 1,borderMode=1).clip(0,255)
SW=dict(mens46=.86,hirsch=.90,vor=.90,haus_l=.9,haus_r=.9,razzia=.88)
def film(q,AF,n,aus):
    f_=hqname(q) if q.get('hq') and os.path.exists(hqname(q)) else q['f']; gl=os.path.exists(glatt(q)); f_=glatt(q) if gl else f_; hq=f_!=q['f']; v0=cv2.VideoCapture(q['f']); sp,sf=(1.,25) if gl else tempo(q,v0,n+UB); v=cv2.VideoCapture(f_); s0=0 if hq else round(q['s']*sf); nv=int(v.get(7)); roh=q.get('roh'); x0,y0,x1,y1=(0,0,1,1) if roh or hq else q.get('cr',(.012,.012,.988,.975)); G=[]
    for zf in np.linspace(0,int((n-1)*sp),6).astype(int):
        v.set(1,min(nv-1,s0+zf)); ok,x=v.read()
        if ok: h,w=x.shape[:2]; g=cv2.cvtColor(x[int(y0*h)+8:int(y1*h)-8,int(x0*w)+8:int(x1*w)-8],6); G.append((np.percentile(g,1)/255,np.percentile(g,99.5)/255))
    lo,hi=min(a for a,b in G),max(.32,max(b for a,b in G)); z0,z1=(1,1) if roh else q.get('z',(1.,1.05)); u,vv=(.5,.5) if hq else q.get('p',(.5,.46)); c=-1; im=vo=None; v.set(1,s0)
    for f in AF:
        zf=int(f*sp)
        if len(AF)<20 and zf-c>40: v.set(1,min(nv-1,s0+zf)); c=zf-1
        while c<zf:
            ok,x=v.read(); c+=1
            if ok: vo,im=im,x
        ro=im; g_=f*sp-zf      # yavaşlatılmış film: ara kareler yumuşak karışır, takılma olmaz
        if len(AF)>19 and .5<sp<.97 and sf<59:
            while c<zf+1 and ok:
                ok,x=v.read(); c+=1
                if ok: vo,im=im,x
            ro=cv2.addWeighted(vo,1-g_,im,g_,0) if vo is not None else im
        h,w=ro.shape[:2]; X0,Y0,cw,ch=x0*w,y0*h,(x1-x0)*w,(y1-y0)*h; z=z0*(z1/z0)**(f/(n+UB)); bw=min(cw,ch*16/9)/z; bh=bw*9/16; cx=X0+min(max(u*cw,bw/2),cw-bw/2); cy=Y0+min(max(vv*ch,bh/2),ch-bh/2); k=W/bw
        o=cv2.warpAffine(ro,np.float32([[k,0,W/2-cx*k],[0,k,H/2-cy*k]]),(W,H),flags=2 if k>1 else 3,borderMode=1)
        if roh: aus(text(o.astype('f4'),q,f/F).clip(0,255).astype('u1'),f); continue
        o=o.astype('f4')/255; y=(o@np.array((.114,.587,.299),'f4'))[...,None]; o=y+(o-y)*.85 if q.get('renk') else np.repeat(y,3,2); o=np.clip((o-lo)/(hi-lo),0,1)**1.02; o=(o if q.get('renk') else o*np.array((.95,.975,1.),'f4')+np.array((.022,.02,.018),'f4'))*236; aus(fin(text(o,q,f/F),f),f)
def frames(j,AF,aus):
    q=S[j]; n=q['f1']-q['f0']
    if q['t']=='P': G=Foto(q); [aus(fin(text(G.bild(f,n),q,f/F),f),f) for f in AF]
    else: film(q,AF,n,aus)
def rendern(j):
    n=S[j]['f1']-S[j]['f0']; T=[]
    if j: m=S[j-1]['f1']-S[j-1]['f0']; frames(j-1,range(m,m+UB),lambda o,f:T.append(o.astype('f4')))
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - -c:v libx264 -crf 20 -preset fast -pix_fmt yuv420p {AUS}/s{j:02d}.mp4'.split(),stdin=-1)
    def aus(o,f):
        if f<len(T): k=ss(-1,UB,f); o=(T[f]*(1-k)+o*k).astype('u1')
        p.stdin.write(o.tobytes())
    frames(j,range(n),aus); p.stdin.close(); p.wait(); print(j,flush=True)
def probe(j): R=[]; n=S[j]['f1']-S[j]['f0']; frames(j,[2,n-3],lambda o,f:R.append(cv2.resize(o,(480,270),interpolation=3))); return R
if __name__=='__main__':
    m=sys.argv[1]
    if m=='k':
        for q in S: print(f"{q['j']:2d} {int(q['S']//60)}:{q['S']%60:05.2f} {q['E']-q['S']:5.2f} {q.get('n') or os.path.basename(q['f']):30s} {q['c']}{'  ['+q['tx']+']' if q.get('tx') else ''}")
        print('toplam',SON)
    elif m=='t':
        J=[int(x) for x in sys.argv[3:]] or range(len(S))
        with get_context('fork').Pool(4) as p: R=p.map(probe,J,1)
        for j,r in zip(J,R): cv2.putText(r[0],str(j),(6,262),0,.8,(0,255,255),2)
        Q=[np.hstack(r) for r in R]; Q+=[Q[0]*0]*(-len(Q)%3); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(Q[i:i+3]) for i in range(0,len(Q),3)]),[1,88])
    else:
        AUS=sys.argv[2]; os.makedirs(AUS,exist_ok=True); J=[int(x) for x in sys.argv[3:]] or range(len(S))
        with get_context('fork').Pool(4) as p: p.map(rendern,sorted(J,key=lambda j:S[j]['f0']-S[j]['f1']),1)
