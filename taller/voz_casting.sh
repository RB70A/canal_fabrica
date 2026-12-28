#!/bin/bash
# Voces nuevas a partir de una descripción, todas con el mismo texto. Uso: voz_casting.sh qwen|vox "semillas" ["a b c"]
# No repite lo que ya está hecho. Salida: pruebas/voces-nuevas/tomas/modelo_descripción_semilla.wav
cd "$(dirname "$0")/.."; D=pruebas/voces-nuevas/tomas
TX="¿Te acordás de Beyblade? ¿Te acordás cuando lo veías en Cartoon Network? Así llegamos a agosto de 2011. Clarín recorre jugueterías: faltan Legos, Hot Wheels y Barbies. Hasbro y Mattel los fabricaban. Lo único que cambiaba eran las trabas: el permiso."
declare -A P
P[a]="Argentine man in his late forties, deep low-pitched chest voice, warm and natural, documentary narrator from Buenos Aires, Rioplatense Spanish accent, calm conversational pace, sober. Pronounces English brand names like a native English speaker."
P[b]="Argentine man around sixty, very deep, slightly gravelly voice, telling a story to a friend, intimate and unhurried, Rioplatense Spanish accent from Buenos Aires, restrained indignation. Fluent in English."
P[c]="Argentine man in his late thirties, deep but clear voice, natural podcast host, relaxed everyday speech, Rioplatense Spanish accent from Buenos Aires, not theatrical, not an announcer. Fluent in English."
case $1 in
 qwen) M=(--family qwen3_tts --model modelos/qwen3-tts-1.7b-voicedesign/qwen3-tts-12hz-1.7b-voicedesign-q8_0.gguf --language es --max-tokens 450);;
 vox) M=(--family voxcpm2 --model modelos/voxcpm2/voxcpm2-q8_0.gguf);;
 *) echo "falta el modelo: qwen o vox"; exit 1;; esac
for s in $2; do for k in ${3:-a b c}; do o="$D/$1_${k}_$s.wav"; [ -s "$o" ] && continue
[ $1 = vox ] && I=(--text "(${P[$k]})$TX") || I=(--instruct "${P[$k]}" --text "$TX")  # VoxCPM2 lleva la descripción entre paréntesis, dentro del texto
herramientas/audiocpp-0.9.9/audiocpp_cli.exe --task ${TAREA:-tts} "${M[@]}" --backend vulkan "${I[@]}" --seed $s --out "$o" >"$D/$1.log" 2>&1 </dev/null && echo "ok $o" || { echo "FALLA $o"; tail -4 "$D/$1.log"; }
done; done
