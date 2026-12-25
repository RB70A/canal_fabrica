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

Fuentes: https://docs.n8n.io/deploy/host-n8n/install-options/install-with-docker y https://docs.docker.com/desktop/setup/install/windows-install/

## Estado
- 24/12/2026: Agus va a prender SVM Mode en la BIOS. Al volver: comprobar la virtualización, activar WSL2 y seguir con Docker.
- 24/12/2026: virtualización prendida y funciones de WSL2 activadas; falta reiniciar. Instalador de Docker 4.103.0 en `herramientas/docker/`, firma válida. Agus aceptó los términos de Docker por chat. Al volver: terminar WSL2, instalar Docker con datos en D: y arrancar n8n.
- 24/12/2026: **instalado y probado.** WSL2 3.0.5, Docker 4.103.0 y n8n 3.7.6. n8n conserva su clave al borrar y recrear el contenedor; desde la IP de la red local no responde.
- La memoria que Windows le ve ocupada a WSL2 llegó a 4 GB, el tope puesto en `.wslconfig`, aunque n8n usa unos 500 MB. Antes de jugar: `docker desktop stop` y después `wsl --shutdown`; sin lo segundo quedó 1,2 GB ocupado.
- No aparece en el arranque automático de Windows: hay que abrir Docker Desktop, y n8n arranca con él (falta comprobarlo tras un reinicio).
- La primera vez n8n prepara su base: no reiniciarlo hasta que `/healthz/readiness` dé 200.
- Cuenta de dueño creada por Agus el 24/12/2026; sobrevivió a recrear el contenedor.
