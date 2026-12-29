#!/bin/bash
# ganze Fassung klein (270x480) zur Kontrolle: klein.sh [F0 F1]
export DISPLAY=:77 SKAL=.25 LP_NUM_THREADS=1 CRF=20; cd /home/user/Brnkry/chronik/portraets/kod/kino; D=/dev/shm/kl; mkdir -p $D
s(){ a=$1; b=$((a+107)); [ $b -gt 3210 ] && b=3210; python3 ablauf.py $a $b /dev/shm/kl/$(printf %05d $a).mp4 > /dev/null 2>/dev/shm/kl/$a.err || tail -2 /dev/shm/kl/$a.err; }; export -f s
seq ${1:-0} 107 $((${2:-3210}-1)) | xargs -P4 -I{} bash -c 's {}'; ls $D/0*.mp4 | sed "s/^/file '/;s/$/'/" > $D/l.txt; ffmpeg -y -v error -f concat -safe 0 -i $D/l.txt -c copy $D/klein.mp4; date +%H:%M:%S
