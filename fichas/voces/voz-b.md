# Voz B
**Reemplazada por la voz 5 el 27/12/2026.** Sirve solo para el video de prueba de juguetes.

- **Referencia:** `voz/voz_B_referencia.wav` (15 s, 24 kHz). No borrar ni reemplazar.
- **Modelo:** Qwen3-TTS 1.7B Base, clonación con texto de referencia.
- **Carácter:** grave, clara, sobria.
- **Control:** solo las preguntas pueden subir al final (Agus, 25/12/2026). Se mide con `voz/pit.py`; si sube una frase que no es pregunta, se rehace.

Texto que dice la referencia:
> En mil novecientos cuarenta y seis, la Argentina era acreedora del mundo. Y unos años después... buena parte de ese capital ya no estaba. No hubo una invasión. Tampoco una catástrofe. Hubo decisiones.

## Aprobada en esta PC (24/12/2026)
Agus aprobó la voz generada con la placa AMD: audio.cpp 0.9.9, Vulkan, modelo q8.
- Configuración: `taller/voz-prueba.yaml`. Muestras: `pruebas/voz-placa/`.
- No eligió una semilla en particular (probadas: 31, 32 y 33).
