# kapak = giriş videosunun ilk karesi + yazı: python3 kapak_ok.py ILK_KARE.png Quarterback.otf CIKTIKLASORU
import sys,os
a,f,o=sys.argv[1:4]; K0=os.path.dirname(os.path.abspath(__file__)); s=open(K0+'/kapak_narben.py').read().split('# 1: Skorzeny')[0].replace('__file__','DATEI'); DATEI=K0+'/x'; sys.argv=['x','.',f,o]; exec(s)
c=cv2.resize(cv2.imread(a),(W,H),interpolation=2).astype('f4')/255
c=c*(1-.25*np.clip((760-X)/500,0,1))[...,None]; ROT,GELB=(.24,.08,.90),(.055,.80,.97); C0=c
# ok yazı kutusunun altından çıkar, omuzun üstünden dolanıp çenedeki yara ucunu gösterir; kutu okun üstüne çizilir, ikisi tek parça görünür
def var(ad,kutu,yazi,ok,ziel=(1452,1262)):
    global AKZ
    c=C0.copy()
    if ok: AKZ=ok; c=pfeil(c,(430,840),(640,1300),ziel,30,38,92)
    c=schrift(c,'WARUM',78,478,166,WEISS)[0]; r=np.zeros((H,W),'f4'); cv2.rectangle(r,(58,680),(947,871),1,-1); c=c*(1-r[...,None])+np.float32(kutu)*r[...,None]
    m=schrift(np.zeros((H,W,3),'f4'),'NARBEN?',82,704,143,(1,1,1),2)[0][...,:1].clip(0,1); c=c*(1-m)+np.float32(yazi)*m; ende(c,ad)
S=(.06,.05,.05); var('Ok_1',WEISS,S,WEISS); var('Ok_2',WEISS,S,ROT); var('Ok_3',ROT,WEISS,ROT); var('Ok_4',GELB,S,GELB); var('Ok_5',ROT,WEISS,WEISS); var('Ok_6',ROT,WEISS,None)
