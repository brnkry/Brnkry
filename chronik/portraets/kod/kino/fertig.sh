#!/bin/bash
# Endfassung einer Sprache: fertig.sh de|en|es|pt ton.wav ziel.mp4
# Nur die Bilder 1560 bis 1767 (22 und 13 mit Wörtern) unterscheiden sich je Sprache. Drei Abschnitte werden einzeln kodiert (A und C nur einmal) und ohne Neukodierung verbunden; der Ton hat schon -14 LUFS.
W=/dev/shm/kw; l=$1; B0=1560; B1=1768; N=3210; O="-c:v libx264 -preset medium -crf 19.5 -maxrate 13M -bufsize 26M -bf 2 -g 60 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -video_track_timescale 30000"
teil(){ # sprache F0 F1 ziel
  [ -s $4 ] && return 0; L=$4.txt; : > $L; for a in $(seq $2 52 $(($3-1))); do f=$W/$1/$(printf %05d $a).mp4; [ -s $f ] || { echo fehlt $f; return 1; }; echo "file '$f'" >> $L; done
  ffmpeg -y -v error -f concat -safe 0 -r 30 -i $L -an $O $4.x.mp4 && mv $4.x.mp4 $4; }
teil de 0 $B0 $W/e_A.mp4 & p=$!; teil de $B1 $N $W/e_C.mp4 & q=$!; teil $l $B0 $B1 $W/e_B_$l.mp4 || exit 1; wait $p || exit 1; wait $q || exit 1
printf "file '%s'\nfile '%s'\nfile '%s'\n" $W/e_A.mp4 $W/e_B_$l.mp4 $W/e_C.mp4 > $W/e_$l.txt
ffmpeg -y -v error -f concat -safe 0 -i $W/e_$l.txt -i $2 -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart $3
ls -la $3 | awk '{print $5}'; ffprobe -v error -show_entries stream=codec_type,nb_frames,duration -of csv=p=0 $3
