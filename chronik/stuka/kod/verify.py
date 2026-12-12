"""Check the finished voice tracks: transcribe each, compare with the script (word coverage), and list the
voice-free gaps longer than 1 s so breaks and the ending can be checked. Run in the work dir."""
import json, os, re, subprocess, sys, difflib, unicodedata
import numpy as np
from faster_whisper import WhisperModel
m = WhisperModel('medium', device='cpu', compute_type='int8', cpu_threads=os.cpu_count())
norm = lambda s: re.sub(r'[^a-z0-9äöüßáéíóúñãõçâêô ]', '', unicodedata.normalize('NFC', s.lower()))
for l in sys.argv[1:]:
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'Stuka_audio_{l}.m4a', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
    segs, _ = m.transcribe(np.frombuffer(raw, np.float32), language=l, word_timestamps=True, vad_filter=False)
    W = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
    ref = norm(' '.join(w[0] for w in json.load(open(f'words_{l}.json')))).split(); got = norm(' '.join(w[0] for w in W)).split()
    sm = difflib.SequenceMatcher(None, ref, got)
    miss = [' '.join(ref[a:b]) for t, a, b, c, d in sm.get_opcodes() if t in ('delete', 'replace')]
    gaps = [(round(W[i][2], 2), round(W[i+1][1], 2)) for i in range(len(W) - 1) if W[i+1][1] - W[i][2] > 1.0]
    print(l, f'match {sm.ratio():.3f}', 'last word', W[-1], '\n  differs:', miss[:8], '\n  gaps:', gaps, flush=True)
