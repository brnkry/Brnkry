#!/bin/bash
# Zwischenstände laufend auf die Platte sichern
Z=/tmp/claude-0/s/732440802147/scratchpad/cf/foto_stand; mkdir -p $Z/gross $Z/ab $Z/cache $Z/kino $Z/kw
while true; do
  for d in gross ab cache kino; do q=/dev/shm/f/$d; [ $d = kino ] && q=/dev/shm/kino
    for f in $q/*; do [ -f "$f" ] || continue; [ $(( $(date +%s) - $(stat -c %Y "$f") )) -lt 6 ] && continue; [ "$f" -nt "$Z/$d/$(basename $f)" ] || continue; [ $(df -m / | tail -1 | awk '{print $4}') -lt 400 ] && continue; cp -p "$f" "$Z/$d/"; done; done
  for f in /dev/shm/kw/[0-9][0-9][0-9][0-9][0-9].mp4; do [ -f "$f" ] || continue; [ "$f" -nt "$Z/kw/$(basename $f)" ] || continue; [ $(df -m / | tail -1 | awk '{print $4}') -lt 200 ] && continue; cp -p "$f" "$Z/kw/"; done
  [ -f /dev/shm/f/sicher_ende ] && exit 0; sleep 10
done
