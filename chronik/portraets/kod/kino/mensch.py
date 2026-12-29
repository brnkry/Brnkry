"""Figuren aus Rundkegeln (Raymarching): Haltung und Gang werden in Python berechnet. Masse in Metern."""
from motor import *
_M=Voll('mensch','''uniform vec3 j[16]; uniform int hut; uniform vec3 stoff,haut,vorn; uniform float dick,basis,waffe,mantel,skala,rauh; uniform vec3 wa,wb; 
float rk(vec3 p,vec3 a,vec3 b,float r1,float r2){vec3 ba=b-a;float l2=dot(ba,ba),rr=r1-r2,a2=l2-rr*rr,il=1./l2;vec3 pa=p-a;float y=dot(pa,ba),z=y-l2;vec3 q=pa*l2-ba*y;float x2=dot(q,q),y2=y*y*l2,z2=z*z*l2,k=sign(rr)*rr*rr*x2;if(sign(z)*a2*z2>k)return sqrt(x2+z2)*il-r2;if(sign(y)*a2*y2<k)return sqrt(x2+y2)*il-r1;return (sqrt(x2*a2*il)+y*rr)*il-r1;}
float sm(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}
float karte(vec3 p){ vec3 s=normalize(j[5]-j[4]); vec3 v=normalize(cross(s,vec3(0,1,0))); 
 vec3 q=p-(j[2]+j[3])*.5; vec3 e=vec3(dot(q,s),q.y,dot(q,v)); float d=rk(vec3(e.x,e.y,e.z*1.38),vec3(0,(j[2].y-j[3].y)*.5,0),vec3(0,-(j[2].y-j[3].y)*.5,0),.158*dick,.135*dick)*.8; d=sm(d,rk(p,j[4],j[5],.062*dick,.062*dick),.07);
 d=sm(d,rk(p,j[1],j[0],.056,.052),.045); float h=length((p-j[0])/vec3(.080,.112,.098))*.09-.09; h=sm(h,length(p-j[0]-v*.02+vec3(0,.055,0))-.062,.03); {vec3 g=p-j[0]-vec3(0,.030,0)+v*.022; float ha=length(g/vec3(.090,.098,.104))*.095-.095; ha=max(ha,-(dot(p-j[0],v)*-.9+.030+(p.y-j[0].y)*.55)); if(hut==0) h=sm(h,ha,.012); h=min(h,length((p-j[0]-s*.081*sign(dot(p-j[0],s)))/vec3(.016,.030,.020))*.02-.02);} d=sm(d,h,.02);
 float a=sm(rk(p,j[4],j[6],.056*dick,.047*dick),rk(p,j[6],j[8],.046*dick,.036*dick),.02); a=min(a,sm(rk(p,j[5],j[7],.056*dick,.047*dick),rk(p,j[7],j[9],.046*dick,.036*dick),.02)); a=min(a,min(length(p-j[8]),length(p-j[9]))-.043); d=sm(d,a,.035);
 float l=sm(rk(p,j[10],j[12],.092*dick,.066*dick),rk(p,j[12],j[14],.066*dick,.053),.03); l=min(l,sm(rk(p,j[11],j[13],.092*dick,.066*dick),rk(p,j[13],j[15],.066*dick,.053),.03)); for(int i=14;i<16;i++){ vec3 g=p-j[i]-vorn*.055+vec3(0,.035,0); vec3 e=abs(vec3(dot(g,s),g.y,dot(g,vorn)))-vec3(.034,.028,.115); l=min(l,length(max(e,0.))+min(max(e.x,max(e.y,e.z)),0.)-.014); } l=max(l,-(p.y-min(j[14].y,j[15].y)+.079)); d=sm(d,l,.03);
 if(mantel>0.){ vec3 g=p-j[3]; float y=-g.y; float r=length(vec2(dot(g,s),dot(g,v)*1.25)); float m=max(abs(y-mantel*.5+.10)-mantel*.5-.0,(r-(.150+.10*y)*dick)*.85); d=sm(d,m,.05);} 
 if(hut==1){ vec3 g=p-j[0]-vec3(0,.082,0); vec3 k=vec3(dot(g,s),g.y-dot(g,v)*.10,dot(g,v)); d=min(d,length(k/vec3(.075,.062,.125))*.07-.07); }
 if(hut==2){ vec3 g=p-j[0]-vec3(0,.105,0)-v*.005; float r=length(g.xz); d=min(d,max(r-.128+abs(g.y-.045)*.35,abs(g.y-.035)-.030)*.85); d=min(d,max(r-.098,abs(g.y+.012)-.030)); vec3 k=g-v*.10+vec3(0,.040,0); d=min(d,length(vec3(dot(k,s),k.y*2.6+dot(k,v)*1.1,dot(k,v)*1.35))*.7-.055); }
 if(hut==3){ vec3 g=p-j[0]-vec3(0,.020,0); float q2=length(g/vec3(.122,.128,.140))*.125-.125; q2=max(q2,-g.y-.035+dot(g,v)*.25); d=min(d,q2); float r=length(g.xz/vec2(1.,1.12)); d=min(d,max(r-.150,abs(g.y+.030-dot(g,v)*.22)-.012)); }
 if(waffe>0.) d=min(d,rk(p,wa,wb,.017*waffe,.011*waffe)); return d; }
uniform vec4 kas; uniform vec3 kmi; uniform float krad;
void main(){ vec3 rd=strahl(); vec3 o=(ro-kmi); float b=dot(o,rd),c=dot(o,o)-krad*krad,h=b*b-c; if(h<0.) discard; h=sqrt(h); float d=max(0.,-b-h),e=-b+h; float m=1e9; bool f=false; vec3 p; for(int i=0;i<56;i++){ p=ro+rd*d; float q=karte(p/skala)*skala; if(q<.0012*skala+d*.0004){f=true;break;} d+=q*.92; if(d>e)break; } if(!f) discard;
 vec2 w=vec2(.004,-.004); vec3 x=p/skala; vec3 n=normalize(w.xyy*karte(x+w.xyy)+w.yyx*karte(x+w.yyx)+w.yxy*karte(x+w.yxy)+w.xxx*karte(x+w.xxx)); float fa=vn(vec3(x*vec3(16.,7.,16.)))*.6+vn(x*39.)*.4; n=normalize(n+(vec3(vn(x*22.),vn(x*22.+7.),vn(x*22.+13.))-.5)*rauh);
 float kopf=step(length((x-j[0]+vec3(0,.02,0))*vec3(1.,.8,1.)),.105)*step(x.y,j[0].y+.055); float hand=step(min(length(x-j[8]),length(x-j[9])),.06); vec3 al=mix(stoff*(.75+.5*fa),haut,max(kopf*(hut==0?step(.0,dot(x-j[0],vorn)+.045):1.),hand)); vec3 V=-rd; float fr=pow(1.-max(0.,dot(n,V)),3.); vec3 L=licht(p,n,.15); vec3 g=al*(basis+L)+L*fr*.05; o0=vec4(g,1); tief(d,rd,1.); }''')
def haltung(h=1.75,schulter=.19,kopf=0.,arme=(0.,0.),ell=(.12,.12),beine=(0.,0.),knie=(.03,.03),ab=(.07,.07),beug=0.,ruck=(0,0,0)):
    """Winkel in rad; + = nach vorn (z-). arme: Schwung, ell: Beugung, beine: Schwung, knie: Beugung, beug: Rumpf vor. Blick nach -z"""
    k=h/1.75; J=np.zeros((16,3)); be=.95; J[3]=(0,be,0); v=lambda a,l:np.array([0,-math.cos(a)*l,-math.sin(a)*l]); J[2]=J[3]+(0,.34*math.cos(beug),-.34*math.sin(beug)); J[1]=J[2]+(0,.19*math.cos(beug),-.19*math.sin(beug)); J[0]=J[1]+(0,.155*math.cos(beug+kopf),-.155*math.sin(beug+kopf)-.012)
    for i,x in enumerate((-1,1)):
        s=J[2]+(x*schulter,.135*math.cos(beug),-.135*math.sin(beug)); J[4+i]=s; a=arme[i]+beug; o=v(a,.285)+(x*ab[i]*.7,0,0); J[6+i]=s+o; J[8+i]=J[6+i]+v(a+ell[i],.265)+(x*ab[i]*.1,0,0)
        q=J[3]+(x*.092,-.03,0); J[10+i]=q; J[12+i]=q+v(beine[i],.43)+(x*.012,0,0); J[14+i]=J[12+i]+v(beine[i]-knie[i],.42)
    J[:,1]-=min(J[14,1],J[15,1])-.075; return J*k+np.array(ruck)
def gang(ph,tempo=1.,h=1.75,beug=.06,**k):
    """Schrittphase ph in Schritten (1 = ein Schritt)"""
    a=math.pi*ph; s=math.sin(a); c=math.cos(a); A=.44*tempo; kn=lambda x:.10+.75*tempo*max(0,x)**1.5; return haltung(h,arme=(-s*A*.75,s*A*.75),ell=(.25+.35*(tempo>1.2),.25+.35*(tempo>1.2)),beine=(s*A,-s*A),knie=(kn(c),kn(-c)),beug=beug,ruck=(0,.018*abs(c),0),**k)
def mensch(J,pos=(0,0,0),ry=0.,hut=0,stoff=(.10,.095,.09),haut=(.42,.28,.21),dick=1.,basis=.02,mantel=.30,waffe=None,skala=1.,rauh=.18):
    c,s=math.cos(ry),math.sin(ry); R=np.array([[c,0,s],[0,1,0],[-s,0,c]]); K=(J@R.T)+np.array(pos)/skala; vo=R@np.array([0,0,-1.]); wa=wb=np.zeros(3)
    if waffe is not None: wa,wb=[(R@np.array(w))+np.array(pos)/skala for w in waffe[:2]]
    m=(K.max(0)+K.min(0))/2*skala; r=(np.linalg.norm(K*skala-m,axis=1).max()+.25*skala); k=Z['_k']; x,y,w=k.proj(m); q=r*k.e/max(w,.1)*.5; 
    if w<-r: return
    fb=ctx.fbo; 
    if w>r*1.3: a=q*H/W; x0,x1=int((x-a)*BW),int((x+a)*BW); y0,y1=int((y-q)*BH),int((y+q)*BH); x0,y0=max(0,x0),max(0,y0); x1,y1=min(BW,x1),min(BH,y1); 
    else: x0,y0,x1,y1=0,0,BW,BH
    if x1<=x0 or y1<=y0: return
    fb.scissor=(x0,y0,x1-x0,y1-y0); _M(j=K,hut=hut,stoff=stoff,haut=haut,vorn=tuple(vo),dick=dick,basis=basis,mantel=mantel,waffe=float(waffe[2]) if waffe is not None else 0.,wa=tuple(wa),wb=tuple(wb),skala=skala,kmi=tuple(m),krad=r,rauh=rauh); fb.scissor=None
