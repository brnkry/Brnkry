# Cover in the Deen layout: video frame, white name line + yellow line at the top
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys
F = '/home/user/Brnkry/chronik/fonts/Anton.ttf'
im = Image.open(sys.argv[1]).convert('RGBA'); W = im.width
sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); tx = Image.new('RGBA', im.size, (0, 0, 0, 0))
for t, size, y, col in [('ME 323 GIGANT', 150, 440, (245, 242, 235)), ('EIN PANZERWAGEN IM BAUCH', 84, 580, (242, 196, 36))]:
    f = ImageFont.truetype(F, size)
    while f.getlength(t) > 900: size -= 4; f = ImageFont.truetype(F, size)
    ImageDraw.Draw(sh).text((W / 2 + 4, y + 6), t, font=f, fill=(0, 0, 0, 220), anchor='mm')
    ImageDraw.Draw(tx).text((W / 2, y), t, font=f, fill=col + (255,), anchor='mm')
im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9))); im.alpha_composite(tx)
im.convert('RGB').save(sys.argv[2], quality=93)
