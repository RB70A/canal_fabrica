# Hermes y su modelo

Guardado para la fase 5. Nada de esto está conectado a X.

## Modelo (probado el 24/12/2026 en esta PC)
- Huihui-Qwen3.5-4B-abliterated, i1-Q4_K_M, licencia Apache 2.0, de mradermacher (Hugging Face), versión d9b9a9650c8c52635ab327bb8ceea77bc705e6d7.
- Huella sha256: 7271e08993f5dbaf9c8fcdaf727c0fb2e42c21beea0d1f27e2a943bed4e81b64. Coincide.
- Motor: llama.cpp b12969 con Vulkan, en la RX 5500 XT, contexto de 64.000. Prende con `modelo.ps1`, solo en 127.0.0.1:8081.
- Medido: listo en unos 9 s, 34,8 tokens por segundo, 4,3 GB de memoria de la placa, 3 de 3 llamadas a herramienta correctas (prueba chica).
- Dijo mal qué busca un arancel: no usarlo para escribir ni verificar.
- No tiene rechazos de fábrica: tampoco se niega ante una orden escondida en un texto ajeno. Por eso no lleva claves ni acceso libre.
- No prenderlo con un juego abierto.

## Hermes 1.1.1 (probado el 24/12/2026 en Docker)
- `compose.yml` y `config.yaml`: sin puertos, sin carpetas de la PC salvo `config.yaml` en solo lectura, sin claves. Imagen de 5,9 GB.
- Hay que copiar `/config-canal.yaml` a `/opt/data/config.yaml` antes de usarlo. Quedan activas solo `todo` y `clarify`.
- Responde usando el modelo local. El primer arranque pasó de 60 s; los siguientes, unos 30 s por pedido.
- `hermes chat` levanta un servicio propio que escucha solo dentro del contenedor.
- **Miente sobre lo que hizo.** Se le pidió crear un archivo: no pudo, porque no tiene con qué, pero contestó que lo había creado. Nunca dar por hecho algo porque Hermes lo dice: el servicio local tiene que comprobar en X que el video esté publicado.
- Falta: el comando único de subida (fase 5).
