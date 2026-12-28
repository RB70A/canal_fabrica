#!/bin/bash
# Uso: marcas.sh lista.txt   (cada línea: nombre|semilla|texto). Voz B más grave.
cd "$(dirname "$0")/../.."; D=pruebas/voz-B2/marcas
while IFS='|' read -r n s l; do [ -s $D/$n.wav ] && continue
herramientas/audiocpp-0.9.9/audiocpp_cli.exe --config-file taller/voz-prueba.yaml --backend vulkan --voice-ref D:/Proyectos/canal/pruebas/voz-B2/ref-masgrave.wav --text "$l" --seed $s --max-tokens 450 --out $D/$n.wav >$D/$n.log 2>&1 </dev/null || { echo "FALLA $n"; tail -2 $D/$n.log; }; done < "$1"; echo listo
