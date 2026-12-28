# Voz 5
**Descartada por Agus el 27/12/2026**, después de escucharla en el video de juguetes entero.

Elegida por Agus el 27/12/2026, en una escucha a ciegas de ocho voces. Reemplaza a la voz B.

- **Referencia:** `voz/voz_5_referencia.wav`. No borrar ni reemplazar.
- **Muestra que eligió Agus:** `voz/voz_5_muestra.wav`.
- **Modelo:** VoxCPM2 q8, clonación, con audio.cpp 0.9.9 y Vulkan. Semilla de la muestra: 31.
- **Cómo se genera:** la parte `vox` de `taller/voz_clonar.sh`. La referencia tiene que ser corta.
- **Origen:** voz inventada con Qwen3-TTS VoiceDesign (toma `qwen_b_31`). No es la voz de una persona.
- **Control:** solo las preguntas pueden subir al final. Se mide con `voz/pit.py`.

Texto que dice la referencia:
> ¿Te acordás de Beyblade? ¿Te acordás cuando lo veías en Cartoon Network? Así llegamos a agosto de 2011.

## Prueba en un guion entero (27/12/2026)
Video de juguetes, versión 3: 30 bloques con `taller/voz5_lote.sh`, tres tomas de cada uno, y ritmo ajustado con `taller/ritmo.py`. Resultado: 199 palabras por minuto al hablar y 146 en general.

## Falta
- El OK de Agus a la voz en el video entero.
- "Lyon Toys": la transcripción oye "Leon" en las tres tomas. Hay que escucharlo.
