#!/bin/bash
# lauf.sh KLASÖR KARE0 KARE1 [ÇEKİRDEK]: aralığı 400 karelik parçalar halinde üretir (hazır parçaları atlar)
cd "$(dirname "$0")"; export O=$1; seq $2 400 $(($3-1)) | while read a; do b=$((a+400)); [ $b -gt $3 ] && b=$3; echo $a $b; done | xargs -P ${4:-4} -L1 bash -c 'f=$O/p$(printf %05d $0); [ -f $f.ok ] || { OMP_NUM_THREADS=1 python3 ${KOD:-kurgu.py} teil 0 1 $f.mp4 $0 $1 && touch $f.ok; }'; echo FERTIG
