#!/bin/bash
# Clona una muestra de voz_casting.sh con los dos motores y un texto nuevo. Uso: voz_clonar.sh "qwen_b_33 qwen_a_31" [semilla]
# No repite lo que ya está hecho. Salida: pruebas/voces-nuevas/clones/muestra_motor_semilla.wav
cd "$(dirname "$0")/.."; T=pruebas/voces-nuevas/tomas; D=pruebas/voces-nuevas/clones; S=${2:-31}
REF="¿Te acordás de Beyblade? ¿Te acordás cuando lo veías en Cartoon Network? Así llegamos a agosto de 2011. Clarín recorre jugueterías: faltan Legos, Hot Wheels y Barbies. Hasbro y Mattel los fabricaban. Lo único que cambiaba eran las trabas: el permiso."
TX="¿Había juguetes? Sí, había. Pero faltaban los Hot Wheels, faltaban las Barbies. A Mattel, el Estado le había suspendido la licencia para importar. Fuera de Asia, Beyblade lo vendía Hasbro. Un día había. Al otro día, no."
C=herramientas/audiocpp-0.9.9/audiocpp_cli.exe
# VoxCPM2 no admite referencias largas: usa las tres primeras frases, cortadas a mano en CORTE (segundos)
REFC="${REF%% Clarín*}"; FF=$(ls herramientas/ffmpeg-9.1/*/bin/ffmpeg.exe)
declare -A CORTE; while read -r a b; do CORTE[$a]=$b; done < pruebas/voces-nuevas/cortes.txt
for r in $1; do
"$FF" -v error -y -i $T/$r.wav -t ${CORTE[$r]} -ar 16000 -ac 1 $D/../$r-corta.wav
o="$D/${r}_qwen_$S.wav"; [ -s "$o" ] || $C --task tts --family qwen3_tts --model modelos/qwen3-tts-1.7b-base/qwen3-tts-12hz-1.7b-base-q8_0_v2.gguf --language es --max-tokens 450 --backend vulkan --voice-ref $T/$r.wav --reference-text "$REF" --text "$TX" --seed $S --out "$o" >$D/log.txt 2>&1 </dev/null || { echo "FALLA $o"; tail -3 $D/log.txt; }
o="$D/${r}_vox_$S.wav"; [ -s "$o" ] || $C --task tts --family voxcpm2 --model modelos/voxcpm2/voxcpm2-q8_0.gguf --backend vulkan --voice-ref $D/../$r-corta.wav --reference-text "$REFC" --request-option ultimate_clone=true --text "$TX" --seed $S --out "$o" >$D/log.txt 2>&1 </dev/null || { echo "FALLA $o"; tail -3 $D/log.txt; }
done; ls $D
