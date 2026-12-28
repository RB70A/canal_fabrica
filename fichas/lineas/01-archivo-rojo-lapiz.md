# Guía de estilo · Línea 1: archivo, rojo y lápiz

Estado: **borrador del 27/12/2026, falta que Agus la apruebe.**
Sirve para: análisis político e histórico, en ensayo y en clip.

Las medidas salen del video de juguetes, versión 2.

## 1. La línea en una frase
Una historia argentina contada con archivo real, oscuro y con grano, donde alguien va marcando con un lápiz la línea conectora y lo que importa.

- **Tiene que sentirse:** sobrio, cercano, con indignación contenida.
- **No tiene que sentirse:** noticiero, propaganda, tutorial ni video hecho por IA.
- **Una línea dibujada conecta los puntos de la historia:** el concepto rector es dibujar una línea que los une, para quien no conoce la historia o no entiende el problema de fondo.

## 2. Narración
- Todo texto cumple `fichas/reglas-escritura.md`: guion, pantalla, título y post. Es obligatorio.
- El guion suena según `fichas/guion-agus.md`. Si chocan, mandan las reglas de escritura.
- Hechos exactos; ningún dato sin fuente.
- La forma es siempre neutral y sigue la línea editorial.

### Línea editorial
- **Mirada:** liberal clásica. Se nota en los temas que se eligen, las preguntas que se hacen y las consecuencias que se muestran.
- **Preguntas de base:** ¿quién decide?, ¿quién paga?, ¿quién gana?, ¿qué se pierde y nadie ve?
- **Hechos completos:** también se cuentan los que favorecen a la otra parte. En juguetes, que Rasti creció con las trabas.
- **Conclusión:** la saca el que mira, con los datos y las consecuencias a la vista.

## 3. Estructura
| Parte | Qué pasa |
|---|---|
| Gancho | La narración tiene que iniciar inmediatamente con una pregunta que suscite curiosidad o una declaración impactante. |
| Portada | Es el primer cuadro, ya completa: el gancho escrito a mano, grande, y el título debajo. La voz arranca ahí mismo diciendo el gancho, sin silencio antes, y no lee el título. |
| Detalle de la portada | Fondo de archivo oscuro y desenfocado, sin carteles legibles. La línea roja nace subrayando la palabra clave. Referencia: `videos/2026-12-24-juguetes/render/gancho-15s.mp4`. |
| Entrada | Algo que el que mira vivió o reconoce. Todavía sin fechas ni leyes. |
| Desarrollo | Dato, prueba en pantalla y consecuencia en una persona. |
| Giro | Un dato que cambia cómo se entiende lo anterior. |
| Cierre | La última frase agrega algo: una implicancia, una apertura o una vuelta de tuerca. No repite lo dicho. |
| Imagen del cierre | Acompaña la conclusión del guion, y ahí termina el video. La línea llega al último punto y los deja conectados. No hace falta volver a la imagen del comienzo. Sin "seguinos". |

## 4. Imagen
- El archivo real lleva el peso, argentino primero.
- Blanco y negro, oscuro, con grano.
- Una imagen ilustrativa puede ser de otro lugar y no se aclara en pantalla.
- Si un objeto se nombra varias veces, cada vez con una imagen distinta.
- Color: blanco y negro y escala de grises como predominante. Imágenes a color únicamente cuando la narración describe algo bueno, mejor, optimista, libre o se llega a una conclusión de buena noticia. El cambio de colores no debe ser abrupto.

### Colores (RGB)
| Uso | Valor en `taller/dibujo.py` | Ficha 1 aprobada |
|---|---|---|
| Fondo rojo oscuro | 66, 14, 18 | 66, 14, 18 |
| Acento rojo | 205, 36, 32 | 196, 34, 30 |
| Crema | 232, 222, 202 | 226, 218, 200 |

El acento y la crema del programa son apenas más claros que los aprobados. Propuesta: quedarse con los del programa, que son los que ya se ven en el video.

## 5. Dibujo
- Lápiz de alguien no muy talentoso: pulso flojo, trazos que no cierran. Se traza solo, tiembla apenas y se funde. Sin sonido.
- Calco (rastreo de siluetas): en todos los videos de esta línea, el dibujo rastrea la silueta del objeto del que trata el video, en fotos y en filmaciones.
    - También se rastrean otros objetos parecidos, si son importantes para lo que se está contando.
    - Sin abusar: si el objeto no es importante en esa toma, no se rastrea.
    - La imagen va detrás y el dibujo encima. En las filmaciones, el dibujo sigue al objeto mientras se mueve.
    - Trazos tranquilos, que no cierran del todo. No tiene que ser exacto.
    - Nunca se rastrea la silueta de una persona. Tampoco paisajes, tomas aéreas ni panorámicas.
- Una sola línea recorre el video. Lo que se contrapone va arriba y abajo.
- **Crema** dibuja objetos, fechas y números. **Rojo** señala: subraya, tacha, une.
- El dibujo aparece solo si agrega algo: fecha clave, número clave, mapa, objeto del relato o subrayado.

## 6. Texto en pantalla
| Pieza | Cómo es |
|---|---|
| Subtítulos | Siempre. |
| Letra del subtítulo | Georgia, 54 px en 1080p, crema con sombra negra, centrado abajo. Una línea, hasta 48 letras. |
| Cita | Esquina superior derecha, Georgia 34 px, en formato APA corto: (Clarín, 2011). Solo textos, programas de TV y cuentas de redes. La cita completa va en un lugar aparte, que Agus define después. |
| Origen de fotos y filmaciones | Nunca en pantalla; va en `material.csv`. |
| Fechas y números clave | A mano, grandes, en crema. |

### Documentos, diarios y posteos
- Se muestra el texto real, virado a blanco y negro. No se rearma.
- La frase importante se subraya en rojo cuando la voz la dice.
- Entra completa en el cuadro: en la versión 2 hay renglones cortados a la derecha.
- Nada legible detrás del subtítulo: en la versión 2 a veces se pisan.
- Sin publicidad, botones ni menús de la página.
- Cuando un medio realiza una acción (ej.: "Clarín recorrió jugueterías") se debe ilustrar la acción con imágenes representativas en formato de collage (ej.: imágenes de jugueterías), incluyendo también el logo del medio en cuestión (ej.: logo de Clarín).

## 7. Ritmo y movimiento
- Cambio cada 1 o 2 segundos cuando el ritmo lo pide. Acercamiento lento, fundidos cortos de 0,13 a 0,3 s.
- Documento: queda lo que se tarda en leer la frase subrayada.
- Después de una frase fuerte, una toma quieta.

### Ritmo de la narración
| Qué se mide | Medida |
|---|---|
| Velocidad general, con silencios | 140 a 155 palabras por minuto |
| Velocidad al hablar | 190 a 205 palabras por minuto |
| Silencio de la coma | 0,20 a 0,35 s |
| Silencio de los dos puntos | 0,45 a 0,55 s |
| Silencio del punto y de la pregunta | 0,60 a 0,80 s |
| Cambio de idea | 0,8 a 1,5 s |
| Después de una frase fuerte | 1,5 a 2,0 s |
| Palabras entre silencios | 4 a 11 |

La ajusta y la mide `taller/ritmo.py`, con cualquiera de las voces.

## 8. Voz
- Masculina, grave, natural, bien rioplatense, y que pronuncie bien el inglés. Tiene que escucharse bien en un celular.
- Voz B grave, elegida por Agus el 27/12/2026. Va al video tal cual, sin retoques de tono ni de velocidad. Las marcas en inglés se le escriben como indica `fichas/voces/voz-b-grave.md`.
- Sube al final solo en las preguntas; se mide con `voz/pit.py`.
- Toda marca o nombre extranjero se escucha antes de cerrar el audio.
- Una palabra que sale mal se agrega a una lista con la escritura que la hace sonar bien. El subtítulo conserva la escritura real.

## 9. Música y efectos
- Sin licencias que reclamen; se guarda enlace y licencia de cada pieza.
- El dibujo no suena. No se repite siempre el mismo efecto.
- Una base suave sostiene el ritmo de punta a punta y baja cuando hay voz.
- Un sonido propio del tema, usado poco. (Ej.: en juguetes, la cajita musical.)
- La música sale del objeto del guion: cada video tiene su propia ambientación. Marca el tema y el ritmo, y no dice quién tiene razón.
- Cómo se elige y de qué bibliotecas sale: `fichas/musica.md` (propuesta, falta que Agus la apruebe).

## 10. Formatos
- **Ensayo:** 3 a 6 minutos, horizontal, un solo tema.
- **Clip:** 30 a 90 segundos, horizontal y vertical. Se entiende solo. El vertical se reencuadra a mano: ni bandas ni texto cortado.

## 11. Prohibido
Piezas que vuelan, rebotan o se acomodan solas; mapas que se parten; papel arrugado; sonido de lápiz; aspecto de IA; logos o material de otros canales.

## 12. Control antes de mostrarle el video a Agus
- [ ] La voz arranca con el video, y lo primero que dice es una pregunta que da curiosidad o una declaración impactante.
- [ ] El primer cuadro es la portada completa, y se entiende sin sonido.
- [ ] Guion, pantalla, título y post pasaron el chequeo de `fichas/reglas-escritura.md`.
- [ ] Cada dato tiene fuente en `fuentes.md`.
- [ ] Cada imagen está en `material.csv`, con licencia.
- [ ] Ningún subtítulo se pisa con un texto ni se sale del cuadro.
- [ ] Las citas de arriba son solo de textos, TV o cuentas.
- [ ] Marcas y nombres extranjeros suenan bien.
- [ ] Solo las preguntas suben al final.
- [ ] La línea empieza, recorre y termina.
- [ ] No hay nada de la lista de prohibidos.

Al aprobarla, `fichas/esteticas/01-archivo-rojo-lapiz.md` queda como enlace a esta guía, para no tener dos versiones.
