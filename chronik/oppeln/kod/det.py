# det.py name clip "a-b,a-b" : 1 frame / 2 s, 160x120 tiles with time labels
import sys, subprocess, os
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ob as bb
name, key, rng = sys.argv[1:4]; src, cr = bb.VID[key]; fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
tiles = []
def mmss(t): return '%d:%02d' % (t // 60, t % 60)
for r in rng.split(','):
    a, b = [float(x.split(':')[0]) * 60 + float(x.split(':')[1]) for x in r.split('-')]
    vf = (f'crop={cr[2]}:{cr[3]}:{cr[0]}:{cr[1]},' if cr else '') + 'fps=0.5,scale=192:144'
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-i', src, '-t', str(b - a), '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    n = len(raw) // (192 * 144 * 3)
    for k in range(n):
        im = Image.frombytes('RGB', (192, 144), raw[k * 192 * 144 * 3:(k + 1) * 192 * 144 * 3]); ImageDraw.Draw(im).text((3, 2), mmss(a + 2 * k), font=fnt, fill=(255, 255, 0)); tiles.append(im)
C = 10; S = Image.new('RGB', (C * 192, ((len(tiles) + C - 1) // C) * 144))
for k, t in enumerate(tiles): S.paste(t, ((k % C) * 192, (k // C) * 144))
S.save(os.path.dirname(os.path.abspath(__file__)) + '/../sheets/' + name + '.jpg', quality=85); print(name, len(tiles))
