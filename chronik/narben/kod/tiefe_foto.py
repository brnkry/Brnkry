"""python3 tiefe_foto.py da.onnx FOTO_KLASORU D3 : Boran'ın renkli fotoğrafları -> D3/<ad>_c.jpg + derinlik <ad>_c_d.png"""
import sys,cv2,glob,numpy as np,onnxruntime as r
MO,FO,D=sys.argv[1:4]; o=r.SessionOptions(); o.intra_op_num_threads=2; s=r.InferenceSession(MO,o,providers=['CPUExecutionProvider']); n=s.get_inputs()[0].name
Z={'01_':'nach86','02_':'saal83','05_':'juden06','06_':'bruns','07_':'albia','08_':'m25','09_':'sk43','10_':'sk_por','11_':'sk45','Anna':'burda31','d5cc5f_0277':'schutz','d5cc5f_104e':'muetze','d5cc5f_7905':'arzt','d5cc5f_c073':'profil','d5cc5f_c74d':'publikum','d5cc5f_e880':'tweed'}
for k,z in Z.items():
    f,=glob.glob(f'{FO}/{k}*'); a=cv2.imread(f); h,w=a.shape[:2]; q=(700*700/(h*w))**.5; W,H=[max(14,int(round(v*q/14))*14) for v in (w,h)]
    x=cv2.resize(cv2.cvtColor(a,4),(W,H),interpolation=3)/255.; x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('f4'); d=s.run(None,{n:x})[0].squeeze(); lo,hi=np.percentile(d,(.5,99.5)); d=np.clip((d-lo)/(hi-lo),0,1).astype('f4')
    cv2.imwrite(f'{D}/{z}_c.jpg',a,[1,95]); cv2.imwrite(f'{D}/{z}_c_d.png',cv2.resize(d,(w//2,h//2),interpolation=2)*255)
    for e in ('.jpg','_d.png'):      # siyah beyaz hali olmayan yeni fotoğraflar
        import os
        if not os.path.exists(f'{D}/{z}{e}'): os.link(f'{D}/{z}_c{e}',f'{D}/{z}{e}')
    print(z,(W,H),flush=True)
