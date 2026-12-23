"""Gerçek film kesitleri -> 1920x1080, 25 fps, siyah beyaz, eşit ton. klipler.py KAYNAK_DIZINI CIKTI_DIZINI [adlar]
Kaynak kareler bire bir 25 fps'e dizilir (30 -> 25: çok hafif ağırlaşır, tekrar kare / titreme olmaz)."""
import sys,subprocess,os,glob,numpy as np,cv2
from concurrent.futures import ProcessPoolExecutor as PE
# ad: dosya, başlangıç s, süre s (filmde, 25 fps), kırpma (x,y,w,h oran), kaynak kare hızı, tekrar kare atılsın mı
C=dict(
 us=('ADC-2640c.mov',24.75,4.2,(0,0,1,1),29.97,0,.85),
 rigag=('kaiser1917.webm',71.8,5.4,(0,0,1,1),18,0),
 rigak=('kaiser1917.webm',38.5,4.4,(.10,.06,.86,.86),18,0),
 pw=('ADC-1395.mov',31.0,3.4,(0,0,1,1),29.97,1),
 war=('siege.mov',144.6,3.8,(.128,.03,.744,.744),0,0),
 tr=('ADC-2640c.mov',19.3,5.2,(0,0,1,1),29.97,0,.62),
 of=('ADC-3419b.mov',28.2,3.4,(.01,.02,.98,.98),29.97,0),
 vz=('ADC-4011.mov',496.6,4.4,(.01,.02,.98,.98),29.97,0),
 vh=('ADC-4012.mov',97.3,3.4,(.01,.02,.98,.98),29.97,0),
 ka=('ADC-4544a.mov',87.2,3.6,(.01,.02,.98,.98),29.97,0))
FT=dict(btr=('nara/nara_nva_kesif_araci_1961.jpg',(14,70,1366,830)))   # tek kare fotoğraf kesitleri
def foto(n):
    f,(x0,y0,x1,y1)=FT[n]; g=cv2.imread(os.path.dirname(os.path.abspath(__file__))+'/../gorsel/'+f,0)[y0:y1,x0:x1]; g=cv2.resize(g,(1920,1080),interpolation=cv2.INTER_LANCZOS4).astype(np.float32); g+=(g-cv2.GaussianBlur(g,(0,0),2.))*.35
    o=f'{sys.argv[2]}/{n}'; os.makedirs(o,exist_ok=True); cv2.imwrite(o+'/000.jpg',np.clip(g*.88,0,255).astype(np.uint8),[1,93]); return n,1
def one(n):
    if n in FT: return foto(n)
    cv2.setNumThreads(1); f,s,d,(x,y,w,h),fr,dc,*gm=C[n]; o=f'{sys.argv[2]}/{n}'; os.makedirs(o,exist_ok=True); [os.remove(q) for q in glob.glob(o+'/*')]
    p=f'{sys.argv[1]}/{f}'; W,H=map(int,subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',p],capture_output=True,text=True).stdout.split(',')[:2])
    vf=('decimate=cycle=5,' if dc else '')+f'crop={int(W*w)//2*2}:{int(H*h)//2*2}:{int(W*x)}:{int(H*y)},hqdn3d=1.5:1.5:3:3,scale=1920:1080:flags=lanczos,format=gray'
    r=subprocess.run(['ffmpeg','-v','error','-threads','1','-ss',str(s),'-i',p,'-an','-fps_mode','passthrough','-vf',vf,'-frames:v',str(int(d*25)),'-f','rawvideo','-'],capture_output=True); a=np.frombuffer(r.stdout,np.uint8).reshape(-1,1080,1920)
    if fr==18:   # 18 fps sessiz film: hareket akışıyla 25 fps'e, gerçek hızında
        D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); Y,X=np.mgrid[0:1080,0:1920].astype(np.float32); q=[]; c=-1; sm=lambda g:cv2.GaussianBlur(cv2.resize(g,(640,360),interpolation=cv2.INTER_AREA),(0,0),1)
        up=lambda v:cv2.GaussianBlur(cv2.resize(v,(1920,1080)),(0,0),3)*3
        for j in range(int((len(a)-1)*25/18)):
            p=j*18/25; i=int(p); k=p-i
            if i!=c and k>0: A,B=sm(a[i]),sm(a[i+1]); F,G=up(D.calc(A,B,None)),up(D.calc(B,A,None)); c=i
            if k<1e-6: q.append(a[i]); continue
            u=cv2.remap(a[i],X-F[...,0]*k,Y-F[...,1]*k,1,borderMode=1); v=cv2.remap(a[i+1],X-G[...,0]*(1-k),Y-G[...,1]*(1-k),1,borderMode=1); q.append(cv2.addWeighted(u,1-k,v,k,0))
        a=np.array(q[:int(d*25)])
    lo,hi=np.percentile(a[::8,::6,::6],[.7,99.3]); m0=None
    for i,g in enumerate(a):
        g=np.clip((g.astype(np.float32)-lo)/(hi-lo),0,1); m=float(g[::6,::6].mean()); m0=m if m0 is None else .85*m0+.15*m; g=np.clip(g*(m0/max(m,.01)),0,1)   # film titremesi yumuşar
        k=np.log(.40)/np.log(np.clip(np.clip((a[::8,::8,::8]-lo)/(hi-lo),0,1).mean(),.1,.9)); g=g**(gm[0] if gm else np.clip(k,.75,1.35)); g=g+(g-cv2.GaussianBlur(g,(0,0),2.2))*.55; cv2.imwrite(f'{o}/{i:03d}.jpg',np.clip(g*255,0,255).astype(np.uint8),[1,91])
    return n,len(a),round(float(lo)),round(float(hi)),r.stderr.decode()[:100]
if __name__=='__main__':
    with PE(4) as e:
        for q in e.map(one,sys.argv[3:] or [*C,*FT]): print(*q)
