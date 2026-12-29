"""Speicher-Vormerkung: platz.nimm(MB) wartet, bis unter der Grenze der Umgebung (13,3 GB mit /dev/shm) genug frei ist"""
import os,time,fcntl
R='/dev/shm/f/res'; G=float(os.environ.get('GRENZE_MB','13800'))
def _anon(p):
    try:
        if 'claude-code-bash' not in open(f'/proc/{p}/cgroup').read(): return 0
        for z in open(f'/proc/{p}/status'):
            if z.startswith('RssAnon'): return int(z.split()[1])*1024/1e6
    except Exception: pass
    return 0
def belegt(ohne=0):
    s=os.statvfs('/dev/shm'); u=(s.f_blocks-s.f_bfree)*s.f_frsize/1e6; res={}
    for f in os.listdir(R) if os.path.isdir(R) else []:
        if f.isdigit():
            if os.path.exists(f'/proc/{f}'): res[int(f)]=float(open(f'{R}/{f}').read() or 0)
            else:
                try: os.remove(f'{R}/{f}')
                except OSError: pass
    return u+sum(max(_anon(p),res.get(int(p),0)) for p in os.listdir('/proc') if p.isdigit() and int(p)!=ohne)
def nimm(mb,name=''):
    os.makedirs(R,exist_ok=True)
    while True:
        with open(R+'/.lock','w') as L:
            fcntl.flock(L,2)
            if belegt(os.getpid())+mb<=G: open(f'{R}/{os.getpid()}','w').write(str(mb)); return
        time.sleep(2)
if __name__=='__main__': print(round(belegt()),'MB von',G)
