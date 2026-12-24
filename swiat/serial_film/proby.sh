#!/bin/sh
# próbne klatki ujęć: proby.sh <katalog> "<ujęcie>:<klatki>" …   (małe, szkicowe)
K="$1"; shift
for q in "$@"; do python -B "$(dirname "$0")/blender.py" odcinek${ODC:-1}.py "${q%%:*}" "$K" --klatki "${q##*:}" --rozm ${ROZM:-405x720} --probki ${PROBKI:-16} --gest ${GEST:-0.5} 2>&1 | grep -vE "HIPEW|hash|Blender quit" | tail -${WIERSZE:-6}; done
