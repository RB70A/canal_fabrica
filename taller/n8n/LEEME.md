# Docker y n8n: cómo se instaló

1. **BIOS (Agus):** reiniciar, apretar Supr, y entrar a M.I.T. > Advanced Frequency Settings > Advanced CPU Core Settings > SVM Mode > Enabled. Guardar con F10. El nombre del menú puede variar un poco según la versión.
2. **WSL2:** `wsl --install --no-distribution`, con administrador y reinicio.
3. **Docker Desktop:** `taller/instalar-docker.ps1` (sin administrador, datos en D:).
4. **n8n:** `docker compose -f taller/n8n/compose.yml up -d`

## Decisiones
- Versión fija 3.7.6, la estable al 24/12/2026.
- Puerto cerrado a esta PC. Tope de memoria de 1 GB para no molestar a los juegos.
- El disparador de Telegram de n8n necesita una dirección pública. Como no abrimos puertos, n8n va a preguntarle a Telegram cada tanto si hay respuesta. Falta armarlo y probarlo.
- La clave de cifrado de n8n vive en el volumen `canal_n8n_data`: la copia de seguridad tiene que incluirlo.
- Nodos de la comunidad: habilitados todos, también los no verificados por n8n (decisión de Agus, 24/12/2026). Son código de terceros que corre junto a las claves de X y Telegram: antes de instalar uno se lee su código y se fija la versión.

## Para la fase 4: control de escritura
Después de `guion` y antes de `voz`, y también antes de `publicar`, va el control de `fichas/reglas-escritura.md`. n8n solo pide la acción y lee el resultado: pasa, vuelve a escribir (hasta dos veces) o `frenado` con aviso. Las reglas no se pegan dentro de los nodos.

El programa ya está: `taller/control_escritura.py` (27/12/2026). n8n mira cómo termina: 0 pasa, 2 decide Agus, 3 frenado, 1 error, y en ese caso se reintenta más tarde. Lo llama el servicio local (`taller/servicio.py`, 28/12/2026). Antes de `voz`, el servicio tiene que volver a correrlo: si el texto no cambió, responde al instante y sin gasto; si cambió, lo revisa de nuevo.

Fuentes: https://docs.n8n.io/deploy/host-n8n/install-options/install-with-docker y https://docs.docker.com/desktop/setup/install/windows-install/

## Estado
- 24/12/2026: Agus va a prender SVM Mode en la BIOS. Al volver: comprobar la virtualización, activar WSL2 y seguir con Docker.
- 24/12/2026: virtualización prendida y funciones de WSL2 activadas; falta reiniciar. Instalador de Docker 4.103.0 en `herramientas/docker/`, firma válida. Agus aceptó los términos de Docker por chat. Al volver: terminar WSL2, instalar Docker con datos en D: y arrancar n8n.
- 24/12/2026: **instalado y probado.** WSL2 3.0.5, Docker 4.103.0 y n8n 3.7.6. n8n conserva su clave al borrar y recrear el contenedor; desde la IP de la red local no responde.
- La memoria que Windows le ve ocupada a WSL2 llegó a 4 GB, el tope puesto en `.wslconfig`, aunque n8n usa unos 500 MB. Antes de jugar: `docker desktop stop` y después `wsl --shutdown`; sin lo segundo quedó 1,2 GB ocupado.
- No aparece en el arranque automático de Windows: hay que abrir Docker Desktop, y n8n arranca con él (falta comprobarlo tras un reinicio).
- La primera vez n8n prepara su base: no reiniciarlo hasta que `/healthz/readiness` dé 200.
- Cuenta de dueño creada por Agus el 24/12/2026; sobrevivió a recrear el contenedor.
- 28/12/2026: n8n estaba vacío. Se importó "Canal: proceso completo (maqueta)" (`proceso-canal.json`, lo arma `armar_proceso.py`). Los pasos no hacen nada todavía; corrió bien de punta a punta por el camino del sí. Volver a importarla pisa los cambios hechos en n8n. Es solo el dibujo del proceso entero; lo que ya trabaja de verdad es el flujo de abajo.

## Primer tramo real: de la idea al guion (28/12/2026)
- Flujo «Canal 1: de la idea al guion» (`1-idea-a-guion.json`, lo arma `armar_guion.py`), con formularios. **Archivado el 29/12/2026**, igual que la maqueta: el único que trabaja es «Fábrica de videos».
- Servicio local: `.venv/Scripts/python.exe taller/servicio.py`. Tiene que estar prendido. **Todavía no arranca solo con Windows.** Escucha en 127.0.0.1:8765; n8n lo ve como `host.docker.internal:8765`.
- Clave: `herramientas/servicio/clave.txt`, fuera de Git. En n8n está cifrada como «Servicio local del canal». Con una clave mala responde 401.
- Acciones que funcionan: ideas, guion, control_guion, verificar, corregir, aprobar_guion. Las demás responden que no están conectadas.
- Claude corre sin ver el proyecto ni escribir archivos: solo busca y lee páginas. Los archivos los escribe el servicio.
- Cada paso guarda en `estado.json`. Si algo se corta, se abre el formulario de nuevo y se elige la misma idea: no vuelve a escribir el guion ni a verificar un texto que no cambió.
- Reimportar pisa los cambios hechos en n8n. Después de importar: `n8n publish:workflow --id=canalguion000001` y reiniciar el contenedor.

## Manejo desde Obsidian (pedido de Agus, 28/12/2026)
- Flujo «Fábrica de videos» (`2-obsidian.json`, lo arma `armar_obsidian.py`, id `canalobsidian001`). Cada minuto pide `pendientes` al servicio y llama a Claude solo si hay algo para crear.
- Una nota cuenta solo si está en su carpeta: ideas en `ideas/`, guiones en `guiones/`.
- Se decide solo por Telegram (28/12/2026): las notas ya no llevan casillas. Los cambios de un guion se escriben en Obsidian, en «Tus notas», y el bot nunca manda el guion entero. Lo decidido queda en `estado.json` (`pedido`, `pospuesto`, `canal`, `decisiones`) y, para las ideas, en `herramientas/servicio/ideas.json`.
- `guiones/Canales.md` (la edita Agus) une cada canal con su guía de `fichas/lineas/`. Canal sin guía: no avanza.
- La cabecera de cada guía dice `orientada_a` y a dónde sale cada formato (`ensayo`, `clip`). El flujo tiene un nodo por guía y desde ahí reparte a X, YouTube, Instagram y TikTok. Los destinos están sin conectar: no publican.
- Al sumar una guía: correr `armar_obsidian.py`, importar, `n8n publish:workflow --id=canalobsidian001` y reiniciar el contenedor. Si solo cambian los destinos de una guía, no hace falta.
- «estado» en el bot muestra guiones e ideas con botones: escribir guion, aprobar, corregir con mis notas, dejar para después, retomar y cambiar canal. Si Telegram no anda, `#guion` en una idea sigue sirviendo. El estado general está también en `guiones/Canal.md`, que escribe el sistema.
- Fuentes (28/12/2026): lo sabido no pide fuente; el botón «Aprobar sin fuente» aparece, solo para Agus, cuando un guion se frena por eso, y lo aceptado queda en `estado.json`; `guiones/Fuentes vetadas.md` es la lista negra de Agus.
- Si el texto cambia después de tocar un botón, el pedido no corre y el bot manda el guion de nuevo.
- Hace una tarea por vez. Si una frase queda sin fuente, frena y avisa sin gastar otra corrección: el bot lista solo esas frases. «Aprobar sin fuente» las acepta al instante, sin Claude, y el guion queda esperando el «Aprobar». Por estilo, Claude corrige solo hasta dos veces. Si Agus editó el texto, no lo reescribe: solo lo revisa.
- Si algo falla, reintenta a la media hora, cinco veces como máximo, y lo anota en `Canal.md`. Si se corta la luz, retoma a los 40 minutos.
- Un video pospuesto, o con `espera` en su `estado.json` no se toca.
- La estructura del guion sale de la guía de su canal. Si el canal cambia después de escrito, el guion se frena y se adapta con el botón «Adaptarlo al canal».
- Guion aprobado: sigue solo con «Generar la voz» (`taller/voz.py`, en esta PC, sin Claude) y «Armar las escenas» (`taller/escenas.py`, una llamada a Opus, dos si no pasa el control). El resultado queda en `guiones/escenas/`. La voz espera si hay un programa a pantalla completa.
- Después sigue «Buscar y elegir el archivo» (`taller/archivo.py`): busca en Wikimedia Commons, Internet Archive y Openverse, solo material libre; captura las fuentes del guion con Edge; Sonnet mira láminas y elige, sin preguntar nada. Deja `archivo.json`, `material.csv`, una fila por archivo en `biblioteca/indice.csv` y la lámina en `guiones/escenas/`. Commons corta si se le pide más de uno por segundo: por eso tarda varios minutos, sin gastar Claude.
- Dónde se busca: `fichas/archivos.md`. Claude elige hasta dos archivos por escena en la misma llamada que arma las escenas; el programa busca primero ahí y después en general. Un renglón nuevo en la tabla se usa solo, si está en Commons, Internet Archive o Wellcome.
- «Elegir la música» (`taller/musica.py`): apenas están las escenas, elige sola la música en `biblioteca/musica/indice.csv`, con lo que Claude pidió siguiendo la guía de estilo. No le pregunta nada a Agus. Lo elegido queda en `musica.json`, en la carpeta del video.
- «Poner la música»: con el video armado, mezcla la música elegida, suma los sonidos del tema en las pausas y anota el crédito en `post.md`. Deja `render/video-musica.mp4`.
- Sumar temas al catálogo: `taller/musica.py catalogo 60` (Incompetech, CC BY 4.0).
- «Armar el video» (`taller/armado.py`): dibuja con la estética del video de juguetes, por partes de 12 segundos, cinco a la vez y con prioridad baja. Con un juego abierto no empieza partes nuevas; si se corta, sigue desde la parte que faltaba. Claude interviene en dos llamadas a Sonnet: los dibujos y dónde está el objeto que se calca. El texto de los documentos lo lee Windows (`taller/ocr.ps1`), gratis. Deja `render/video.mp4` en alta calidad y `render/video-celular.mp4`, que es la que manda el bot.
- Personas, documentos y banco (28/12/2026): toda persona nombrada se busca aparte, en Commons e Internet Archive; si no tiene foto libre, se recorta la de la nota citada, y si tampoco hay, va el papel con su nombre. De cada documento, Claude elige el pasaje sobre el texto leído por Windows, y un pasaje no se usa dos veces. Las filmaciones salen de un banco de hasta 20 películas, de las que se miran 24 cuadros.
- «Control de las imágenes» y «Control final» (`taller/control.py`, acción `control`, 28/12/2026): **nada le llega a Agus sin pasarlos.** El primero va antes de armar: cuenta escenas vacías y filmaciones, y Sonnet mira un cuadro de cada toma con la línea editorial de la guía. Las malas se buscan de nuevo, tres vueltas como máximo. El segundo mide el archivo terminado: duración, volumen, tramos negros y silencios. Si no pasa, el estado queda en `control` y el bot manda el motivo, sin el video, con «Rehacer lo que falló» y «Seguir igual», solo para Agus. Lo que vio queda en la carpeta `control/` del video.
- Época y medios (28/12/2026): «Buscar y elegir el archivo» busca solo en los años del tema, con 10 para cada lado, y suma archivo de medios citado en pantalla: Internet Archive y la carpeta `biblioteca/medios`. El control frena el video si queda una imagen de otra época.
- Barra de avance (`taller/avance.py`, 28/12/2026): un solo mensaje a Agus, sin sonido, que se edita mientras se hace el video. El paso y el porcentaje salen de lo que ya está en el disco. Los porcentajes de cada paso son aproximados y están en `PASOS`. No necesita nodos en n8n; si Telegram falla, el video sigue.
- Los nodos que dicen «Falta» son el resto de la fábrica, dibujado en su lugar. No hacen nada.
- Balance: 5 filmaciones de cada 10 imágenes entre filmaciones y fotos (los documentos van aparte), y de 4 a 8 calcos repartidos entre las dos. Lo controla `balance()` en `taller/escenas.py`.
- Consumo: `herramientas/servicio/consumo.csv` anota cada llamada a Claude para guion, verificación y escenas. Medido el 28/12/2026 con el guion de juguetes: 12.512 tokens de entrada, 15.158 de salida, 108 segundos, 78 escenas. Fue sin pasarle las fuentes; ahora van, así que la entrada es algo mayor.
- Telegram (`taller/telegram.py`): va después de «Avisar en Obsidian», con los botones para decidir. La clave la carga Agus con `.venv\Scripts\python.exe taller\telegram.py clave` y queda en el Administrador de credenciales de Windows, no en n8n. El bot es @canal_private_n8n_bot, con dos personas (28/12/2026).
- Notas nuevas: el bot avisa a los dos cuando llega una idea, o un guion que no escribió el sistema. Espera un minuto sin cambios y no avisa las ediciones. Un guion escrito a mano solo se avisa: el sistema no lo procesa.
- Segunda persona en el bot: Agus escribe «sumar» al bot y le pasa el código; con «sacar» y el nombre, la saca. Los avisos de guiones van a los dos y las fallas técnicas solo a Agus. Quién decidió qué por Telegram queda en `decisiones`, en `estado.json`.
- Fallas: el flujo «Alarma de la fábrica» (`3-alarma.json`, id `canalalarma00001`) avisa si «Fábrica de videos» se corta. La misma falla se avisa una vez por hora como máximo. Si se apaga el servicio no hay aviso, porque es el que manda los mensajes; Windows intenta volver a prenderlo.
- Checklist de n8n: quedó hecho el aviso de errores. Se descartaron el tiempo ahorrado (corre cada minuto y daría un número falso) y el acceso MCP (abre un acceso que no se usa).

## La fábrica sola (29/12/2026)
- Con el video, el bot le manda a Agus dos botones: «Aprobar el video» y «Cambiar una escena». Para cambiar, escribe el minuto y el problema («1:23 ese hospital no es argentino»), un renglón por cambio. Se rehacen solo esas escenas.
- Aprobado el video, la acción `post` escribe el texto y lo manda para copiar. No publica.
- La acción `copia` corre una vez por día y deja un zip en `D:\Copias del canal`. Nada del canal usa C:, tampoco los temporales, que van a `D:\Canal temporal` (Agus, 29/12/2026). Es el mismo disco que el proyecto: si se rompe D:, se pierden los dos. Guarda los últimos 5. No lleva claves, videos armados ni el volumen de n8n: los flujos se rehacen con `armar_obsidian.py`.
- El control de las imágenes no le pregunta nada a Agus. Busca tres veces en internet, después en el archivo propio y, si falta algo, dos veces más en internet. No espera a la madrugada: si aun así faltan imágenes, el video sale con hasta 25 % de dibujos y el aviso dice en qué minutos. Los números están en `taller/archivo.py` (`SIGUE`, `DIBUJO_NORMAL`, `DIBUJO_MAX`, `DIBUJO_ULTIMO`, `HUECOS`) y en `taller/servicio.py` (`VUELTAS_CONTROL`, `PROPIO`).

### Prender
Arrancan solos al iniciar sesión en Windows (`taller/arranque.ps1`; con `-Sacar` se desinstala). Falta probarlo reiniciando la PC. A mano:
1. `docker desktop start`, y minimizar su ventana (pedido de Agus)
2. `Start-ScheduledTask 'Canal Servicio'`

### Apagar
1. `Stop-ScheduledTask 'Canal Servicio'`. 2. `docker desktop stop`. 3. `wsl --shutdown`

## Maqueta de la fábrica terminada (30/12/2026)
- «La fábrica terminada: 3 canales (maqueta)» (`maqueta-3-canales.json`, la arma `armar_maqueta3.py`, id `canalmaqueta0003`): nivel 3, con X; Facebook e Instagram A; YouTube con clips para Shorts, Instagram B y TikTok. Arranca solo a mano y ningún paso hace nada. Se probó en un n8n descartable, sin internet: los 47 pasos corrieron.
- Por pedido de Agus, en este diseño un dato sin fuente no frena: el guion se corrige solo y sigue.
