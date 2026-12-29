"""Zeitachse: bild(t) -> RGB; python3 ablauf.py F0 F1 aus.mp4 rendert Bilder [F0,F1)"""
import sys,subprocess,time; from motor import *
def bild(t):
    if t<9.46: import s01 as m; return m.s1(t)
    if t<18.55: import s02 as m; return m.s2(t)
    if t<21.5: import s03 as m; return m.s3(t)
    if t<27.87: import s04 as m; return m.s4(t)
    if t<32.71: import s03 as m; return m.s3(t)
    if t<46.27: import s06 as m; return m.s6(t)
    import s09 as m; return m.s9(t)
if __name__=='__main__':
    a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; crf=os.environ.get('CRF','16')
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{BW}x{BH}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-preset','veryfast','-crf',crf,'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(np.ascontiguousarray(bild(i/FPS)).tobytes())
    p.stdin.close(); p.wait(); print(o,b-a,flush=True)
