"""Zeitachse des Foto-Films: bild(n) -> RGB; python3 ablauf.py F0 F1 aus.mp4 rendert Bilder [F0,F1) (echte Zeit der Stimme, siehe zeit.py)"""
import sys,subprocess,time; from motor import *; import zeit,hilf
def bild(n):
    T=n/FPS; hilf.NR[0]=n
    if T<zeit.T1: hilf.VS=1/48; import f1 as m; return m.bild1(T)
    t=zeit.W(T); hilf.VS=zeit.tempo(T)/48
    if t<46.25: import f2 as m; return m.bild2(max(t,21.63))
    if t<86.69: import f3 as m; return m.bild3(t)
    import f4 as m; return m.bild4(t)
def echt(T): return bild(int(round(T*FPS)))   # für probe.py: ablauf.echt 1.5,1.6,...
if __name__=='__main__':
    a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; crf=os.environ.get('CRF','16')
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{BW}x{BH}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-preset','veryfast','-crf',crf,'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(np.ascontiguousarray(bild(i)).tobytes())
    p.stdin.close(); p.wait(); print(o,b-a,flush=True)
