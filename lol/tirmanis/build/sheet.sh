#!/bin/bash
# sheet.sh OUT.jpg t1,t2,... : render stills on 4 processes and tile them
S=/tmp/claude-0/s/320202327351/scratchpad/st; IFS=, read -ra T <<< "$2"; rm -f $S/*.jpg
for w in 0 1 2 3; do L=""; for i in "${!T[@]}"; do [ $((i%4)) = $w ] && L="$L,${T[$i]}"; done; [ -n "$L" ] && node render.js $S "${L:1}" 2>&1 | grep -v "GPU stall" & done; wait
A=(); for t in "${T[@]}"; do A+=(-i $S/$t.jpg); done; n=${#T[@]}; c=${3:-3}; F=""; for i in "${!T[@]}"; do F+="[$i]crop=1920:830:0:125,scale=${4:-660}:-2,drawtext=text='${T[$i]}':fontsize=20:fontcolor=yellow:x=6:y=6[a$i];"; done; for i in "${!T[@]}"; do F+="[a$i]"; done
if [ $n = 1 ]; then ffmpeg -v error -y "${A[@]}" -vf "crop=1920:830:0:125" $1; else ffmpeg -v error -y "${A[@]}" -filter_complex "${F}xstack=inputs=$n:grid=${c}x$((n/c)):fill=black" -frames:v 1 -update 1 $1; fi
