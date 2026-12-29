# Música: cómo se elige y de dónde sale

Estado: **aprobada por Agus el 28/12/2026.** Vale para todas las líneas.
Dado por Agus: documental neutral, inspirado en Vox y Jubilee. La música sale del objeto del guion; cada video tiene su propia ambientación.

## Cómo funciona
1. **Con el guion aprobado, Claude escribe la ficha de música**, en el mismo paso en que arma las escenas: objeto, época, lugar, instrumentos, clima de cada tramo y qué evitar.
2. **Un programa fijo compone la música.** Para el repuesto, busca en el catálogo por clima, instrumentos, velocidad y duración. Saltea lo usado en los últimos cinco videos y elige el que mejor le queda.
3. **Es automático en todos los niveles** (Agus, 28/12/2026): no se le pregunta nada. Los criterios para elegir están en la guía de estilo de cada canal, punto 9.
4. **El programa la acomoda:** la lleva al largo del video, la baja cuando hay voz, la cambia o la corta en el giro y anota el crédito en `post.md`.
**Aprobado por Agus el 29/12/2026: la música propia va primero e Incompetech queda de repuesto.** La compone `taller/compone.py` con instrumentos reales grabados, a partir de la ficha. El repuesto entra solo si la propia falla.

### Recetas de la música propia
Cada video usa una. El programa elige la que mejor va con la ficha y nunca repite las tres últimas. La melodía y los acordes cambian en cada video.

| Receta | Cómo es | Va con |
|---|---|---|
| piano | Piano que no para, bombo suave y melodía. La de juguetes y Favaloro, aprobada de oído por Agus | Relato, curiosidad |
| vals | Tres tiempos, arpa que acompaña y flauta | Recuerdos, algo que mejora |
| tramite | Cuerdas pulsadas que se repiten, contrabajo y marimba | Papeles, demoras, investigación |
| espera | Acordes espaciados de piano, chelo de fondo y vibráfono | Lo serio, lo triste |
| mecanismo | Marimba y piano que se contestan, como un engranaje | Cómo funciona algo, plata, economía |
| caminata | Contrabajo que camina, vibráfono y piano | Calle, costumbres, historia liviana |

Las seis están aprobadas por Agus, de oído (29/12/2026). Muestra de las cinco nuevas: `fichas/musica-recetas-muestra.mp3`.

5. **Sonido propio del tema:** uno o dos por video, con instrumentos o grabaciones CC0. En juguetes, la cajita musical.

Que se entienda neutral: la música marca el tema y el ritmo. No dice quién tiene razón: ni villanos, ni épica, ni tristeza subrayada.

### Ejemplo de ficha: juguetes
| Tramo | Clima | Instrumentos |
|---|---|---|
| Recuerdo | Tranquilo, curioso | Cajita musical, piano de juguete |
| Trámites y faltantes | Sobrio, algo de tensión | Piano, cuerdas pulsadas |
| Vuelven los juguetes | Más claro | Marimba, cajita |
| Cierre | Queda abierto | Piano solo |

## Bibliotecas
| Fuente | Qué da | Licencia | Cómo entra |
|---|---|---|---|
| **[Incompetech](https://incompetech.com/music/royalty-free/faq.html)** (repuesto) | 1.443 temas con clima, instrumentos, velocidad y duración anotados | CC BY 4.0: se puede cobrar, con crédito | Automática: publica su catálogo en un archivo |
| **[Audionautix](https://audionautix.com/)** | Temas de Jason Shaw, por clima | CC BY 4.0, con crédito | A mano, para sumar al catálogo |
| **[Scott Buckley](https://www.scottbuckley.com.au/library/licensing/)** | Música de cine | CC BY con crédito; paga si va sin crédito | A mano, para sumar al catálogo |
| **[Free Music Archive](https://freemusicarchive.org/faq)** y [ccMixter](http://dig.ccmixter.org/) | Muchos géneros | Cambia en cada tema: solo CC BY o CC0 | A mano, mirando cada licencia |
| **Instrumentos CC0**, ya instalados | Música propia y el sonido del tema | CC0, sin crédito | Automática |
| **[Freesound](https://freesound.org/help/faq/)** | Efectos y ambientes | Solo lo que diga CC0 | Tiene API y se puede conectar con una clave. Para uso comercial, [sus condiciones](https://freesound.org/help/tos_api/) piden acordarlo antes con ellos. Bajar a mano no tiene ese límite |
| **[BigSoundBank](https://bigsoundbank.com/licenses.html)** | Efectos y ambientes, 3.500 | Libre para uso comercial, sin crédito | A mano: [pide](https://bigsoundbank.com/ai.txt) que ningún programa baje sus audios |

El catálogo propio es `biblioteca/musica/indice.csv`. Se arma una vez con unos 40 temas y se suma de a poco. Así la licencia se controla una sola vez por tema. Los efectos van en `biblioteca/efectos/indice.csv`, con las mismas columnas y una descripción: Claude elige solo de esa lista.

**Punto flojo de Incompetech:** su música está usada en muchísimos videos y puede sonar conocida. Por eso se cambia con otras fuentes y se le suma el sonido propio.

## No se usan
- **Pixabay Music:** permite uso comercial, pero su [propia ayuda](https://pixabay.com/service/faq/) avisa que hay temas registrados que disparan reclamos.
- **Jamendo:** su [búsqueda automática](https://devportal.jamendo.com/api_terms_of_use) es gratis solo sin fines comerciales.
- **Biblioteca de YouTube:** queda para cuando haya canal ahí. [YouTube](https://support.google.com/youtube/answer/3376882) no da garantías fuera de su plataforma.
- **Musopen:** [no revisa](https://musopen.org/faq/) si lo que suben sus usuarios es libre. **FreePD:** [cerró](https://freepd.com/).
- Música hecha con IA, temas comerciales, y todo lo que diga "NC" (no comercial) o no muestre su licencia.

## Música de época
Solo si el tema del guion la pide. El [National Jukebox](https://www.loc.gov/collections/national-jukebox/about-this-collection/rights-and-access/) tiene grabaciones hasta 1925 libres en Estados Unidos. En Argentina se controla aparte: 70 años desde que se publicó la grabación y 70 desde la muerte del último autor ([ley 11.723](https://www.argentina.gob.ar/normativa/nacional/ley-11723-42755/actualizacion), art. 5 y 5 bis).

**A consultar:** en Argentina, usar obras de dominio público puede pagar un derecho al Fondo Nacional de las Artes ([decreto-ley 1224/58](https://www.argentina.gob.ar/normativa/nacional/decreto_ley-1224-1958-37242/actualizacion), art. 6 inc. c). No habla solo de música: puede alcanzar también a fotos y filmaciones viejas. No encontré cuánto cobra en 2026 por redes. Esto no es consejo legal.

## Reglas
1. Ningún tema se usa si no está en el índice, con autor, enlace, licencia, fecha en que se miró y crédito.
2. Se guarda una copia de la licencia, por si hay un reclamo.
3. El crédito va en el post o en su primera respuesta. Si falta, el video no sale.
4. Con un reclamo, se registra y se prepara la respuesta. La envía Agus.
