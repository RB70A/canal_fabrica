#!/bin/sh
# Arranque de Hermes para el canal: copia su configuración y abre solo el chat.
set -e
cp /config-canal.yaml "$HERMES_HOME/config.yaml"
cp /alma-canal.md "$HERMES_HOME/SOUL.md"
# No es la clave de Claude: es la de un solo uso, que solo sirve en el puente de esta PC.
if [ "$CANAL_PROVEEDOR" = anthropic ]; then export ANTHROPIC_API_KEY="$CANAL_CLAVE"; fi
cd "$HERMES_HOME"
# Si se cierra la ventana de golpe, la puerta de la PC desaparece y Hermes se apaga solo.
yo=$$
(falta=0
while sleep 5; do
  if curl -s -m 4 -o /dev/null http://host.docker.internal:8766/; then falta=0; else falta=$((falta + 1)); fi
  if [ "$falta" -ge 3 ]; then kill -TERM "$yo"; sleep 3; kill -KILL "$yo"; fi
done) </dev/null >/dev/null 2>&1 &
exec /opt/hermes/bin/hermes "$@"
