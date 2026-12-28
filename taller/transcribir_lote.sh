#!/bin/bash
# Transcribe una carpeta en varios procesos a la vez. Uso: transcribir_lote.sh carpeta salida.json procesos [patrón: f*.wav]
A="$PWD/$1"; T="$(cd "$(dirname "$0")" && pwd)"; O="$PWD/$2"; cd "$A"; export PYTHONIOENCODING=utf8; mkdir -p _tr
l=(${4:-*.wav}); for ((k=0;k<$3;k++)); do p=(); for ((i=k;i<${#l[@]};i+=$3)); do p+=("${l[i]}"); done; [ ${#p[@]} -gt 0 ] && "$T/../.venv/Scripts/python.exe" "$T/transcribir.py" _tr/$k.json "${p[@]}" >_tr/$k.txt 2>&1 & done; wait
"$T/../.venv/Scripts/python.exe" -c "
import json,glob,os,sys
o=json.load(open(sys.argv[1],encoding='utf8')) if os.path.exists(sys.argv[1]) else {}
for f in glob.glob('_tr/*.json'):o.update(json.load(open(f,encoding='utf8')))
json.dump(o,open(sys.argv[1],'w',encoding='utf8'),ensure_ascii=False);print(len(o),'transcriptos')" "$(cygpath -m "$O")"; rm -r _tr
