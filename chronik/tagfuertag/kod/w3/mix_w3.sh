#!/bin/bash
# Miks Woche 3 (wie Woche 2): Stimme -16 LUFS, Musik -30 LUFS (+ 2.5 kHz -3 dB), Effekte unverändert, Summe -14 LUFS.
# Zweistufiges lineares loudnorm. ./mix_w3.sh STEMDIR OUT.wav
set -e
D=$1; O=$2
meas() { ffmpeg -hide_banner -nostats $1 -af "${2}loudnorm=I=$3:TP=-2:LRA=20:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p'; }
norm() {  # in-args filter-prefix target out
  J=$(meas "$1" "$2" $3)
  g() { echo "$J" | python3 -c "import sys,json;print(json.load(sys.stdin)['$1'])"; }
  ffmpeg -v error -y $1 -af "${2}loudnorm=I=$3:TP=-2:LRA=20:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true" -ar 48000 $4
}
norm "-f f32le -ar 48000 -ac 1 -i $D/voice.raw" "" -16 $D/v.wav
norm "-f f32le -ar 48000 -ac 2 -i $D/music.raw" "equalizer=f=2500:t=q:w=1.2:g=-3," -30 $D/m.wav
ffmpeg -v error -y -f f32le -ar 48000 -ac 1 -i $D/fx.raw $D/fx.wav
ffmpeg -v error -y -i $D/v.wav -i $D/m.wav -i $D/fx.wav -filter_complex \
 "[0]aformat=channel_layouts=stereo[a];[2]aformat=channel_layouts=stereo[c];[a][1][c]amix=inputs=3:normalize=0:duration=longest" -c:a pcm_f32le $D/sum.wav
norm "-i $D/sum.wav" "" -14 $O
ffmpeg -hide_banner -nostats -i $O -af ebur128=peak=true -f null - 2>&1 | grep -A12 Summary | grep -E "I:|Peak"
