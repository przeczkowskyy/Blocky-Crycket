#!/bin/sh
# sklejenie filmu z kawałków złożonych osobno (montazN.py --od … --do …): sklej.sh <wyjscie.mp4> <sciezka.wav> <crf> <kawalek1.mp4> [kawalek2.mp4 …]
# Kawałki po kolei, klatka w klatkę (liczy się tylko obraz); dźwięk zawsze z jednej, całej ścieżki. Dzięki temu gotowe ujęcia montują się już w trakcie renderu reszty.
W="$1"; D="$2"; C="$3"; shift 3
n=0; f=""; suma=0
for k in "$@"; do
  suma=$((suma + $(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 "$k" | tr -dc 0-9)))
  f="$f[$n:v:0]"; n=$((n + 1)); set -- "$@" -i "$k"; shift
done
ffmpeg -v error -y "$@" -i "$D" -filter_complex "${f}concat=n=$n:v=1:a=0[v]" -map "[v]" -map "$n:a:0" -r 24 -c:v libx264 -preset "${PRESET:-medium}" -crf "$C" -pix_fmt yuv420p \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -shortest -movflags +faststart "$W" || exit 1
echo "klatek w kawałkach: $suma"
ffprobe -v error -show_entries format=duration,size,bit_rate -show_entries stream=codec_name,width,height,nb_frames -of default=nw=1 "$W"
