#!/bin/bash
# Clona voces argentinas (OpenSLR 61, CC BY-SA 4.0) con VoxCPM2. Uso: voz_ar.sh "08784 07049" semilla "texto" etiqueta
# Referencias en pruebas/voces-ar/ref/N.wav y su texto en N.txt. No repite lo hecho. Salida: pruebas/voces-ar/N_etiqueta_semilla.wav
cd "$(dirname "$0")/.."; D=pruebas/voces-ar
for r in $1; do o="$D/${r}_$4_$2.wav"; [ -s "$o" ] && continue
herramientas/audiocpp-0.9.9/audiocpp_cli.exe --task tts --family voxcpm2 --model modelos/voxcpm2/voxcpm2-q8_0.gguf --backend vulkan --voice-ref $D/ref/$r.wav --reference-text "$(cat $D/ref/$r.txt)" --request-option ultimate_clone=true --text "$3" --seed $2 --out "$o" >$D/log.txt 2>&1 </dev/null || { echo "FALLA $o"; tail -3 $D/log.txt; }
done
