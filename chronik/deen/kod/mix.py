import subprocess,sys,json
vo,segs,out=sys.argv[1],json.loads(sys.argv[2]),sys.argv[3]
fc=[];labs=[]
for i,(a,b,at) in enumerate(segs):
    fc.append(f"[1:a]atrim={a-0.06}:{b+0.12},asetpts=PTS-STARTPTS,afade=in:d=0.03,afade=out:st={b-a+0.06}:d=0.06,adelay={int(at*1000)}|{int(at*1000)}[s{i}]");labs.append(f"[s{i}]")
fc.append("".join(labs)+f"amix=inputs={len(segs)}:normalize=0,loudnorm=I=-15:TP=-2,aresample=48000,aformat=channel_layouts=stereo,apad,asplit[vo][sc]")
fc.append("[0:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-19:TP=-3[bed0]")
fc.append("[bed0][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[bed]")
fc.append("[bed][vo]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]")
subprocess.run(['ffmpeg','-v','error','-y','-i','clean.mp4','-i',vo,'-filter_complex',';'.join(fc),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',out],check=True)
