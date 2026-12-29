# Repos candidatos

Revisado el 25/12/2026. **No se instaló ni se ejecutó nada para este análisis.** Lo que ya estaba instalado de antes figura como tal.

**Cómo leerlo**
- **Leído:** está en el README, la licencia, el instalador o el código del commit indicado. De OpenMontage leí además unos 60 archivos de código, no los 2.777 del repo.
- **Supuesto:** deducción mía, sin probar. Se confirma o se tira en la prueba.
- **Consumo de Claude:** nulo, bajo, medio o alto. Es una estimación; ninguno está medido acá.
- Licencias: lo que digo sobre monetizar es mi lectura, no asesoramiento legal. Una licencia de programa (MIT, GPL, AGPL) no alcanza a las filmaciones ni a la música que baje ese programa: eso se revisa pieza por pieza.

## 1. Qué entra y qué no (criterio de Agus, 25/12/2026)

- Se mantiene el plan original. Solo entra lo que sirve o cubre un hueco.
- Lo que no aporta queda a un costado, anotado para lo que sí podría servir.
- Lo pensado para NVIDIA espera a tener una placa así, o no se usa. No se pasa ese trabajo al procesador.
- Lo que se busca ahora: levantar la estética, estudiando otros canales.
- Fotos y videos reales, muchos. Animaciones programadas, no generadas con IA.

**Esta sección manda sobre los veredictos de las fichas de abajo.**

### Entra
| # | Repo | Hueco que cubre |
|---|---|---|
| 2 | perfect-freehand | Trazo y línea. Ya instalado. |
| 4 | real-music | Música. Ya instalado. |
| 1 | OpenMontage, **solo el buscador de archivo** | Hoy buscamos a mano. Usa el modo rápido, sin CLIP y sin placa. |
| 7 | PySceneDetect | Corta filmaciones en tomas. También mide el ritmo de un video de referencia: cuántos cortes y cuánto dura cada toma. |

### Espera su momento
| # | Repo | Cuándo |
|---|---|---|
| 3 | humanizer rioplatense | Reemplazado por `fichas/reglas-escritura.md` (reglas de Agus, 27/12/2026). Queda como consulta. |
| 5 | n8n-mcp | Fase 4. Ya instalado. |
| 6 | xurl | Fase 5. Ya instalado. |
| 8 | SoundKit | Si faltan efectos |
| 11 | video2x | Si una filmación sale muy chica. Usa Vulkan, anda con placas AMD. |
| 12 o 13 | Remotion o HyperFrames, uno solo | Si alguna animación no sale bien con Python, que es como se hizo la Prueba 3 |

### Para estudiar otros canales
No hacen nuestros videos; ayudan a entender cómo están hechos los ajenos. Se estudia el ritmo y el recurso; no se copia material, logos ni piezas.

| # | Repo | Para qué | Límite |
|---|---|---|---|
| 20 | reelmimic | Su análisis: ritmo, duración de tomas, transiciones, encuadre y color | Solo la parte de análisis. Lo que produce es animación 2D, con consumo muy alto. |
| 21 | reanimate | Medir una animación puntual de un video | Sin probar en Windows |
| 22 | youtube-to-agent | Aprender de tutoriales de edición | Mac o Linux; acá, por WSL |
| 15 | claude-video-editing-skills | Consulta de cortes, sonido y control | No correr el instalador |

Primero se prueba con PySceneDetect y mirando cuadros. Si alcanza, estos no se instalan.

### A un costado
| # | Repo | Para qué serviría |
|---|---|---|
| 9 | scrapreel | Ideas de collage para clips verticales; buscador de repuesto |
| 14 | diagram-design | Borrador de un gráfico antes de dibujarlo a mano |
| 16 | matchering | Emparejar el sonido entre videos |
| 17 | obsidian-skills | Ordenar la bóveda |
| 18 | LLM Wiki | Segundo cerebro, con varios videos hechos |
| 23, 24, 25 | mattpocock, gstack, pstack | Un proyecto grande de programación, fuera del canal |
| 26 | apify | Juntar datos de sitios. Se paga por uso. |

### Con placa NVIDIA, o nunca
- 19, chatterbox. Además está abandonado.
- 10, whisperX. Seguimos con faster-whisper.
- De OpenMontage: búsqueda por parecido (CLIP), agrandador (Real-ESRGAN) y análisis de imagen.

## 2. Fichas: primer grupo

### 1. OpenMontageInc/OpenMontage
Commit `cdf36a075870201b164c1d865c00dbf7243c9ac0`. Clonar solo de esa dirección. El README usa `calesthio/OpenMontage`, que hoy redirige al mismo repo y al mismo commit.

1. **Paso:** archivo, guion gráfico, subtítulos, música, montaje y control.
2. **En esta PC.** Leído: tiene pasos para Windows; pide Python 3.10+, FFmpeg y Node (el 26.15.1 que tenemos entra en el rango). El buscador rápido no usa placa. El buscador por parecido (CLIP) pide torch y corre en procesador si no hay NVIDIA. El video se codifica con libx264. Supuesto: anda sin tocar la placa AMD; los 16 GB pueden quedar justos con CLIP y el render a la vez.
3. **Costo, claves y consumo.** Leído: el programa es gratis. Sin clave: Archive.org, NASA, Wikimedia, Biblioteca del Congreso y otras. Clave gratuita: Pexels, Pixabay, Unsplash. Consumo **alto**: Claude dirige cada etapa, con instrucciones largas y hasta 3 revisiones por etapa.
4. **Licencia:** AGPL-3.0. Supuesto: no afecta la monetización de los videos; sí obliga a compartir el código si distribuimos una versión modificada.
5. **Riesgos.** Leído: dependencias con versión abierta (`>=`), así que fijar el commit no fija todo; la instalación baja la última HyperFrames; el proceso documental figura como beta. En los archivos que leí no encontré telemetría propia, pero HyperFrames sí la trae. Trae su propio CLAUDE.md, habilidades y comandos: va en carpeta aislada.
6. **Se pisa con:** nuestro buscador, faster-whisper, PySceneDetect, real-music, Remotion, HyperFrames y n8n (por la dirección del proceso).
7. **Estética.** Leído: a favor, trabaja con filmación real y color parejo. En contra, exige música y una frase final salvo que se le indique lo contrario, ofrece subtítulos palabra por palabra y animaciones con resorte. No tiene nuestra línea conectora.

### 2. steveruizok/perfect-freehand
Commit `176e00f2399f4969e1b0965c5921d96a3e50ce9f`. Instalada la 1.2.3.

1. **Paso:** montaje, dibujo del trazo y de la línea conectora.
2. **En esta PC:** ya carga y calcula un trazo. Falta dibujarlo en un cuadro de video.
3. **Costo y consumo:** gratis, sin claves, consumo nulo una vez programado.
4. **Licencia:** MIT. Permite monetizar.
5. **Riesgos.** Leído: no pide red ni cuenta. Último cambio, abril de 2026. Supuesto: riesgo bajo, es una pieza chica y terminada.
6. **Se pisa con:** el trazo de `prueba3/` y con `ink-theater` de OpenMontage.
7. **Estética.** Leído: solo da el contorno de un trazo. Supuesto: sale demasiado prolijo; el pulso flojo y los trazos que no cierran los ponemos nosotros.

### 3. blader/humanizer, en versión rioplatense
Commit `772ddef05eaca885ea74a24eb3ff56c96a200a3b` (5.0.2).

1. **Paso:** guion y texto del post.
2. **En esta PC:** es un texto de instrucciones, sin programa.
3. **Costo y consumo:** gratis, sin claves. Consumo **bajo**: una pasada por guion.
4. **Licencia:** MIT. Se puede adaptar conservando el aviso.
5. **Riesgos.** Leído: permite agregar datos que el modelo dé por ciertos aunque no estén en el original. **Eso choca con "ningún dato sin fuente" y en nuestra versión queda prohibido.**
6. **Se pisa con:** las reglas de escritura de CLAUDE.md, que mandan.
7. **Estética:** no toca la imagen. Ayuda a que el texto no parezca de IA.

**27/12/2026: las reglas de Agus (`fichas/reglas-escritura.md`) ocupan este lugar y mandan sobre lo que sigue.** No se instaló.

**Versión rioplatense propuesta** (nunca se creó):
- *Se conserva de la original:* "no es X, es Y", remates que repiten, frases que suenan profundas, anuncios antes del dato, discutir con nadie, tríos forzados, importancia inflada, "los expertos dicen", restos de chat.
- *Se saca:* rayas con guion inglés, palabras compuestas con guion y mayúsculas de títulos. Son del inglés.
- *Se agrega:* "cabe destacar", "en el marco de", "a lo largo y a lo ancho", "un antes y un después", "no es casualidad", "lo cierto es que", gerundios colgados ("marcando así…"), "poner en valor", español neutro y tú.
- *Reglas fijas:* no agrega, saca ni redondea datos, fechas, nombres ni citas; no cambia el grado de certeza; marca los cambios para que Agus los vea; respeta frases cortas y cortes hechos a propósito.
- *Cuidado:* la voz B ya usa el remate corto ("No hubo una invasión. Tampoco una catástrofe. Hubo decisiones."). Es estilo elegido: la herramienta lo señala, no lo cambia.

### 4. wish-motion/skills (solo real-music)
Commit `cb36ccb0b01bd2382f74c4fe08df06634f1c7ba3`. Ya instalado.

1. **Paso:** música.
2. **En esta PC:** probado antes: 36 s de música en 12 s.
3. **Costo y consumo:** gratis, sin claves. Consumo bajo, para armar cada tema.
4. **Licencia:** código MIT; instrumentos CC0 según el repo. Permite monetizar.
5. **Riesgos.** Leído: el instalador ofrece todas las habilidades del repo; usamos solo esta. Documentación en chino, con versión en inglés.
6. **Se pisa con:** los buscadores de música de OpenMontage y las 25 bases de SoundKit.
7. **Estética.** Leído: usa instrumentos grabados. Falta que Agus la escuche debajo de la voz B.

## 3. Fichas: segundo grupo

### 5. czlonkowski/n8n-mcp
Commit `b633d400451723bcf6a14b2e95122b60fd51c522`. Instalada la 2.109.0.
1. **Paso:** ayuda a armar los flujos de n8n; no produce video. 2. **PC:** ya responde acá. 3. **Costo:** gratis; clave de n8n solo si lo dejamos crear flujos. Consumo medio al armar, nulo después. 4. **Licencia:** MIT, permite monetizar. 5. **Riesgos.** Leído: manda datos de uso por defecto, incluida la estructura de los flujos. **Ya está apagado en nuestro `.mcp.json`.** Puede borrar flujos: empezar en solo lectura. 6. **Se pisa con:** nadie. 7. **Estética:** no aplica.

### 6. xdevplatform/xurl
Commit `fd307f8effa803f8f9963faffadd552402847908`. Instalada la 1.3.4.
1. **Paso:** subida y métricas. 2. **PC:** abre acá; sin cuenta. 3. **Costo:** programa gratis; pide cuenta de desarrollador de X. El precio de esa cuenta no lo revisé. Consumo nulo. 4. **Licencia:** MIT, permite monetizar. 5. **Riesgos.** Leído: guarda las claves en un archivo, `~/.xurl/auth.yml`. **Choca con la regla del almacén de credenciales**; hay que resolverlo antes de cargar claves. También sabe responder y mandar mensajes: solo se usa detrás del comando cerrado. 6. **Se pisa con:** nadie. 7. **Estética:** no aplica.

### 7. Breakthrough/PySceneDetect
Commit `889a6e7e1128b263186bad2ca2a0b78c7d6c672e`. Versión 0.7.4.
1. **Paso:** archivo; corta una filmación larga en tomas. 2. **PC.** Leído: instalador para Windows y paquete de Python. Supuesto: anda sin placa. 3. **Costo:** gratis, sin claves, consumo nulo. 4. **Licencia:** BSD-3, permite monetizar. 5. **Riesgos:** ninguno a la vista; activo. 6. **Se pisa con:** el detector de OpenMontage, que lo usa por dentro si está instalado. **Se complementan.** 7. **Estética:** ayuda a cambiar de imagen cada 1 o 2 segundos.

### 8. soundza/soundkit
Commit `c9ec55f61fcbc784f1f0d1390c7a6f79b0e68cd4`.
1. **Paso:** efectos de sonido. 2. **PC.** Leído: pensado para Remotion y React, con el sonido metido en un archivo de código. Supuesto: se puede sacar el MP3 y usarlo con FFmpeg. 3. **Costo:** gratis, sin cuenta. Consumo bajo. 4. **Licencia:** código MIT, sonidos CC0. Permite monetizar. 5. **Riesgos:** proyecto nuevo y chico (30 estrellas); baja de soundza.com. 6. **Se pisa con:** efectos de Freesound vía OpenMontage. 7. **Estética.** Leído: declara sonidos sin IA. Hay muchos zumbidos y golpes de tráiler: elegir pocos y sobrios.

### 9. Knowasiak/scrapreel
Commit `fc6fe439edc2221286bc6943cfd74e545daccdb6`. Confirmado por Agus el 25/12/2026.
1. **Paso:** archivo y clips verticales. 2. **PC.** Leído: probado solo en Mac; en Windows pide WSL. Supuesto: sus dos buscadores en Python andan sin WSL. 3. **Costo:** gratis, sin claves. Consumo medio completo, casi nulo si usamos solo el buscador. 4. **Licencia:** MIT; cada filmación se revisa aparte. 5. **Riesgos:** una estrella, recién empieza; instala paquetes sin versión fija. 6. **Se pisa con:** la búsqueda de OpenMontage. 7. **Estética:** archivo real, sí. Collage recargado, destellos y voz con fallas, no. **Solo sirve el buscador**, que muestra año y licencia.

### 10. m-bain/whisperX
Commit `46a4714dd56f39ff83c037dd63680abfcd287178`.
1. **Paso:** subtítulos, tiempo exacto de cada palabra. 2. **PC.** Leído: la aceleración pide NVIDIA; acá va por procesador. Arrastra torch 2.8 y pyannote: entorno aparte. 3. **Costo:** gratis; clave de Hugging Face solo para separar hablantes, que no necesitamos. Consumo nulo. 4. **Licencia:** BSD-2, permite monetizar. 5. **Riesgos:** instalación pesada. 6. **Se pisa con:** faster-whisper, ya instalado, y el transcriptor de OpenMontage, que usa faster-whisper. 7. **Estética:** neutral. Se prueba solo si los tiempos actuales no alcanzan.

### 11. k4yt3x/video2x
Commit `7db9c18d6278bbad9c3eda0e4e4ae210f9a688eb`. Versión 6.4.0.
1. **Paso:** archivo; agranda filmación chica. 2. **PC.** Leído: instalador para Windows y Vulkan, con AMD compatible. **Es el que mejor calza con la RX 5500 XT.** Velocidad sin medir. 3. **Costo:** gratis, sin claves, consumo nulo. 4. **Licencia:** AGPL-3.0; mismo criterio que OpenMontage. 5. **Riesgos:** último cambio en marzo de 2026. 6. **Se pisa con:** el agrandador de OpenMontage, pensado para NVIDIA. 7. **Estética.** Supuesto: puede alisar caras y dar aspecto de IA. Usarlo poco y volver a poner grano.

### 12. remotion-dev/remotion
Commit `b6891efa79254b1f1fda7a2a93f32dd6d00ded14`.
1. **Paso:** montaje. 2. **PC:** Node, sí; render sin medir. 3. **Costo.** Leído: gratis para una persona o empresa de hasta 3 empleados, también con uso comercial. Consumo medio para armar plantillas, nulo después. 4. **Licencia:** propia, **permite monetizar en nuestro caso**; avisan cambios en la 5.0. Fijar la versión. 5. **Riesgos:** ese cambio de licencia. 6. **Se pisa con:** HyperFrames y FFmpeg + `prueba3/`. 7. **Estética:** depende de la plantilla. **El proceso documental de OpenMontage obliga a usar Remotion**, así que si se elige uno, es este.

### 13. heygen-com/hyperframes
Commit `c8791f968586ba9b9d59ace11a87ddd22a784d2c`.
1. **Paso:** montaje. 2. **PC.** Leído: Node 22.19+ y FFmpeg; aplicación para Windows. 3. **Costo:** gratis en la PC; nube y planes pagos opcionales, apagados. Consumo medio. 4. **Licencia:** Apache-2.0, permite monetizar. 5. **Riesgos.** Leído: **manda datos de uso por defecto**; el código reconoce `HYPERFRAMES_NO_TELEMETRY=1`. OpenMontage lo baja solo. 6. **Se pisa con:** Remotion. 7. **Estética:** depende de la plantilla. Lo necesita `ink-theater`, el dibujo a tinta de OpenMontage: muñecos animados con resorte, lejos de nuestra línea.

### 14. cathrynlavery/diagram-design
Commit `aadb0331b392a43329d6bae45f5976e22a519a24`.
1. **Paso:** datos; ordenarlos antes de redibujarlos a mano. 2. **PC:** archivos web y programas chicos; sin requisitos de placa. 3. **Costo:** gratis, sin claves. Consumo bajo o medio por diagrama. 4. **Licencia:** MIT, permite monetizar. 5. **Riesgos.** Leído: sin telemetría; al abrir el diagrama pide las letras a Google. 6. **Se pisa con:** nadie. 7. **Estética:** resultado digital y prolijo. **Solo borrador; nunca va a pantalla.**

### 15. Viprasol-Tech/claude-video-editing-skills
Commit `0a0e8a46eb5ebaa52b126197e329488e0a6c5ddb`. Bajado, sin instalar.
1. **Paso:** montaje, subtítulos, control. 2. **PC.** Leído: Windows y procesador, sin placa. 3. **Costo:** gratis, sin claves. Consumo medio o alto. 4. **Licencia:** MIT, permite monetizar. 5. **Riesgos.** Leído: **el instalador borra y reemplaza cualquier habilidad con el mismo nombre.** No correrlo. 6. **Se pisa con:** OpenMontage y FFmpeg. 7. **Estética:** tarjetas de vidrio y estilos de red social; choca. Sirve como consulta para cortes de audio y control.

### 16. sergree/matchering
Commit `49ee375df81bfa26d58486580413b7142d8df181`.
1. **Paso:** mezcla; iguala el sonido a una referencia. 2. **PC.** Leído: Python y 4 GB. 3. **Costo:** gratis, sin claves, consumo nulo. 4. **Licencia:** GPL-3.0; supuesto: no alcanza al video. 5. **Riesgos:** pensado para canciones, no para voz con música. 6. **Se pisa con:** el volumen que ya ajustamos con FFmpeg y pyloudnorm. 7. **Estética:** neutral. Probar solo si los videos suenan distintos entre sí.

### 17. obsidianmd/obsidian-skills
Commit `43d0e1faa2c671b07264cfd5e2406d6f5745eba5`. Se mudó: `kepano/obsidian-skills` redirige acá.
1. **Paso:** notas de la bóveda. 2. **PC:** son instrucciones. 3. **Costo:** gratis, sin claves, consumo bajo. 4. **Licencia:** MIT. 5. **Riesgos:** ninguno a la vista. 6. **Se pisa con:** ya aparecen habilidades de Obsidian disponibles en esta sesión de Claude; no hace falta instalarlo dos veces. 7. **Estética:** no aplica.

### 18. Karpathy, LLM Wiki
Una idea escrita, no un programa: gist `442a6bf555914893e9891c11519de94f`.
1. **Paso:** datos; fuentes intactas, fichas enlazadas que Claude mantiene y reglas. 2. **PC:** nada que instalar. 3. **Costo:** gratis; consumo medio por cada fuente que entra. 4. **Licencia:** no figura en el texto que leí; tomamos la idea, no el texto. 5. **Riesgos.** Supuesto: un resumen con un error lo repite en varios videos. La cita va siempre a la fuente original. 6. **Se pisa con:** `guiones/` y `fuentes.md`. 7. **Estética:** no aplica. Tiene sentido después de varios videos.

## 4. Fichas: tercer grupo

### 19. resemble-ai/chatterbox
Commit `ab55923c27757c90cfcc407baa57dc25a7d25217`.
1. **Paso:** voz de repuesto. 2. **PC.** Leído: probado en Linux; usa NVIDIA, Mac o procesador. Acá, procesador. 3. **Costo:** gratis, sin claves, consumo nulo. 4. **Licencia:** MIT, permite monetizar. 5. **Riesgos.** Leído: **retirado desde agosto de 2026, sin mantenimiento**; una dependencia se baja sin versión fija; **pone una marca de agua inaudible de voz artificial en cada audio**. 6. **Se pisa con:** la voz B. 7. **Estética:** habla español y tiene un modelo latinoamericano (es-mx); no vi variante rioplatense.
**Motivo:** abandonado. Falta elegir otro repuesto; mientras tanto, conviene tener copia del modelo y de la referencia de la voz B.

### 20. edenfunf/reelmimic
Commit `0c3bfa108fbd1eb096756d7e863c85240aec08fa`.
1. **Paso:** escenas y montaje. 2. **PC.** Leído: probado sobre todo en Windows. 3. **Costo:** gratis; consumo **muy alto**, hasta 6 agentes y de 1 a 3,5 horas por video. 4. **Licencia:** MIT, permite monetizar. 5. **Riesgos:** corre con permisos amplios; paquetes sin versión fija. 6. **Se pisa con:** OpenMontage. 7. **Estética:** solo animación 2D, **no trabaja con filmación real**.
**Motivo:** lo contrario de la ficha 1.

### 21. NiazMorshed2007/reanimate
Commit `3f7a55a2986a84ca2173e86ee9127eefe31d046d`.
1. **Paso:** copia animaciones de páginas web. 2. **PC.** Leído: Windows sin probar. 3. **Costo:** gratis; consumo alto, de 2 a 5 vueltas. 4. **Licencia:** MIT; no da derecho sobre la animación copiada. 5. **Riesgos:** dos días de actividad en total. 6. **Se pisa con:** Remotion y HyperFrames. 7. **Estética:** animación de sitio web, ajena.
**Motivo:** no resuelve ningún paso.

### 22. JensHeitmann/youtube-to-agent
Commit `218d3c788366429883a6947d6b716c2170026769`.
1. **Paso:** ninguno; arma agentes a partir de videos de YouTube. 2. **PC.** Leído: Mac o Linux. 3. **Costo:** gratis; consumo alto. 4. **Licencia:** MIT. 5. **Riesgos:** instala siempre la última versión si no se le indica otra; sin telemetría. 6. **Se pisa con:** nadie. 7. **Estética:** no aplica.
**Motivo:** no hace videos.

### 23. mattpocock/skills
Commit `688f28b1fffc493a91d0d92f4a41ec1a8a853194`.
1. **Paso:** ninguno; hábitos de programación. 2. **PC:** instrucciones. 3. **Costo:** gratis; consumo medio. 4. **Licencia:** MIT. 5. **Riesgos.** Leído: el complemento se actualiza solo; choca con "versión fija". 6. **Se pisa con:** gstack, pstack y habilidades que ya tenemos. 7. **Estética:** no aplica.
**Motivo:** el taller es chico.

### 24. garrytan/gstack
Commit `5e799b65190b66681baa41d6810e049fb21b4ea0`.
1. **Paso:** ninguno; equipo de programación. 2. **PC.** Leído: Windows con Git, Bun y Node. 3. **Costo:** gratis; consumo alto. 4. **Licencia:** MIT. 5. **Riesgos.** Leído: telemetría apagada, pero la revisión con un segundo modelo viene prendida y manda código. 6. **Se pisa con:** mattpocock y pstack. 7. **Estética:** no aplica.
**Motivo:** demasiado para lo que programamos.

### 25. backnotprop/pstack
Commit `8b6f0a1f7f2bb11009816b76701f03ed5ebb56c7`.
1. **Paso:** ninguno; copia adaptada de habilidades de Cursor. 2. **PC:** instrucciones. 3. **Costo:** gratis; consumo medio o alto. 4. **Licencia:** MIT. 5. **Riesgos:** es un espejo de otro repo. 6. **Se pisa con:** los dos anteriores; su `unslop`, por el nombre, con humanizer. 7. **Estética:** no aplica.
**Motivo:** repetido.

### 26. apify/apify-mcp-server
Commit `f55e411d1496efe60e01338866b402d18da352ab`.
1. **Paso:** datos y métricas; extrae información de sitios. 2. **PC:** corre en la nube de Apify. 3. **Costo.** Leído: cuenta y clave; 5 dólares gratis por mes y después **se paga por uso**. Consumo medio. 4. **Licencia:** MIT; no da derecho sobre lo extraído. 5. **Riesgos.** Leído: telemetría prendida por defecto. 6. **Se pisa con:** xurl para métricas. 7. **Estética:** no aplica.
**Motivo:** cuesta plata y no hace falta.

### 27. Acly/MobileSAM (instalado el 29/12/2026, con el OK de Agus)
1. **Paso:** rastreos; separa el objeto del fondo. 2. **PC:** 45 MB, cerca de 1 segundo por foto, sin placa. 3. **Costo:** gratis, sin Claude. 4. **Licencia:** MIT. 5. **Versión fija:** `0d3b403339b4674a82493d5e97964dd78089ddc8`, en `herramientas/modelos/mobilesam/` (fuera de Git). 6. **Se pisa con:** el recorte por color, que queda de repuesto si falta la carpeta.
**Prueba:** 8 objetos, mismo rectángulo: MobileSAM 8 bien; el método anterior, 4. Juicio de Claude a ojo. Sin probar en filmaciones.

## 5. Convivencia con OpenMontage

OpenMontage suma, no reemplaza. Donde los dos hacen lo mismo, **seguimos con lo nuestro** (criterio del 25/12/2026). Por ahora solo entra su buscador; las demás "Prueba A/B" quedan escritas y en espera.

| Paso | Qué tenemos | Qué aporta OpenMontage | Cómo conviven |
|---|---|---|---|
| Guion | Notas de Agus, reglas y verificación con fuentes | Investigación y propuesta de guion | Manda lo nuestro. OpenMontage recibe el guion aprobado. |
| Guion gráfico | `escenas.json`, sin programa todavía | Lista de tomas con búsquedas y un tablero local (Backlot) | `escenas.json` es el original; el tablero, solo para mirar. **Prueba A/B.** |
| Voz | Voz B y control de finales (`pit.py`) | Piper gratis y servicios pagos | Solo voz B. Entra como audio ya terminado. Sin comparación. |
| Búsqueda de archivo | Búsqueda manual en Internet Archive, Wikimedia y Biblioteca del Congreso | Buscador programado con esas tres y más | Un solo buscador (sección 6). **Prueba A/B.** |
| Catálogo | `biblioteca/indice.csv` | Índice propio, sin fecha real | Manda `indice.csv`. Todo entra ahí. |
| Cortar tomas | PySceneDetect anotado | Detector que usa PySceneDetect si está | Se complementan. |
| Agrandar | video2x anotado (Vulkan) | Real-ESRGAN, pensado para NVIDIA | video2x primero, por la placa. Quedan los dos. **Prueba A/B** si hace falta. |
| Color y grano | `prueba3/`: blanco y negro, rojo, grano | Corrección de color pareja | Última pasada, siempre la nuestra. **Prueba A/B** solo del emparejado previo. |
| Dibujo y línea | `prueba3/` y perfect-freehand | `ink-theater`, muñecos a tinta | Solo lo nuestro en los videos. `ink-theater` queda apagado, como repuesto. |
| Subtítulos | faster-whisper y whisperX anotado | Transcriptor con faster-whisper, generador y quemado | Texto siempre del guion aprobado, sin palabra por palabra. **Prueba A/B.** |
| Música | real-music | Freesound, Pixabay Music y carpeta propia | Primero real-music. Lo demás, con licencia por tema. **Prueba A/B.** |
| Efectos | SoundKit anotado | Freesound | Quedan los dos. **Prueba A/B.** |
| Montaje | FFmpeg y `prueba3/` | FFmpeg y Remotion, según lista de cortes | **Prueba A/B.** |
| Mezcla | FFmpeg y pyloudnorm | Mezclador con FFmpeg | Quedan los dos. **Prueba A/B.** |
| Control | `pit.py` y revisión visual | Archivo, cuadros, audio, negros y subtítulos | Se suman: el video pasa los dos. |
| Proceso | n8n y `estado.json` | Claude dirige las etapas | Manda n8n. Se llaman herramientas sueltas de OpenMontage. **Ver conflicto 1.** |
| Subida y métricas | xurl | No lo vi en lo que leí | Lo nuestro. |

`prueba3/` es base, no producto: `snd3.py` hace sonido de lápiz y `r2.py` tiene el mapa que se parte y ladrillos que caen. Eso está prohibido y no se reutiliza.

### Funciones pagas: apagadas
Se apagan **no cargando la clave**, y además poniendo el presupuesto en `cap` con tope 0. De fábrica viene en `warn`, que avisa pero no frena, con 10 dólares.
- **Video e imagen con IA:** fal, Kling, Runway, Pika, LTX, MiniMax, Replicate, Higgsfield, Google Imagen y Veo, OpenAI, xAI, Ark, Volcengine, BFL, Bria, Ideogram, Atlas, HeyGen y similares. Quedan apagadas también por estética.
- **Voz:** ElevenLabs, Google, OpenAI, Azure, Cartesia, Inworld, Fish, Doubao, DashScope.
- **Música con IA:** Suno y similares. **3D:** Meshy, Tencent.
- **Regla:** si una función pide una clave que no está en la lista gratuita, no se usa.
- **Claves gratuitas permitidas:** Pexels, Pixabay, Unsplash y Freesound. NARA (archivo nacional de EE. UU.) da una por correo. Las pide y las carga Agus, en el almacén de credenciales.

## 6. Buscador único de archivo (diseño, sin programar)

**Orden**
1. `biblioteca/`, por `indice.csv`.
2. OpenMontage. Para temas históricos: Archive.org, Biblioteca del Congreso, Wikimedia, NASA y NARA. Pexels, Pixabay y Unsplash van al final, solo si no hay archivo real.
3. Lo nuestro que OpenMontage no cubre:
   - Internet Archive fuera de las tres colecciones que consulta OpenMontage (Prelinger, películas abiertas y filmaciones caseras), y sus fotos.
   - Fuentes argentinas. Supuesto: Archivo General de la Nación. Falta revisar acceso y condiciones.
   - La Biblioteca del Congreso **ya está cubierta**. La búsqueda nuestra queda como repuesto y para comparar.

4. Internet en general: notas periodísticas, posteos, videos y fotos (pedido de Agus, 25/12/2026).

**Material de internet: dos usos distintos**

*Como fuente de un dato:*
- Nota periodística: sirve, con medio, fecha y enlace. Un dato fuerte pide una segunda fuente.
- Posteo, video o foto: prueba que alguien lo dijo o lo mostró, no que sea cierto.
- Se guarda una captura, porque pueden borrarlo.

*Como imagen en pantalla:* que esté en internet no la hace libre. Cada pieza lleva uno de estos estados:

| Estado | Qué es | Va al video |
|---|---|---|
| `libre` | Dominio público o licencia que permite uso comercial | Sí |
| `de tercero` | Tiene dueño y no hay permiso: tapa de diario, posteo, foto, tramo de video | Solo si el guion habla de esa pieza, breve, con crédito en pantalla y con el OK de Agus en cada una |
| `a verificar` | No se sabe de quién es | No |

Supuesto, sin asesoramiento legal: citar una pieza para comentarla tiene más respaldo que usarla de relleno, pero no evita un reclamo en X. Para relleno, solo `libre`.

**Al guardar**
- Todo entra en `biblioteca/` y en `indice.csv`, venga de donde venga.
- **Duplicados:** primero por fuente e identificador, después por huella del archivo y al final por parecido de cuadros, para encontrar la misma toma en dos sitios.
- **Licencia:** se lee de la ficha original de cada pieza. Si no figura o es dudosa, queda `a verificar` y **no puede ir al video**. Si tiene dueño conocido, queda `de tercero`.
- **Fecha real:** se lee de la ficha original. Sin fecha comprobada, `sin fecha`; no se estima.
- **Época:** `sí`, `no` o `sin dato`, comparando con el año del que habla la frase. Si es `no`, se avisa en el guion gráfico.
- **IA:** toda pieza de Pixabay se revisa a mano. El propio OpenMontage dice que ahí hay muchos videos hechos con IA y su buscador no los filtra.

**Columnas nuevas propuestas** para `indice.csv`: `fuente_id`, `huella`, `epoca`, `licencia_estado`. No las agregué todavía.

**Lo que hay que programar:** el buscador de OpenMontage no entrega la fecha en sus resultados. Hace falta un programa chico que use sus conectores y complete fecha y licencia desde cada ficha.

## 7. Conflictos

1. **Quién dirige.** OpenMontage pone a Claude al mando y pide que toda producción pase por su proceso, sin programas sueltos. Nosotros usamos n8n y programas fijos para gastar poco. Propuesta: usar sus herramientas de a una. **Resuelto:** se mantiene n8n; de OpenMontage entra solo el buscador.
2. **Remotion y HyperFrames.** CLAUDE.md dice uno, no los dos. OpenMontage trae los dos y el proceso documental obliga a Remotion. **Resuelto por ahora:** no usamos su proceso documental, así que no hace falta ninguno. Si más adelante hace falta uno, se elige con una prueba.
3. **Versiones.** Nuestra regla pide fijarlas; OpenMontage las deja abiertas. Hay que congelar la lista completa al instalar.
4. **Biblioteca del Congreso.** No era exclusiva nuestra.
5. **Fecha real.** OpenMontage no la guarda en su índice.
6. **Licencias de Archive.org.** Si la pieza no trae licencia, OpenMontage la deduce por la colección. Para nosotros eso queda `a verificar`.
7. **Pixabay** mezcla filmación real con videos de IA.
8. **Unsplash** pide usar la imagen desde su dirección, según el propio conector. Puede chocar con guardar todo en `biblioteca/`. Queda última hasta leer sus condiciones.
9. **Placa.** CLIP y el agrandador buscan NVIDIA; acá irían por procesador. **Resuelto:** esas funciones quedan apagadas y el montaje sigue siendo el nuestro.
10. **Estética.** Música y frase final obligatorias, subtítulos palabra por palabra y animación con resorte: se piden apagados desde el principio.
11. **Claves de X.** xurl las guarda en un archivo propio, no en el almacén de credenciales.
12. **scrapreel.** Resuelto: es el de Knowasiak (Agus, 25/12/2026).
13. **Voz de repuesto.** Chatterbox está abandonado y no queda otro candidato.

## 8. Pruebas cortas (listas, sin correr)

**Orden vigente:** buscador de archivo, trazo y música. Las demás esperan.

**Base común**
- Texto: 30 segundos, unas 75 palabras, del primer guion aprobado. Datos con fuente. Se congela antes de empezar.
- Audio: voz B, una sola toma, aprobada con `pit.py`. El mismo archivo para todas.
- Referencia a igualar: `pruebas/Prueba de estetica 3.mp4`.
- Salida: 1920x1080, mismos cuadros por segundo, mismo codificador y mismo volumen.
- Se instala de a uno, con versión fija y OK de Agus.
- Se anota: minutos de máquina, minutos de Agus, consumo de Claude (tokens de la sesión), errores y correcciones.

Los topes de abajo son propuestas mías; Agus los puede cambiar antes de empezar.

| Repo | Prueba | Qué medir | Se adopta si |
|---|---|---|---|
| OpenMontage | Solo el buscador, contra la búsqueda a mano (sección 9). Subtítulos, montaje y video completo quedan en espera. | Lo común, más las medidas de archivo | Agus lo elige a ciegas en al menos un paso, sin gastar plata y sin material de licencia dudosa. Se adopta solo ese paso. |
| perfect-freehand | El mismo video, con la línea conectora y dos dibujos, contra el trazo de `prueba3/`. | Tiempo por segundo de video, correcciones y si parece hecho a mano | Agus lo elige a ciegas y dibujar los 30 s tarda menos de 5 minutos. |
| humanizer rioplatense | El texto de 30 s y un post, con y sin la pasada; las dos versiones leídas por la voz B. | Datos cambiados, giros sacados, cambios que Agus deshace y consumo | Cero datos cambiados, Agus prefiere esa versión y deshace menos de 1 de cada 5 cambios. |
| real-music | El mismo video, con un tema de real-music y con uno de OpenMontage. | Tiempo, si la voz se entiende, licencia y correcciones | Agus lo elige, no tapa la voz y cada instrumento tiene licencia clara. |

## 9. Comparación a ciegas: OpenMontage contra lo nuestro

**Condiciones**
1. Mismo guion, misma voz B y mismas reglas de estética.
2. De a un paso, con todo lo demás igual. Por ahora, solo búsqueda. En espera: subtítulos, montaje, los otros marcados "Prueba A/B" y un video completo con cada una.
3. Mismo límite de tiempo y de correcciones para las dos. El que corrige aplica el mismo pedido a ambas.

**Qué se mide**

| Medida | Cómo |
|---|---|
| Tiempo | Reloj de cada paso en esta PC, sin juegos abiertos. La instalación va aparte. |
| Consumo de Claude | Tokens de una sesión nueva por opción |
| Errores | Fallas y repeticiones |
| Correcciones | Pedidos hasta quedar aprobado |
| Archivo: corresponde | Imágenes que muestran lo que dice la frase, sobre el total |
| Archivo: época | Imágenes de la época, sobre el total; `sin fecha` cuenta como no |
| Archivo: licencia | Imágenes con licencia clara en su ficha, sobre el total |

**Cómo se mantiene a ciegas**
1. Un programa sortea para cada paso cuál es A y cuál es B. No muestra el resultado.
2. La clave se guarda en `pruebas/ab/<fecha>-<paso>/clave.json`. Los videos van en la misma carpeta como `A.mp4` y `B.mp4`, con el mismo formato y sin datos internos que los delaten.
3. A Agus se le entregan solo A y B. Mientras no elija, no se mencionan nombres, tiempos ni medidas.
4. Agus elige y dice por qué. La elección se guarda en `eleccion.md` **antes** de abrir la clave.
5. Recién ahí se muestran la clave, la tabla de medidas y mi recomendación.

**Qué pesa, en orden**
1. Que no parezca hecho por IA.
2. Que la imagen corresponda a la frase.
3. Licencia clara.
4. Tiempo.
5. Consumo.

Si una gana un paso y la otra gana otro, se combinan. La que pierde queda como repuesto.

**Ganadores**

| Paso | Fecha | Ganador | Motivo | Repuesto |
|---|---|---|---|---|
| Búsqueda de archivo | | | | |
| Subtítulos | | | | |
| Montaje | | | | |
| Guion gráfico | | | | |
| Música | | | | |
| Efectos | | | | |
| Mezcla | | | | |
| Video completo | | | | |
