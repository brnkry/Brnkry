import cv2,numpy as np,onnxruntime as o,sys,os
sys.path.insert(0,'../foto2');sys.argv=['x']
exec(open('../foto2/derin.py').read().split('for f in')[0])
P='../pg/';F='../foto3/';I='img/'
a=cv2.imread(P+'fz-010.jpg');b=cv2.imread(P+'fz-011.jpg')
def c(im,x,y,w,h,n):cv2.imwrite(I+n,im[y:y+h,x:x+w])
c(a,832,392,684,722,'k_brit.jpg');c(a,826,1292,690,714,'k_ger.jpg');c(a,1712,1300,690,730,'k_5a.jpg');c(b,18,316,722,716,'k_fr.jpg')
wall=np.full((2560,3400,3),(150,205,215),'u1')
cv2.imwrite(I+'wand.jpg',np.hstack([a[330:3010,760:2450],b[250:2930,20:1700]]))
for s,d in((F+'g79','l_kopf'),(F+'g14','l_saal'),(F+'g35','l_bier'),(F+'f021','l_graeber'),(F+'f018','l_grab'),(F+'f047','h_m1'),(P+'fr-072','d_kappe'),(P+'fr-227','d_227'),(P+'fz-007','d_titel'),(P+'hbk-01','d_hb1'),(P+'hbk-12','d_hb12')):
    im=cv2.imread(s+'.jpg');k=min(1,3000/max(im.shape));cv2.imwrite(I+d+'.jpg',cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA))
im=cv2.imread(I+'l_saal.jpg');h,w=im.shape[:2];cv2.imwrite(I+'l_saal.jpg',im[int(.07*h):int(.80*h),int(.075*w):int(.94*w)])
im=cv2.imread(I+'l_graeber.jpg');h,w=im.shape[:2];cv2.imwrite(I+'l_graeber.jpg',cv2.resize(im[int(.08*h):int(.92*h),int(.05*w):int(.94*w)],None,fx=3,fy=3,interpolation=cv2.INTER_LANCZOS4))
# kesme
S=o.InferenceSession('/tmp/claude-0/s/732440802147/scratchpad/thk/onx/isnet.onnx');n=S.get_inputs()[0].name
def cut(src,dst,bot=1.,right=1.):
    im=cv2.imread(src);k=min(1,1900/max(im.shape));im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);h,w=im.shape[:2]
    x=(cv2.resize(im,(1024,1024))[...,::-1]/255.-.5).transpose(2,0,1)[None].astype('f4');m=S.run(None,{n:x})[0].squeeze();m=(m-m.min())/(m.max()-m.min());m=cv2.resize(m,(w,h),interpolation=cv2.INTER_CUBIC)
    m[int(bot*h):]=0;m=np.clip((m-.35)/.5,0,1);t=(m>.5).astype('u1');q,l,st,_=cv2.connectedComponentsWithStats(t)
    if q>1:g=1+st[1:,4].argmax();kk=cv2.dilate((l==g).astype('u1'),np.ones((7,7)));m=m*kk
    f=np.zeros((h+2,w+2),'u1');z=(m>.4).astype('u1')
    if dst=='c_tri':
        cs,_=cv2.findContours(z,0,1);z2=np.zeros_like(z);cv2.drawContours(z2,cs,0 if len(cs)==1 else int(np.argmax([cv2.contourArea(k) for k in cs])),1,-1);mm=np.zeros_like(z);mm[:int(.62*h)]=1;m=np.maximum(m,(z2*mm).astype('f4'))
    m=cv2.erode(m,np.ones((3,3)));ys,xs=np.where(m>.3);p=30;y0,y1,x0,x1=max(0,ys.min()-p),min(h,ys.max()+p),max(0,xs.min()-p),min(w,xs.max()+p)
    cv2.imwrite(I+dst+'.png',np.dstack([im,(m*255).astype('u1')])[y0:y1,x0:x1]);print(dst,x1-x0,y1-y0)
for s,d in(('f182','c_adr'),('f183','c_adr2'),('f190','c_brit'),('f199','c_m16'),('f289','c_eag'),('f290','c_290'),('f292','c_292'),('f298','c_298'),('f302','c_loch'),('f304','c_tri'),('h_m1','c_m1'),('f144','c_spl')): cut(I+s+'.jpg',d,{'c_loch':.70,'c_m16':.69,'c_m1':.735}.get(d,1.))
