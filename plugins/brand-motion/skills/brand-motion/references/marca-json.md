# marca.json: referencia completa

Un archivo por proyecto. Las rutas son relativas a la carpeta del proyecto. `construir` valida todo y dice qué falta.

## Estructura

```json
{
  "marca": "Nombre visible",
  "idioma": "es",
  "logo": { "svg": "logo/logo.svg", "isotipo": [7, 8, 9], "letras": [4, 5, 6, 0, 1, 2, 3], "extras": [10, 11] },
  "colores": [ { "nombre": "Volt Surge", "rol": "Primary", "hex": "#2457FF" } ],
  "papeles": { "fondo": "Dark Matter", "texto": "Ion Light", "primario": "Volt Surge", "secundario": "Arc Pulse", "suave": "Plasma Frost" },
  "fuentes": { "titulos": { "familia": "Clash Display", "archivos": { "300": "fuentes/X-Light.otf", "600": "fuentes/X-Semibold.otf" } } },
  "firma": { "tipo": "barrido", "angulo": -33, "desde": "izquierda" },
  "escenas": [ { "tipo": "logo" }, { "tipo": "paleta" }, { "tipo": "cierre" } ]
}
```

### Campos generales

| Campo | Qué es |
|---|---|
| `marca` | Nombre que aparece en los rótulos de la mesa de trabajo. |
| `idioma` | `es`, `en` o `pt`. Cambia los rótulos fijos (Trazo, Vértices, Tipografía...). Los textos de marca los escribes tú. |
| `logo.svg` | El SVG. |
| `logo.isotipo` | Índices de las piezas que se construyen con vectores. Obligatorio. Orden = orden de construcción. |
| `logo.letras` | Piezas del nombre, **en orden de lectura**. Entran sólidas: las del renglón del isotipo salen de detrás de él; las de otros renglones suben por máscara. Puede ir vacío. |
| `logo.extras` | ® y ™: aparecen al final. |
| `colores` | La paleta, en el orden en que se quiere ver. `rol` es el rótulo de la franja (Primary, Fondo...). De 2 a 7 colores. |
| `papeles` | Qué color hace de qué. Acepta hex o el `nombre` de un color. Si falta alguno se deduce: fondo = el más oscuro, texto = el que más contrasta, primario = el más vivo. Con marcas de fondo claro, decláralos tú. |
| `fuentes.titulos` | Familia y archivos por peso (100 a 900). Obligatorio. |
| `fuentes.textos` | Opcional: segunda familia para párrafos y pies. |
| `firma` | Movimiento firma. Ver abajo. |
| `iconos` | Opcional. Lista de SVG, uno por ícono de la marca (`["logo/iconos/dado.svg", ...]`). Con `jugueton` aparecen en las cartas de la paleta, en la escena `patron` y en el dorso de las cartas de mockups. El primero de la lista es el del dorso. |
| `estilo` | Personalidad de animación: `tecnico` (por defecto) o `jugueton`. Cambia cómo entra todo, las transiciones y los fondos. Cómo elegirla: `lectura-de-marca.md`. |

Los índices salen de `python BM analizar PROYECTO` y de `datos/mapa-logo.png`.

### Firma

| Valor | Efecto |
|---|---|
| `{"tipo": "barrido", "angulo": A, "desde": "izquierda"}` | Un borde recto cruza el cuadro. `angulo` en grados, de -60 a 60: 0 es un borde recto, positivo se inclina como `/`, negativo como `\`. `desde`: `izquierda`, `derecha`, `arriba`, `abajo`. Las piezas del isotipo entran disparadas desde ese lado. |
| `{"tipo": "circulo"}` | Las transiciones se abren en círculo desde el centro y las piezas del isotipo crecen desde su centro. |
| `{"tipo": "tablero"}` | Una cuadrícula de fichas cubre el cuadro y se retira; el corte ocurre debajo. Cada transición usa otro par de colores y otra dirección. |

## Escenas

Se reproducen en el orden de la lista. Cada una acepta `dur` (segundos) para cambiar su duración, y `entrada`: `firma`, `corte` o `fundido` (cada tipo ya trae la suya; cámbiala solo con motivo).

Cada escena acepta también `fondo` (un papel, el nombre de un color o un hex): el color de fondo de esa escena. El texto y el logo toman solos el color que contrasta; `tinta` lo fija a mano cuando la marca usa otra combinación (logo blanco sobre un color medio, por ejemplo). En la personalidad `tecnico` los fondos por defecto son los de siempre; en `jugueton` conviene dar un `fondo` distinto a cada escena.

`construir` imprime una tabla con el id de cada escena (`e0`, `e1`...), sus tiempos y por dónde entra: "franjas que suben", "las franjas de la paleta bajan", "llenado de color", "firma (revela)", "firma (cubre y descubre)" (la firma en tomas de mockup), "fundido" o "corte".

### `logo` (siempre la primera)

Construcción por defecto: caja, vértices, curvas, relleno, logotipo. Con `"construccion": "linea"`: retícula, un paso por cada parte del logo, relleno.

| Opción | Por defecto | Qué hace |
|---|---|---|
| `construccion` | `"caja"` | `"linea"` cambia la construcción entera por un **paso a paso del logo completo**: se tiende una retícula de logo y, paso por paso, la cámara encuadra una parte del logo y una pluma la dibuja contorno tras contorno, dejando sus anclas y enseñando los manejadores de la curva que traza; al final la cámara se aleja y todo se rellena. No usa `pausas`, `cota` ni `espacios`. Elígela para logos con muchas piezas dibujadas (escudos, íconos, letras ornamentadas) o cuando pidan "ver cómo se construye todo el logo, vector por vector". Dura de 15 a 30 s según los pasos: avisa de que el video pasará de 50 s. |
| `pasos` | automático | Solo con `"construccion": "linea"`. Lista de pasos: `{"nombre": "El escudo", "piezas": [28, 31, 29], "dur": 4.6}`. `piezas` son números del mapa del logo; una lista de listas (`[[28, 24], [31], [29]]`) pone **una pluma por lista**, que dibujan a la vez. `dur` en segundos (si falta, sale del largo del trazo: 2.6 a 5 s). Si un paso es un renglón de piezas pequeñas (un lema), la cámara sigue a la pluma de izquierda a derecha (`"seguir": true/false` para forzarlo). Un paso con `"aparece": true` no se dibuja: sus piezas aparecen ya sólidas, de izquierda a derecha, mientras la cámara se aleja; úsalo para el lema o cualquier texto pequeño (dibujarlo letra por letra alarga el video unos 6 s y no aporta). Sin `pasos`: paso 1 el isotipo, paso 2 el resto con una pluma por renglón. Regla de ritmo: que cada pluma tarde de 4 a 5 s en un ícono o una palabra; más rápido no se alcanzan a ver los vectores. |
| `suavizado` | `false` | Solo con `"construccion": "linea"`. `true` hace que en cada paso la pluma acelere al salir y frene al llegar (curva `sine.inOut`) en vez de dibujar a velocidad constante; también acepta el nombre de una curva de GSAP (`"power1.inOut"`, `"power2.out"` para arrancar rápido y frenar). Con él los pasos aguantan `dur` más cortos (3.2 a 3.6 s) sin verse atropellados. |
| `espacios` | `false` | Añade el paso "área de respeto": retícula y luces que se encienden (unos 4 s más). |
| `ritmo` | `1.0` | Multiplica la duración de trazo, vértices y curvas. 1.15 = más pausado. No bajar de 0.85. |
| `pausas` | `1.0` (`0.35` con `jugueton`) | Multiplica las esperas entre un paso y el siguiente. 0.3 encadena los pasos sin tiempos muertos. |
| `cota` | `true` | Muestra la cota del ángulo si el isotipo tiene una diagonal clara. |
| `fondo`, `tinta` | papeles `fondo` y el que contraste | Color de la mesa de trabajo y del dibujo. |
| `fondo_final`, `tinta_final` | ninguno | En el revelado el fondo cambia a este color (con la firma) y el logo toma `tinta_final` o el color que contraste. |
| `encuadre` | automático | `"amplio"` mantiene el isotipo entero en cuadro durante vértices y curvas, con un acercamiento leve. Úsalo cuando el isotipo es una pieza con el detalle dentro (un ícono dentro de un escudo) y el acercamiento automático lo cortaría. |
| `rotulo`, `rotulo2` | marca + "Sistema de identidad"; "Isotipo · Construcción" | Rótulos de las esquinas superiores. |
| `etiquetas` | del idioma | Renombra pasos: `{"vertices": "Corte diagonal", "curvas": "Remate curvo"}`. Úsalo para nombrar lo que de verdad pasa en ese logo. |

### `versiones`

Todas las versiones del logo en una retícula de marcos, cada una armándose. Va bien justo después de `logo`.

| Opción | Por defecto | Qué hace |
|---|---|---|
| `logos` | obligatorio | Lista de `{"svg": "logo/vertical.svg", "nombre": "Vertical"}`. De 2 a 6; con 4 o más se reparten en dos renglones y los logos anchos reciben marcos anchos. |
| `fondo`, `tinta` | papel `fondo` y el que contraste | Colores de la escena. |

### `paleta`

Una franja vertical por color que sube. Sin opciones propias. Si la escena siguiente es `degradado`, `tipografia`, `ventanas` o `frase`, las franjas bajan y la dejan ver (`"salida": false` lo evita).

### `lamina` (opcional)

Una lámina de marca en mosaico (el logo a color, los íconos, una versión, una foto) que se despliega **pieza por pieza**, cada celda girando desde la vecina que llegó antes, como un tablero que se abre. Sirve para animar un tablero de presentación que el diseñador ya tiene armado, en vez de enseñarlo como una imagen fija entre los mockups; va antes de `aplicaciones`. Dura 5.4 s.

`celdas` es la lista, en el orden en que llegan. Cada celda lleva `caja`: `[x, y, ancho, alto]` en fracciones del cuadro (0 a 1), `fondo` (color) y un contenido:

| Contenido | Campos | Qué hace |
|---|---|---|
| `icono` | número del ícono en `iconos`, `tinta`, `escala` (0.42 del lado menor) | El ícono salta al centro de la celda. |
| `logo` | ruta de un SVG, `piezas` (para dibujar solo algunas), `colores` (`{"Petróleo": [28, 34], "Turquesa": [31]}`: color por pieza), `color: "original"`, `tinta`, `escala` (0.62) | El logo o una parte se arma por grupos de piezas. |
| `imagen` | ruta, `recorte` (`[x0, y0, x1, y1]` en px del original) | Una foto o una zona de un tablero, que cubre la celda y se asienta. |

`desde` (`izquierda`, `arriba`, `derecha`, `abajo`, `centro`) fuerza por dónde se despliega una celda. Para copiar un tablero existente mide sus divisiones en el archivo y reparte las celdas con las mismas proporciones; lo que sea vectorial (logo, íconos) dibújalo con `logo` e `icono`, y recorta del tablero solo lo que no tengas en vector. Quita ese tablero de las tomas de `aplicaciones` para no repetirlo.

### `degradado` (opcional)

Los colores de la marca fundidos en manchas que fluyen.

| Opción | Por defecto | Qué hace |
|---|---|---|
| `colores` | `["primario", "secundario", "suave"]` | Tres colores (papel, nombre o hex): mancha grande, media y de luz. |
| `marcas` | roles de esos colores | Tres rótulos con anillo. `""` omite uno. |
| `pie` | ninguno | Una línea abajo a la izquierda. |
| `llenar` | sí, si sigue `tipografia` | El color de la siguiente escena crece hasta llenar el cuadro. |

### `tipografia`

"Aa" gigante, nombre de la familia, lista de pesos y un párrafo.

| Opción | Por defecto | Qué hace |
|---|---|---|
| `fuente` | `titulos` | Qué familia de `fuentes` se muestra. Dos escenas `tipografia` seguidas enseñan dos familias; entre ellas siempre hay corte (tienen el mismo diseño). |
| `fondo` | `primario` | Color de fondo. El texto elige solo el color que contrasta. |
| `muestra` | `Aa` | El texto gigante. |
| `rotulo`, `cuenta` | "Tipografía"; "N pesos" | Rótulos superiores. |
| `texto` | ninguno | Párrafo abajo a la izquierda (18 palabras máximo). |

### `ventanas`

Las piezas del isotipo se vuelven ventanas con fotos; a la derecha, titulares.

| Opción | Por defecto | Qué hace |
|---|---|---|
| `fotos` | ninguna | Una por pieza del isotipo, en el orden de `logo.isotipo`. Con menos fotos que piezas se repiten y se nota (`construir` avisa): da tantas como piezas o usa `silueta`. Sin fotos, el isotipo sale sólido. |
| `modo` | `piezas` hasta 4 piezas; si no `silueta` | `silueta`: una sola foto recortada por todo el isotipo. |
| `titulares` | ninguno | Hasta 4 líneas cortas en mayúsculas. Una línea que empieza con `~` va en peso ligero y separada. |
| `pie` | ninguno | Una línea bajo los titulares. |

### `aplicaciones`

Secuencia de mockups. `tomas` es la lista; la primera entra con la firma y las demás por corte.

| Toma | Campos | Qué hace |
|---|---|---|
| `imagen` | `src`, `dur` (1.6), `titulares` | A cuadro completo con un asentamiento de escala. |
| `video` | `src`, `desde` (0), `dur` (2.3), `titulares` | Video o GIF a cuadro completo, sin sonido. Se normaliza solo a 1920x1080. |
| `partida` | `izq`, `der`, `fondo`, `dur` (2.0) | Dos imágenes verticales que entran de lados opuestos, con el isotipo al centro. |
| `tarjetas` | `imgs` (2 a 5), `dur` (2.9) | Tarjetas verticales que suben: historias, posts, pantallas de app. |

`titulares` en imagen o video: de 1 a 3 líneas a la izquierda; `*así*` marca el énfasis.

### `libre` (opcional)

Un lienzo vacío para una escena hecha a mano: el motor pone el fondo, la duración y la transición, y `extra.js` dibuja y anima dentro de `#eN-lienzo` (ver `personalizar.md`). Sirve para un momento único de la marca que ninguna escena describe.

| Opción | Por defecto | Qué hace |
|---|---|---|
| `fondo` | fondo de la marca | Color del lienzo. |
| `tinta` | la que contraste | Color sugerido para lo que se dibuje; llega a `extra.js` como `e.tinta`. |
| `dur` | 4.0 | Duración. |
| `puntos` | `true` | `false` quita el fondo de puntos de la personalidad juguetona. |
| `nombre` | ninguno | Etiqueta para encontrar la escena desde `extra.js` (`DATA.esc.find(e => e.nombre === "...")`). |

### `frase`

| Opción | Por defecto | Qué hace |
|---|---|---|
| `texto` | nombre de la marca | La frase. `*palabra*` la resalta con el color de acento. Una línea: hasta unos 32 caracteres a buen tamaño. |
| `sub` | ninguno | Línea de apoyo. |
| `fondo` | `franjas` | `liso` quita las franjas de luz. |

### `cierre` (siempre la última)

El isotipo vuelve a entrar con la firma, el nombre se descubre y el video funde a negro.

| Opción | Por defecto | Qué hace |
|---|---|---|
| `texto` | ninguno | URL o lema bajo el logo. |
| `color` | un color | `original` usa los rellenos del SVG (logos de varios colores). |
| `fondo` | `franjas` | `liso` quita las franjas. |
| `fundido` | `true` | Fundido final a negro. |

## Ejemplo 1: marca oscura, logo horizontal con diagonal

Es un proyecto real y sirve para ver la forma del archivo. Sus textos, colores y decisiones (`espacios`, `degradado`) son de esa marca: no los copies a otra.

```json
{
  "marca": "EpicLabs®", "idioma": "es",
  "logo": { "svg": "logo/horizontal.svg", "isotipo": [7, 8, 9], "letras": [4, 5, 6, 0, 1, 2, 3], "extras": [10, 11] },
  "colores": [
    { "nombre": "Ion Light", "rol": "Light", "hex": "#F6F8FF" },
    { "nombre": "Plasma Frost", "rol": "Atmosphere", "hex": "#E2ECFF" },
    { "nombre": "Arc Pulse", "rol": "Secondary", "hex": "#86ABFF" },
    { "nombre": "Volt Surge", "rol": "Primary", "hex": "#2457FF" },
    { "nombre": "Dark Matter", "rol": "Foundation", "hex": "#080D23" }
  ],
  "papeles": { "fondo": "Dark Matter", "texto": "Ion Light", "primario": "Volt Surge", "secundario": "Arc Pulse", "suave": "Plasma Frost" },
  "fuentes": { "titulos": { "familia": "Clash Display", "archivos": {
    "200": "fuentes/ClashDisplay-Extralight.otf", "300": "fuentes/ClashDisplay-Light.otf", "400": "fuentes/ClashDisplay-Regular.otf",
    "500": "fuentes/ClashDisplay-Medium.otf", "600": "fuentes/ClashDisplay-Semibold.otf", "700": "fuentes/ClashDisplay-Bold.otf" } } },
  "firma": { "tipo": "barrido", "angulo": -33, "desde": "izquierda" },
  "escenas": [
    { "tipo": "logo", "espacios": true, "etiquetas": { "vertices": "Corte diagonal", "curvas": "Remate curvo" } },
    { "tipo": "paleta" },
    { "tipo": "degradado", "colores": ["Volt Surge", "Arc Pulse", "Ion Light"], "marcas": ["Light", "Primary", "Foundation"],
      "pie": "Un degradado, tres niveles: luz, color primario y base." },
    { "tipo": "tipografia", "rotulo": "Typeface", "cuenta": "Seis pesos · Títulos y textos",
      "texto": "Formas geométricas y seis pesos: los trazos ligeros aportan equilibrio y los robustos dan fuerza." },
    { "tipo": "ventanas", "fotos": ["img/atleta-1.jpg", "img/hidratacion.jpg", "img/atleta-2.jpg"],
      "titulares": ["THE", "EPICLABS", "SPIRIT", "~PURE DRIVE"], "pie": "Ciencia y disciplina para quienes entrenan con intención." },
    { "tipo": "aplicaciones", "tomas": [
      { "tipo": "video", "src": "video/producto.mp4", "desde": 2.0, "dur": 2.3 },
      { "tipo": "imagen", "src": "img/envases.jpg" },
      { "tipo": "partida", "izq": "img/envase-detalle.jpg", "der": "img/etiqueta.jpg" },
      { "tipo": "video", "src": "video/isotipo-3d.mp4", "dur": 2.2, "titulares": ["*Fuerza.*", "Dirección.", "Movimiento."] },
      { "tipo": "imagen", "src": "img/stand.jpg" },
      { "tipo": "tarjetas", "imgs": ["img/historia-1.png", "img/historia-2.png", "img/historia-3.png", "img/historia-4.png"] }
    ] },
    { "tipo": "frase", "texto": "Eleva tu *estándar.*", "sub": "Ciencia y precisión para llevar tu rendimiento más lejos." },
    { "tipo": "cierre" }
  ]
}
```

## Ejemplo 2: marca clara, logo apilado y redondo

Está completo y se puede construir tal cual en `assets/ejemplo/` (es el que usa `python BM prueba`).

```json
{
  "marca": "Órbita", "idioma": "es",
  "logo": { "svg": "logo/orbita.svg", "isotipo": [0, 1], "letras": [2, 3, 4, 5, 6], "extras": [] },
  "colores": [
    { "nombre": "Crema", "rol": "Fondo", "hex": "#FFF7EC" }, { "nombre": "Arena", "rol": "Suave", "hex": "#F3E3CF" },
    { "nombre": "Ámbar", "rol": "Secundario", "hex": "#FFB23F" }, { "nombre": "Coral Órbita", "rol": "Primario", "hex": "#FF5A36" },
    { "nombre": "Carbón", "rol": "Texto", "hex": "#1B1410" }
  ],
  "papeles": { "fondo": "Crema", "texto": "Carbón", "primario": "Coral Órbita", "secundario": "Ámbar", "suave": "Arena" },
  "fuentes": { "titulos": { "familia": "Space Grotesk", "archivos": {
    "300": "fuentes/space-grotesk-300.woff2", "500": "fuentes/space-grotesk-500.woff2", "700": "fuentes/space-grotesk-700.woff2" } } },
  "firma": { "tipo": "circulo" },
  "escenas": [
    { "tipo": "logo" },
    { "tipo": "paleta" },
    { "tipo": "tipografia", "texto": "Una grotesca con carácter técnico y curvas amables." },
    { "tipo": "ventanas", "titulares": ["GIRA", "A TU", "~RITMO"], "pie": "Café de especialidad, tostado cada semana." },
    { "tipo": "frase", "texto": "Todo gira alrededor del *café.*", "sub": "Órbita · tostadores" },
    { "tipo": "cierre", "texto": "orbita.cafe", "color": "original" }
  ]
}
```

## Archivos que genera `construir`

| Archivo | Para qué |
|---|---|
| `index.html` | La composición. No la edites a mano: se regenera. |
| `datos/tiempos.json` | Inicio y fin de cada escena, `revelado` (el logo queda limpio) y `golpe_final` (el isotipo entra en el cierre). |
| `datos/cues.json` | Efectos de sonido con su segundo exacto. |
| `media/_gen/` | Videos normalizados, grano y GSAP local. Se puede borrar: se regenera. |

## Qué cambia con `"estilo": "jugueton"`

| Escena | Con `tecnico` | Con `jugueton` |
|---|---|---|
| `logo` | mesa oscura con retícula, trazo fino, cámara técnica, relleno por barrido, letras por máscara | mesa de color con puntos, trazo grueso, anclas redondas, vértices y curvas con rebote, el isotipo se llena y rebota, cada pieza del nombre salta a su sitio |
| `paleta` | franjas que suben y bajan | cartas que caen boca abajo, rebotan y se voltean una por una; con `iconos`, cada carta muestra un ícono (`fondo` = mesa, `dorso` = color del reverso; `"iconos": false` deja las cartas sin ícono). Con `"formato": "franjas"`: franjas a todo lo alto que caen una tras otra, rebotan y llenan el cuadro, sin íconos, con número, papel, nombre, HEX y RGB; elígelo cuando pidan que los colores abarquen toda la pantalla |
| `lamina` | las celdas se despliegan con suavizado y su contenido entra en fundido | las celdas se despliegan con rebote, los íconos y las piezas del logo saltan, y al final los íconos dan un brinco |
| `patron` (solo `jugueton`, necesita `iconos`) | no existe | mosaico de íconos que se arma ficha por ficha; los renglones se deslizan en sentidos opuestos y los íconos dan una vuelta (`colores` = lista de colores del mosaico) |
| `versiones` | los marcos suben y cada logo aparece por partes | cada marco salta y su logo se arma a saltos |
| `tipografia` | texto por máscara | la muestra crece como de goma, los pesos entran rebotando |
| `aplicaciones` / `imagen` | a cuadro completo, por corte | cartas premium que se desbloquean, una a la vez: entran boca abajo, tiemblan, se rompe el sello, giran con destello y después llenan la pantalla con un zoom leve (`fondo` en `aplicaciones` = color de la mesa, `dorso` = reverso; 2.6 s por carta) |
| `frase` | fundido con desenfoque sobre franjas de luz | palabras que saltan y confeti de la paleta |
| `cierre` | el isotipo entra disparado y el nombre se descubre | el logo se arma pieza por pieza, a saltos |

`video`, `partida`, `tarjetas`, `ventanas` y `degradado` se ven igual en las dos personalidades.

## Ejemplo 3: marca lúdica con escudo de cuarteles (personalidad juguetona)

```json
{
  "marca": "La Ficha", "idioma": "es", "estilo": "jugueton",
  "logo": { "svg": "logo/la-ficha.svg", "isotipo": [10, 8, 9, 11, 16, 21, 24], "letras": [5, 4, 0, 1, 2, 3, 7, 6, 27, 29, 30, 31, 28, 32, 33, 37, 40, 39, 35, 38, 36, 34], "extras": [] },
  "firma": { "tipo": "tablero" },
  "escenas": [
    { "tipo": "logo", "fondo": "Hueso", "fondo_final": "Bosque", "tinta_final": "Hueso", "encuadre": "amplio", "cota": false,
      "etiquetas": { "trazo": "Cajas", "vertices": "El dado", "curvas": "Esquinas", "logotipo": "El escudo" } },
    { "tipo": "paleta", "fondo": "Noche" },
    { "tipo": "tipografia", "fuente": "titulos", "fondo": "Mandarina" },
    { "tipo": "tipografia", "fuente": "textos", "fondo": "Turquesa", "entrada": "corte" },
    { "tipo": "aplicaciones", "fondo": "Petróleo", "tomas": [ { "tipo": "imagen", "src": "img/5.png" }, { "tipo": "imagen", "src": "img/2.png" } ] },
    { "tipo": "frase", "texto": "Que empiece *la partida.*", "fondo": "Mandarina" },
    { "tipo": "cierre", "texto": "Café, juegos y amigos", "fondo": "Bosque", "tinta": "Hueso" }
  ]
}
```

(`colores`, `papeles` y `fuentes` van igual que en los otros ejemplos.)
