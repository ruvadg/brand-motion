# Lectura de la marca: del logo a las decisiones del video

El video funciona cuando cada decisión sale de la marca. Antes del guion, responde estas cinco preguntas y deja la respuesta en una línea cada una.

## 1. ¿Qué piezas son el isotipo?

Mira `datos/mapa-logo.png`. El isotipo es lo que se construye con vectores en primer plano, así que debe ser poco y reconocible.

- **Logo con símbolo y nombre**: el símbolo es el isotipo; las letras van en `letras`, en orden de lectura.
- **Símbolo que además es una letra** (una "E" hecha de barras, una "O" que es un anillo): el símbolo sigue siendo el isotipo. Las letras de su mismo renglón salen deslizándose desde detrás de él.
- **Nombre en dos renglones o debajo del símbolo**: no hay que hacer nada especial. Las letras que comparten renglón con el isotipo salen de detrás de él; las de otros renglones suben por máscara, cada renglón en su sitio. Solo cuida que `letras` vaya en orden de lectura (primer renglón completo, luego el segundo).
- **Solo nombre, sin símbolo**: elige como isotipo la letra o el rasgo más propio (la inicial, una ligadura, el punto de la i). El resto son `letras`.
- **Solo símbolo**: todo en `isotipo`, `letras` vacío.
- **®, ™, lemas diminutos**: a `extras`.

Límite práctico: hasta unas 60 anclas en el isotipo (`analizar` las cuenta por pieza). Con más, la construcción se satura; quita piezas del isotipo y pásalas a `letras`. Si una sola pieza ya pasa de 60 anclas, el SVG viene de un vectorizado automático: pide el archivo original.

El orden dentro de `isotipo` es el orden en que arrancan las piezas (con un pequeño escalón entre ellas). Ordénalas como se leería el gesto: de arriba abajo, de dentro afuera.

## 2. ¿Cuál es el movimiento firma?

Un solo gesto, derivado de la geometría, que se repite en las transiciones, en la entrada de las fotos y en el cierre. `analizar` propone uno; confírmalo con esta tabla. Las filas van por prioridad: si `analizar` informa una diagonal que ocupa 8 % o más del contorno del isotipo, gana la diagonal aunque el isotipo también sea de barras.

| Rasgo del isotipo | Firma | Por qué |
|---|---|---|
| Una diagonal dominante (cortes, cursivas, flechas) | `barrido` con ese `angulo` y el signo que da `analizar` | Los barridos repiten el corte del logo. |
| Formas redondas (anillos, puntos, sellos) | `circulo` | Las transiciones se abren como el logo. |
| Barras o bloques horizontales | `barrido`, `angulo` 0, `desde` `izquierda` | Las piezas entran disparadas en su propia dirección. |
| Formas verticales (columnas, torres, llamas) | `barrido`, `angulo` 0, `desde` `abajo` | Todo sube. |
| Simetría fuerte y estática (escudos, monogramas) | `circulo` o `barrido` a 0 desde `abajo` | Movimiento contenido, sin inclinaciones que el logo no tiene. |
| Retícula, cuarteles, mosaicos, tableros | `tablero` | Fichas que cubren el cuadro y se retiran; cada transición cambia de colores y de dirección. |

`desde` sigue la dirección en que el logo "avanza": un logo que apunta a la derecha entra desde la izquierda.

## 3. ¿Qué personalidad de animación?

Es la decisión que más cambia el video: define cómo entran las cosas, qué transición hay entre escenas y cómo son los fondos. Va en `"estilo"` de `marca.json`. Si dos marcas comparten personalidad, firma y fondos, el segundo video se ve como una plantilla del primero.

| `estilo` | Para marcas | Cómo se mueve | Fondos | Firma que le va |
|---|---|---|---|---|
| `tecnico` (por defecto) | tecnología, deporte, ingeniería, finanzas, salud | preciso y continuo: barridos con suavizado, máscaras, fundidos, cámara que empuja | mesa de trabajo oscura con retícula, resplandores, franjas de luz | `barrido` con el ángulo del logo, `circulo` |
| `jugueton` | juego, comida, infancia, entretenimiento, marcas cercanas y con humor | las cosas caen, rebotan, saltan y giran; curvas de goma en la construcción | colores planos con puntos, uno distinto por escena | `tablero` (fichas), `circulo` |

Cómo decidir: lee los mockups y el tono de los textos, no solo el logo. Ilustración, colores planos y lemas con humor piden `jugueton`. Fotografía, degradados y lenguaje de rendimiento piden `tecnico`. Si la marca es, por ejemplo, de lujo, artesanal o editorial, ninguna de las dos le queda: crea su personalidad (`references/personalizar.md`) y dilo en el guion.

Dentro de una misma personalidad, cambia lo que se pueda: el `fondo` de cada escena, el orden y tipo de tomas, la firma, las `etiquetas` de los pasos del logo.

## 4. ¿Qué ritmo pide la marca?

| Personalidad | `ritmo` del logo | Tomas | Texto |
|---|---|---|---|
| Deportiva, tecnológica, enérgica | 1.0 | cortes rápidos, 1.6 s por imagen | titulares cortos en mayúsculas |
| Lujo, belleza, bienestar | 1.15 a 1.25 | menos tomas y más largas (`dur` 2.2 a 2.6) | frases suaves, minúsculas |
| Institucional, salud, educación | 1.1 | 4 o 5 tomas claras | lenguaje directo, sin jerga |
| Gastronomía, artesanal, cercana | 1.0 a 1.1 | producto en primer plano, `tarjetas` para redes | cálido, una idea por línea |

La construcción nunca se acelera para ganar tiempo. Si hay que recortar, se quitan escenas.

## 5. ¿Qué escenas lleva?

Estructura base del género, en este orden: `logo`, `paleta`, `tipografia`, `ventanas`, `aplicaciones`, `frase`, `cierre`. Sobre esa base:

- `espacios` (dentro de `logo`): solo si el manual de marca define un área de respeto y el usuario quiere mostrarla. Por defecto, no. Suma unos 4 s.
- `degradado`: solo si la marca usa degradados. Si su identidad es de colores planos, no lo pongas.
- `ventanas`: necesita fotos con personas o producto que aguanten un recorte. Sin fotos buenas, deja el isotipo sólido con titulares o quita la escena.
- `aplicaciones`: de 3 a 7 tomas. Empieza por la más fuerte (producto o espacio físico) y deja `tarjetas` (redes) para el final. Alterna tipos: no pongas cuatro `imagen` seguidas si hay material para una `partida`.
- Segunda tipografía: otra escena `tipografia` con `"fuente": "textos"` y `"fondo": "fondo"`.

Cuenta de tiempo antes de construir: logo 15 a 20 s, cada escena de marca 4 a 5 s, cada toma 1.6 a 2.9 s, frase 3.6 s, cierre 4.2 s. El objetivo es 36 a 50 s.

## Colores con criterio

- `fondo` es donde vive el logo. Marcas oscuras: el color más profundo. Marcas claras: su crema o blanco, con `texto` oscuro.
- `primario` es el color que la gente asocia a la marca; llena la escena de tipografía.
- `secundario` acompaña: rótulos técnicos, bandas de transición. Si no contrasta con el fondo, el motor cambia solo los rótulos a un tono legible.
- `suave` es el texto secundario. Igual: si no contrasta, el motor lo sustituye por un tono derivado del texto.

## Textos

- Titulares de `ventanas`: 2 a 4 líneas de una o dos palabras. La última, con `~`, cambia de peso y cierra la idea.
- Frase: una promesa, no una descripción. Resalta una sola palabra o pareja de palabras.
- Párrafo de tipografía: por qué esa letra, en una oración.
- Nada de texto de relleno. Si el usuario no dio un texto, propón dos opciones en el guion y espera.
