# 9:16 için sahneye özel değişiklikler: (dosya, eski, yeni). Kaynakta "H-150" -> burada "YB-150" (dik.py önce çevirir).
DUO=[("f.position.x=.66;g.position.set(-.67,-.10,.02);","f.position.x=.44;g.position.set(-.40,-.10,.02);g.traverse(o=>{if(o.isMesh)o.renderOrder+=3});"),
     ("f.children[0].position.x=-.66;","f.children[0].position.x=-.44;"),
     ("const gC=(x,y,h)=>[-.67+","const gC=(x,y,h)=>[-.40+"),("fC=(x,y,h)=>[.66+","fC=(x,y,h)=>[.44+")]
EK=[('teil1_3d.js',a,b) for a,b in DUO]+[('teil7_3d.js',a,b) for a,b in DUO]+[
('teil1_3d.js',"const duoLook=(x,y,r,p)=>{","const duoLook=(x,y,r,p)=>{x*=.64;"),
('teil7_3d.js',"const look=(x,y,r,p)=>{","const look=(x,y,r,p)=>{x*=.64;"),
('teil1_3d.js',"B=P2(DUO.f.px(558,1395),c)","B=P2(DUO.f.px(1000,1440),c)"),
('teil1_3d.js',"const y=300,hw=205*p","const y=430,hw=205*p"),
('teil1_3d.js',"l=x-(q.w+70)/2;","l=cl(x-(q.w+70)/2,v===undefined?0:x<W/2?45:575,x<W/2?45+(W/2-20-45-q.w-70>0?W/2-65-q.w-70:0):W-45-q.w-70);"),
('teil1_3d.js',"{sz:96,wt:700,sp:0,p:up(t,41.75,.3),a:b,col:'#A9C4E6'}","{sz:96,wt:700,sp:0,nc:1,p:up(t,41.75,.3),a:b,col:'#A9C4E6'}"),
('teil1_3d.js',"T2('HANDBUCH DES US-NACHRICHTENDIENSTES',120,","T2('HANDBUCH DES US-NACHRICHTENDIENSTES',70,"),
# iki kitap çapraz
('teil1_3d.js',"A.position.x=-x-lerp(1.4,0,i);B.position.x=x+lerp(1.4,0,i);","A.position.x=-x*.40-lerp(1.4,0,i);B.position.x=x*.40+lerp(1.4,0,i);A.position.y=.62;B.position.y=-.60;"),
# Teil 2
('teil2_3d.js',"a.position.x=-.90;b.position.x=.90;s.add(a,b);","a.position.y=.62;b.position.y=-.62;const dk=desk(s,-.03);dk.renderOrder=-1;s.add(a,b);"),
('teil2_3d.js',"litP(S4.a,-.8,.5,.62,1.35-.35*ss(20,21,t));litP(S4.b,lerp(.0,1.3,up(t,19,3)),.5,.62,1.5);","lamp(0,0,2.4,.85,.2);litP(S4.a,-.2,1.05,.62,1.45-.25*ss(20,21,t));litP(S4.b,lerp(-.8,.3,up(t,19,3)),-.15,.62,1.6);"),
('teil2_3d.js',"T2('BIS 1918',120,YB-262,","T2('BIS 1918',90,YB-470,"),
('teil2_3d.js',"foot(a*ss(22.9,23.5,t),520,.9)","foot(a*ss(22.9,23.5,t),760,.9)"),
('teil2_3d.js',"let x=120;const it=","let x=90,yy=YB-350;const it="),
('teil2_3d.js',"X.fillRect(x,YB-184,(q.w)*io(p),4);X.restore();T2(s,x,YB-140,{sz:50,wt:700,sp:.1,p,a});x+=q.w+78}","X.fillRect(x,yy-26,4,52*io(p));X.restore();T2(s,x+26,yy,{sz:54,wt:700,sp:.1,p,a});yy+=84}"),
('teil2_3d.js',"const y=YB-330,x0=430,x1=W/2-250;T2('1806',120,y,","const y=YB-700,x0=430,x1=W-90;T2('1806',90,y,"),
('teil2_3d.js',"T2('ENDE DES REGIMENTS',120,y+84,","T2('ENDE DES REGIMENTS',90,y+84,"),
('teil2_3d.js',"p.tr(0,'(Generale)',.845,.4415,.26)","p.tr(0,'(Generale)',.537,.4095,.24)"),
# Teil 3
('teil3_3d.js',"V(0,-.36,.01)","V(0,0,.01)"),
('teil3_3d.js',"const q=P2(m.px(x,y),c);T2(n,q[0],q[1],{sz:72,","foot((1-ss(b-.3,b,t))*ss(a-.2,a+.1,t),440,.84);T2(n,W/2,YB-150,{sz:104,"),
('teil3_3d.js',"'REKRUT',S(20.8),S(22.2)","'REKRUT',S(20.8),S(21.85)"),('teil3_3d.js',"'OBERST',S(21.85),S(25.6)","'OBERST',S(21.95),S(25.55)"),
# Teil 4
('teil4_3d.js',".50,.815,.90);",".50,.775,.80);"),
('teil4_3d.js',"T2('ZU LANGSAM',W/2-60,YB-150,{sz:96,wt:700,sp:.1,al:'r',","T2('ZU LANGSAM',W/2,YB-240,{sz:104,wt:700,sp:.1,al:'c',"),
('teil4_3d.js',"T2('ZU TEUER',W/2+60,YB-150,{sz:96,wt:700,sp:.1,","T2('ZU TEUER',W/2,YB-110,{sz:104,wt:700,sp:.1,al:'c',"),
# Teil 5
('teil5_3d.js',"AC,-.85)[0]","AC,0,.72)[0]"),('teil5_3d.js',"{...SC,y:[760,1900]},.85)[0]","{...SC,y:[760,1900]},0,-.72)[0]"),
('teil5_3d.js',"V(0,-.60,0)","V(0,-.44,0)"),
('teil5_3d.js',"V(0,-1.0,0)","V(.34,0,0)"),
('teil5_3d.js',"{sz:50,wt:700,sp:.08,al:'c',p:up(t,S(T10[i]),.35),a}","{sz:64,wt:700,sp:.08,al:'c',p:up(t,S(T10[i]),.35),a:p[1]>60&&p[1]<H-60?a:0}"),
# Teil 6: yan yana armalar alt alta
('teil6_3d.js',"stk(s,['lw'],LW,i*1.62)[0]","stk(s,['lw'],LW,0,-i*1.36)[0]"),
('teil6_3d.js',"lamp(lerp(0,2.4,ss(S(7.6),S(9.8),t)),0,","lamp(0,lerp(0,-2.0,ss(S(7.6),S(9.8),t)),"),
('teil6_3d.js',"stk(s,[n],o,X0[i])[0]);const w=wing(s,a[1],2);const g=s.children.filter(q=>q.position.x>6.5);return{s,a,w,g,x0:g.map(q=>q.position.x)}","stk(s,[n],o,0,-X0[i]*.68)[0]);const w=wing(s,a[1],2);const g=s.children.filter(q=>q.position.y<-4.5);return{s,a,w,g,x0:g.map(q=>q.position.y)}"),
('teil6_3d.js',"q.position.x=S3.x0[i]+d","q.position.y=S3.x0[i]-d*.5"),
('teil6_3d.js',"lamp(3.4,0,5.2,.6)","lamp(0,-2.3,5.4,.6)"),
('teil6_3d.js',"V(-1.0,.72,0)","V(-1.2,.58,0)"),('teil6_3d.js',"V(1.0,.72,0)","V(-1.2,-.58,0)"),
('teil6_3d.js',"X.moveTo(L0[0],L0[1]+16)","X.moveTo(L0[0]+18,L0[1])"),('teil6_3d.js',"X.lineTo(R0[0],R0[1]+16)","X.lineTo(R0[0]+18,R0[1])"),
('teil6_3d.js',"T2('WEHRMACHT',(L0[0]+R0[0])/2,(L0[1]+R0[1])/2-46,","T2('WEHRMACHT',W/2,L0[1]-58,"),
('teil6_3d.js',"stk(s,['tb'+n],TB,i*1.4)[0]","stk(s,['tb'+n],TB,0,-i*1.22)[0]"),
('teil6_3d.js',"lamp(lerp(0,1.4,ss(S(24),S(25.8),t)),0,2.4,.6)","lamp(0,lerp(0,-1.2,ss(S(24),S(25.8),t)),2.4,.6)"),
('teil6_3d.js',"x=800+c*51,y=196+r*66","x=58+c*50.7,y=860+r*66"),
('teil6_3d.js',"T2('EINE FIGUR = 100 SOLDATEN, GERUNDET',126,870","T2('EINE FIGUR = 100 SOLDATEN, GERUNDET',90,790"),
# Teil 7: kimlik kartı üstte
('teil7_3d.js',"{const al=ss(a,a+.35,t)*(1-ss(b-.3,b,t));if(al<=0)return;const w=640,r=x>W/2;X.save();X.globalAlpha=al;const g=r?X.createLinearGradient(x-330,0,x+60,0):X.createLinearGradient(x+w+330,0,x+w-60,0);g.addColorStop(0,'rgba(2,4,8,0)');g.addColorStop(1,'rgba(2,4,8,.88)');X.fillStyle=g;r?X.fillRect(x-330,0,W-x+330,H):X.fillRect(0,0,x+w+330,H);X.restore();",
 "{const al=ss(a,a+.35,t)*(1-ss(b-.3,b,t));if(al<=0)return;x=90;const w=900;X.save();X.globalAlpha=al;const g=X.createLinearGradient(0,1080,0,620);g.addColorStop(0,'rgba(2,4,8,0)');g.addColorStop(1,'rgba(2,4,8,.86)');X.fillStyle=g;X.fillRect(0,0,W,1080);X.restore();X.save();X.translate(0,40);"),
('teil7_3d.js',"const y=350+q*150,","const y=350+q*128,"),
('teil7_3d.js',"X.fillRect(x,798,w*k,3);X.restore();T2(res,x,866,{sz:112,wt:700,sp:.05,p:up(t,tr,.5),a:al})}","X.fillRect(x,712,w*k,3);X.restore();T2(res,x,782,{sz:112,wt:700,sp:.05,p:up(t,tr,.5),a:al});X.restore()}"),
('teil7_3d.js',"const p=page('r41'),A=card(.63,1,p,.05);s.add(A);","const p=page('r41'),A=card(.63,1,p,.05);s.add(A);s.box=[-.315,.315,-.5,.5];"),
('teil3_3d.js',"SK.a.px(1090,1180),230,-120,","SK.a.px(1090,1180),-60,330,"),
('teil3_3d.js',"SK.a.px(490,720),-190,-90,","SK.a.px(490,720),130,110,"),
('teil4_3d.js',"SK.b.px(1105,900),110,-110,","SK.b.px(1105,900),-200,170,"),
('teil3_3d.js',"const q=P2(V(i*.52,fy(i*.52)+.21,.01),c);","const q=P2(V(i*.30,fy(i*.30)+.21,.01),c);"),
]+[(f,a,b) for f in('teil1_3d.js','teil7_3d.js') for a,b in[
("num(c,1,'KRAGEN',[1032,1352],70,-215,","num(c,1,'KRAGEN',[1165,1560],-90,170,"),
("num(c,3,'ÄRMEL',[1345,1905],-70,-40,","num(c,3,'ÄRMEL',[1345,1905],-70,-60,")]]+[
('teil1_3d.js',"num(c,2,'SCHULTER',[1400,1430],38,-110,","num(c,2,'SCHULTER',[1330,1440],60,570,"),
('teil7_3d.js',"num(c,2,'SCHULTER',[1400,1430],14,-110,","num(c,2,'SCHULTER',[1330,1440],60,570,"),
]
# beş rütbe: liste yerine altta o anki rütbe
import re
def ozel(n,s):
    if n in('teil1_3d.js','teil7_3d.js'):s=re.sub(r"trace\(c,'(kl|sl)',io\(up\(t,[^;]*?,f\);",'',s)
    if n=='teil5_3d.js':
        i=s.index(" ov(t){const a=ss(S(17.0),S(17.4),t)");j=s.index("\n// 4 Gerçek",i)
        s=s[:i]+" ov(t){R3.forEach(([n,d,a0],i)=>{const b=i<4?S(R3[i+1][2])-.02:B[3]-.02,al=1-ss(b-.22,b,t);if(t<S(a0)-.2||al<=0)return;foot(al*ss(S(a0)-.2,S(a0)+.1,t),440,.86);T2(n,W/2,YB-176,{sz:104,wt:700,sp:.08,al:'c',p:up(t,S(a0),.45),a:al});T2(d,W/2,YB-84,{sz:46,wt:700,sp:.2,al:'c',p:up(t,S(a0)+.2,.4),a:al,col:'#C4D4E4'})})}});"+s[j:]
    return s
