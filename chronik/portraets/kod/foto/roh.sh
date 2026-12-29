#!/bin/bash
# Rohfassung klein: roh.sh F0 F1 aus.mp4 [Prozesse] [Skala]
export DISPLAY=:77 SKAL=${5:-.3} LP_NUM_THREADS=1 CRF=20; P=${4:-2}; D=/dev/shm/kv/r_$1; mkdir -p $D; cd /home/user/Brnkry/chronik/portraets/kod/kino
seq $1 60 $(($2-1)) | xargs -P$P -I{} bash -c 'a={}; b=$((a+60)); [ $b -gt '$2' ] && b='$2'; python3 ablauf.py $a $b '$D'/$(printf %05d $a).mp4 >/dev/null 2>'$D'/$a.err || tail -2 '$D'/$a.err'
for a in $(seq $1 60 $(($2-1))); do printf "file '%s/%05d.mp4'\n" $D $a; done > $D/l.txt; ffmpeg -y -v error -f concat -safe 0 -i $D/l.txt -c copy $3
