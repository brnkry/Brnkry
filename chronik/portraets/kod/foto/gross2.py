"""Wie gross.py (gleiche Gewichte, aus den ONNX-Dateien geholt), aber mit PyTorch und AMX/BF16: gross2.py name faktor modell rausch aus threads"""
import sys; sys.path.insert(0,'/dev/shm/f'); import platz; platz.nimm(800) if __name__=='__main__' else None
import time,cv2,numpy as np; sys.path.insert(0,'/dev/shm/pt/lib26'); import torch,torch.nn as nn,torch.nn.functional as Fn
class D(nn.Module):
    def __init__(s,n=64,g=32):
        super().__init__(); s.conv1,s.conv2,s.conv3,s.conv4,s.conv5=[nn.Conv2d(n+k*g,g if k<4 else n,3,1,1) for k in range(5)]
    def forward(s,x):
        a=Fn.leaky_relu(s.conv1(x),.2); b=Fn.leaky_relu(s.conv2(torch.cat((x,a),1)),.2); c=Fn.leaky_relu(s.conv3(torch.cat((x,a,b),1)),.2); d=Fn.leaky_relu(s.conv4(torch.cat((x,a,b,c),1)),.2); return s.conv5(torch.cat((x,a,b,c,d),1))*.2+x
class R(nn.Module):
    def __init__(s): super().__init__(); s.rdb1,s.rdb2,s.rdb3=D(),D(),D()
    def forward(s,x): return s.rdb3(s.rdb2(s.rdb1(x)))*.2+x
class N(nn.Module):
    def __init__(s,k=3): super().__init__(); s.k=k; C=lambda a,b:nn.Conv2d(a,b,3,1,1); s.conv_first=C(k,64); s.body=nn.Sequential(*[R() for _ in range(23)]); s.conv_body=C(64,64); s.conv_up1=C(64,64); s.conv_up2=C(64,64); s.conv_hr=C(64,64); s.conv_last=C(64,3)
    def forward(s,x):
        x=Fn.pixel_unshuffle(x,2) if s.k==12 else x; f=s.conv_first(x); f=f+s.conv_body(s.body(f)); L=lambda v:Fn.leaky_relu(v,.2); U=lambda v:Fn.interpolate(v,scale_factor=2,mode='nearest'); f=L(s.conv_up1(U(f))); f=L(s.conv_up2(U(f))); return s.conv_last(L(s.conv_hr(f)))
def netz(p='/dev/shm/mod2/x4.pt',th=2):
    torch.set_num_threads(th); w=torch.load(p,map_location='cpu',weights_only=True); w=w.get('params_ema',w.get('params',w)); m=N(w['conv_first.weight'].shape[1]); m.load_state_dict(w); return m.eval().to(memory_format=torch.channels_last)
def lauf(m,x):
    with torch.no_grad(),torch.autocast('cpu',dtype=torch.bfloat16): return m(torch.from_numpy(x).to(memory_format=torch.channels_last)).float().numpy()
if __name__=='__main__':
    n,f,mo,h=sys.argv[1],int(sys.argv[2]),sys.argv[3],float(sys.argv[4]); aus=sys.argv[5] if len(sys.argv)>5 else n; th=int(sys.argv[6]) if len(sys.argv)>6 else 2; m=netz(f'/dev/shm/mod2/{mo}.pt',th)
    i=cv2.imread(f'/dev/shm/f/roh/{n}.jpg'); g=cv2.cvtColor(i,6)
    if h>0: g=cv2.fastNlMeansDenoising(g,None,h,5,17)
    i=cv2.cvtColor(g,8); F=2 if mo=='x2' else 4; T=256; p=16; st=T-2*p; H,W=g.shape; q=cv2.copyMakeBorder(i,p,p+T,p,p+T,cv2.BORDER_REPLICATE); O=np.zeros((H*F,W*F),'f4'); t=time.time()
    for y in range(0,H,st):
        for x in range(0,W,st): a=lauf(m,(q[y:y+T,x:x+T,::-1].astype('f4')/255).transpose(2,0,1)[None].copy())[0].mean(0)[p*F:-p*F,p*F:-p*F]; b=O[y*F:(y+st)*F,x*F:(x+st)*F]; b[:]=a[:b.shape[0],:b.shape[1]]
    O=(O.clip(0,1)*255).astype('u1')
    if f!=F: O=cv2.resize(O,(W*f,H*f),interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'/dev/shm/f/gross/{aus}.png',O); print(n,mo,O.shape,round(time.time()-t,1),'s',flush=True)
