import sys,subprocess,json,numpy as np
from faster_whisper import WhisperModel
l,f=sys.argv[1:3]; A=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,'f4')
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2); s,_=m.transcribe(A,language=l,beam_size=1,condition_on_previous_text=False)
print('\n'.join(f'{q.start:.1f} {q.text.strip()}' for q in s))
