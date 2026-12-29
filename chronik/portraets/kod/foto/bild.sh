#!/bin/bash
# bild.sh aus.jpg breite t1 t2 ... : Bilder aus den fertigen Stücken nebeneinander
o=$1; w=$2; shift 2; rm -f /dev/shm/an/x_*.png; k=0
for t in "$@"; do f=$(python3 -c "print(int(round($t*30)))"); a=$((f/52*52)); n=$((f-a)); ffmpeg -v error -y -i /dev/shm/kw/$(printf %05d $a).mp4 -vf "select=eq(n\,$n),scale=$w:-2:flags=lanczos" -frames:v 1 /dev/shm/an/x_$k.png & k=$((k+1)); done; wait
python3 -I -c "
import cv2,numpy as np,sys
T='$*'.split(); a=[cv2.imread(f'/dev/shm/an/x_{k}.png') for k in range($k)]
for i,t in zip(a,T): cv2.putText(i,t,(10,i.shape[0]-12),0,.7,(0,255,255),2)
cv2.imwrite('$o',np.hstack(a),[1,90])"
