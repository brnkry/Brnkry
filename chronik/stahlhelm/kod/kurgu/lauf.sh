#!/bin/bash
# bütün filmi 4 çekirdekte üretir: lauf.sh AUSGABEKLASÖRÜ
cd "$(dirname "$0")"; O=$1; for k in 0 1 2 3; do OMP_NUM_THREADS=1 python3 kurgu.py teil $k 4 $O/t$k.mp4 & done; wait
for k in 0 1 2 3; do echo "file $O/t$k.mp4"; done > $O/l.txt; ffmpeg -y -loglevel error -f concat -safe 0 -i $O/l.txt -c copy $O/bild.mp4 && echo FERTIG
