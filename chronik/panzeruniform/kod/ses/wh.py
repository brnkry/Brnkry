import sys,json
from faster_whisper import WhisperModel
i=int(sys.argv[1]);m=WhisperModel(sys.argv[2],device='cpu',compute_type='int8',cpu_threads=1)
s,_=m.transcribe(__import__('numpy').frombuffer(open(f'v{i}.wav','rb').read()[78:],'<i2').astype('f4')/32768,language='de',vad_filter=False,word_timestamps=True,beam_size=1,condition_on_previous_text=False)
json.dump([[w.word.strip(),round(w.start+i*90,2),round(w.end+i*90,2)] for q in s for w in q.words],open(f'w{i}.json','w'),ensure_ascii=False)
