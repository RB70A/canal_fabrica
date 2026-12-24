# Carga las herramientas del canal en esta ventana. Uso:  . .\taller\entorno.ps1
$raiz = Split-Path $PSScriptRoot -Parent
$h = Join-Path $raiz 'herramientas'
$env:Path = @("$raiz\.venv\Scripts", "$h\ffmpeg-9.1\ffmpeg-9.1-essentials_build\bin", "$h\audiocpp-0.9.9",
  "$h\node-v26.15.1-win-x64", "$h\uv-0.14.0", "$h\xurl-1.3.4", $env:Path) -join ';'
$env:HF_HOME = "$raiz\modelos\huggingface"
$env:REAL_MUSIC_SAMPLES = "$h\samples-cc0"
$env:UV_CACHE_DIR = "$h\uv-cache"
$env:UV_PYTHON_INSTALL_DIR = "$h\python"
$env:npm_config_cache = "$h\npm-cache"
$env:PYTHONIOENCODING = 'utf-8'
