"""kelime zamanları: python3 wl.py DIL PARCA PARCA_SAYISI MODEL (KG/dub/DIL.wav, 16 kHz mono) -> KG/dub/DIL_p.json"""
import sys, json, os, numpy as np
from faster_whisper import WhisperModel
l, i, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); K = os.environ['KG'] + '/dub/'; A = np.frombuffer(open(K + l + '.raw', 'rb').read(), '<i2').astype('f4') / 32768; L = len(A) / 16000 / n
a = max(0, i * L - 2); b = min(len(A) / 16000, (i + 1) * L + 2); m = WhisperModel(sys.argv[4], device='cpu', compute_type='int8', cpu_threads=1)
s, _ = m.transcribe(A[int(a * 16000):int(b * 16000)], language=l, word_timestamps=True, beam_size=1, condition_on_previous_text=False)
json.dump([[w.word.strip(), round(w.start + a, 2), round(w.end + a, 2)] for q in s for w in q.words if i * L <= w.start + a < (i + 1) * L], open(f'{K}{l}_{i}.json', 'w'), ensure_ascii=False)
