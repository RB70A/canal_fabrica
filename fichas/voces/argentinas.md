> **Descartado el 27/12/2026:** Agus pidió empezar de cero con la voz. Queda solo como registro.

# Voces elegidas: Argentina 2, 3 y 5
Elegidas por Agus el 27/12/2026, después de escuchar seis en el celular. Se turnan: cada video usa **una sola**, la que mejor le quede.
No confundir con la "voz 5" anterior, que quedó descartada.

| Voz | Persona | Cómo es, medido en la muestra | Para qué la propongo |
|---|---|---|---|
| **Argentina 5** | La misma que la 3, bajada un poco | La más grave: 86 Hz | Temas serios o de recuerdo. **La del video de juguetes** (Agus) |
| **Argentina 3** | OpenSLR 08784 | Grave, 97 Hz; ritmo medio | Datos, leyes y economía |
| **Argentina 2** | OpenSLR 00610, bajada | Grave, 98 Hz; la más rápida | Temas con más movimiento, y clips |

La última columna es propuesta de Claude, por las medidas. La voz se anota en `estado.json`, en `voz`, y Agus la puede cambiar.

- **Archivos:** `voz/argentinas/`: referencias, textos, muestras y `voces.json` con los ajustes de cada una.
- **Cómo se narra:** `taller/voz_lote_ar.sh` y después `taller/ritmo.py`, para llevarla a la tabla de ritmo.
- **Origen:** [OpenSLR 61](https://www.openslr.org/61), voluntarios de Buenos Aires. Licencia CC BY-SA 4.0 (copia en la carpeta): hay que citar la fuente y decir que se modificó.
- **Ojo:** son clones de personas reales. La licencia no cubre los derechos de esa persona sobre su voz (sección 2.b).
- **Prueba de celular:** `taller/voz_celular.py`, una simulación. No reemplaza escucharla en el celular.
