#!/bin/bash
# Warteschlange: eine Zeile = ein Foto; oberste zuerst
cd /dev/shm/f
while true; do
  n=$(head -1 schlange.txt 2>/dev/null)
  if [ -z "$n" ]; then sleep 3; [ -f ende ] && exit 0; continue; fi
  sed -i 1d schlange.txt
  NT=${NT:-2} python3 bau.py $n >> bau.log 2>&1
done
