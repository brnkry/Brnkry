# Colorize a black and white video with DDColor (open source), frame by frame,
# with temporal smoothing of the color channels to reduce flicker.
# usage: colorize_video.py DDCOLOR_DIR IN.mp4 OUT.mp4 START DUR Y0 Y1 [MODEL]
import sys, subprocess, numpy as np, cv2, torch, time
D, SRC, OUT, T0, DUR, Y0, Y1 = sys.argv[1:8]; T0, DUR, Y0, Y1 = float(T0), float(DUR), int(Y0), int(Y1)
MODEL = sys.argv[8] if len(sys.argv) > 8 else 'ddcolor_modelscope'
sys.path.insert(0, D)
from ddcolor import DDColor, ColorizationPipeline
from huggingface_hub import PyTorchModelHubMixin
class DDColorHF(DDColor, PyTorchModelHubMixin):
    def __init__(self, config=None, **kw):
        if isinstance(config, dict): kw = {**config, **kw}
        super().__init__(**kw)
torch.set_num_threads(4)
model = DDColorHF.from_pretrained(f'piddnad/{MODEL}').eval()
pipe = ColorizationPipeline(model, input_size=512, device=torch.device('cpu'))
cap = cv2.VideoCapture(SRC); fps = cap.get(5); W = int(cap.get(3)); H = int(cap.get(4))
cap.set(cv2.CAP_PROP_POS_FRAMES, int(T0 * fps)); N = int(DUR * fps)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
ema = None; prevL = None; t = time.time()
for i in range(N):
    ok, f = cap.read()
    if not ok: break
    band = f[Y0:Y1]
    gray = cv2.cvtColor(cv2.cvtColor(band, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    col = pipe.process(gray)
    lab_in = cv2.cvtColor(gray, cv2.COLOR_BGR2LAB).astype(np.float32)
    ab = cv2.cvtColor(col, cv2.COLOR_BGR2LAB).astype(np.float32)[..., 1:]
    small = cv2.resize(lab_in[..., 0], (160, 120))
    cut = prevL is not None and np.abs(small - prevL).mean() > 18      # scene change: restart smoothing
    ema = ab if ema is None or cut else 0.6 * ema + 0.4 * ab
    prevL = small
    # black oil smoke must stay neutral (the model paints it like trees): little color in dark areas,
    # and an overall muted 1940s film look
    L = lab_in[..., 0]
    k = (0.12 + 0.6 * np.clip((L - 70) / 70, 0, 1))[..., None]
    abm = 128 + (ema - 128) * k
    lab = np.dstack([L, abm]).clip(0, 255).astype(np.uint8)
    f = f.copy(); f[Y0:Y1] = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
    enc.stdin.write(f.tobytes())
    if i % 30 == 0: print(f'{i}/{N} frames, {time.time() - t:.0f}s, cut={cut}', flush=True)
enc.stdin.close(); enc.wait(); print('done', time.time() - t)
