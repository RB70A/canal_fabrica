# Hermes y su cerebro

**Modo de prueba desde el 30/12/2026. Nada de esto está conectado a X.**

## Cómo se usa
- Acceso directo «Hermes» en el escritorio de Agus, o `.venv\Scripts\python.exe taller\hermes\hermes.py`. Tarda cerca de un minuto en abrir.
- `hermes.py publicar`: le pide que publique el que sigue, sin charla.
- `taller\publicar.py ver`: qué videos están listos y por qué los otros no. No usa Hermes.
- Al salir se ve lo que pasó de verdad, leído de lo que anotó el sistema y no de lo que dice Hermes.
- Si está cargada la clave de Claude, usa Claude. Si no, usa el modelo local. `hermes.py local` y `hermes.py publicar local` fuerzan el local.
- No abre si Docker está apagado. Con el modelo local, tampoco si hay un programa a pantalla completa o si la fábrica está trabajando: ocupa 4,3 GB de la placa, y la fábrica la necesita para la voz.

## Claude por API (armado el 30/12/2026; probado solo con un Claude simulado, falta la clave real)
- Modelo: Haiku 5.5 (`claude-haiku-5-5`), con esfuerzo bajo (Agus, 30/12/2026). Se cambia en `MODELO`, en `puente.py`. Precio por millón de tokens de entrada y salida, en USD: Opus 5.6, 4 y 20; Sonnet 5.6, 2 y 10; Haiku 5.5, 0,10 y 0,50.
- La clave la carga Agus con `taller\claves.py claude`. Queda en el Administrador de credenciales de Windows y nunca entra al contenedor: Hermes recibe una de un solo uso que solo sirve en `puente.py` (puerto 8767, solo en esta PC y solo mientras está abierto).
- El puente deja pasar solo mensajes para ese modelo. Frena las herramientas de internet de Claude, 30 pedidos por apertura como máximo y 8.000 tokens de respuesta por pedido. Al cerrar, dice cuántos pedidos hubo. El tope de plata de verdad se pone en la consola de Claude.
- Crédito mensual de la suscripción para la API: Max, 100 USD; Ultra, 200; Free y Pro, nada. Se activa en claude.ai, Settings > Billing > API credits. No se acumula y no cubre Claude Code, así que la fábrica (`claude -p`) sigue usando la suscripción. Sin saldo comprado, al agotarse los pedidos se frenan. (platform.claude.com/docs/en/about-claude/api-credits-for-subscribers, 30/12/2026.)

## Cómo está armado
- `taller/publicar.py` controla y simula. No tiene claves ni código para salir a internet.
- Hermes ve una sola herramienta, `publicar_siguiente`, que no recibe datos. El sistema elige el video más viejo que esté listo, con su texto aprobado.
- La puerta (puerto 8766) escucha solo en esta PC y vive mientras Hermes está abierto. La clave es nueva cada vez y no se guarda. No sirve para el servicio de la fábrica.
- Un video está listo si Agus aprobó el video y el texto, si el armado, la música, el control final y el post son de ese guion, y si el archivo no cambió después de aprobado.
- La simulación queda en `videos/…/publicacion-prueba.json`. No toca `estado.json`. Repetirla no duplica nada; para simular de nuevo, borrar ese archivo.
- El contenedor arranca en blanco cada vez, sin los servicios de fábrica: actualizaban complementos solos desde internet. No resuelve direcciones de internet, aunque una IP escrita a mano todavía responde. Hermes no tiene con qué pedirla.

## Falta para publicar de verdad
- Cuenta de desarrollador de X con saldo y claves, que carga Agus en el almacén de credenciales.
- El archivo de Favaloro pesa 1157 MB. X acepta 512 MB y 20 minutos sin Premium, 16 GB y 6 horas con Premium (docs.x.com, 30/12/2026). O Premium, o una copia más liviana para subir.
- El código que sube, y la comprobación en X de que el video quedó publicado una sola vez.
- Las métricas y que n8n llame a este paso: `publicar` y `metricas` siguen sin conectar en `servicio.py`.


## Modelo local (probado el 24/12/2026 en esta PC)
- Huihui-Qwen3.5-4B-abliterated, i1-Q4_K_M, licencia Apache 2.0, de mradermacher (Hugging Face), versión d9b9a9650c8c52635ab327bb8ceea77bc705e6d7.
- Huella sha256: 7271e08993f5dbaf9c8fcdaf727c0fb2e42c21beea0d1f27e2a943bed4e81b64. Coincide.
- Motor: llama.cpp b12969 con Vulkan, en la RX 5500 XT, contexto de 64.000. Prende con `modelo.ps1`, solo en 127.0.0.1:8081.
- Medido: listo en unos 9 s, 34,8 tokens por segundo, 4,3 GB de memoria de la placa, 3 de 3 llamadas a herramienta correctas (prueba chica).
- Dijo mal qué busca un arancel: no usarlo para escribir ni verificar.
- No tiene rechazos de fábrica: tampoco se niega ante una orden escondida en un texto ajeno. Por eso no lleva claves ni acceso libre.
- No prenderlo con un juego abierto.

## Hermes 1.1.1 (probado el 24/12/2026 en Docker)
- `compose.yml` y `config.yaml`: sin puertos, sin carpetas de la PC salvo sus tres archivos de configuración en solo lectura, sin claves. Imagen de 5,9 GB.
- `arranque.sh` copia la configuración. Quedan activas `todo`, `clarify` y `publicar_siguiente`.
- Con el modelo local, el primer arranque pasó de 60 s; los siguientes, unos 30 s por pedido.
- `hermes chat` levanta un servicio propio que escucha solo dentro del contenedor.
- **Miente sobre lo que hizo.** Se le pidió crear un archivo: no pudo, porque no tiene con qué, pero contestó que lo había creado. Nunca dar por hecho algo porque Hermes lo dice: el servicio local tiene que comprobar en X que el video esté publicado.
- El 30/12/2026, al simular, contestó «Se publicó en X» aunque la herramienta decía que no. Por eso el resultado se lee del sistema.
