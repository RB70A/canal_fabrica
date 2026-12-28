#!/bin/bash
# Voz B grave (fichas/voces/voz-b-grave.md), una línea por bloque, tal cual sale. Uso: voz_b_lote.sh texto.txt carpeta semilla [solo: "8 12"]. No repite lo hecho. El primer bloque es el 0.
T="$(cygpath -am "$1")"; O="$(cygpath -am "$2")"; cd "$(dirname "$0")/.."; R="$(cygpath -am voz/voz_B_grave_referencia.wav)"; n=-1
while IFS= read -r l || [ -n "$l" ]; do l=${l%$'\r'}; n=$((n+1)); [ -n "$4" ] && [[ " $4 " != *" $n "* ]] && continue
o="$O/f${n}_$3.wav"; [ -s "$o" ] && continue
herramientas/audiocpp-0.9.9/audiocpp_cli.exe --config-file taller/voz-prueba.yaml --backend vulkan --voice-ref "$R" --text "$l" --seed $3 --max-tokens 450 --out "$o" >"$O/log.txt" 2>&1 </dev/null || { echo "FALLA $n"; tail -3 "$O/log.txt"; }
done < "$T"; echo listo
