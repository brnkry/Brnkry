#!/bin/bash
# Vergrößern + Farbe je Foto, danach in die Bau-Schlange; kette.sh liste
cd /dev/shm/f
while read -r n f m r; do
  [ -z "$n" ] && continue
  mkdir /dev/shm/f/s_$n 2>/dev/null || continue
  [ -s gross/$n.png ] || python3 -W ignore gross2.py $n $f $m $r $n 2 >> gross.log 2>&1
  [ -s ab/$n.npy ] || python3 ab.py $n >> ab.log 2>&1
  echo $n >> schlange.txt
done < $1
echo "kette fertig $(date +%H:%M:%S)" >> gross.log
