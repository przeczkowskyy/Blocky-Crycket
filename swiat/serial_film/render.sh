#!/bin/sh
# cały odcinek (numer w ODC, domyślnie 1) ujęcie po ujęciu: render.sh <katalog> [ujęcia…]; brakujące klatki dorabia, gotowych nie rusza
K="$1"; shift
for u in ${@:-1 2 3 4 5 6 7 8 9 10 11 12 13 17 14 15 16}; do
  python -B "$(dirname "$0")/blender.py" odcinek${ODC:-1}.py $u "$K" --rozm ${ROZM:-810x1440} --probki ${PROBKI:-48} --gest ${GEST:-1.0} 2>&1 | grep -E "ujęcie|rror|Trace"
done
