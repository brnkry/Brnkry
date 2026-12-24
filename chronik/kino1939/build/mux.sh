#!/bin/bash
# ./mux.sh ORDNER : ORDNER/fr/%04d.jpg + mix.wav -> September_1939_Kino.mp4 (-14 LUFS, Spitzen unter -1 dBTP)
cd "$1"; ffmpeg -v error -y -framerate 24 -i fr/%04d.jpg -i mix.wav -af "volume=-1.2dB,aresample=192000,alimiter=limit=0.79:level=false:attack=3:release=80,aresample=48000" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset medium -crf 18 -maxrate 30M -bufsize 45M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 320k -t 30 -movflags +faststart September_1939_Kino.mp4
