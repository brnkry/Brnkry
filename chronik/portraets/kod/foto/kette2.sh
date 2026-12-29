#!/bin/bash
# Wie kette.sh, aber 1 Thread je Prozess (mehrere Läufe nebeneinander) und Farbe nur einmal gleichzeitig (Speicher): kette2.sh liste
cd /dev/shm/f; export OMP_NUM_THREADS=1
while read -r n f m r; do
  [ -z "$n" ] && continue
  mkdir /dev/shm/f/s_$n 2>/dev/null || continue
  [ -s gross/$n.png ] || python3 -W ignore gross2.py $n $f $m $r $n 1 >> gross.log 2>&1
  [ -s ab/$n.npy ] || flock /dev/shm/f/ab.lock python3 ab.py $n >> ab.log 2>&1
  echo $n >> schlange.txt
done < $1
echo "kette fertig $(date +%H:%M:%S)" >> gross.log
