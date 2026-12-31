# Fábrica de videos

Una idea escrita en una nota termina en un video con voz, archivo histórico, dibujos, música y subtítulos. Casi todo corre en una sola PC con Windows. Claude interviene donde hace falta criterio; el resto lo hacen programas fijos.

Los videos son de análisis político e histórico, para X. La forma es sobria y ningún dato va sin fuente.

![Cómo funciona hoy la fábrica](taller/fabrica-hoy.png)

## Contenido

1. [Estado](#estado)
2. [Cómo funciona](#cómo-funciona)
3. [Quién hace qué](#quién-hace-qué)
4. [Carpetas](#carpetas)
5. [Qué no está en el repo](#qué-no-está-en-el-repo)
6. [Requisitos](#requisitos)
7. [Instalación](#instalación)
8. [Uso diario](#uso-diario)
9. [Pruebas](#pruebas)
10. [Seguridad](#seguridad)
11. [Hacia dónde va](#hacia-dónde-va)
12. [Cómo colaborar](#cómo-colaborar)
13. [Licencias](#licencias)

## Estado

Al 30/12/2026:

| Parte | Estado |
|---|---|
| Idea, guion y sus controles | Funciona |
| Voz, escenas, imágenes, música y armado | Funciona |
| Control de imágenes y control final | Funciona |
| Aprobar y pedir cambios por Telegram | Funciona |
| Texto del post | Funciona; se copia y se publica a mano |
| Búsqueda en Pixabay | Programada; falta probarla en un video entero |
| Voz nueva, menos monótona | En prueba |
| Publicación en X | En modo de prueba: controla y simula, no publica |
| Métricas | Sin conectar |
| Hermes, el agente que va a publicar | Conectado a la publicación simulada. Con Claude o con el modelo local |
| Clips y otros canales | Solo la [maqueta](#hacia-dónde-va) |

Todavía falta hacer dos videos completos sin intervenir para saber cuánto aguanta sola.

## Cómo funciona

n8n pregunta cada minuto si hay algo para hacer. Hace una tarea por vez.

**1. Guion**
1. La idea se escribe en Obsidian, en `guiones/ideas/`, y el guion se pide por Telegram.
2. Claude lo escribe con las reglas de escritura y la guía de estilo del canal.
3. Pasa tres controles: ortografía, reglas de escritura y fuente de cada dato. Si algo falla, Claude lo corrige hasta dos veces. Si queda un dato sin fuente, frena y avisa.
4. Una persona lo aprueba por Telegram.

**2. Video**
1. **Voz:** se genera en la PC, con una voz clonada de una grabación de referencia.
2. **Escenas:** Claude decide qué se ve en cada frase.
3. **Música:** se elige sola, según el tema.
4. **Imágenes:** un programa busca en Wikimedia Commons, Internet Archive y Openverse, entre otros. Claude mira las opciones y elige.
5. **Control de las imágenes:** Claude mira un cuadro de cada toma. Las malas se buscan de nuevo.
6. **Armado:** blanco y negro, grano, dibujos a lápiz que se trazan solos y subtítulos.
7. **Control final:** mide duración, volumen, silencios y cuadros negros.
8. El video llega por Telegram, para aprobarlo o marcar el minuto de la escena que hay que rehacer.

**3. Salida**
Claude escribe el texto del post y lo manda por Telegram. Publicar es a mano.

### Estados de un video

```
idea > guion > verificado > guion_ok > escenas > audio > archivo > render > control > video_ok > publicado > medido
```

También existe `frenado`, con el motivo. Cada paso lee y escribe `videos/<video>/estado.json`. Se puede repetir sin duplicar nada y retoma donde quedó si se corta la luz.

## Quién hace qué

```
Telegram y Obsidian  <->  servicio local  <->  n8n (en Docker)
                               |
                 +-------------+-------------+
                 |                           |
          programas fijos                 Claude
     voz, archivo, armado,        guion, controles, escenas,
     música y mediciones          elección de imágenes y post
```

- **n8n** ordena los pasos. No tiene acceso a la consola de la PC ni un modelo propio.
- **El servicio local** ([`taller/servicio.py`](taller/servicio.py)) acepta una lista cerrada de acciones, con clave, y solo desde la misma PC.
- **Claude** corre como `claude -p`, lanzado por el servicio. No ve el proyecto ni escribe archivos: contesta, y el servicio guarda.
- **Las personas** aprueban. Ningún programa responde, cita, sigue ni da me gusta en las redes.

## Carpetas

| Carpeta | Qué tiene |
|---|---|
| [`taller/`](taller) | Los programas, el servicio local y sus pruebas |
| [`taller/n8n/`](taller/n8n) | Los flujos de n8n y los programas que los arman |
| [`taller/hermes/`](taller/hermes) | Hermes, en dos versiones: completo, con panel en el navegador, y encerrado, con un solo comando. Los dos publican solo en modo de prueba |
| [`fichas/`](fichas) | Reglas de escritura, guías de estilo, formatos, voces, música y archivos donde buscar |
| [`guiones/`](guiones) | La bóveda de Obsidian: ideas, guiones y fichas del archivo |
| [`videos/`](videos) | Una carpeta por video, con guion, fuentes, escenas y estado |
| [`biblioteca/`](biblioteca) | El índice del archivo descargado, con origen, fecha y licencia |
| [`voz/`](voz) | Grabaciones de referencia para clonar la voz |
| [`pruebas/`](pruebas) y [`prueba3/`](prueba3) | Pruebas de voz, de estética y de video |

Programas principales:

| Programa | Qué hace |
|---|---|
| [`servicio.py`](taller/servicio.py) | Recibe los pedidos de n8n y lanza cada paso |
| [`telegram.py`](taller/telegram.py) | El bot: avisos y botones |
| [`control_escritura.py`](taller/control_escritura.py) | Revisa los textos con las reglas de escritura |
| [`voz.py`](taller/voz.py) | Convierte el guion en narración |
| [`escenas.py`](taller/escenas.py) | Ata cada escena a los tiempos de la voz |
| [`archivo.py`](taller/archivo.py) | Busca, elige y baja las imágenes con su licencia |
| [`musica.py`](taller/musica.py) y [`compone.py`](taller/compone.py) | Eligen o componen la música y la mezclan |
| [`armado.py`](taller/armado.py) y [`dibujo.py`](taller/dibujo.py) | Dibujan y arman el video |
| [`control.py`](taller/control.py) | Revisa las imágenes y el archivo final |

## Qué no está en el repo

- Las claves.
- Los videos terminados y los audios de cada video.
- Casi todo el archivo descargado: queda el índice.
- Los modelos de voz y los programas instalados (`modelos/` y `herramientas/`).

**Por eso clonarlo no alcanza para hacer un video.** Alcanza para leer todo, revisar el código y ver los flujos en n8n.

## Requisitos

Es la PC donde se probó. En otra no se probó.

- Windows 10 Pro, Ryzen 7 2700, Radeon RX 5500 XT de 8 GB y 16 GB de memoria.
- Python 3.12.
- Docker Desktop con WSL2, para n8n 3.7.6.
- FFmpeg 9.1.
- audio.cpp 0.9.9 con Vulkan y el modelo Qwen3-TTS 1.7B Base, para la voz.
- Claude Code, con la sesión iniciada.
- Obsidian y un bot de Telegram propio.

Versiones y pruebas de cada herramienta: [`taller/herramientas.md`](taller/herramientas.md).

## Instalación

No hay un instalador único y estos pasos no se probaron de cero en otra PC. Van con PowerShell, desde la carpeta del proyecto. Algunos archivos tienen escrita la ruta `D:/Proyectos/canal`; en otra carpeta hay que cambiarla, por ejemplo en `taller/voz-prueba.yaml` y `.mcp.json`.

1. Crear el entorno de Python e instalar las librerías:

   ```powershell
   py -3.12 -m venv .venv
   .venv\Scripts\python.exe -m pip install -r taller\requirements.txt
   ```

2. Poner FFmpeg y audio.cpp en `herramientas/` y el modelo de voz en `modelos/`. Los nombres de carpeta que espera cada programa están en [`taller/entorno.ps1`](taller/entorno.ps1) y [`taller/voz-prueba.yaml`](taller/voz-prueba.yaml).

3. Prender n8n, que abre en http://localhost:5678:

   ```powershell
   docker compose -f taller/n8n/compose.yml up -d
   ```

4. Crear la clave del servicio. Queda en `herramientas/servicio/clave.txt`, fuera de Git:

   ```powershell
   .venv\Scripts\python.exe taller\servicio.py clave
   ```

5. En n8n, importar `taller/n8n/2-obsidian.json` y `taller/n8n/3-alarma.json`. Después, cargar esa clave en una credencial llamada «Servicio local del canal», para el encabezado `X-Clave`.

6. Conectar el bot de Telegram. Pide la clave sin mostrarla:

   ```powershell
   .venv\Scripts\python.exe taller\telegram.py clave
   ```

7. Cargar el mail de contacto y las claves de las bibliotecas de imágenes. `ver` dice cuáles están, sin mostrarlas:

   ```powershell
   .venv\Scripts\python.exe taller\claves.py mail
   .venv\Scripts\python.exe taller\claves.py openverse
   .venv\Scripts\python.exe taller\claves.py pixabay
   .venv\Scripts\python.exe taller\claves.py ver
   ```

8. Prender el servicio:

   ```powershell
   .venv\Scripts\python.exe taller\servicio.py
   ```

Para que el servicio y Docker arranquen con Windows está [`taller/arranque.ps1`](taller/arranque.ps1). El detalle de n8n, con cada decisión y su fecha, está en [`taller/n8n/LEEME.md`](taller/n8n/LEEME.md).

## Uso diario

1. Escribir la idea en `guiones/ideas/`, desde Obsidian.
2. En Telegram, escribirle `estado` al bot y tocar el botón para escribir el guion. También se le puede escribir normal, por ejemplo «mandá el de Lavalle a Próceres»: Haiku elige qué se pidió de una lista cerrada y el programa lo valida. Aprobar es siempre con los botones.
3. Leer el guion en Obsidian. Los cambios se le dicen al bot, que pide un sí antes de hacerlos, o se anotan en «Tus notas».
4. Aprobarlo por Telegram y esperar el video.
5. Aprobar el video, o contestar con el minuto y el problema: `1:23 ese hospital no es argentino`. Se rehace solo esa escena.

Con un juego a pantalla completa, la voz y el armado esperan.

## Pruebas

```powershell
.venv\Scripts\python.exe -m unittest discover -s taller/pruebas
```

Son 202 y pasaron todas el 31/12/2026, en la PC del proyecto. Conviene correrlas antes de proponer un cambio.

## Seguridad

- Las claves de Telegram y de las bibliotecas viven en el Administrador de credenciales de Windows. Nunca en una nota, en el código ni en Git.
- n8n y el servicio solo se abren desde la misma PC. No se abren puertos a internet.
- Nada se publica sin aprobación. Del canal, Hermes tiene un único comando, sin datos: el sistema elige el video y el texto ya aprobados. Hoy solo simula. Hermes completo tiene además terminal e internet, pero dentro de su contenedor: no ve las carpetas de la PC ni las claves.
- Un programa o repositorio ajeno se instala con versión fija y después de leer su instalador. Los revisados están en [`repos.md`](repos.md).

## Hacia dónde va

La fábrica tiene tres niveles de automatización:

1. **Hoy:** una persona aprueba el guion y el video.
2. **Después:** una persona manda el guion y el resto sale solo.
3. **Al final:** el guion también se genera solo, con aviso y tiempo para frenarlo.

El diseño final tiene tres canales: X; Facebook e Instagram; y YouTube, con clips para Shorts, Instagram y TikTok.

![La fábrica terminada, con tres canales](taller/fabrica-nivel-3.png)

Ese diseño se puede recorrer en n8n: hay que importar [`maqueta-3-canales.json`](taller/n8n/maqueta-3-canales.json) y tocar «Execute workflow». No escribe, no gasta ni publica nada.

Orden de lo que sigue:

1. Elegir la voz nueva.
2. Hacer dos videos completos sin intervenir y arreglar lo que falle.
3. Conectar la publicación en X.
4. Pasar a Hermes de la prueba a la publicación real y juntar las métricas.

## Cómo colaborar

1. Leer [`CLAUDE.md`](CLAUDE.md): tiene las reglas del proyecto y los límites.
2. Antes de tocar un texto o un guion, leer [`fichas/reglas-escritura.md`](fichas/reglas-escritura.md) y [`fichas/guion-agus.md`](fichas/guion-agus.md).
3. Antes de tocar la estética, leer la [guía de estilo](fichas/lineas/01-archivo-rojo-lapiz.md).
4. Trabajar en una rama propia, o en un fork, y proponer el cambio con un pull request.
5. Contar qué cambia, por qué y cómo se probó.
6. No subir claves, modelos ni videos.

Las correcciones que ya se hicieron están en [`lecciones.md`](lecciones.md).

## Licencias

El proyecto todavía no tiene una licencia propia: verlo no da permiso para reutilizarlo.

El material ajeno conserva la suya. El origen y la licencia de cada archivo están en [`biblioteca/indice.csv`](biblioteca/indice.csv) y en el `material.csv` de cada video. Las voces argentinas de `voz/argentinas/` tienen su [licencia](voz/argentinas/LICENSE) en la misma carpeta.
