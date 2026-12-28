# Kontrollblätter aller Szenen: kontrolle.sh CF
python3 - "$1" <<"P" > $1/kt
import subprocess,sys
B=[float(l.split()[0]) for l in subprocess.run(['python3','film.py',sys.argv[1],'-','plan'],capture_output=True,text=True).stdout.splitlines()[1:]]+[126.6]
for j in range(21): a,b=B[j],B[j+1]; print(','.join(f'{x:.2f}' for x in ((a+.35,(a+b)/2,b-.7,b+.02) if j<20 else (a+.35,a+2,(a+b)/2,b-.1))))
P
for k in 0 1 2 3; do (n=0; while read z; do [ $((n/6)) = $k ] && echo $z; n=$((n+1)); done < $1/kt | paste -sd, | xargs -I{} python3 film.py $1 $1/k$k.jpg blatt {}) & done; wait
