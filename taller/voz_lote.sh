#!/bin/bash
# Voz de un texto, una frase por línea. Uso: voz_lote.sh texto.txt carpeta primer_numero semilla [solo: "8 12"]
# No repite lo que ya está hecho.
cd "$(dirname "$0")/.."; n=$(($3-1))
while IFS= read -r l || [ -n "$l" ]; do l=${l%$'\r'}; n=$((n+1)); [ -n "$5" ] && [[ " $5 " != *" $n "* ]] && continue
o="$2/f${n}_$4.wav"; [ -s "$o" ] && continue
herramientas/audiocpp-0.9.9/audiocpp_cli.exe --config-file taller/voz-prueba.yaml --backend vulkan --text "$l" --seed $4 --max-tokens 450 --out "$o" >"$2/log.txt" 2>&1 </dev/null || { echo "FALLA $n"; tail -3 "$2/log.txt"; }
done < "$1"; echo listo
