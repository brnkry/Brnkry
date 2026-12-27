"""Heidelberger Studentenleben (1886) ve A Tramp Abroad (1880) levhaları -> d3/ + derinlik. nb klasöründe çalıştır: python3 neue_bilder.py [ad..]. Kaynak sayfalar buch/j (archive.org jp2)."""
import cv2,numpy as np,onnxruntime as r,sys
k=3569/420; J='buch/j/'
C=dict(h117=(82,78,322,223),h93=(85,62,317,239),h33=(92,52,326,216),h35=(109,83,304,200),h43=(86,78,326,226),h47=(82,70,322,234),h59=(115,42,297,259),h63=(83,61,325,239),h67=(75,73,331,231),h97=(82,61,321,229),h121=(81,69,325,226),h127=(78,81,324,231))
o=r.SessionOptions(); o.intra_op_num_threads=4; s=r.InferenceSession('../ana/onx/da.onnx',o); i=s.get_inputs()[0].name; A={}
for n,(a,b,c,d) in C.items(): A[n]=cv2.imread(J+n+'.jpg')[int(b*k):int(d*k),int(a*k):int(c*k)]
t=2138/300
if 'dorpat_u' in sys.argv:
    n4=r.InferenceSession('up/x4.onnx',o); im=cv2.imread('d3/dorpat.jpg'); y=(n4.run(None,{'input':im[...,::-1].astype('f4').transpose(2,0,1)[None]/255})[0][0].transpose(1,2,0)[...,::-1].clip(0,1)*255); A['dorpat_u']=cv2.resize(y,None,fx=.75,fy=.75,interpolation=3).astype('u1')
g=lambda n:cv2.imread(J+n+'.jpg')
A['t45']=g('t45')[int(30*t):int(408*t),int(9*t):int(268*t)]; A['t65']=g('t65')[int(154*t):int(303*t),int(18*t):int(258*t)]
A['t56']=g('t56')[1110:2345,310:1985]
for n,(a,b,c,d) in dict(t41=(8,30,258,440),t69=(8,28,262,432)).items(): A[n]=cv2.rotate(g(n)[int(b*t):int(d*t),int(a*t):int(c*t)],cv2.ROTATE_90_CLOCKWISE)
for z,a in A.items():
    if len(sys.argv)>1 and z not in sys.argv[1:]: continue
    h,w=a.shape[:2]; q=(700*700/(h*w))**.5; W,H=[max(14,int(round(v*q/14))*14) for v in(w,h)]; x=cv2.resize(cv2.cvtColor(cv2.GaussianBlur(a,(0,0),2),4),(W,H),interpolation=3)/255.; x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('f4'); d=s.run(None,{i:x})[0].squeeze(); d=(d-d.min())/(d.max()-d.min())
    cv2.imwrite(f'd3/{z}.jpg',a,[1,95]); cv2.imwrite(f'd3/{z}_d.png',cv2.resize(d,(w//2,h//2))*255)
