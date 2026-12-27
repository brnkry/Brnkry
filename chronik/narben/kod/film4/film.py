"""Narben v4. NB=<nb> python3 film.py k | t AUS.jpg [no@oran..] | r AUS [no..]
Kural: hiçbir görsel iki kez geçmez, kamera tek yönde yürür, geçişler çeşitli ve art arda aynısı gelmez."""
import os,sys,importlib.util
D=os.path.dirname(os.path.abspath(__file__)); sp=importlib.util.spec_from_file_location('alt',D+'/../film/film.py'); A=importlib.util.module_from_spec(sp); sp.loader.exec_module(A)
import subprocess,cv2,numpy as np
from multiprocessing import get_context
from motor import *
import motor as mo
PF,PZ,NEU,SP,AP=A.PF,A.PZ,A.NEU,A.SP,A.AP; TX,zeit,SON=A.TX,A.zeit,A.SON; S=[]
U=dict(c=0,t=26,q=20,s=28,l=24,k=22,p=20,d=14)      # geçiş süreleri (kare)
def P(c,g,n,a,b,**k): S.append(dict(c=c,g=g,t='P',n=n,a=a,b=b,**k))      # a,b: (u,v,görünen genişlik)
def G_(c,g,n,a,b,**k): P(c,g,n,a,b,**{**dict(stich=1.04,li=.34),**k})
def B(c,g,n,a,b,mark,**k): S.append(dict(c=c,g=g,t='B',n=n,a=a,b=b,mark=mark,**k))
def FI(c,g,f,s=0,**k): S.append(dict(c=c,g=g,t='F',f=f,s=s,**k))
M=lambda x0,y0,x1,y1,t,d:(x0/985,y0/1584,x1/985,y1/1584,t,d)
FI('Diese Narben','c',NB+'/gir3/Giris_Film.mp4',0,roh=1)
P('hatten sie schon','q','muetze_c',(.5,.36,.95),(.5,.37,.80),tx=50,dol=(-.02,.12))
P('und zwar in einem','t','m25_c',(.5,.52,.96),(.53,.66,.60),tx=(40,-30),dol=(-.08,.20),fo=.35,st=.30,thr=150)
P('Eine solche Narbe','l','bruns_c',(.5,.36,.95),(.45,.33,.74),tx=60,txt='SCHMISS')
P('Zwei Studenten stellten','t','dorpat_u',(.5,.5,.74),(.5,.5,.60),tx=60,dol=(-.03,.10),li=.2,zeich=1)
P('und schlugen mit','k','mens64',(.5,.56,.90),(.50,.64,.62),tx=(-45,45),dol=(-.05,.18),fo=.4)
P('Augen, Hals','q','schutz_c',(.56,.27,.92),(.60,.27,.76),tx=60,dol=(-.02,.12))
P('die Wangen und','l','profil_c',(.5,.40,.94),(.45,.42,.80),tx=(-50,40))
G_('Wer zurückwich','t','h67',(.46,.55,.94),(.52,.62,.68),tx=80,dol=(-.06,.20))
P('Es ging also','s','saal83_c',(.5,.50,.95),(.5,.66,.62),tx=(-50,50),dol=(-.08,.22),fo=.35,st=.32,thr=150)
P('Die meisten Schmisse','q','tweed_c',(.5,.33,.95),(.52,.32,.76),tx=60,dol=(-.03,.12))
FI('Der Grund ist einfach','k',NB+'/v2/a2.mp4',3.4,roh=1)
G_('Seit der Mitte','s','h97',(.5,.52,.94),(.46,.60,.72),tx=80,dol=(-.06,.18))
P('Die Verbindungen bestimmten','p','vor',(.48,.50,.92),(.50,.52,.72),tx=(-50,50),dol=(-.05,.16),stich=1.0)
P('und ein Arzt','t','arzt_c',(.52,.5,.80),(.60,.48,.60),tx=60,dol=(-.04,.16))
P('Der Schriftsteller','l','hgasse',(.5,.50,.96),(.5,.42,.74),tx=(-70,60),dol=(-.05,.18),txt='HEIDELBERG 1878')
B('Er schrieb, dass','q','t71',(.50,.70,.98,16,-9),(.52,.785,.80,5,-3),[M(478,1226,890,1257,0.8,.9),M(6,1263,226,1294,1.7,.5)])
P('und dass schon','k','nach86_c',(.45,.42,.92),(.50,.46,.66),tx=60,dol=(-.05,.18))
P('Vor dem Ersten','t','clo',(.44,.55,.94),(.50,.57,.66),tx=(80,-80),dol=(-.05,.20),txt='RUND 12.000 IM JAHR')
B('Twain hörte','s','t75',(.62,.30,1.0,17,10),(.58,.455,.72,4,3),[M(528,684,800,716,2.3,1.2),M(418,722,722,753,4.0,1.0)])
G_('Es kam aber','p','h59',(.5,.40,.94),(.48,.50,.72),tx=(-50,45),dol=(-.08,.20),fo=.3)
P('und viele Verbindungen verboten','q','albia_c',(.5,.24,.95),(.55,.25,.80),tx=60)
G_('Denn der Schmiss','l','h127',(.5,.62,.92),(.56,.66,.74),tx=50,dol=(-.03,.14),st=.30,thr=140)
G_('Er zeigte jedem','t','h63',(.42,.56,.90),(.52,.58,.68),tx=95,dol=(-.05,.20),li=.4)
P('Der Verleger Franz','s','burda31_c',(.5,.175,.95),(.49,.13,.66),tx=(-60,60),dol=(-.04,.16))
P('Auch jüdische','k','publikum_c',(.5,.46,.92),(.52,.50,.76),tx=60,dol=(-.04,.16))
G_('Viele katholische','q','haus_l',(.5,.62,.94),(.5,.50,.86),tx=(-45,45),dol=(-.03,.12),stich=1.0)
FI('So konnten','s',PZ+'F2_Panzer_III_mit_Infanterie.mp4',4.85)
FI('Wer Berufsoffizier','p',PZ+'F3_Blick_vom_Turm.mp4',.2)
FI('Reserveoffiziere dagegen','k',PZ+'F4_Turm_nah.mp4',3.62)
G_('Wer von ihnen','l','t56',(.45,.52,.94),(.58,.54,.70),tx=80,dol=(-.05,.18),li=.35)
FI('Wie viele Offiziere','s',PZ+'F6_Zwei_Panzer.mp4',9.8,e=12.45)
G_('Nach einer Verbindung','q','h43',(.5,.55,.93),(.55,.58,.72),tx=(-70,60),dol=(-.05,.18))
FI('Der Panzerkommandeur','l',PZ+'F2_Panzer_III_mit_Infanterie.mp4',0,e=4.4)
FI('Würzburger','k',PZ+'F7_Halt_im_Gelaende.mp4',5.0,e=9.95)
FI('Deutlich zu sehen','q',NEU+'F2_Skorzeny_nah2_zl.mp4',0,hq=1,p=(.5,.42))
P('Er studierte in Wien','s','sk43_c',(.5,.27,.95),(.5,.24,.72),tx=80,dol=(-.04,.16))
P('Aus dieser Zeit','l','sk_por_c',(.5,.33,.95),(.52,.325,.82),tx=(-50,50),dol=(-.03,.12))
FI('Im Krieg diente','k',PF+'F4_Skorzeny_Truppe.mp4',0,hq=1,p=(.5,.42))
FI('Im September 1943','s',PF+'F6_Storch_Start.mp4',4.2,e=8.0,hq=1,p=(.5,.5),txt='SEPTEMBER 1943')
FI('Geplant und','p',PF+'F6_Storch_Start.mp4',.78,e=3.4,hq=1,p=(.5,.5))
FI('Die Propaganda','l',NEU+'F3_Skorzeny_nah3_zl.mp4',0,hq=1,p=(.5,.42))
P('Die Alliierten','q','sk45_c',(.5,.32,.95),(.52,.24,.72),tx=60,dol=(-.04,.16))
P('Auch Fritz-Dietlof','s','schul_c',(.5,.215,.95),(.55,.18,.72),tx=(80,-60),dol=(-.04,.16))
G_('und trat dort','k','h121',(.48,.62,.90),(.52,.66,.76),tx=60,dol=(-.04,.14))
G_('Sein Biograf','t','h47',(.5,.52,.94),(.5,.58,.68),tx=(-80,80),dol=(-.05,.20))
G_('Bei einigen Kämpfen','q','h117',(.45,.54,.94),(.54,.58,.72),tx=70,dol=(-.05,.15))
G_('Der wollte ihn','l','t65',(.5,.52,.94),(.52,.50,.66),tx=(90,-90),dol=(-.05,.20))
FI('Schulenburg trat 1932','s',PF+'F8_Heidelberg_Strasse.mp4',16.04,hq=1,p=(.5,.42))
FI('1940 meldete','k',PZ+'F1_Panzerspaehwagen.mp4',3.4,txt='OSTFRONT')
FI('Dort wurde','p',PZ+'F7_Halt_im_Gelaende.mp4',0)
FI('Am 20. Juli','q',NEU+'V_13598.mp4',0,p=(.5,.42),cr=(.03,.03,.97,.97),txt='20. JULI 1944')
FI('Am 10. August','l',NEU+'V_5197.mp4',0,e=5.0,hq=1,p=(.5,.42),txt='10. AUGUST 1944')
FI('und er wurde am selben','s',NEU+'V_56.mp4',5,hq=1,p=(.5,.42))
P('Nicht jede Narbe','q','rh_w',(.5,.27,.96),(.60,.22,.74),tx=(-60,60),dol=(-.03,.14),li=.12)
FI('Im September 1914','s',SP+'/ana/film/111-m-59-r3.mp4',440,cr=(.125,.02,.875,.98),txt='SEPTEMBER 1914')
P('und die Ärzte','l','roehm_w',(.55,.5,.92),(.62,.44,.76),tx=50,dol=(-.02,.10),li=.1)
B('Ein Schmiss ist','k','t76',(.42,.37,1.0,15,-10),(.33,.345,.74,3,-2),[],)
FI('Splitter und','p',SP+'/ana/film/111-m-59-r3.mp4',352,e=355.0,cr=(.125,.02,.875,.98))
G_('Sicher ist man','q','haus_r',(.5,.36,.95),(.5,.62,.86),tx=(-50,50),dol=(-.03,.14),stich=1.0)
P('Lange behandelten','t','razzia',(.5,.56,.94),(.48,.64,.66),tx=80,dol=(-.05,.20),stich=1.0)
P('doch bestraft wurde','l','karzer',(.5,.52,.94),(.55,.60,.74),tx=(-60,50),dol=(-.10,.18),fo=.3)
FI('Im Mai 1933','k',PF+'F8_Heidelberg_Strasse.mp4',12.6,e=15.88,hq=1,p=(.5,.42),txt='MAI 1933')
G_('Wenig später','s','h35',(.46,.60,.94),(.52,.64,.74),tx=70,dol=(-.05,.18))
G_('und bis 1936 waren','q','t45',(.5,.42,.95),(.5,.33,.84),tx=(-50,50),dol=(-.04,.14),stich=1.1)
FI('Wer 1944','l',PZ+'F6_Zwei_Panzer.mp4',12.9,e=19.5)
G_('Der Schmiss gehört','p','h93',(.5,.50,.94),(.5,.62,.72),tx=70,dol=(-.06,.18))
FI('Auch bei der NASA','s',NEU+'N_raum.mp4',.5,cr=AP,renk=1)
P('Kurt Debus','q','debus_u',(.5,.35,.96),(.53,.285,.72),tx=(-70,70),dol=(-.03,.14))
FI('Danach ging','l',NEU+'N_start.mp4',5.4,cr=AP)
FI('Als Apollo 11','k',NEU+'N_start.mp4',30.6,cr=AP,renk=1,txt='16. JULI 1969')
P('Die Mensur gibt','s','h33',(.45,.60,.95),(.52,.62,.76),tx=70,dol=(-.04,.16),stich=1.0,li=.34,txt='1953',td=1.9)
G_('Sichtbare Narben','t','t69',(.5,.55,.94),(.48,.52,.72),tx=(-80,80),dol=(-.08,.20),fo=.3)
G_('Wenn ihr mehr','l','t41',(.52,.52,.94),(.46,.48,.72),tx=(100,-90),dol=(-.08,.18),fo=.3)
pos=0
for j,q in enumerate(S): i=TX.index(q['c'],pos); pos=i+1; q['j']=j; q['u']=U[q['g']]; q['f0']=0 if j==0 else round((zeit(i)-.10)*F)-int(.42*q['u']); q['tx_']=q.pop('txt',None)
for q,n in zip(S,S[1:]+[dict(f0=round(SON*F),u=0)]): q['f1']=n['f0']; q['tail']=n['u']; q['S'],q['E']=q['f0']/F,q['f1']/F
for q in S:
    if q['t']!='P': q['tx']=q['tx_']
nam=[q['n'] for q in S if q['t']!='F']; assert len(nam)==len(set(nam)); assert all(a['g']!=b['g'] for a,b in zip(S,S[1:])); assert all(q['f1']-q['f0']>q['u'] for q in S)
glatt=lambda q:f"{NB}/glatt4/{os.path.basename(q['f'])[:-4]}_{q['s']}.mp4"; hqname,tempo=A.hqname,A.tempo; A.glatt=glatt
def frames(j,AF,aus,tiefe=False):
    q=S[j]; n=q['f1']-q['f0']; N=n+q['tail']; tq=dict(q,tx=q['tx_'],S=0,E=n/F-q.get('td',0)); lin=lambda f:.88*(f/N)+.12*ss(f/N)
    if q['t']=='F': A.UB=q['tail']; A.film(q,AF,n,lambda o,f:aus(o,f,None)); return
    G=(Foto if q['t']=='P' else Seite)(q)
    for f in AF: o,z=G.bild(lin(f),tiefe) if q['t']=='P' else G.bild(ss(f/N)*.75+.25*f/N,t=f/F); aus(A.fin(A.text(o,tq,(f-q['u']*.5)/F-q.get('td',0)),f),f,z)
def rendern(a):
    j,AUS=a; q=S[j]; n=q['f1']-q['f0']; T=[]; u=q['u']
    if u: m=S[j-1]['f1']-S[j-1]['f0']; frames(j-1,range(m,m+u),lambda o,f,z:T.append((o,z)),q['g']=='t')
    p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - -c:v libx264 -crf {os.environ.get('CRF','20')} -preset fast -threads 1 -pix_fmt yuv420p {AUS}/s{j:02d}.mp4".split(),stdin=-1)
    def aus(o,f,z):
        if f<len(T): o=ueber(q['g'],T[f][0].astype('f4'),o.astype('f4'),(f+1)/(u+1),T[f][1],j).clip(0,255).astype('u1'); T[f]=0
        p.stdin.write(o.tobytes())
    frames(j,range(n),aus); p.stdin.close(); p.wait(); print(j,flush=True)
def mitte(j):   # geçişin ortası ve sahnenin ortası, tam boy
    q=S[j]; n=q['f1']-q['f0']; m=S[j-1]['f1']-S[j-1]['f0']; u=q['u']; R=[]; X=[u//3,u//2,2*u//3]; O=[]; N=[]; frames(j-1,[m+x for x in X],lambda o,f,z:O.append((o,z)),q['g']=='t'); frames(j,X+[(n+u)//2],lambda o,f,z:N.append(o))
    return [ueber(q['g'],a[0].astype('f4'),b.astype('f4'),(x+1)/(u+1),a[1],j).clip(0,255).astype('u1') for x,a,b in zip(X,O,N)]+[N[3]]
def probe(j): R=[]; q=S[j]; n=q['f1']-q['f0']; frames(j,[min(n-3,q['u']),n-2],lambda o,f,z:R.append(cv2.resize(o,(480,270),interpolation=3))); return R
if __name__=='__main__':
    m=sys.argv[1]
    if m=='k':
        for q in S: print(f"{q['j']:2d} {int(q['S']//60)}:{q['S']%60:05.2f} {q['E']-q['S']:5.2f} {q['g']} {q.get('n') or os.path.basename(q['f']):30s} {q['c']}{'  ['+q['tx_']+']' if q.get('tx_') else ''}")
    elif m=='m':
        J=[int(x) for x in sys.argv[3:]]
        with get_context('fork').Pool(3) as p: R=p.map(mitte,J,1)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(r) for r in R]),[1,88])
    elif m=='t':
        J=[int(x) for x in sys.argv[3:]] or range(len(S))
        with get_context('fork').Pool(3) as p: R=p.map(probe,J,1)
        for j,r in zip(J,R): cv2.putText(r[0],str(j),(6,262),0,.8,(255,255,255),2)
        Q=[np.hstack(r) for r in R]; Q+=[Q[0]*0]*(-len(Q)%3); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(Q[i:i+3]) for i in range(0,len(Q),3)]),[1,88])
    else:
        AUS=sys.argv[2]; os.makedirs(AUS,exist_ok=True); J=[int(x) for x in sys.argv[3:]] or range(len(S))
        with get_context('fork').Pool(int(os.environ.get('PR',4)),maxtasksperchild=1) as p: p.map(rendern,[(j,AUS) for j in sorted(J,key=lambda j:S[j]['f0']-S[j]['f1'])],1)
