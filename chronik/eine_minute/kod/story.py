# Hindenburg (Eine Minute vor, Folge 1) Instagram/Facebook story 9:16: the short's opening up to "Noch eine Minute.", cut in the
# silence after it, then a "Neues Video" card over the same film (darkened, keeps running). Voice ends with the hook, the music runs on and fades.
# python3 story.py FINAL_MP4 ARCH_MP4 AUDDIR MUSIC_A MUSIC_B WORK OUT
import sys, os, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FIN, ARCH, AUDD, MUSA, MUSB, WK, OUT_ = sys.argv[1:8]
sys.argv = ['x', ARCH, AUDD, MUSA, MUSB, 'c', 'd', WK, 'o']
exec(open(__file__.replace('story.py', 'hindenburg.py')).read().split('# ---------- Einstellungen')[0])
OUT = OUT_; os.makedirs(WK, exist_ok=True)
i = widx('Minute.'); h = round(V(quiet(WS[i]['end'], WS[i + 1]['start'])) * 30) / 30; CARD = 5.0; L_ = h + CARD
W, H, FPS = 1080, 1920, 30
YEL, WHITE, RED, DARK, CREAM = (244, 199, 15), (245, 245, 240), (196, 38, 40), (14, 15, 18), (236, 232, 222)
FD = '/tmp/claude-0/fonts/'
def anton(s): return ImageFont.truetype(FD + 'Anton.ttf', s)
def bebas(s): return ImageFont.truetype(FD + 'BebasNeue.ttf', s)
def eio(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def text(img, t, t0, s, y, fn, size, col, maxw=900):
    if t < t0: return
    f = fn(size)
    while f.getlength(s) > maxw: size -= 4; f = fn(size)
    u = eio((t - t0) / 0.4); La = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(La)
    d.text((540, y + 30 * (1 - u)), s, font=f, fill=col + (int(255 * u),), anchor='mm')
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.putalpha(La.getchannel('A').point(lambda v: int(v * 0.8)))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)), (4, 8)); img.alpha_composite(La)
def badge(img, x, y, h_=100):
    f = anton(int(h_ * 0.82)); d = ImageDraw.Draw(img); wc = d.textlength('C', font=f); gap, pad = h_ * 0.07, h_ * 0.06; cy = y + h_ * 0.48; xd = x + wc + gap + pad
    b = d.textbbox((xd, cy), 'DM', font=f, anchor='lm')
    d.text((x, cy), 'C', font=f, fill=WHITE, anchor='lm'); d.rectangle((b[0] - pad, b[1] - h_ * 0.06, b[2] + pad, b[3] + h_ * 0.05), fill=YEL)
    d.text((xd, cy), 'DM', font=f, fill=DARK, anchor='lm'); d.rectangle((b[0] - pad, b[3] + h_ * 0.12, b[0] + h_ * 0.4, b[3] + h_ * 0.17), fill=RED)
def card(bg, t):
    u0 = eio(t / 0.6); img = Image.blend(bg, bg.filter(ImageFilter.GaussianBlur(14)), u0).convert('RGBA'); img.alpha_composite(Image.new('RGBA', (W, H), (6, 7, 9, int(205 * u0))))
    text(img, t, 0.4, 'SCHNELL INS PROFIL', 400, anton, 116, YEL)
    text(img, t, 0.6, 'UND ANSEHEN!', 525, anton, 96, WHITE)
    if t > 0.8:
        u = eio((t - 0.8) / 0.35); bob = 8 * math.sin((t - 0.8) * 6); a_, b_ = (250 + bob, 262 + bob * 0.6), (132 + bob, 178 + bob * 0.6)
        La = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(La); ang = math.atan2(b_[1] - a_[1], b_[0] - a_[0]); hd = 50
        d.line((a_, b_), fill=YEL + (int(255 * u),), width=18)
        d.polygon([(b_[0] + 16 * math.cos(ang), b_[1] + 16 * math.sin(ang)), (b_[0] - hd * math.cos(ang - .55), b_[1] - hd * math.sin(ang - .55)), (b_[0] - hd * math.cos(ang + .55), b_[1] - hd * math.sin(ang + .55))], fill=YEL + (int(255 * u),))
        img.alpha_composite(La)
    if t > 1.0:
        La = Image.new('RGBA', (W, H), (0, 0, 0, 0)); badge(La, 448, 760, 100); La.putalpha(La.getchannel('A').point(lambda v: int(v * min(1, (t - 1.0) / 0.4)))); img.alpha_composite(La)
    text(img, t, 1.2, 'NEUES VIDEO', 1010, bebas, 80, YEL)
    text(img, t, 1.5, 'EINE MINUTE VOR', 1170, bebas, 96, CREAM)
    text(img, t, 1.75, 'HINDENBURG', 1300, anton, 150, WHITE)
    if t > 2.2:
        f = anton(150); w_ = f.getlength('HINDENBURG'); x0 = 540 - w_ / 2; u = eio((t - 2.2) / 0.35)
        La = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(La).line((x0, 1395, x0 + w_ * u, 1395), fill=RED + (250,), width=9); img.alpha_composite(La)
    return img.convert('RGB')
fr = subprocess.run(['ffmpeg', '-v', 'error', '-i', FIN, '-t', f'{L_:.3f}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
fr = np.frombuffer(fr, np.uint8).reshape(-1, H, W, 3); n1 = int(round(h * FPS)); n = int(round(L_ * FPS))
if len(sys.argv) > 1 and os.environ.get('PREVIEW'):
    P = Image.new('RGB', (4 * 270, 480))
    for k, tt in enumerate((0.5, 1.6, 2.6, 4.8)): P.paste(card(Image.fromarray(fr[n1 + int(tt * FPS)]), tt).resize((270, 480)), (k * 270, 0))
    P.save(WK + '/story.jpg'); print('h', h); sys.exit()
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-b:v', '10M', '-preset', 'medium', WK + '/story_v.mp4'], stdin=subprocess.PIPE)
for k in range(n): p.stdin.write(fr[k].tobytes() if k < n1 else np.asarray(card(Image.fromarray(fr[k]), (k - n1) / FPS)).tobytes())
p.stdin.close(); p.wait()
# audio: the finished short's sound up to the cut, then the same music (same position) continuing alone and fading out
SR = 48000
a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', FIN, '-t', f'{L_:.3f}', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
ma = np.fromfile(MUSA, np.float32).reshape(-1, 2); mb = np.fromfile(MUSB, np.float32).reshape(-1, 2); off = 114.2 - T0
N = len(a); hs = int(h * SR); m = (ma[int(off * SR):int(off * SR) + N] + mb[int(off * SR):int(off * SR) + N])[:N]
ref = np.sqrt((a[:hs] ** 2).mean()); m *= ref / np.sqrt((m[:hs] ** 2).mean()) * 10 ** (-6 / 20)
xf = int(0.06 * SR); a[hs - xf:hs] *= np.linspace(1, 0, xf)[:, None]; a[hs:] = 0
mm = m.copy(); mm[:hs] = 0; mm[hs:hs + xf] *= np.linspace(0, 1, xf)[:, None]; fo = int(3.0 * SR); mm[-fo:] *= np.linspace(1, 0, fo)[:, None]
(a + mm).astype(np.float32).tofile(WK + '/story_a.raw')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', WK + '/story_v.mp4', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', WK + '/story_a.raw',
                '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', OUT], check=True)
print(OUT, round(L_, 2), 's, cut at', h)
