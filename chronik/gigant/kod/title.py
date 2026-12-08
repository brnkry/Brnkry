# name card: MESSERSCHMITT ME 323 / GIGANT (only on-screen text of the video)
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys
F = '/home/user/Brnkry/chronik/fonts/Anton.ttf'
W, H = 1080, 420
img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
lines = [('MESSERSCHMITT ME 323', 78, 40), ('GIGANT', 190, 130)]
for t, size, y in lines:
    f = ImageFont.truetype(F, size)
    w = ImageDraw.Draw(img).textlength(t, font=f); x = (W - w) / 2
    ImageDraw.Draw(sh).text((x + 4, y + 6), t, font=f, fill=(0, 0, 0, 200))
    ImageDraw.Draw(img).text((x, y), t, font=f, fill=(245, 242, 235, 255))
sh = sh.filter(ImageFilter.GaussianBlur(10))
Image.alpha_composite(sh, img).save(sys.argv[1])
