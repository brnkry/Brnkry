# Rendert den Film in 16 Stücken, 4 gleichzeitig: render.sh CF
CF=$1; N=$(python3 film.py $CF - plan | head -1 | cut -d' ' -f1); K=16; L=$(( (N+K-1)/K ))
seq 0 $((K-1)) | xargs -P4 -I{} sh -c 'k={}; python3 film.py '$CF' '$CF'/r/t$k.mp4 $((k*'$L')) $((k*'$L'+'$L')) && mv '$CF'/r/t$k.mp4 '$CF'/r/f$(printf %02d $k).mp4 && echo $k $(date +%T) >> '$CF'/r/log'
echo fertig >> $CF/r/log
