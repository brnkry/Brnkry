#!/bin/bash
# zweite Warteschlange: nimmt nur, wenn genug Speicher frei ist
cd /dev/shm/f
while true; do
  [ -f ende ] && exit 0
  frei=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)
  if [ "$frei" -lt 5600 ]; then sleep 4; continue; fi
  n=$(sed -n 2p schlange.txt 2>/dev/null)
  if [ -z "$n" ]; then sleep 4; continue; fi
  sed -i 2d schlange.txt
  NT=2 python3 bau.py $n >> bau2.log 2>&1
done
