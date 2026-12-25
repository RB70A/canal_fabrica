# Fase 0: revisión de la PC (24/12/2026)

## Qué hay
| Parte | Estado |
|---|---|
| Windows | 10 Pro 22H2, 19045 |
| Procesador | Ryzen 7 2700, 8 núcleos, 16 hilos |
| Memoria | 16 GB, unos 11 GB libres al medir |
| Placa de video | RX 5500 XT, 8 GB, controlador 26.10.1. Vulkan la detecta |
| C: | SSD de 120 GB, 38 GB libres. Tiene 2 errores de lectura anotados en `D:\Proyectos\arreglo-pc.md` |
| D: | Disco mecánico de 1 TB, 713 GB libres |
| Placa madre | Gigabyte B450M DS3H, BIOS F31 (2019) |
| Virtualización | Apagada en la BIOS |
| WSL2 y Hyper-V | Desactivados |
| Instalado | Git 2.40, Python 3.10.6 sin paquetes extra, Claude Code |
| En `herramientas/` | FFmpeg 9.1 y audio.cpp 0.9.9, con huella verificada |
| Falta | Node, Docker, uv, Go, GitHub CLI |

## Propuesta: Windows para producir, WSL2 solo como motor de Docker
- Voz: la RX 5500 XT no figura en la lista de ROCm de AMD, ni para Windows ni para WSL2, así que el Qwen3-TTS original (PyTorch) no tiene soporte oficial en esta placa. Hay otra vía: audio.cpp corre el mismo modelo con Vulkan en Windows. Probada: funciona. (Corrige la primera versión, que daba por hecho que la voz iba por procesador.)
- Video: probado, la placa codifica desde Windows. Ver "Prueba de la placa".
- Memoria: con 16 GB, tener WSL2 abierto compite con la voz, el render y los juegos.
- Archivos: todo queda en D:, sin cruzar entre dos sistemas.
- Docker necesita virtualización también con Hyper-V. Se enciende antes de la fase 4 (SVM Mode en la BIOS).

En contra: algunos programas están pensados para Linux. Si uno no anda en Windows, se revisa ese caso.

## Dónde va cada cosa
Modelos, archivo y renders en D:. Nada pesado en C:.

## Prueba de la placa (24/12/2026, sin instalar nada)
- Cálculo: el controlador la reconoce con 7,98 GB por HIP. OpenCL y Vulkan informan soporte de 16 bits (fp16). Vulkan informa además matrices cooperativas.
- Codificar la Prueba 3 (21 s, 1080p, 12 Mbps) con el codificador de Windows, dos veces cada modo:

| Modo | Tiempo | Procesador usado |
|---|---|---|
| Con la placa | 4,0 y 3,4 s | 1,5 y 1,3 s |
| Sin la placa para codificar | 4,5 y 4,5 s | 40,1 y 41,3 s |

Mide solo la codificación final. El dibujo de los cuadros es otro paso y hoy corre en el procesador.

### Voz B con audio.cpp y Vulkan
Qwen3-TTS 1.7B Base q8. Tiempos con la carga del modelo aparte.

| Prueba | Audio | Tiempo | Tiempo por segundo de audio |
|---|---|---|---|
| Placa, texto completo, semilla 31 | 18,0 s | 20,7 s | 1,15 |
| Placa, semilla 32 | 19,1 s | 17,8 s | 0,93 |
| Placa, semilla 33 | 19,1 s | 17,7 s | 0,92 |
| Placa, texto corto | 4,8 s | 7,6 s | 1,59 |
| Procesador, 8 hilos, texto corto | 5,0 s | 40,7 s | 8,21 |

- Tono: 79 a 81 Hz; la referencia tiene 81 Hz.
- Todas las frases detectadas terminan bajando, de 0,6 a 5,5 semitonos. Medido con `taller/finales.py`, una aproximación sin librerías; falta confirmarlo con `voz/pit.py`.
- Falta que Agus escuche si suena igual a la voz B.
- Configuración: `taller/voz-prueba.yaml`. Muestras: `pruebas/voz-placa/`.

### FFmpeg: placa contra procesador
Prueba 3, 21 s en 1080p. Calidad en VMAF, de 0 a 100, contra el video ya comprimido.

| Codificador | Tiempo | Peso | Calidad |
|---|---|---|---|
| Procesador (libx264 veryfast, 12 Mbps) | 7,1 s | 34,4 MB | 87,0 |
| Placa (h264_amf, 12 Mbps) | 5,0 s | 31,2 MB | 84,0 |
| Placa (h264_amf, 20 Mbps) | 4,7 s | 52,0 MB | 90,0 |

## Sin probar todavía
Tiempo de dibujo de los cuadros y convivencia con juegos. (Docker y n8n ya se probaron: ver `n8n/LEEME.md`.)

## Ojo con el prototipo
- `prueba3/` no corre tal cual: faltan las filmaciones, el mapa, la tipografía y las rutas son de otra máquina.
- `snd3.py` genera sonido de lápiz, hoy prohibido. `r2.py` tiene el mapa que se parte y ladrillos que caen. No reutilizar esas partes.
- `generar_voz.py` busca `v_EN11.wav`; hay que apuntarlo a `voz_B_referencia.wav`.

## Fuentes
- Docker en Windows: https://docs.docker.com/desktop/setup/install/windows-install/
- ROCm en Windows: https://rocm.docs.amd.com/projects/radeon-ryzen/en/latest/docs/compatibility/compatibilityrad/windows/windows_compatibility.html
- ROCm en WSL2: https://rocm.docs.amd.com/projects/radeon-ryzen/en/latest/docs/compatibility/compatibilityrad/wsl/wsl_compatibility.html
- Qwen3-TTS: https://github.com/QwenLM/Qwen3-TTS
- audio.cpp: https://github.com/0xShug0/audio.cpp
