#!/bin/bash
# DATA=... ./bogen.sh ORDNER t1,t2,... [Spalten] : Standbilder auf 3 Prozessen rendern und als Bogen legen
cd "$(dirname "$0")"; mkdir -p $1; rm -f $1/*.jpg; IFS=, read -ra T <<< "$2"
for w in 0 1 2; do L="";for i in "${!T[@]}";do [ $((i%3)) = $w ]&&L="$L,${T[$i]}";done;[ -n "$L" ]&&node render.js $1 "${L:1}" 2>&1 | grep -v "GPU stall" | cut -c1-900 & done; wait
A=();F="";I="";n=${#T[@]};c=${3:-3};for i in "${!T[@]}";do A+=(-i $1/${T[$i]}.jpg);F+="[$i]crop=1920:804:0:138,scale=640:-2,drawtext=text='${T[$i]}':fontsize=18:fontcolor=white:x=6:y=6[v$i];";I+="[v$i]";done
ffmpeg -v error -y "${A[@]}" -filter_complex "$F${I}xstack=inputs=$n:grid=${c}x$((n/c)):fill=black" -frames:v 1 $1/s.jpg
