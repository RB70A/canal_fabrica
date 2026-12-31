# Herramientas instaladas (24/12/2026)
Todo vive en D:, dentro del proyecto. Para usarlas: `. .\taller\entorno.ps1`

| Herramienta | Versión | Para qué | Probada acá |
|---|---|---|---|
| audio.cpp (Vulkan) | 0.9.9 | Voz B en la placa | Sí |
| FFmpeg | 9.1 | Render y mezcla | Sí |
| Python | 3.12.16 | Programas del taller | Sí |
| Librerías de Python | `requirements.txt`, con huellas | Dibujo, tono, subtítulos, música | Tono y subtítulos, sí |
| uv | 0.14.0 | Instalar Python y librerías | Sí |
| Node | 26.15.1 | n8n-mcp y perfect-freehand | Sí |
| perfect-freehand | 1.2.3 | Trazo a mano | Carga y calcula un trazo; falta dibujar |
| n8n-mcp | 2.109.0 | Armar flujos de n8n | Responde; falta conectarlo a n8n |
| xurl | 1.3.4 | Publicar en X | Abre; sin cuenta ni claves |
| real-music | cb36ccb | Música con instrumentos CC0 | Sí: 36 s de música en 12 s |
| WSL2 | 3.0.5 | Motor de Docker | Sí; tope de 4 GB y 4 hilos en `C:\Users\Usuario\.wslconfig` |
| Docker Desktop | 4.103.0 | n8n | Sí: motor 29.10.2, datos en `herramientas/docker/datos` |
| n8n | 3.7.6 | Manejar el proceso | Sí: abre, conserva los datos y está cerrado a esta PC; cuenta creada |
| `taller/servicio.py` | propio | Lo que n8n le puede pedir a la PC | Ideas y guion conectados; faltan voz, video y publicación. Pruebas en `taller/pruebas/test_servicio.py` |
| Syncthing | 2.2.0 | Traer la bóveda del celular y la laptop | Sí, con el celular de Agus: por Wi-Fi y por datos móviles; falta la laptop |

## No instalado, a propósito
- **claude-video-editing-skills (0a0e8a4):** su instalador agrega 95 habilidades y reemplaza las que tengan el mismo nombre. Muchos estilos chocan con la ficha 1. Queda en `herramientas/repos/` como consulta.
- **Lista "sumá solo si hacen falta":** nada por ahora.

## Control de escritura (27/12/2026)
`taller/control_escritura.py`, según `fichas/reglas-escritura.md`. Las opciones están al principio del archivo.

- **Texto del sistema** (`--autor sistema`): corrige hasta dos veces y guarda la versión anterior en `control/`. Si no alcanza, deja el video en `frenado`.
- **Texto de Agus** (`--autor agus`): solo señala. Con `--acepta` queda registrado que lo vio y lo deja así.
- **Gancho (regla 14):** solo en guiones. Revisa la primera oración; no mide en qué segundo entra la voz.
- **Candado:** rechaza una corrección si cambia números, nombres, citas o fuentes. No detecta un cambio en el grado de certeza; eso solo se le pide a Claude.
- **Si Claude no responde o no hay cupo:** no aprueba ni frena; se reintenta.
- **Consumo:** una consulta a Sonnet por revisión, hasta tres por texto. En el guion de juguetes, unos 5.000 tokens de entrada y 1.300 de salida. Si el texto no cambió, no vuelve a consultar.

- **No juzga siempre igual:** revisó dos veces el mismo guion de juguetes; la primera pasó y la segunda señaló el anteúltimo párrafo por repetir lo dicho (regla 13). Lo claro lo detecta; lo dudoso puede variar.

Probado: 37 pruebas automáticas (`python -m unittest discover -s taller/pruebas`) y tres casos con Claude: el guion de juguetes, sin modificarlo; el mismo guion con cuatro vicios agregados salió corregido solo en esos cuatro; un texto hueco quedó frenado y sin tocar. Es poca muestra: falta ver cómo juzga guiones nuevos.

## Voz medida con `voz/pit.py`
Semillas 31, 32 y 33: todas las frases terminan bajando, entre 1,5 y 5,7 semitonos. El reconocimiento de voz entendió el texto completo en las tres.

## Syncthing (bóveda del canal)
- Carpeta compartida: `guiones/`, con el identificador `canal`. Datos y clave en `herramientas/syncthing-datos/`, fuera de Git.
- Configuración: `taller/syncthing_config.py --afuera`. Funciona en casa y afuera, usando los servidores públicos de Syncthing para encontrarse (OK de Agus, 24/12/2026). Las notas viajan cifradas. No abre puertos en el router.
- Firewall y arranque con Windows: `taller/syncthing-permisos.ps1`, aplicado. Solo entra lo que viene de la red local.
- Lo que se borra o cambia desde otro equipo queda guardado 90 días en `herramientas/syncthing-datos/versiones/`.
- Celular emparejado y probado el 24/12/2026. En Syncthing-Fork hay que activar "Ejecutar con datos móviles" y reiniciar la app para que tome el cambio.
- Falta: emparejar la laptop.

## Hermes y su modelo

Instalados y probados el 24/12/2026. Desde el 30/12/2026 Hermes simula la publicación; sigue sin conexión a X. Puede usar Claude por API en lugar del modelo local, falta cargar la clave. Detalle en `taller/hermes/LEEME.md`.
