# Docker y n8n: qué falta para arrancar

1. **BIOS (Agus):** reiniciar, apretar Supr, y entrar a M.I.T. > Advanced Frequency Settings > Advanced CPU Core Settings > SVM Mode > Enabled. Guardar con F10. El nombre del menú puede variar un poco según la versión.
2. **WSL2:** `wsl --install --no-distribution`, con administrador y reinicio.
3. **Docker Desktop:** instalador oficial de docker.com, 620 MB. Datos en D:.
4. **n8n:** `docker compose -f taller/n8n/compose.yml up -d`

## Decisiones
- Versión fija 3.7.6, la estable al 24/12/2026.
- Puerto cerrado a esta PC. Tope de memoria de 1 GB para no molestar a los juegos.
- El disparador de Telegram de n8n necesita una dirección pública. Como no abrimos puertos, n8n va a preguntarle a Telegram cada tanto si hay respuesta. Falta armarlo y probarlo.
- La clave de cifrado de n8n vive en el volumen `canal_n8n_data`: la copia de seguridad tiene que incluirlo.

Fuentes: https://docs.n8n.io/deploy/host-n8n/install-options/install-with-docker y https://docs.docker.com/desktop/setup/install/windows-install/

## Estado
- 24/12/2026: Agus va a prender SVM Mode en la BIOS. Al volver: comprobar la virtualización, activar WSL2 y seguir con Docker.
- 24/12/2026: virtualización prendida y funciones de WSL2 activadas; falta reiniciar. Instalador de Docker 4.103.0 en `herramientas/docker/`, firma válida. Agus aceptó los términos de Docker por chat. Al volver: terminar WSL2, instalar Docker con datos en D: y arrancar n8n.
