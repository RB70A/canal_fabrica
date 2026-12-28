#!/bin/bash
# Narra un texto con una voz guardada en voz/argentinas (clon con VoxCPM2). Una frase o bloque por línea; la primera es la 0.
# Uso: voz_lote_ar.sh referencia texto.txt carpeta semilla [solo: "8 12"]. referencia: 08784 o 00610. No repite lo hecho. Salida: carpeta/fN_semilla.wav
# El tono final de cada voz (voz.json) se baja después de elegir las tomas, con voz_grave.py.
cd "$(dirname "$0")/.."; n=-1; R=voz/argentinas/$1; mkdir -p "$3"
while IFS= read -r l || [ -n "$l" ]; do l=${l%$'\r'}; n=$((n+1)); [ -n "$5" ] && [[ " $5 " != *" $n "* ]] && continue
o="$3/f${n}_$4.wav"; [ -s "$o" ] && continue
herramientas/audiocpp-0.9.9/audiocpp_cli.exe --task tts --family voxcpm2 --model modelos/voxcpm2/voxcpm2-q8_0.gguf --backend vulkan --voice-ref $R.wav --reference-text "$(cat $R.txt)" --request-option ultimate_clone=true --text "$l" --seed $4 --out "$o" >"$3/log.txt" 2>&1 </dev/null || { echo "FALLA $n"; tail -3 "$3/log.txt"; }
done < "$2"; echo listo
