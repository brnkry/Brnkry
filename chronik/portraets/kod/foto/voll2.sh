#!/bin/bash
# Endfassung mit Sperre je Stück: voll2.sh F0 F1 [Prozesse]; mehrere Läufe dürfen sich überlappen
export DISPLAY=:77 SKAL=1 LP_NUM_THREADS=1 CRF=15; P=${3:-2}; export D=/dev/shm/kw E=$2; mkdir -p $D; cd /home/user/Brnkry/chronik/portraets/kod/kino
stueck(){ a=$1; b=$((a+52)); [ $b -gt 3804 ] && b=3804; z=$D/$(printf %05d $a).mp4; [ -s $z ] && return 0; mkdir $D/l_$a 2>/dev/null || return 0
  if nice -n 8 python3 ablauf.py $a $b $D/tmp_$a.mp4 >/dev/null 2>$D/$a.err; then mv $D/tmp_$a.mp4 $z; else tail -2 $D/$a.err >> $D/fehler.txt; fi; rmdir $D/l_$a; }
export -f stueck
seq $1 52 $(($2-1)) | xargs -P$P -I{} bash -c 'stueck {}'
echo fertig $1 $2 $(date +%H:%M:%S) >> $D/stand.txt
