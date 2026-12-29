#!/bin/bash
# streifen.sh name mitte_echt [abstand] [anzahl]: kleine Vorschau um einen Übergang (echte Zeit)
export DISPLAY=:77 SKAL=.25 LP_NUM_THREADS=1; cd /home/user/Brnkry/chronik/portraets/kod/kino
a=${3:-2}; n=${4:-18}; L=$(python3 -c "m=round($2*30); print(','.join(f'{(m+($a)*(k-$n//2))/30:.4f}' for k in range($n)))"); python3 probe.py ablauf.echt $L /dev/shm/an/n/$1.jpg $n > /dev/shm/an/n/$1.log 2>&1 || tail -2 /dev/shm/an/n/$1.log
