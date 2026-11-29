# zoom.py out.jpg "i,fx,fy,fr" ...  : crops around (fx,fy) fraction, half-size fr*min(w,h); labelled pixel grid every 10% of crop
import sys, os
from PIL import Image, ImageDraw, ImageFont
F = sorted(os.listdir('img')); T = int(os.environ.get("T", 360)); tiles = []
fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
for a in sys.argv[2:]:
    i, fx, fy, fr = a.split(','); i = int(i); fx, fy, fr = float(fx), float(fy), float(fr)
    im = Image.open('img/' + F[i]).convert('RGB'); w, h = im.size; r = fr * min(w, h); cx, cy = fx * w, fy * h
    box = (int(cx - r), int(cy - r), int(cx + r), int(cy + r)); c = im.crop(box).resize((T, T), Image.LANCZOS); d = ImageDraw.Draw(c)
    for k in range(1, 10):
        p = k * T / 10; d.line((p, 0, p, T), fill=(255, 0, 0), width=1); d.line((0, p, T, p), fill=(255, 0, 0), width=1)
        d.text((p + 1, 1), str(int(box[0] + k * 2 * r / 10)), font=fnt, fill=(255, 255, 0)); d.text((1, p + 1), str(int(box[1] + k * 2 * r / 10)), font=fnt, fill=(255, 255, 0))
    d.text((4, T - 18), a, font=fnt, fill=(0, 255, 0)); tiles.append(c)
n = len(tiles); cols = min(n, 5); rows = (n + cols - 1) // cols; S = Image.new('RGB', (cols * T, rows * T))
for k, t in enumerate(tiles): S.paste(t, ((k % cols) * T, (k // cols) * T))
S.save(sys.argv[1], quality=90); print(S.size)
