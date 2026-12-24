#!/bin/bash
# bogen.sh ORDNER : alle Standbilder 1..7 rendern und als Bogen legen (DATA= Datenordner)
cd "$(dirname "$0")"; (node render.js $1 1,2,3,4 2>&1 & node render.js $1 5,6,7 2>&1 & wait) | grep -v "GPU stall" | cut -c1-900
F="";I="";A=();for i in 1 2 3 4 5 6 7; do A+=(-i $1/$i.jpg);F+="[$((i-1))]crop=1920:804:0:138,scale=960:-2[v$i];";I+="[v$i]";done
ffmpeg -v error -y "${A[@]}" -f lavfi -i color=black:s=960x402 -frames:v 1 -filter_complex "$F${I}[7]xstack=inputs=8:grid=2x4" $1/s.jpg
