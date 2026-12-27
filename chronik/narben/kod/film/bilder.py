"""python3 bilder.py NB DA_ONNX : foto hazırlığı -> d3/<ad>.jpg + derinlik. Küçük fotoğraflar yakın plan yerine bütün olarak, kenarları yumuşak uzatılarak gösterilir."""
import sys,cv2,glob,os,numpy as np,onnxruntime as r
NB,MO=sys.argv[1:3]; D=NB+'/d3/'; HC=NB+'/hc/'; ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
o=r.SessionOptions(); o.intra_op_num_threads=4; N=r.InferenceSession(NB+'/up/x4.onnx',o)
def up(im,k=.62):   # büyütme, orijinalle karışık: iz ve yüz değişmesin
    y=(N.run(None,{'input':im[...,::-1].astype('f4').transpose(2,0,1)[None]/255})[0][0].transpose(1,2,0)[...,::-1].clip(0,1)*255); return (y*k+cv2.resize(im,y.shape[1::-1],interpolation=2).astype('f4')*(1-k)).clip(0,255).astype('u1')
def weit(im,x,fl,fr,dunkel):   # im 1080 yüksekliğe, yanlar kendi kenarının bulanığıyla uzar
    B,H=2400,1350; h,w=im.shape[:2]; a=cv2.resize(im,(int(w*H/h),H),interpolation=3).astype('f4'); w=a.shape[1]; X=int(x*B-w/2); L=np.repeat(cv2.GaussianBlur(a[:,:w//14],(0,0),40).mean(1)[:,None],B,1); R=np.repeat(cv2.GaussianBlur(a[:,-w//14:],(0,0),40).mean(1)[:,None],B,1); g=ss((np.arange(B)-X)/w)[None,:,None]; bg=cv2.GaussianBlur(L*(1-g)+R*g,(0,0),30) if dunkel<.3 else cv2.GaussianBlur(L*(1-g)+R*g,(0,0),sigmaX=60,sigmaY=230); 
    d=np.abs(np.arange(B)-X-w/2)-w/2; q=ss(d/500)[None,:,None]; bg=bg*(1-dunkel*(.45+.55*q if dunkel>.3 else q)); m=(ss(np.arange(w)/fl)*ss((w-1-np.arange(w))/fr))[None,:,None]; bg[:,X:X+w]=bg[:,X:X+w]*(1-m)+a*m; return bg.clip(0,255).astype('u1')
NUR=sys.argv[3:]; A={}
for n in('hgasse','mens64','mens46','razzia','karzer'): A[n]=cv2.imread(HC+n+'.jpg')
A['mens64']=A['mens64'][8:-34,6:]; A['karzer']=A['karzer'][16:-80,10:-10]; A['mens46']=A['mens46'][10:]; A['razzia']=A['razzia'][:,6:]
h=cv2.imread(HC+'haeuser.jpg')
if not NUR or 'haus_l' in NUR: A['haus_l']=up(h[210:1560,130:1075],.55)[::2,::2]; A['haus_r']=up(h[330:1600,1262:2205],.55)[::2,::2]
for n in('hgasse','mens64','karzer'): A[n]=cv2.imread(NB+f'/boran2/{n}.jpg')      # Boran'ın renklendirdikleri
A['schul_c']=cv2.imread(NB+'/boran2/schul.jpg'); A['debus_u']=cv2.imread(NB+'/boran2/debus.jpg'); A['roehm_w']=weit(cv2.imread(NB+'/boran2/roehm.jpg')[:1820],.69,60,1,0)      # kol bandı kadrajın dışında (Boran)
A['rh_w']=cv2.imread(NB+'/boran2/rh33.jpg')[32:1880,24:1592]
s=r.InferenceSession(MO,o,providers=['CPUExecutionProvider']); i=s.get_inputs()[0].name; R=[]
for z,a in A.items():
    if NUR and z not in NUR: continue
    h,w=a.shape[:2]; q=(700*700/(h*w))**.5; W,H=[max(14,int(round(v*q/14))*14) for v in(w,h)]; x=cv2.resize(cv2.cvtColor(a,4),(W,H),interpolation=3)/255.; x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('f4'); d=s.run(None,{i:x})[0].squeeze(); lo,hi=np.percentile(d,(.5,99.5)); d=np.clip((d-lo)/(hi-lo),0,1).astype('f4')
    cv2.imwrite(f'{D}{z}.jpg',a,[1,95]); cv2.imwrite(f'{D}{z}_d.png',cv2.resize(d,(w//2,h//2))*255); print(z,a.shape[1::-1],flush=True); b=cv2.resize(a,(int(w*400/h),400),interpolation=3)[:,:760]; R.append(cv2.copyMakeBorder(b,0,0,0,760-b.shape[1],0))
R+=[R[0]*0]*(-len(R)%3); cv2.imwrite(NB+'/bilder.jpg',np.vstack([np.hstack(R[k:k+3]) for k in range(0,len(R),3)]))
