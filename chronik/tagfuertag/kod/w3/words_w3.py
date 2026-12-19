import json,sys,glob,os,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("small",device="cpu",compute_type="int8",cpu_threads=4)
for f in sorted([f for f in glob.glob("assets/audio_w3/w3_*.mp3") if "vorhoer" not in f and (len(sys.argv)<2 or sys.argv[1] in f)]):
    a=np.frombuffer(subprocess.run(["ffmpeg","-v","0","-i",f,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
    segs,_=m.transcribe(a,language="de",word_timestamps=True)
    W=[[round(w.start,2),round(w.end,2),w.word.strip()] for s in segs for w in s.words]
    out="kod/w3/"+os.path.basename(f)[:-4]+".words.json"
    json.dump(W,open(out,"w"),ensure_ascii=False)
    print(out,len(W)," ".join(x[2] for x in W)[:3000],flush=True)
