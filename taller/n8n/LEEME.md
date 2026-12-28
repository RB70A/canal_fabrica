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
- Flujo «Canal 1: de la idea al guion» (`1-idea-a-guion.json`, lo arma `armar_guion.py`), con formularios. **Apagado**: lo reemplaza el de Obsidian.
- Servicio local: `.venv/Scripts/python.exe taller/servicio.py`. Tiene que estar prendido. **Todavía no arranca solo con Windows.** Escucha en 127.0.0.1:8765; n8n lo ve como `host.docker.internal:8765`.
- Clave: `herramientas/servicio/clave.txt`, fuera de Git. En n8n está cifrada como «Servicio local del canal». Con una clave mala responde 401.
- Acciones que funcionan: ideas, guion, control_guion, verificar, corregir, aprobar_guion. Las demás responden que no están conectadas.
- Claude corre sin ver el proyecto ni escribir archivos: solo busca y lee páginas. Los archivos los escribe el servicio.
- Cada paso guarda en `estado.json`. Si algo se corta, se abre el formulario de nuevo y se elige la misma idea: no vuelve a escribir el guion ni a verificar un texto que no cambió.
- Reimportar pisa los cambios hechos en n8n. Después de importar: `n8n publish:workflow --id=canalguion000001` y reiniciar el contenedor.

## Manejo desde Obsidian (pedido de Agus, 28/12/2026)
- Flujo «Canal 2: manejado desde Obsidian» (`2-obsidian.json`, lo arma `armar_obsidian.py`, id `canalobsidian001`). Cada minuto pide `pendientes` al servicio y llama a Claude solo si hay algo para crear.
- Agus pone `#guion` en una idea, y en el guion marca `aprobar` o `corregir`. Los pedidos de cambio van en «Tus notas». El estado general está en `guiones/Canal.md`, que escribe el sistema.
- Hace una tarea por vez. Si un dato queda sin confirmar, Claude corrige solo hasta dos veces y después frena. Si Agus editó el texto, no lo reescribe: solo lo revisa.
- Si algo falla, reintenta a la media hora, cinco veces como máximo, y lo anota en `Canal.md`. Si se corta la luz, retoma a los 40 minutos.
- Un video con `espera` en su `estado.json` no se toca.
- Telegram va después de «Avisar en Obsidian». Falta que Agus cree el bot y cargue la clave en n8n.

### Prender
1. `docker desktop start`
2. `.venv/Scripts/python.exe taller/servicio.py`

### Apagar
1. Parar el servicio. 2. `docker desktop stop`. 3. `wsl --shutdown`
