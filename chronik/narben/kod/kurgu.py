"""Narben: film kurgusu. Zaman: zaman.json varsa kelime zamanları (seslendirme), yoksa metin uzunluğundan tahmin.
Çalıştırma: NB=<malzeme>/v2 W=1280 python3 kurgu.py k (liste) | t [no..] (kontrol kareleri) | r (render)"""
import os,sys,json,subprocess,cv2,numpy as np
from multiprocessing import get_context
import mpi as M; from mpi import W,H,F,K,ss,mix,staub,strahlen,bump,fin,XX,YY
from PIL import Image,ImageDraw,ImageFont
D=os.path.dirname(os.path.abspath(__file__)); NB=M.D; AUS=os.environ.get('AUS',NB+'/../roh'); SP=NB+'/../..'
FT=SP+'/v3d/fonts/saira-condensed-latin-700-normal.woff'
TX=open(D+'/../script_de.txt').read().strip(); PF=NB+'/../PAKET/film/'; NEU=NB+'/../neu/'; PZ=SP+'/pz/f3/k/'
# ---- zaman
def zeit(i): return .25+(i+11*TX[:i].count('. '))*TAKT
TAKT=344./(len(TX)+11*TX.count('. ')); SON=zeit(len(TX))+2.2
if os.path.exists(D+'/zaman.json'): ZJ=json.load(open(D+'/zaman.json')); zeit=lambda i: float(np.interp(i,ZJ['i'],ZJ['t'])); SON=ZJ['son']
# ---- çekimler. P: foto (ad, kamera1, kamera2, ayar) kamera=(u,v,z); FI: film (dosya, başlangıç, ayar); a: yazı, r: gelecek canlı sahne
S=[]
def P(c,n,k1,k2,**k):
    if os.environ.get('FARBE') and os.path.exists(f'{NB}/../d3/{n}_c.jpg'): n+='_c'; k['renk']=1.04   # renklendirilmiş sürüm varsa onu kullan
    S.append(dict(c=c,t='P',n=n,a_=k1,b=k2,**k))
def FI(c,f,s=0,**k): S.append(dict(c=c,t='F',f=f,s=s,**k))
AP=(.15,.05,.85,.97); W1=(.125,.02,.875,.98)
FI('Diese Narben',NB+'/../gir3/Giris_Film.mp4',0,roh=1)      # giriş: kapaktaki portre, kırmızı yavaşça söner
P('hatten sie schon','juden06',(.47,.47,.76),(.55,.47,.62),tx=90,L=1)
P('und zwar in einem','m25',(.51,.46,.70),(.56,.62,.42),tx=40,st=.34,un=5,fo=.35)
P('Eine solche Narbe','muetze',(.47,.42,.44),(.50,.46,.25),tx=40,L=1,a='SCHMISS')
FI('Zwei Studenten stellten',NB+'/a2.mp4',.3,roh=1)
P('und schlugen mit','publikum',(.50,.54,.69),(.50,.47,.50),tx=60,un=3)
P('Augen, Hals','schutz',(.60,.34,.41),(.66,.25,.30),tx=45,un=3)
P('die Wangen und','juden06',(.80,.42,.44),(.79,.45,.34),tx=50,L=1)
P('Wer zurückwich','hirsch',(.42,.55,.80),(.55,.60,.62),tx=60)
P('Es ging also','m25',(.556,.61,.42),(.590,.645,.35),tx=60,st=.22,un=4)
P('Man musste stehen','saal83',(.48,.72,.42),(.50,.76,.30),tx=40)
P('Die meisten Schmisse','bruns',(.52,.40,.42),(.44,.46,.24),tx=40,L=1)
FI('Der Grund ist einfach',NB+'/a2.mp4',4.2,roh=1)
FI('Seit der Mitte',PF+'F7_Heidelberg_Stadt.mp4',3)
P('Die Verbindungen bestimmten','vor',(.42,.50,.76),(.45,.55,.56),tx=60)
P('und ein Arzt','arzt',(.55,.50,.95),(.62,.46,.62),tx=60)
P('Der Schriftsteller','saal83',(.42,.50,.86),(.55,.55,.70),tx=60,st=.25,a='HEIDELBERG 1878')
P('Er schrieb, dass','nach86',(.58,.55,.60),(.50,.58,.46),tx=50)
P('und dass schon','nach86',(.425,.60,.36),(.43,.60,.27),tx=30)
P('Vor dem Ersten','clo',(.47,.56,.80),(.50,.58,.62),tx=60,renk=1,un=5,a='RUND 12.000 IM JAHR')
P('Twain hörte','arzt',(.22,.46,.66),(.40,.47,.60),tx=50)
P('Das gilt heute','hirsch',(.70,.58,.56),(.62,.58,.48),tx=50)
P('Es kam aber','bruns',(.46,.44,.28),(.44,.48,.18),tx=30,L=1)
P('und viele Verbindungen verboten','nach86',(.65,.55,.48),(.72,.55,.44),tx=50)
P('Denn der Schmiss','muetze',(.53,.47,.24),(.48,.42,.42),tx=-40,L=1)
FI('Er zeigte jedem',PF+'F8_Heidelberg_Strasse.mp4',18)
P('Der Verleger Franz','burda31',(.44,.215,.35),(.50,.175,.29),tx=40)
P('Auf seinem Hochzeitsfoto','burda31',(.47,.145,.21),(.49,.135,.13),tx=30)
P('Auch jüdische','juden06',(.52,.47,.70),(.44,.47,.78),tx=-70,L=1)
FI('Viele katholische',PF+'F7_Heidelberg_Stadt.mp4',11)
FI('So konnten',SP+'/pz/film/ADC-4360d.mp4',20)
FI('Wer Berufsoffizier',PZ+'F3_Blick_vom_Turm.mp4',1)
FI('Reserveoffiziere dagegen',SP+'/pz/film/ADC-4360d.mp4',8.5)
P('Wer von ihnen','nach86',(.40,.55,.72),(.56,.55,.66),tx=70)
FI('Wie viele Offiziere',SP+'/pz/film/ADC-4360d.mp4',23.8)
P('Nach einer Verbindung','albia',(.40,.22,.42),(.30,.24,.36),tx=40)
FI('Der Panzerkommandeur',PZ+'F5_Panzerverband.mp4',0)
FI('doch auf seinem',PZ+'F2_Panzer_III_mit_Infanterie.mp4',4.5)
FI('Deutlich zu sehen',NEU+'F2_Skorzeny_nah2_zl.mp4',0,z=(1.05,1.18),p=(.45,.4))
P('Er studierte in Wien','sk43',(.50,.25,.40),(.53,.27,.24),tx=40,L=1,a='WIEN 1927')
P('Aus dieser Zeit','sk_por',(.56,.36,.27),(.60,.38,.18),tx=40,L=1)
FI('Im Krieg diente',PF+'F4_Skorzeny_Truppe.mp4',0)
FI('Im September 1943',PF+'F5_Gran_Sasso_Hotel.mp4',0,a='SEPTEMBER 1943')
FI('Geplant und',PF+'F6_Storch_Start.mp4',.72)
FI('vor allem von Fall',PF+'F5_Gran_Sasso_Hotel.mp4',6.08)
FI('Die Propaganda',NEU+'F3_Skorzeny_nah3_zl.mp4',0,z=(1.0,1.1))
P('Die Alliierten','sk45',(.52,.36,.44),(.53,.32,.30),tx=50)
P('Auch Fritz-Dietlof','schul',(.52,.30,.41),(.54,.26,.34),tx=40,renk=1)
P('Er studierte ab 1920','clo',(.62,.52,.42),(.54,.50,.38),tx=50,renk=1,un=4,a='GÖTTINGEN 1920')
P('Sein Biograf','schul',(.52,.22,.30),(.55,.20,.20),tx=30,renk=1)
P('Bei einigen Kämpfen','hirsch',(.30,.55,.62),(.36,.52,.46),tx=60)
P('Der wollte ihn','clo',(.33,.54,.42),(.38,.52,.34),tx=45,renk=1,un=4)
FI('Schulenburg trat 1932',PF+'F8_Heidelberg_Strasse.mp4',0)
FI('1940 meldete',PZ+'F1_Panzerspaehwagen.mp4',0,a='OSTFRONT')
FI('Dort wurde',PZ+'F7_Halt_im_Gelaende.mp4',0)
P('Am 20. Juli','schul',(.50,.30,.41),(.54,.24,.28),tx=40,renk=1,a='20. JULI 1944')
FI('Am 10. August',NEU+'V_5197.mp4',0,a='10. AUGUST 1944')
P('und er wurde am selben','schul',(.54,.27,.33),(.50,.33,.41),tx=-40,renk=1)
P('Nicht jede Narbe','profil',(.46,.42,.44),(.42,.47,.29),tx=40,L=1)
P('Ernst Röhm','rh33',(.60,.13,.26),(.62,.10,.20),tx=30)
FI('Im September 1914',SP+'/ana/film/111-m-59-r3.mp4',440,cr=W1,a='SEPTEMBER 1914')
P('und die Ärzte','roehm',(.52,.29,.26),(.52,.29,.17),tx=30,L=1)
P('Ein Schmiss ist','bruns',(.42,.49,.17),(.47,.44,.27),tx=30,L=1)
FI('Splitter und',SP+'/ana/film/111-m-59-r3.mp4',352,cr=W1)
P('Sicher ist man','tweed',(.47,.37,.44),(.50,.42,.28),tx=40)
P('Auch das Alter','clo',(.70,.50,.44),(.66,.50,.52),tx=-50,renk=1,un=4)
P('Lange behandelten','vor',(.30,.52,.60),(.38,.52,.50),tx=60)
FI('Im Mai 1933',PF+'F8_Heidelberg_Strasse.mp4',9,a='MAI 1933')
FI('Wenig später',PF+'F7_Heidelberg_Stadt.mp4',17)
FI('Wer 1944',PZ+'F6_zeitlupe.mp4',0)
P('Der Schmiss gehört','nach86',(.62,.56,.56),(.44,.58,.62),tx=-70)
FI('Auch bei der NASA',NEU+'N_raum.mp4',.5,cr=AP,renk=1)
P('Kurt Debus','debus',(.55,.38,.43),(.60,.37,.35),tx=50,renk=1)
P('Im Krieg arbeitete','debus',(.62,.37,.29),(.58,.37,.41),tx=-40,renk=1)
FI('Danach ging',NEU+'N_start.mp4',4.1,cr=AP)
FI('Als Apollo 11',NEU+'N_start.mp4',30.6,cr=AP,renk=1,a='16. JULI 1969')
P('eine Narbe auf der Wange, die','debus',(.61,.38,.30),(.63,.40,.17),tx=40,renk=1)
FI('Die Mensur gibt',NB+'/a2.mp4',1.6,roh=1)
P('1953 entschied','hirsch',(.55,.52,.86),(.52,.56,.70),tx=60,a='1953')
P('Sichtbare Narben','m25',(.56,.60,.46),(.52,.48,.68),tx=-50,st=.3,un=4,fo=.35)
FI('Wenn ihr wissen',SP+'/pz/Panzeruniform_Film.mp4',0,roh=1)
P('Und wenn euch','clo',(.50,.58,.60),(.48,.56,.82),tx=-60,renk=1,un=5)
pos=0
for q in S:
    i=TX.index(q['c'],pos); pos=i+1; q['S']=0. if i==0 else zeit(i)-.06
for q,n in zip(S,S[1:]+[dict(S=SON)]): q['E']=n['S']
for j,q in enumerate(S): q['j']=j; q['f0'],q['f1']=round(q['S']*F),round(q['E']*F)
_T={}; GR_=[]
def schrift(s,sz,tr=.04):
    if (s,sz) not in _T:
        f=ImageFont.truetype(FT,sz*2); x=12; im=Image.new('L',(int(f.getlength(s)+len(s)*sz*2*tr+40),sz*3)); d=ImageDraw.Draw(im)
        for c in s: d.text((x,sz*.3),c,255,f); x+=f.getlength(c)+sz*2*tr
        _T[s,sz]=cv2.resize(np.array(im),None,fx=.5,fy=.5,interpolation=3).astype('f4')/255
    return _T[s,sz]
def auf(o,a,x,y,k,c=(250,243,238)):
    h,w=a.shape; y,x=int(y),int(x); w=min(w,W-x); r=o[y:y+h,x:x+w]; m=(a[:,:w]*k)[...,None]; r[:]=r*(1-m)+np.array(c,'f4')*m
def texte(o,q,t):
    d=q['E']-q['S']
    if q.get('a'):
        k=ss(.15,.5,t)*(1-ss(max(2.6,d-1.2) if d>4.5 else d,max(3.1,d-.6) if d>4.5 else d+.01,t)); g=np.clip((YY-H*.62)/(H*.3),0,1)[...,None]*np.clip(1.3-XX/(W*.6),0,1)[...,None]; o*=1-.55*g*k
        a=schrift(q['a'],int(74*K)); x,y=110*K,H-205*K; auf(o,a,x+14*K,y,k); h=a.shape[0]; l=ss(.05,.45,t); o[int(y+h*.12):int(y+h*(.12+.62*l)),int(x):int(x+4*K)]=(232,205,178) if k>.02 else o[int(y+h*.12):int(y+h*(.12+.62*l)),int(x):int(x+4*K)]
    if q.get('r') and not os.environ.get('FINAL'): auf(o,schrift(q['r']+' GELECEK',int(42*K)),40*K,30*K,.8,(225,205,185))
    return o
def bild(q,G,f):
    n=q['f1']-q['f0']; d=n/F; t=f/F; p=f/max(1,n-1); p=.72*p+.28*ss(0,1,p)
    c=[mix(a,b,p) for a,b in zip(q['a_'],q['b'])]; tx=q.get('tx',50); hu=c[2]*G.h*16/9/G.w/2+.028; hv=c[2]/2+.012; c[0]=min(max(c[0],hu),1-hu) if hu<.5 else .5; c[1]=min(max(c[1],hv),1-hv) if hv<.5 else .5; dz=q['a_'][2]-q['b'][2]
    o,Z=G.bild((*c,mix(tx,-tx,p),0,mix(-.04,.12,p) if dz>=0 else mix(.12,-.04,p)),fo=q.get('fo',.5),un=q.get('un',0))
    if q.get('L'): u=t/d; o=bump(o,Z,mix(150,1750,u),mix(160,330,u),.36)*1.06
    if q.get('st'): o=strahlen(o,W/2,0,q['st'])*1.08
    return staub(o,t+q['j']*1.7,.8)
def filmgrad(im,renk):
    if renk: x=im.astype('f4')/255; y=(x@np.array((.114,.587,.299),'f4'))[...,None]; x=y+(x-y)*.68
    else: x=np.repeat(cv2.cvtColor(im,6)[...,None],3,2).astype('f4')/255
    lo,hi=GR_[0]; x=np.clip((x-lo)/(hi-lo),0,1)**1.08; return np.clip(x*np.array((1.02,.97,.90),'f4')*(1-.08*(1-x))+np.array((.035,.024,.017),'f4')*(1-x),0,1)*245
def rendern(j,nur=None):
    q=S[j]; n=q['f1']-q['f0']; AF=nur if nur is not None else range(n); R=[]; ff=None
    if nur is None: ff=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - -c:v libx264 -crf 19 -preset fast -pix_fmt yuv420p {AUS}/s{j:02d}.mp4'.split(),stdin=-1)
    aus=lambda o,f: (R.append(o) if ff is None else ff.stdin.write(o.tobytes()))
    if q['t']=='P':
        G=M.Szene(q['n'],mx=int(min(3000,max(1500,W/.9/max(.3,min(q['a_'][2],q['b'][2]))*.75))),he=dict(schul=1.5,sk45=1.2,publikum_c=.72,saal83_c=.85,nach86_c=.9,schutz_c=.92,sk45_c=1.05).get(q['n'],1.),renk=q.get('renk',False),flach=q['n'].replace('_c','') in('publikum','arzt','schutz','m25','clo','saal83','hirsch','vor','nach86','dorpat'))
        for f in AF: aus(fin(texte(bild(q,G,f),q,f/F),f),f)
    else:
        v=cv2.VideoCapture(q['f']); sf=v.get(5); s0=round(q['s']*sf); nv=v.get(7); d=n/F; v.set(1,s0); av=nv-1-s0; sp=min(sf/F,av/n) if sf<59 else min(1.,av/n)*1.
        if sf<59 and sp<.72: print('KISA KLİP',j,q['c'],round(sp,2),flush=True)
        c=-1; im=None; x0,y0,x1,y1=q.get('cr',(.012,.012,.988,.975)) if not q.get('roh') else (0,0,1,1); G_=[]
        for zf in np.linspace(0,int((n-1)*sp),6).astype(int):   # ton bütün sahneden ölçülür
            v.set(1,s0+zf); ok,x=v.read()
            if ok: h,w=x.shape[:2]; g=cv2.cvtColor(x[int(y0*h)+8:int(y1*h)-8,int(x0*w)+8:int(x1*w)-8],6); G_.append((np.percentile(g,1)/255,np.percentile(g,99.5)/255))
        GR_[:]=[(min(a for a,b in G_),max(.32,max(b for a,b in G_)))]; v.set(1,s0)
        z0,z1=q.get('z',(1.0,1.06)) if not q.get('roh') else (1,1); u,vv=q.get('p',(.5,.46))
        for f in AF:
            zf=int(f*sp)
            if nur is not None: v.set(1,s0+zf); _,im=v.read()
            else:
                while c<zf:
                    ok,x=v.read(); c+=1
                    if ok: im=x
            h,w=im.shape[:2]; X0,Y0,cw,ch=x0*w,y0*h,(x1-x0)*w,(y1-y0)*h
            z=mix(z0,z1,f/max(1,n-1)); bw=min(cw,ch*16/9)/z; bh=bw*9/16; cx=X0+min(max(u*cw,bw/2),cw-bw/2); cy=Y0+min(max(vv*ch,bh/2),ch-bh/2); s_=W/bw
            o=cv2.warpAffine(im,np.float32([[s_,0,W/2-cx*s_],[0,s_,H/2-cy*s_]]),(W,H),flags=2 if s_>1 else 3,borderMode=cv2.BORDER_REPLICATE)
            if q.get('roh'): o=texte(o.astype('f4'),q,f/F).clip(0,255).astype('u1')
            else:
                o=filmgrad(o,q.get('renk'))
                if q.get('gl'):   # yaranın üstünden geçen ışık
                    l=ss(.35,2.2,f/F); gx,gy=W*mix(.36,.70,l),H*mix(.62,.40,l); m=np.exp(-((XX-gx)/(150*K))**2-((YY-gy)/(230*K))**2)[...,None]*np.sin(np.pi*l); b=cv2.GaussianBlur(o,(0,0),14*K); o=np.clip(o+m*(1.1*(o-b)+.30*o),0,250)
                o=fin(texte(staub(o,f/F+q['j'],.35),q,f/F),f)
            aus(o,f)
    if ff: ff.stdin.close(); ff.wait(); print(j,flush=True)
    return R
def kontrol(j): n=S[j]['f1']-S[j]['f0']; return [cv2.resize(x,(480,270),interpolation=3) for x in rendern(j,[2,n-3])]
if __name__=='__main__':
    os.makedirs(AUS,exist_ok=True); m=sys.argv[1]; J=[int(x) for x in sys.argv[2:]] or list(range(len(S)))
    if m=='k':
        for q in S: print(f"{q['j']:2d} {int(q['S']//60)}:{q['S']%60:05.2f} {q['E']-q['S']:5.2f} {q['t']} {q.get('n') or os.path.basename(q['f']):28s} {q['c']} {q.get('r','')}")
        print('toplam',SON)
    elif m=='t':
        with get_context('fork').Pool(4) as p: R=p.map(kontrol,J,1)
        for (j,r) in zip(J,R):
            for x in r: cv2.putText(x,f'{j}',(6,260),0,.8,(255,255,255),2)
        Q=[np.hstack(r) for r in R]; Q+=[np.zeros_like(Q[0])]*(-len(Q)%2); cv2.imwrite(AUS+'/kontrol.jpg',np.vstack([np.hstack(Q[i:i+2]) for i in range(0,len(Q),2)]))
    else:
        with get_context('fork').Pool(4) as p: p.map(rendern,sorted(J,key=lambda j:S[j]['f0']-S[j]['f1']),1)
