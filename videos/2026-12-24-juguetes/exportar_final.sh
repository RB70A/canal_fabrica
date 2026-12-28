#!/bin/bash
# v7: rehace el video desde 173,3 s (partes 16 a 23 de 24) y usa las partes 0 a 3 de 6 de la v6, que no cambiaron
cd "$(dirname "$0")"; export PYTHONIOENCODING=utf8 PATH="/d/Proyectos/canal/herramientas/ffmpeg-9.1/ffmpeg-9.1-essentials_build/bin:$PATH"; PY=../../.venv/Scripts/python.exe; mkdir -p render/p7
for g in "16 17 18 19 20 21" "22 23"; do for k in $g; do $PY video.py parte $k 24 render/p7/$k.mp4 > render/p7/$k.log 2>&1 & done; wait; done
(for k in 0 1 2 3; do echo "file '../p6/$k.mp4'"; done; for k in 16 17 18 19 20 21 22 23; do echo "file '$k.mp4'"; done) > render/p7/l.txt
ffmpeg -v error -y -f concat -safe 0 -i render/p7/l.txt -i audio/video-fuerte.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart render/video-v7.mp4 && ffmpeg -v error -y -i render/video-v7.mp4 -vf scale=960:-2 -c:v libx264 -preset medium -b:v 680k -maxrate 1100k -bufsize 2200k -c:a aac -b:a 160k -movflags +faststart render/video-v7-celular.mp4
ls -la render/*v7*; ffprobe -v error -show_entries stream=codec_type,duration,nb_frames -of csv render/video-v7.mp4; cat render/p7/*.log | tail -3; date
