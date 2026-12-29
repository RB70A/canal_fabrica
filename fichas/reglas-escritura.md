# Reglas de escritura humana

Al escribir cualquier texto, estas reglas de estilo son obligatorias e irrenunciables.

Estado: **obligatorias, dadas por Agus el 27/12/2026.** Valen para todas las líneas y todos los niveles.
Se aplican a todo texto que se diga o se lea como de una persona: guion, texto en pantalla, título y post.
El texto de las tres primeras secciones es de Agus. Solo él lo cambia.

## Patrones a evitar
1. **Antítesis por negación ("no es A, es B").** Definir conceptos por contraste explícito es una muletilla de IA. Si aparece, es un efecto especial usado una sola vez, no una fórmula repetida.
2. **Personificaciones vacías de conceptos abstractos.** "La época", "el sistema", "el mundo" no hablan ni proponen. Si personificás algo abstracto, tiene que haber una razón retórica concreta, no decorativa.
3. **Puntos donde debería haber comas o nexos.** Las oraciones relacionadas respiran juntas. No las separes con punto cuando la lógica pide coma, punto y coma o conector.
4. **Mezcla de conceptos sin relación lógica en el mismo párrafo.** Antes de encadenar ideas, verificá que exista una relación real entre ellas.
5. **Sentencia universal + consecuencia para el lector.** El patrón "todo X, nada Y. Y si nada Y, vos tampoco" suena persuasivo pero parte de premisas no demostradas. Solo usarlo si la premisa está justificada en el texto.
6. **Jerga técnica aplicada a contextos humanos.** Palabras como "error de diseño", "modo borrador" o "editable" aplicadas a decisiones de vida o emociones son marca de IA.
7. **Fragmentos de una sola palabra o nexo como párrafo independiente.** "Y sin embargo." / "Presencia." Solo son válidos si hay una construcción rítmica real que los sostenga.
8. **Argumentos que requieren información que solo existe después de tomar la decisión.** No justifiques una elección con consecuencias que solo son visibles a posteriori, presentándolas como razones previas.
9. **Repetición del mismo recurso retórico más de dos veces por texto.** Antítesis, fragmento dramático, tricolon: usá cada figura una o dos veces máximo.
10. **Enumeraciones separadas por punto en vez de coma.** Las listas dentro de una oración van con coma. El punto es para oraciones completas e independientes.
11. **Pseudo-poesía sin ritmo real.** Prohibido usar saltos de línea y punto y aparte como sustituto del ritmo poético. Si querés fragmentación, tiene que haber un patrón que la sostenga.
12. **Abuso del guión largo (—).** Legítimo, pero sobreusado para crear tensión artificial. Usalo solo cuando ningún otro signo funcione igual de bien.
13. **Conclusiones que solo repiten lo dicho.** Una conclusión debe agregar algo: una implicancia, una apertura, una vuelta de tuerca. Si solo resume con otras palabras, es un eco, no un cierre.

## Antes de entregar, chequeá
1. ¿Alguna frase suena bien pero no dice nada concreto?
2. ¿Hay ideas encadenadas sin relación lógica real?
3. ¿Usé el mismo recurso retórico más de dos veces?
4. ¿La conclusión avanza o solo repite?
5. ¿Hay algún fragmento suelto que exista solo para generar drama?

Si la respuesta a alguna es sí, reescribí antes de entregar.

## Solo para guiones
14. **Gancho.** La narración tiene que iniciar inmediatamente con una pregunta que suscite curiosidad o una declaración impactante.

---

## Cómo se aplican en el sistema (aprobado por Agus, 27/12/2026)
- **Un solo original.** Todo paso que escribe recibe este archivo entero, leído en el momento. No se copia ni se resume en n8n ni en otro lado.
- **Gancho:** importa lo que se escucha, porque la atención se capta por ahí (Agus, 27/12/2026). La voz arranca con el video, sin presentación, saludo, fecha ni contexto antes. La declaración impactante también necesita fuente. En pantalla lo acompaña la portada, que se entiende sin sonido.
- **Ritmo:** en la narración pesa el ritmo. Un remate que retoma lo dicho vale si la última línea agrega algo (Agus, 27/12/2026, por el cierre de juguetes).
- **Orden de mando:** ningún dato sin fuente, después estas reglas, después `fichas/guion-agus.md`.
- **Qué no toca:** citas textuales, nombres, fechas, números ni grado de certeza. Al reescribir no se agrega ningún dato.
- **Texto escrito o editado por Agus:** se revisa igual, pero no se cambia nada. El bot le muestra cada frase que choca, por qué, y qué pondría la IA. Él elige: aprobar como está, cambiar con IA o editar en Obsidian (Agus, 28/12/2026).

### Control en el taller, antes de la voz
Programa: `taller/control_escritura.py`. Uso y resultados: `taller/herramientas.md`.

1. **Programa fijo, sin gasto de Claude.** Marca lo que se puede contar: "no es…, es…", rayas largas, párrafos de una palabra, frases cortas seguidas, enumeraciones con punto, saltos de línea de más. Avisa, no corrige: puede marcar casos válidos.
2. **Claude, una pasada aparte de la que escribió.** Recibe el texto, este archivo y las marcas. Responde las cinco preguntas, cita cada frase que falla y la reescribe.
3. **Si después de dos vueltas sigue fallando:** el video pasa a `frenado`, con la regla y la frase.
4. **Si corregir borra más del 20 % del texto** (y al menos 12 palabras): no se toca y se frena. Hay que escribirlo de nuevo.

Vale igual en los niveles 1, 2 y 3. En el 3 importa más, porque nadie lee el guion antes. El post pasa por el mismo control.

El modelo local no escribe ni controla textos: en la prueba del 24/12 se equivocó en algo básico (`taller/hermes/LEEME.md`).
