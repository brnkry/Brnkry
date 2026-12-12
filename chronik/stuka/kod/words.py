"""Word timings for each voice (faster-whisper medium, int8) -> words_<lang>.json. Run in the work dir: words.py en es pt"""
import json, os, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
m = WhisperModel('medium', device='cpu', compute_type='int8', cpu_threads=os.cpu_count())
for l in sys.argv[1:]:
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'v_{l}.mp3', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
    segs, _ = m.transcribe(np.frombuffer(raw, np.float32), language=l, word_timestamps=True)
    W = [[w.word.strip(), round(w.start, 2), round(w.end, 2)] for s in segs for w in s.words]
    json.dump(W, open(f'words_{l}.json', 'w'), ensure_ascii=False); print(l, len(W), flush=True)
