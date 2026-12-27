"""Netleştirme (yüzü yeniden çizmeden): python3 enhance.py MODELKLASOR NB CIKTI film|sk_por|juden06
nomos8k_sc_x4 (doğal doku) + real_esrgan_x2 (kenar) karışımı; yara biçimi korunur."""
import sys,os,cv2,numpy as np,onnxruntime as r
MD,NB,OUT,WAS=sys.argv[1:5]; o_=r.SessionOptions(); o_.intra_op_num_threads=4; S=[r.InferenceSession(f'{MD}/{n}.onnx',o_,providers=['CPUExecutionProvider']) for n in ('nomos8k_sc_x4','real_esrgan_x2')]
def lauf(s,g):   # kenarlar 4'ün katına tamamlanır, sonra kesilir
    h,w=g.shape; p=cv2.copyMakeBorder(g,0,-h%4,0,-w%4,cv2.BORDER_REFLECT_101); q=np.repeat((p.astype('f4')/255)[None,None],3,1); o=s.run(None,{s.get_inputs()[0].name:q})[0][0].mean(0)*255; k=o.shape[0]//p.shape[0]; return o[:h*k,:w*k]
def netz(g,wh,k=.62):
    a,b=[cv2.resize(lauf(s,g),wh,interpolation=3 if i==0 else 4) for i,s in enumerate(S)]; m=cv2.resize(g.astype('f4'),wh,interpolation=2); o=a*k+b*(1-k); return (o-cv2.GaussianBlur(o,(0,0),25)+cv2.GaussianBlur(m,(0,0),25)).clip(0,255)
if WAS=='film':   # tüm klip; kaynakta tekrar eden kareler atlanır (gerçek kare sayısı ~64), hazır olanlar yeniden hesaplanmaz
    os.makedirs(OUT+'/e2',exist_ok=True); v=cv2.VideoCapture(NB+'/PAKET/film/F1_Skorzeny_nah1.mp4'); fr=[]
    while 1:
        ok,x=v.read()
        if not ok: break
        fr.append(cv2.cvtColor(x,6))
    U=[i for i in range(len(fr)) if i==0 or cv2.absdiff(fr[i],fr[i-1])[60:330,100:560].mean()>.7]; open(OUT+'/einzel.txt','w').write(' '.join(map(str,U))); print(len(U),U,flush=True)
    for i in sorted(U,key=lambda i:(i<8,i)):
        f=f'{OUT}/e2/{i:02d}.png'
        if not os.path.exists(f): cv2.imwrite(f,netz(fr[i][48:334,90:599],(1920,1080)).astype('u1')); print(i,flush=True)
else:
    g=cv2.imread(f'{NB}/d3/{WAS}.jpg',0); h,w=g.shape; 
    if WAS=='sk_por': g=cv2.fastNlMeansDenoising(g,None,9,5,15)
    out=np.zeros((h*2,w*2),'f4'); n=np.zeros_like(out)   # karolarla, bellek için
    for y in range(0,h,300):
        for x in range(0,w,300):
            y0,x0,y1,x1=max(0,y-16),max(0,x-16),min(h,y+316),min(w,x+316); t=netz(g[y0:y1,x0:x1],((x1-x0)*2,(y1-y0)*2)); m=np.zeros(t.shape,'f4'); m[4:-4,4:-4]=1; m=cv2.GaussianBlur(m,(0,0),5)+1e-3; out[y0*2:y1*2,x0*2:x1*2]+=t*m; n[y0*2:y1*2,x0*2:x1*2]+=m
    cv2.imwrite(f'{NB}/d3/{WAS}_e.png',out/n); print(WAS,out.shape)
