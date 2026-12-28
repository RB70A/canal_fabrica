#!/bin/bash
# Voz 5 (VoxCPM2, clonada de voz/voz_5_referencia.wav). Una frase o bloque por línea; la primera línea es la 0.
# Uso: voz5_lote.sh texto.txt carpeta semilla [solo: "8 12"]. No repite lo que ya está hecho. Salida: carpeta/fN_semilla.wav
cd "$(dirname "$0")/.."; n=-1
REF="¿Te acordás de Beyblade? ¿Te acordás cuando lo veías en Cartoon Network? Así llegamos a agosto de 2011."
while IFS= read -r l || [ -n "$l" ]; do l=${l%$'\r'}; n=$((n+1)); [ -n "$4" ] && [[ " $4 " != *" $n "* ]] && continue
o="$2/f${n}_$3.wav"; [ -s "$o" ] && continue
herramientas/audiocpp-0.9.9/audiocpp_cli.exe --task tts --family voxcpm2 --model modelos/voxcpm2/voxcpm2-q8_0.gguf --backend vulkan --voice-ref voz/voz_5_referencia.wav --reference-text "$REF" --request-option ultimate_clone=true --text "$l" --seed $3 --out "$o" >"$2/log.txt" 2>&1 </dev/null || { echo "FALLA $n"; tail -3 "$2/log.txt"; }
done < "$1"; echo listo
