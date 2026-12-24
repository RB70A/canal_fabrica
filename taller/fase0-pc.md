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
| Falta | FFmpeg, Node, Docker, uv, Go, GitHub CLI |

## Propuesta: Windows para producir, WSL2 solo como motor de Docker
- Voz: la RX 5500 XT no figura en la lista de ROCm de AMD, ni para Windows ni para WSL2. La voz va por procesador en los dos casos, así que WSL2 no suma.
- Video: el codificador de AMD se usa directo desde Windows con FFmpeg. Falta probarlo.
- Memoria: con 16 GB, tener WSL2 abierto compite con la voz, el render y los juegos.
- Archivos: todo queda en D:, sin cruzar entre dos sistemas.
- Docker necesita virtualización también con Hyper-V. Se enciende antes de la fase 4 (SVM Mode en la BIOS).

En contra: algunos programas están pensados para Linux. Si uno no anda en Windows, se revisa ese caso.

## Dónde va cada cosa
Modelos, archivo y renders en D:. Nada pesado en C:.

## Sin probar todavía
Voz, FFmpeg, codificador de AMD, tiempos de render y convivencia con juegos.

## Ojo con el prototipo
- `prueba3/` no corre tal cual: faltan las filmaciones, el mapa, la tipografía y las rutas son de otra máquina.
- `snd3.py` genera sonido de lápiz, hoy prohibido. `r2.py` tiene el mapa que se parte y ladrillos que caen. No reutilizar esas partes.
- `generar_voz.py` busca `v_EN11.wav`; hay que apuntarlo a `voz_B_referencia.wav`.

## Fuentes
- Docker en Windows: https://docs.docker.com/desktop/setup/install/windows-install/
- ROCm en Windows: https://rocm.docs.amd.com/projects/radeon-ryzen/en/latest/docs/compatibility/compatibilityrad/windows/windows_compatibility.html
- ROCm en WSL2: https://rocm.docs.amd.com/projects/radeon-ryzen/en/latest/docs/compatibility/compatibilityrad/wsl/wsl_compatibility.html
- Qwen3-TTS: https://github.com/QwenLM/Qwen3-TTS
