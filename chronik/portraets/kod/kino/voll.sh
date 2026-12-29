#!/bin/bash
# Endfassung in Stücken zu 52 Bildern, Sperre je Stück: voll.sh sprache F0 F1 [Prozesse]; mehrere Läufe dürfen sich überlappen
export DISPLAY=${DISPLAY:-:77} SKAL=1 LP_NUM_THREADS=1 CRF=15 SPR=$1; P=${4:-4}; export D=/dev/shm/kw/$1 ENDE=3210; mkdir -p $D; cd "$(dirname "$0")"
stueck(){ a=$1; b=$((a+52)); [ $b -gt $ENDE ] && b=$ENDE; z=$D/$(printf %05d $a).mp4; [ -s $z ] && return 0; mkdir $D/l_$a 2>/dev/null || return 0
  if nice -n 8 python3 ablauf.py $a $b $D/tmp_$a.mp4 >/dev/null 2>$D/$a.err; then mv $D/tmp_$a.mp4 $z; rm -f $D/$a.err; else tail -2 $D/$a.err >> $D/fehler.txt; fi; rmdir $D/l_$a; }
export -f stueck
seq $2 52 $(($3-1)) | xargs -P$P -I{} bash -c 'stueck {}'
echo fertig $1 $2 $3 $(date +%H:%M:%S) >> $D/stand.txt
