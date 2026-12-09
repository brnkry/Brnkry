"""Find shot cuts in the source around each pick (scene score), print continuous ranges."""
import subprocess, re, sys, json
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, '/home/user/Brnkry/chronik/midway/kod')
FORD = 'https://archive.org/download/gov.archives.arc.65422.b/gov.archives.arc.65422.b.mkv'
def cuts(url, a, b):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-ss', str(a), '-i', url, '-t', str(b - a), '-an', '-vf',
                        "scale=320:-2,select='gt(scene,0.10)',showinfo", '-f', 'null', '-'], capture_output=True, text=True).stderr
    return [round(a + float(x), 2) for x in re.findall(r'pts_time:([0-9.]+)', r)]
picks = json.loads(sys.argv[1])
def job(p):
    src, ss = p; url = FORD if src == 'F' else f'https://archive.org/download/{src}/{src}.mov'
    a = max(0, ss - 10); b = ss + 14; c = [a] + cuts(url, a, b) + [b]
    return src, ss, [(c[i], c[i + 1]) for i in range(len(c) - 1)]
with ThreadPoolExecutor(8) as ex:
    for src, ss, rng in ex.map(job, picks):
        print(src, ss, ' '.join(f"[{x:.1f}-{y:.1f}]" for x, y in rng))
