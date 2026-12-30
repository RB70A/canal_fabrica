#!/bin/bash
# Muestras de narración más viva con el mismo texto. Uso: hace.sh  (no repite lo hecho)
cd "$(dirname "$0")/../.."; D=pruebas/voz-viva; C=herramientas/audiocpp-0.9.9/audiocpp_cli.exe
TX="¿Cuánto tiempo tiene que pasar de muerto un autor para que el Estado argentino deje de querer cobrarte por su obra? ¿Por qué habría que pagarle al Estado argentino para editar el Martín Fierro, si José Hernández murió en mil ochocientos ochenta y seis? Uno supone que, cuando los derechos de un autor vencen, la obra pasa a ser de todos."
ES="Argentine man, deep voice, lively and curious storyteller, engaged and expressive, wide pitch variation, energetic pace, slight irony, Rioplatense Spanish accent from Buenos Aires"
G=voz/voz_B_grave_referencia.wav
corre(){ o=$D/$1.wav; shift; [ -s $o ] && return; "$C" --task tts --backend vulkan "$@" --out $o >$D/log.txt 2>&1 </dev/null && echo "ok $o" || { echo "FALLA $o"; tail -3 $D/log.txt; }; }
Q=(--config-file taller/voz-prueba.yaml --voice-ref $G --text "$TX")
for s in 31 32 33 34; do corre base_$s "${Q[@]}" --seed $s; corre calor_$s "${Q[@]}" --seed $s --temperature 1.15 --top-p 0.98; done
for s in 31 32 33; do
corre vox_$s --family voxcpm2 --model modelos/voxcpm2/voxcpm2-q8_0.gguf --voice-ref $G --text "($ES)$TX" --seed $s
corre nueva_$s --family qwen3_tts --model modelos/qwen3-tts-1.7b-voicedesign/qwen3-tts-12hz-1.7b-voicedesign-q8_0.gguf --language es --max-tokens 450 --instruct "$ES" --text "$TX" --seed $s
done
