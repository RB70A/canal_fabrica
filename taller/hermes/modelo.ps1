# Prende el modelo de Hermes en la placa. Se apaga con Ctrl+C. No usar con un juego abierto.
$raiz = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$exe = (Get-ChildItem "$raiz\herramientas\llama-b12969" -Recurse -Filter llama-server.exe | Select-Object -First 1).FullName
$gguf = (Get-ChildItem "$raiz\modelos\qwen3.5-4b-abliterated\*.gguf" | Select-Object -First 1).FullName
& $exe -m $gguf --alias qwen3.5-4b-abliterated --host 127.0.0.1 --port 8081 -c 64000 -np 1 -ngl 99 --jinja --cache-type-k q8_0 --cache-type-v q8_0 -fa on
