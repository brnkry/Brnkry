"""Panzerkampfwagen VI Tiger als echtes 3D-Modell (Meter, Blick nach -z, Boden y=0) mit laufenden Ketten und Schattenkarte"""
from motor import *
# ---- Netzbau: je Ecke pos3 nor3 uv2 mass2 mat1 = 11 Werte; mat 0 Lack, 1 blanker Stahl/Kette, 2 Gummi, 3 dunkel, 4 Holz
class Bau:
    def __init__(s): s.V=[]; s.I=[]; s.n=0
    def add(s,v,i): v=np.asarray(v,'f4').reshape(-1,11); s.V.append(v); s.I.append(np.asarray(i,'u4').ravel()+s.n); s.n+=len(v)
    def viereck(s,a,b,c,d,m=0):
        a,b,c,d=[np.array(x,float) for x in (a,b,c,d)]; n=np.cross(b-a,d-a); l=np.linalg.norm(n); 
        if l<1e-9: n=np.cross(c-b,d-b); l=np.linalg.norm(n)+1e-12
        n/=l; w,h=np.linalg.norm(b-a),np.linalg.norm(d-a); s.add([[*a,*n,0,0,w,h,m],[*b,*n,w,0,w,h,m],[*c,*n,w,h,w,h,m],[*d,*n,0,h,w,h,m]],[0,1,2,0,2,3])
    def kasten(s,x0,x1,y0,y1,z0,z1,m=0,R=None,T=(0,0,0)):
        P=np.array([[x,y,z] for x in (x0,x1) for y in (y0,y1) for z in (z0,z1)],float)
        if R is not None: P=P@np.array(R).T
        P+=np.array(T); q=lambda a,b,c,d:s.viereck(P[a],P[b],P[c],P[d],m); q(0,1,3,2); q(5,4,6,7); q(4,0,2,6); q(1,5,7,3); q(2,3,7,6); q(1,0,4,5)
    def prisma(s,poly,x0,x1,m=0,achse='x'):
        """poly [(z,y)] gegen den Uhrzeigersinn von +x gesehen"""
        f=(lambda p,x:(x,p[1],p[0])) if achse=='x' else (lambda p,y:(p[0],y,p[1])); n=len(poly); c=np.mean(poly,axis=0)
        for i in range(n):
            a,b=poly[i],poly[(i+1)%n]; s.viereck(f(a,x0),f(a,x1),f(b,x1),f(b,x0),m)
        for x,sg in ((x0,-1),(x1,1)):
            v=[]; nn=(sg,0,0) if achse=='x' else (0,sg,0)
            for p in [c,*poly]: v.append([*f(p,x),*nn,p[0]+50,p[1]+50,100,100,m])
            s.add(v,[[0,1+i,1+(i+1)%n] for i in range(n)])
    def dreh(s,prof,n=32,m=0,M=None,a0=0,a1=2*np.pi):
        """prof [(z,r)] um die z-Achse, M 4x4"""
        R=np.array(prof,float); a=np.linspace(a0,a1,n+1); d=np.diff(R,axis=0); V=[]; I=[]; k=0; M=np.eye(4) if M is None else M; Rm=M[:3,:3]
        for j in range(len(R)-1):
            nz,nr=-d[j,1],d[j,0]; l=math.hypot(nz,nr)+1e-12; nz/=l; nr/=l; c,q=np.cos(a),np.sin(a)
            for e in (0,1):
                P=np.stack([R[j+e,1]*c,R[j+e,1]*q,np.full(n+1,R[j+e,0])],1)@Rm.T+M[:3,3]; N=np.stack([nr*c,nr*q,np.full(n+1,nz)],1)@Rm.T; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
                V.append(np.hstack([P,N,np.stack([a*max(R[j,1],.05)+50,np.full(n+1,R[j+e,0])+50,np.full(n+1,100.),np.full(n+1,100.),np.full(n+1,float(m))],1)]))
            i=np.arange(n)+k; I.append(np.stack([i,i+1,i+n+1,i+1,i+n+2,i+n+1],1)); k+=2*(n+1)
        s.add(np.vstack(V),np.vstack(I))
    def netz(s): return np.vstack(s.V).astype('f4'),np.concatenate(s.I).astype('u4')
def rotM(rx=0,ry=0,rz=0,p=(0,0,0)): return Mat(p,1.,ry,rx,rz)
def wanne():
    b=Bau(); b.prisma([(-3.08,.98),(-2.74,.47),(2.62,.47),(2.95,.80),(2.98,1.12),(-2.10,1.36),(-2.98,1.24)][::-1],-.90,.90); K=[(-2.13,1.33),(-2.02,1.80),(2.70,1.80),(2.86,1.14),(-1.95,1.10)]; b.prisma(K[::-1],-1.56,1.56)
    for sx in (-1,1):
        x=lambda v:sx*v; lo,hi=sorted((x(1.12),x(1.86))); b.prisma([(-3.12,.96),(-3.14,1.16),(-2.95,1.27),(-2.12,1.36),(-2.12,1.33),(-2.94,1.24),(-3.10,1.15)][::-1],lo,hi); lo,hi=sorted((x(1.55),x(1.80))); b.kasten(lo,hi,1.165,1.18,-2.1,2.75)
        for z in np.arange(-1.7,2.6,.62): b.kasten(*sorted((x(1.78),x(1.795))),1.03,1.18,z,z+.55)
        b.prisma([(2.72,1.36),(3.10,1.30),(3.22,.98),(3.20,.98),(3.08,1.28),(2.72,1.33)][::-1],*sorted((x(1.12),x(1.80))))
        b.dreh([(0,.0),(0,.13),(.10,.14),(.42,.14),(.52,.10),(.52,.085),(.44,.085)],24,3,rotM(rx=-math.pi/2,p=(x(.42),1.12,3.12))); b.kasten(x(.42)-.18,x(.42)+.18,1.05,1.62,3.27,3.285); 
        for a,c in ((-.18,-.17),(.17,.18)): b.kasten(x(.42)+a,x(.42)+c,1.05,1.62,3.10,3.28)
        # Heckgitter, Lüfter
        for z0,z1 in ((.95,1.62),(1.72,2.40)): b.kasten(*sorted((x(.62),x(1.45))),1.80,1.815,z0,z1,3); [b.kasten(*sorted((x(.62),x(1.45))),1.815,1.83,z,z+.018) for z in np.arange(z0+.03,z1,.066)]
        b.dreh([(0,0),(0,.0),(.0,.20),(.045,.19),(.05,0)],22,0,rotM(rx=-math.pi/2,p=(x(.62),1.80,-1.62)))  # Fahrer-/Funkerluke
        b.dreh([(-.02,.002),(0,.025),(4.6,.025),(4.62,.002)],10,1,rotM(p=(x(1.40),1.835,-1.95),ry=.02*sx)) # Schleppseil
        for z in (-1.35,-.35,.75): b.kasten(*sorted((x(1.30),x(1.50))),1.80,1.86,z,z+.05)
        b.dreh([(0,.0),(0,.055),(.10,.075),(.16,.08),(.165,.0)],18,3,rotM(ry=math.pi,p=(x(1.12),1.90,-1.98)))  # Scheinwerfer
        b.kasten(x(1.12)-.02,x(1.12)+.02,1.78,1.86,-1.96,-1.90)
        b.kasten(*sorted((x(.78),x(.66))),.90,1.06,-3.24,-3.00)  # Abschleppösen
    b.dreh([(0,.0),(0,.02),(.02,.19),(.06,.24),(.10,.25),(.12,.0)][::1],26,0,rotM(ry=math.pi,p=(.62,1.57,-1.99))); b.dreh([(0,.028),(.34,.028),(.34,.012)],12,1,rotM(ry=math.pi,p=(.62,1.575,-2.10)))  # Kugelblende MG
    b.kasten(-.85,-.32,1.52,1.72,-2.16,-2.02); b.kasten(-.78,-.40,1.60,1.645,-2.172,-2.15,3)  # Fahrersehklappe
    b.dreh([(0,0),(0,.50),(.05,.49),(.055,0)],30,0,rotM(rx=-math.pi/2,p=(0,1.80,1.62))); b.dreh([(0,0),(0,.14),(.10,.14),(.16,.09),(.165,0)],20,0,rotM(rx=-math.pi/2,p=(0,1.80,.98)))
    b.kasten(-.52,.52,1.30,1.42,2.92,3.02); return b.netz()
def turm():
    b=Bau(); P=[(-.88,-1.02),(.88,-1.02),(1.04,-.38)]+[(1.05*math.cos(a),.22+1.05*math.sin(a)) for a in np.linspace(0,math.pi,22)]+[(-1.04,-.38)]; P=[(x,z) for x,z in P]; b.prisma(P[::-1],1.835,2.60,achse='y')
    b.prisma([(x*1.0,z) for x,z in [(-.55,-1.03),(.55,-1.03),(.55,-1.00),(-.55,-1.00)]][::-1],1.90,2.60,achse='y')
    # Rommelkiste am Heck
    A=np.linspace(math.radians(35),math.radians(145),16); Q=[(1.42*math.cos(a),.18+1.40*math.sin(a)) for a in A]+[(1.07*math.cos(a),.20+1.07*math.sin(a)) for a in A[::-1]]; 
    for i in range(15):
        o0,o1=Q[i],Q[i+1]; i0,i1=Q[31-i],Q[30-i]; f=lambda p,y:(p[0],y,p[1]); b.viereck(f(o1,2.02),f(o0,2.02),f(o0,2.50),f(o1,2.50)); b.viereck(f(o0,2.50),f(i0,2.52),f(i1,2.52),f(o1,2.50)); b.viereck(f(o1,2.02),f(i1,2.02),f(i0,2.02),f(o0,2.02))
    for o,i in ((Q[0],Q[31]),(Q[15],Q[16])): f=lambda p,y:(p[0],y,p[1]); b.viereck(f(o,2.02),f(i,2.02),f(i,2.52),f(o,2.50))
    # Kuppel, Ladeluke, Lüfter
    b.dreh([(0,.44),(.10,.44),(.20,.41),(.245,.37),(.245,.27),(.17,.27),(.17,.0)],40,0,rotM(rx=-math.pi/2,p=(-.50,2.60,.30)))
    for a in np.arange(7)*2*np.pi/7: c,q=math.cos(a),math.sin(a); R=np.array([[c,0,q],[0,1,0],[-q,0,c]]); b.kasten(-.075,.075,.10,.215,.36,.445,3,R=R,T=(-.50,2.60,.30)); b.kasten(-.09,.09,.215,.235,.30,.46,0,R=R,T=(-.50,2.60,.30))
    b.kasten(.22,.72,2.60,2.64,.05,.50); b.kasten(.28,.66,2.64,2.655,.10,.45); b.dreh([(0,.20),(.05,.20),(.09,.15),(.10,0)],24,0,rotM(rx=-math.pi/2,p=(.05,2.60,.82)))
    # Ersatzkettenglieder an den Seiten
    for sx in (-1,1):
        for j,z in enumerate((-.62,-.44,-.26,-.08,.42,.60)):
            r=.012*((j*7)%3); xx=sx*(1.075 if z<.3 else math.sqrt(max(0,1.05**2-(z+.08-.22)**2))+.03); b.kasten(*sorted((xx,xx+sx*.045)),1.93+r,2.50+r,z,z+.15,1); b.kasten(*sorted((xx+sx*.045,xx+sx*.075)),2.10+r,2.32+r,z+.05,z+.10,1)
    return b.netz()
def rohr_():
    """Blende und Rohr, Drehpunkt = Ursprung (im Turm bei y=2.20,z=-1.00)"""
    b=Bau(); b.prisma([(-.02,-.33),(-.02,.33),(-.14,.34),(-.24,.27),(-.26,.0),(-.24,-.27),(-.14,-.34)],-.86,.86); q=[(.0,.0),(.20,.255),(.30,.25),(.55,.215),(.56,.150),(1.55,.140),(1.60,.118),(3.72,.092),(3.73,.098)]; b.dreh(q,36,0,rotM(ry=math.pi))
    m=[(3.70,.098),(3.72,.150),(3.80,.155),(3.86,.150),(3.87,.105),(3.98,.105),(3.99,.150),(4.07,.150),(4.16,.140),(4.17,.046),(3.9,.044)]; b.dreh(m,36,0,rotM(ry=math.pi)); b.dreh([(3.9,.044),(3.91,.0)],20,3,rotM(ry=math.pi))
    for x,r in ((-.44,.030),(-.52,.022),(.48,.026)): b.dreh([(.0,r*1.6),(.28,r*1.6),(.282,r),(.24,r),(.24,0)],16,3 if r<.028 else 0,rotM(ry=math.pi,p=(x,.02,0)))
    return b.netz()
def rad():
    b=Bau(); b.dreh([(-.05,.10),(-.05,.33),(-.055,.34),(-.055,.395),(-.05,.40),(.05,.40),(.055,.395),(.055,.34),(.02,.33),(.0,.24),(.03,.14),(.085,.13),(.095,.09),(.10,.0)],40,0)
    for a in np.arange(8)*np.pi/4: b.dreh([(.0,.018),(.045,.018),(.05,0)],8,1,rotM(p=(.115*math.cos(a),.115*math.sin(a),.05)))
    return b.netz()
def trieb():
    b=Bau(); b.dreh([(-.30,.02),(-.30,.33),(-.24,.34),(-.24,.10),(.24,.10),(.24,.34),(.30,.33),(.30,.20),(.36,.17),(.37,.0)],40,0)
    for s_ in (-.27,.27):
        for a in np.arange(20)*np.pi/10: c,q=math.cos(a),math.sin(a); R=np.array([[c,-q,0],[q,c,0],[0,0,1]]); b.kasten(.32,.41,-.026,.026,s_-.03,s_+.03,1,R=R)
    return b.netz()
def glied():
    """Kettenglied: x Breite, z Laufrichtung, y nach aussen (unten)"""
    b=Bau(); b.kasten(-.3625,.3625,-.022,.0,-.055,.055,1)
    for z in (-.045,.035): b.kasten(-.355,.355,-.045,-.022,z,z+.012,1)
    for x in (-.30,-.10,.10,.30): b.kasten(x-.012,x+.012,-.043,-.022,-.045,.045,1)
    for x in (-.17,.17): b.prisma([(-.035,.0),(.035,.0),(.012,.075),(-.012,.075)],x-.018,x+.018,1)
    for z in (-.062,.062): b.dreh([(-.36,0),(-.36,.014),(.36,.014),(.36,0)],8,1,rotM(ry=math.pi/2,p=(0,-.008,z)))
    return b.netz()
# ---- Programme ----
_MV='''
in vec3 pos,nor; in vec4 uvm; in float mat_; in vec4 i0,i1,i2; uniform mat4 M; out vec3 wp,N,op; out vec4 uvw; out float mt,dd; void main(){ vec4 p=vec4(pos,1.); vec3 q=vec3(dot(i0,p),dot(i1,p),dot(i2,p)); vec3 n=vec3(dot(i0.xyz,nor),dot(i1.xyz,nor),dot(i2.xyz,nor)); op=q; vec4 w=M*vec4(q,1.); wp=w.xyz; N=mat3(M)*n; uvw=uvm; mt=mat_; dd=length(wp-ro); gl_Position=VP*w; }'''
SCHATT='''uniform sampler2D sm; uniform mat4 SVP; uniform float smw,smk; float schatt(vec3 P){ vec4 q=SVP*vec4(P,1.); vec3 s=q.xyz/q.w*.5+.5; if(s.x<0.||s.y<0.||s.x>1.||s.y>1.||s.z>1.) return 1.; float b=.0016; float v=0.; float e=1./float(textureSize(sm,0).x); for(int i=0;i<9;i++){ vec2 o=vec2(i%%3-1,i/3-1)*e*smw; v+=step(s.z-b,texture(sm,s.xy+o).r); } return mix(1.,v/9.,smk); }
float schatt1(vec3 P){ vec4 q=SVP*vec4(P,1.); vec3 s=q.xyz/q.w*.5+.5; if(s.x<0.||s.y<0.||s.x>1.||s.y>1.||s.z>1.) return 1.; return mix(1.,step(s.z-.0016,texture(sm,s.xy).r),smk); }
'''.replace('%%','%')
_MF='''
in vec3 wp,N,op; in vec4 uvw; in float mt,dd; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; uniform vec3 lack,lack2,schmutz,himmel,erde; uniform float dreck,schnee,basis,glut,nass,tarn; uniform mat4 M; uniform vec4 nr; uniform sampler2D tnr;
'''+SCHATT+'''
void main(){ vec3 n=normalize(N); vec3 V=normalize(ro-wp); if(dot(n,V)<0.) n=-n; vec3 a=abs(n); vec3 q=op; float kr=vn(q*7.)*.5+vn(q*19.)*.3+vn(q*53.)*.2; float fein=vn(q*140.); vec2 e2=min(uvw.xy,uvw.zw-uvw.xy); float kante=min(e2.x,e2.y); 
 vec3 al; float r=.55,F=.04; if(mt<.5||mt>3.5){ float fl=smoothstep(.46,.56,fbm3(q*1.15+3.)); al=mix(lack,lack2,fl*tarn)*(.72+.5*kr); float st=vn(vec3(q.x*22.,q.y*1.6,q.z*22.)); al*=mix(1.,.62+.6*st,step(abs(N.y),.5)*.75); float ab=smoothstep(.016,.002,kante+(vn(q*36.)-.42)*.028)*step(.12,min(uvw.z,uvw.w)); al=mix(al,vec3(.16,.15,.14)*(.6+.6*fein),ab*.8); r=mix(r,.34,ab); float kz=smoothstep(.70,.76,vn(vec3(q.x*9.,q.y*60.,q.z*9.)))*smoothstep(.55,.7,vn(q*2.3)); al=mix(al,vec3(.10,.085,.07),kz*.55); 
   if(nr.w>0.){ vec2 u=vec2(0.); vec3 o_=op; if(abs(o_.x)>.9&&abs(normalize(N).y)<.3){ float sx=sign(o_.x); u=vec2((o_.z*-sx-nr.x*-sx)/nr.z*.5+.5,.5-(o_.y-nr.y)/nr.z*1.05); if(u.x>0.&&u.x<1.&&u.y>0.&&u.y<1.){ float ab2=texture(tnr,u).a; al=mix(al,vec3(.72,.70,.64)*(.8+.4*kr),ab2*smoothstep(.2,.45,vn(q*23.)+.25)*nr.w); } } } }
 else if(mt<1.5){ al=mix(vec3(.115,.105,.10),vec3(.17,.105,.065),smoothstep(.4,.7,kr))*(.6+.8*fein); r=.48; F=.12; } else if(mt<2.5){ al=vec3(.03)*(.7+.6*kr); r=.8; } else { al=vec3(.016,.015,.014); r=.7; }
 float hoch=op.y; float dr=dreck*smoothstep(1.55,.25,hoch+(kr-.5)*1.1); dr=max(dr,dreck*.55*smoothstep(.55,.95,n.y)*smoothstep(.35,.65,kr)); al=mix(al,schmutz*(.55+.7*kr),clamp(dr,0.,.92)); r=mix(r,.85,dr); float sn=schnee*smoothstep(.35,.75,n.y+(kr-.5)*.5); al=mix(al,vec3(.72,.77,.84)*(.85+.2*kr),sn); 
 n=normalize(n+(vec3(vn(q*31.),vn(q*31.+7.),vn(q*31.+13.))-.5)*.16+(vec3(fein)-.5)*.06*vec3(1,-1,1)); float ao=mix(.30,1.,smoothstep(.15,1.35,hoch))*mix(.45,1.,smoothstep(1.62,1.86,abs(op.x)+max(0.,hoch-1.0)*2.)); ao=mix(ao,1.,smoothstep(1.4,1.8,hoch)); ao*=.75+.25*n.y;
 vec3 c=al*ao*basis*mix(erde,himmel,n.y*.5+.5); vec3 R=reflect(-V,n); float fr=F+(1.-F)*pow(1.-max(0.,dot(n,V)),5.)*(1.-r*.7); c+=himmel*basis*fr*smoothstep(-.1,.6,R.y)*ao*(1.6-r); float s0=schatt(wp+n*.015);
 for(int i=0;i<nl;i++){ vec3 d;float at=1.;if(lc[i].w>.5)d=-normalize(lp[i].xyz);else{d=lp[i].xyz-wp;float g=dot(d,d),A=lp[i].w*lp[i].w;at=A/(g+.03*A);d/=sqrt(g);} if(i==0)at*=s0; vec3 h=normalize(d+V); float nh=max(0.,dot(n,h)),nl_=max(0.,dot(n,d)),aa=r*r; float D=min(2.2,aa*aa/(PI*pow(nh*nh*(aa*aa-1.)+1.,2.))); c+=lc[i].rgb*at*nl_*(al+D*(F+.02)*mix(1.,1.9,nass)*.55); }
 o0=vec4(c,1); o1=vec4(dd,0,0,1); }'''
_SVx='#version 430\nin vec3 pos; in vec4 i0,i1,i2; uniform mat4 M,SVP; void main(){vec4 p=vec4(pos,1.);gl_Position=SVP*(M*vec4(dot(i0,p),dot(i1,p),dot(i2,p),1.));}'
_ein=np.float32([[1,0,0,0,0,1,0,0,0,0,1,0]])
class Teil:
    def __init__(s,netz):
        v,i=netz; vb=ctx.buffer(v.tobytes()); ib=ctx.buffer(i.tobytes()); s.ins=ctx.buffer(reserve=48*400,dynamic=True); p=prog('stahl',LIB+_MV,LIB+_MF); d=prog('stahl_s',_SVx,'#version 430\nvoid main(){}'); s.p,s.d=p,d
        s.v=ctx.vertex_array(p,[(vb,'3f 3f 4f 1f','pos','nor','uvm','mat_'),(s.ins,'4f 4f 4f/i','i0','i1','i2')],index_buffer=ib,index_element_size=4); s.s=ctx.vertex_array(d,[(vb,'3f 32x','pos'),(s.ins,'4f 4f 4f/i','i0','i1','i2')],index_buffer=ib,index_element_size=4)
    def __call__(s,M,I=None,sch=False,**k):
        I=_ein if I is None else I; s.ins.write(np.asarray(I,'f4').tobytes()); setz(s.d if sch else s.p,M=M,**k); (s.s if sch else s.v).render(instances=len(I))
_G={}
def teile():
    if not _G: _G.update(wanne=Teil(wanne()),turm=Teil(turm()),rohr=Teil(rohr_()),rad=Teil(rad()),trieb=Teil(trieb()),glied=Teil(glied()))
    return _G
def _bahnkette():
    """geschlossene Kettenbahn (z,y) mit Bogenlänge"""
    R=.44; pts=[]; zs,ys,rs=-2.60,.80,.44; zl,yl,rl=2.42,.66,.36
    for a in np.linspace(math.radians(100),math.radians(228),18): pts.append((zs+rs*math.cos(a),ys+rs*math.sin(a)))
    for a in np.linspace(math.radians(232),math.radians(268),6): pts.append((-1.95+.44*math.cos(a),.49+.44*math.sin(a)))
    pts+=[(z,.05) for z in np.linspace(-1.8,1.6,20)]
    for a in np.linspace(math.radians(272),math.radians(302),6): pts.append((1.72+.44*math.cos(a),.49+.44*math.sin(a)))
    for a in np.linspace(math.radians(300),math.radians(446),18): pts.append((zl+rl*math.cos(a),yl+rl*math.sin(a)))
    for z in np.linspace(2.1,-2.2,40): pts.append((z,.955+.012*math.cos((z+1.95)/.515*2*np.pi)+.11*max(0,(abs(z+.15)-1.75))**2*1.2))
    P=np.array(pts); P=np.vstack([P,P[:1]]); s=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(P,axis=0).T))]); return P,s
_KP,_KS=_bahnkette(); KL=_KS[-1]; NG=int(round(KL/.130))
def kette(weg):
    """Instanzen der Kettenglieder beider Seiten; weg in Metern vorwärts"""
    u=(np.arange(NG)*KL/NG+weg)%KL; z=np.interp(u,_KS,_KP[:,0]); y=np.interp(u,_KS,_KP[:,1]); e=.02; z2=np.interp((u+e)%KL,_KS,_KP[:,0]); y2=np.interp((u+e)%KL,_KS,_KP[:,1]); dz,dy=z2-z,y2-y; l=np.hypot(dz,dy)+1e-9; dz/=l; dy/=l; I=[]
    # Laufrichtung (dz,dy); aussen = (dy,-dz) gedreht: unten zeigt y- nach aussen
    for x in (-1.49,1.49): o=np.zeros(NG); I.append(np.stack([o+1,o,o,o+x,o,dz,dy,y,o,-dy,dz,z],1))
    return np.vstack(I)
AX=[-1.93+.515*i for i in range(8)]
def raeder(weg):
    a=weg/.44; c,s=math.cos(a),math.sin(a); W=[]
    for sx in (-1,1):
        for i,z in enumerate(AX): x=sx*(1.70 if i%2 else 1.40); W.append([0,0,sx,x, s*1.,c,0,.485, -c*1.,s,0,z] if False else [0,0,sx,x, math.sin(a),math.cos(a),0,.485, math.cos(a),-math.sin(a),0,z])
        for i,z in enumerate(AX): x=sx*(1.22 if i%2 else 1.58); W.append([0,0,sx,x, math.sin(a),math.cos(a),0,.485, math.cos(a),-math.sin(a),0,z])
    T=[]; a=weg/.42; 
    for sx in (-1,1): T.append([0,0,sx,sx*1.49, math.sin(a),math.cos(a),0,.80, math.cos(a),-math.sin(a),0,-2.60])
    L=[]; a=weg/.34; g=.78
    for sx in (-1,1):
        for x in (1.36,1.62): L.append([0,0,sx,sx*x, g*math.sin(a),g*math.cos(a),0,.66, g*math.cos(a),-g*math.sin(a),0,2.42])
    return np.float32(W+L),np.float32(T)
_mann=None
def besatzung(b=None):
    global _mann
    if _mann is None:
        b=Bau(); br=np.diag([1.28,1.,.82,1.]); b.dreh([(0,.17),(.14,.19),(.28,.20),(.37,.17),(.42,.10),(.45,.062),(.53,.056)],24,3,br@rotM(rx=-math.pi/2)); ko=np.diag([.82,1.,1.,1.]); b.dreh([(-.125,.0)]+[(.125*math.sin(x),.092*math.cos(x)*(1-.16*max(0,-math.sin(x)))) for x in np.linspace(-1.45,1.45,14)]+[(.125,0)],22,4,ko@rotM(rx=-math.pi/2,p=(0,.625,-.012))); b.dreh([(.035,.0),(.035,.098),(.085,.104),(.12,.085),(.128,.0)],22,3,np.diag([.84,1.,1.08,1.])@rotM(rx=-math.pi/2,p=(0,.625,.004))); [b.dreh([(0,.0),(0,.034),(.022,.034),(.026,0)],14,3,rotM(ry=sx*math.pi/2,p=(sx*.072,.625,.0))) for sx in (-1,1)]
        for sx in (-1,1): b.dreh([(0,.0),(.0,.062),(.30,.050),(.31,0)],14,3,rotM(rx=1.15,p=(sx*.225,.345,.02))); b.dreh([(0,.0),(.0,.048),(.24,.040),(.25,.0)],14,3,rotM(rx=.15,ry=math.pi+sx*.55,p=(sx*.225,.07,-.10)))
        _mann=Teil(b.netz())
    return _mann
FARBE=dict(lack=(.150,.120,.070),lack2=(.070,.080,.045),schmutz=(.075,.058,.040),himmel=(.5,.6,.75),erde=(.10,.085,.065),dreck=.75,schnee=0.,basis=.5,nass=.2,tarn=.75)
def tiger(M,weg=0.,turmw=0.,rohrw=0.,nummer=None,sch=False,mann=True,rueck=0.,lod=0,blick=0.,**k):
    """weg: gefahrene Strecke, turmw/rohrw: Turmdrehung und Rohrerhöhung in rad, rueck: Rohrrücklauf m"""
    G=teile(); F={**FARBE,**k}; W,T=raeder(weg); TM=M@Mat((0,0,.0),ry=turmw); RM=TM@Mat((0,2.20,-1.02+rueck),rx=rohrw)
    if not sch:
        x=schrift(nummer,200,sperr=10,font=ZIFFER) if nummer else None
        if x is not None: x.use(6)
        F['tnr']=6
    G['wanne'](M,sch=sch,nr=(0,0,1,0),**F); G['rad'](M,W,sch=sch,nr=(0,0,1,0),**F); G['trieb'](M,T,sch=sch,nr=(0,0,1,0),**F); G['glied'](M,kette(-weg),sch=sch,nr=(0,0,1,0),**{**F,'lack':(.1,.09,.08)})
    G['turm'](TM,sch=sch,nr=(.24,2.22,.36,1. if nummer else 0.),**F); G['rohr'](RM,sch=sch,nr=(0,0,1,0),**F)
    if mann==2:
        if not sch: from mensch import mensch,haltung; q=TM@np.array([-.50,1.62,.32,1.]); mensch(haltung(1.74,.185,kopf=.04+.03*math.sin(Z['t']*1.1),arme=(.50,.48),ell=(.75,.78),ab=(.05,.05),beug=.05),q[:3],ry=turmw+math.atan2(M[0,2],M[2,2])+blick,hut=1,stoff=(.035,.034,.036),dick=1.02,mantel=0.,basis=F['basis']*.5)
    elif mann: besatzung()(TM@Mat((-.50,2.62,.32)),sch=sch,nr=(0,0,1,0),**{**F,'lack':(.22,.145,.11),'tarn':0.,'dreck':0.,'schnee':0.})
ZIFFER='/mnt/skills/examples/canvas-design/canvas-fonts/BigShoulders-Bold.ttf'
# ---- Schattenkarte ----
SMN=int(os.environ.get('KINO_SM','2048')); _smt=ctx.depth_texture((SMN,SMN)); _smt.filter=(mgl.NEAREST,mgl.NEAREST); _smt.compare_func=''; _smf=ctx.framebuffer([],_smt)
def schattenkarte(richt,mitte,R,zeichne,weich=1.6,kraft=1.):
    """richt: Lichtrichtung (von der Sonne weg), R: halbe Breite des Ausschnitts; zeichne(sch=True) malt die Werfer. Ergebnis: Uniforms"""
    w=np.array(richt,float); w/=np.linalg.norm(w); u=np.array([0,1.,0]) if abs(w[1])<.97 else np.array([0,0,-1.]); r=np.cross(w,u); r/=np.linalg.norm(r); u=np.cross(r,w); V=np.eye(4); V[0,:3],V[1,:3],V[2,:3]=r,u,-w; V[:3,3]=-V[:3,:3]@(np.array(mitte,float)); P=np.diag([1/R,1/R,-1/(3*R),1.]); S=P@V
    fb=ctx.fbo; _smf.use(); _smf.clear(depth=1.); ctx.enable(mgl.DEPTH_TEST); ctx.disable(mgl.BLEND); Z['SVP']=S; zeichne(sch=True); fb.use() if fb is not None else None; ctx.enable(mgl.BLEND); _smt.use(5); u_=dict(sm=5,SVP=S,smw=weich,smk=kraft); Z.update(u_); return u_
SCH=(SCHATT,{})
# ---- Blockhaus ----
_haus=None
def haus(M,B=6.4,L=8.6,HW=2.5,HD=2.7,sch=False,brand=0.,basis=.4,holz=(.115,.082,.055),dach=(.10,.088,.072)):
    global _haus
    if _haus is None:
        b=Bau(); b.kasten(-.5,.5,0,1,-.5,.5,0); f=lambda x,y,z:(x,y,z); o=.075; b.viereck((-.5-o,1-.10,-.5-o),(-.5-o,1-.10,.5+o),(0,2,.5+o),(0,2,-.5-o),1); b.viereck((.5+o,1-.10,.5+o),(.5+o,1-.10,-.5-o),(0,2,-.5-o),(0,2,.5+o),1); b.viereck((-.5-o,1-.14,.5+o),(-.5-o,1-.14,-.5-o),(0,1.96,-.5-o),(0,1.96,.5+o),1); b.viereck((.5+o,1-.14,-.5-o),(.5+o,1-.14,.5+o),(0,1.96,.5+o),(0,1.96,-.5-o),1)
        for z,s_ in ((-.5,-1),(.5,1)): n=(0,0,s_); b.add([[x,y,z,*n,x+50,y+50,100,100,2] for x,y in ((-.5,1),(.5,1),(0,1.97))],[0,1,2])
        v,i=b.netz(); vb=ctx.buffer(v.tobytes()); ib=ctx.buffer(i.tobytes()); fs='''
in vec3 wp,N,op; in float mt,dd; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; uniform vec3 holz,dach_,mass; uniform float basis,brand;
'''+SCHATT+'''void main(){ vec3 n=normalize(N); vec3 V=normalize(ro-wp); if(dot(n,V)<0.) n=-n; vec3 q=op*mass; float u=abs(normalize(op.xyz*vec3(1.,.0,1.)).x)>2.?0.:(abs(abs(op.x)-.5)<.001?q.z:q.x); vec3 al; if(mt>.5&&mt<1.5){ float r=vn(vec3(q.z*7.,length(vec2(q.x,q.y))*2.5,1.)); float z=fract(length(vec2(abs(q.x),q.y))*2.2); al=dach_*(.45+.8*r)*(.7+.4*smoothstep(.0,.3,z)); al=mix(al,vec3(.05,.07,.025),smoothstep(.55,.75,fbm(q.xz*.8))*.7); } else { float y=q.y/.24; float f=fract(y)-.5; float g=vn(vec3(u*1.6,floor(y)*3.7,2.))*.5+vn(vec3(u*14.,q.y*70.,3.))*.5; al=holz*(.35+1.1*g); n=normalize(n+vec3(0,f*1.5,0)); al*=smoothstep(.5,.36,abs(f)); if(mt<.5){ vec2 w=abs(vec2(mod(u+1.45,2.9)-1.45,q.y-1.45))-vec2(.42,.48); float d=max(w.x,w.y); al=mix(al,vec3(.30,.29,.26)*(.5+.6*g),smoothstep(.09,.08,d)); al=mix(al,vec3(.010,.012,.015),smoothstep(.0,-.01,d)); } }
 float s=schatt(wp+n*.05); vec3 L=vec3(0); for(int i=0;i<nl;i++){ vec3 e;float a=1.;if(lc[i].w>.5)e=-normalize(lp[i].xyz);else{e=lp[i].xyz-wp;float r=dot(e,e),R=lp[i].w*lp[i].w;a=R/(r+.03*R);e/=sqrt(r);} L+=lc[i].rgb*a*(i==0?s:1.)*max(0.,(dot(n,e)+.06)/1.06); } vec3 c=al*(basis*(.55+.45*n.y)+L); if(brand>0.){ float fl=fbm(vec3(q.x*1.3,q.y*1.1-t*2.6,q.z*1.3+t*.7)); c+=vec3(6.,1.9,.35)*brand*pow(smoothstep(.45,.85,fl),2.)*smoothstep(-.3,2.6,q.y); } o0=vec4(c,1); o1=vec4(dd,0,0,1); }'''
        vs='\nin vec3 pos,nor; in float mat_; uniform mat4 M; out vec3 wp,N,op; out float mt,dd; void main(){vec4 w=M*vec4(pos,1.);wp=w.xyz;op=pos;N=mat3(transpose(inverse(M)))*nor;mt=mat_;dd=length(wp-ro);gl_Position=VP*w;}'
        p=prog('haus',LIB+vs,LIB+fs); d=prog('haus_s','#version 430\nin vec3 pos; uniform mat4 M,SVP; void main(){gl_Position=SVP*(M*vec4(pos,1.));}','#version 430\nvoid main(){}'); _haus=(p,d,ctx.vertex_array(p,[(vb,'3f 3f 16x 1f','pos','nor','mat_')],index_buffer=ib,index_element_size=4),ctx.vertex_array(d,[(vb,'3f 32x','pos')],index_buffer=ib,index_element_size=4))
    p,d,v,s=_haus; m=M@np.diag([B,1.,L,1.]); 
    # Wände HW hoch, Dach HD: y<=1 -> Wand, y>1 -> Dachhöhe
    m=m@np.diag([1.,(HW+HD)/2,1.,1.]) if False else m@np.diag([1.,HW,1.,1.]); setz(d if sch else p,M=m,holz=holz,dach_=dach,mass=(B,HW,L),basis=basis,brand=brand); (s if sch else v).render()
