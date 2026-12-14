---
name: brand-motion
description: Crea videos de "brand motion" (showreel de identidad de marca en motion graphics, 16:9, 35 a 60 s) a partir del logo en SVG, la paleta, las tipografías y los mockups de cualquier marca. El video muestra el logo construyéndose con vectores (anclas y manejadores que se mueven), la paleta, la tipografía, fotos dentro del isotipo, mockups en transición, una frase y el cierre, con un movimiento firma derivado de la geometría del logo, y sale con efectos de sonido y música alineada. Incluye el instalador de todo lo necesario (Node, FFmpeg, HyperFrames, Chrome) para cualquier computadora o nube. Úsala cuando pidan un brand motion, un video de identidad o de presentación de marca, animar un logo con su construcción, un reel de branding, "motion de marca", "showreel de marca", "animación de manual de marca" o "video de mi logo", aunque no nombren la skill. No sirve para reels con persona a cámara ni para editar metraje grabado.
---

# brand-motion

Convierte la identidad de una marca en un video de motion graphics. Tú diriges; el motor (`scripts/bm.py`) genera una composición de HyperFrames (HTML + GSAP) y la renderiza a MP4.

**Todo pasa por un solo comando.** `BM` es la ruta a `scripts/bm.py` dentro de la carpeta de esta skill (la carpeta donde está este archivo). Llámalo con el Python del sistema:

```
python BM <comando> ...        (en macOS y Linux: python3)
```

Si el equipo no tiene Python, no se lo pidas al usuario: el paso 0 lo instala. Pon las rutas entre comillas cuando lleven espacios.

No llames a `npx hyperframes` directamente: `bm.py` fija la versión probada, apaga la telemetría y encuentra las herramientas instaladas sin administrador.

## Flujo

Sigue los pasos en orden. Los tres puntos de aprobación (marcados ✋) no se saltan: ahorran renders y créditos.

### 0. Preparar el equipo

Primero comprueba que hay Python 3.9 o superior: `python --version` (macOS y Linux: `python3 --version`; Windows, además: `py -3 --version`).

**Si no hay Python** (no responde, es más viejo o en Windows solo abre la Microsoft Store), no le pidas al usuario que lo instale. Dile en una línea que vas a preparar el equipo (un Python portátil dentro de `~/.brand-motion`, Node, FFmpeg, HyperFrames y su Chrome; nada pide administrador) y corre el preparador, que no necesita Python. Está junto a `bm.py`:

```
powershell -NoProfile -ExecutionPolicy Bypass -File "RUTA/scripts/preparar.ps1"     (Windows)
sh "RUTA/scripts/preparar.sh"                                                       (macOS y Linux)
```

Busca un Python que sirva; si no lo hay, baja uno verificado, y después corre `instalar --si`. Al terminar imprime `PYTHON=<ruta>` y la guarda en `~/.brand-motion/python.txt`. **Usa esa ruta completa en lugar de `python` en todos los comandos `BM`**, en esta sesión y en las siguientes (lee `python.txt` cuando `python` no responda). Detalles: `references/instalacion.md`.

**Si ya hay Python:**

```
python BM doctor
```

Si falta algo, di al usuario en una línea qué se va a instalar y corre:

```
python BM instalar --si
```

Instala o comprueba Node 22+, FFmpeg, HyperFrames (versión fijada) y su Chrome sin cabeza. Usa el gestor del sistema si existe (winget, brew, apt) y, si no hay permisos, deja todo en `~/.brand-motion` sin tocar el PATH. Para comprobar de punta a punta que la máquina renderiza: `python BM prueba`. Detalles por plataforma, nubes y entornos sin terminal: `references/instalacion.md`.

Si tu entorno no puede ejecutar comandos (un chat sin terminal), haz los pasos 1 a 4 y entrega `marca.json` y el guion; el render necesita una máquina con terminal. Dilo sin rodeos.

### 1. Reunir la marca

Pide en un solo mensaje lo que falte. No inventes colores, fuentes ni textos de marca.

- **Logo en SVG**, con los textos convertidos a curvas y los trazos expandidos a contornos. Si solo hay PNG o JPG, pide el vectorial: un logo vectorizado automáticamente trae cientos de anclas y la construcción se ve sucia. Pide **todas las versiones** del logo (horizontal, vertical, solo nombre, monograma): van en la escena `versiones`. Si la marca tiene **íconos** o se pueden sacar del logo, pídelos o extráelos: dan patrón, cartas y fondos propios.
- **El eslogan que acompaña al logo es parte del logo.** Va dentro del SVG, en curvas, y entra y sale con él. Nunca lo pongas como una línea de texto aparte (el campo `texto` del cierre es para una dirección web, no para el eslogan). Si en el SVG viene como texto vivo: `references/problemas.md`.
- **Paleta**: nombre, hex y papel de cada color (fondo, texto, primario, secundario).
- **Tipografía**: los archivos (otf, ttf, woff2) o, si es libre, su nombre (`python BM fuente PROYECTO "Nombre" 300 500 700` la baja).
- **Imágenes originales** de fotos y mockups. Mínimos según dónde van: a cuadro completo 1600 px de ancho; mitad de una toma `partida` 860 px; fotos de `ventanas` 900 px; `tarjetas` 400 px. No recortes tableros de portafolio ni escales y enfoques: se ve quemado.
- **Textos**: una frase de marca (obligatoria) y el idioma del video. Opcionales: línea de apoyo, titulares cortos, una oración sobre la tipografía, un pie para las fotos. Lo opcional que el usuario no dé, o se omite, o lo propones en el guion para que lo apruebe; nunca lo metas sin aprobar.
- **Música** (opcional): una pista con derechos de uso.

### 2. Crear el proyecto y leer el logo

```
python BM nuevo CARPETA --logo ruta/logo.svg --nombre "Marca"
```

Crea la carpeta del proyecto, copia el logo, dibuja `datos/mapa-logo.png` (cada pieza con su número) y propone qué piezas son el isotipo, cuáles las letras y qué movimiento firma sugiere la geometría. **Mira el mapa** y decide tú: la propuesta es un punto de partida. Si cambias `logo.isotipo` en `marca.json`, vuelve a leer el logo para obtener la firma que corresponde a ese isotipo:

```
python BM analizar PROYECTO
```

Copia fuentes a `fuentes/`, imágenes a `img/`, videos a `video/`, música a `audio/`. Las carpetas `media/`, `datos/` y `.hyperframes/` las maneja el motor: no pongas nada ahí.

Después decide la **personalidad de animación** (`estilo` en `marca.json`): cómo entran los elementos, qué transición se usa y qué fondo lleva cada escena. Dos marcas no deben moverse igual. Cómo elegir isotipo, firma, personalidad y ritmo: `references/lectura-de-marca.md`. Léelo antes de escribir el guion.

### 3. Guion ✋

Escribe el guion como tabla (escena, fondo, cómo entran los elementos, texto en pantalla, duración), con la personalidad y la firma elegidas y su porqué en una línea cada una. Espera la aprobación del usuario antes de renderizar. Construir y sacar capturas no cuesta nada: acompaña el guion con la hoja de contacto, porque el usuario juzga mejor viendo. Estructura y reglas del género: `references/genero.md`.

### 4. Escribir `marca.json`

Todo el video se describe ahí: colores, fuentes, firma y la lista de escenas. Esquema completo, todas las opciones y dos ejemplos: `references/marca-json.md`. La plantilla marca con `PENDIENTE` solo lo obligatorio (colores, fuente, frase, tomas); mientras quede alguno, `construir` se detiene. Todo lo demás es opcional: quita las escenas y campos que no apliquen a esta marca.

### 5. Construir, revisar y mirar

```
python BM construir PROYECTO      # marca.json -> index.html + tiempos + efectos
python BM revisar PROYECTO        # lint, validación y diseño, ya resumido: debe decir SIN ERRORES
python BM fotogramas PROYECTO     # capturas de cada escena + hoja de contacto
```

`revisar` separa lo que hay que atender de los avisos normales del motor (el informe completo queda en `renders/revisar.txt`). Abre la hoja de contacto (`renders/fotos/hoja.jpg`) y mírala: que `revisar` pase no dice cómo se ve. Para una zona concreta: `--de 10 --a 14 --cada 0.5` o `--en 3.2,5.1`, con `--nombre zona` para no pisar la hoja anterior. Corrige `marca.json` y repite. `construir` imprime por dónde entra cada escena (franjas, llenado, corte, firma): úsalo para comprobar que no se repite la misma transición. Lista de qué mirar y cómo arreglarlo: `references/revision.md`. Atiende los `AVISO` que imprime `construir` (imagen pequeña, isotipo con demasiadas anclas, duración larga).

### 6. Render ✋

```
python BM render PROYECTO --borrador      # rápido, para aprobar: renders/<marca>_borrador.mp4
python BM render PROYECTO                 # definitivo: renders/<marca>_imagen.mp4
python BM render PROYECTO --4k            # definitivo a 3840x2160 (vectores nítidos; fotos y videos se escalan)
```

Enseña el borrador (o la hoja de contacto) y espera el visto bueno antes del render definitivo.

### 7. Sonido ✋

```
python BM sonido PROYECTO                               # solo efectos
python BM sonido PROYECTO --musica audio/pista.mp3      # efectos + música alineada
```

Los efectos salen solos de los tiempos de la imagen. Con música, el motor mide el tempo, hace que el último golpe caiga en el cierre y avisa cuánto falta para que el ritmo entre justo en el revelado del logo. Si no hay pista y tienes una herramienta que genera música, **pide permiso antes de gastar créditos** y di el costo. Tú no puedes escuchar la mezcla: dilo al entregar y pide que la oigan. Guía de música, ancla manual y kit propio: `references/sonido.md`.

### 8. Entregar

```
python BM entregar PROYECTO
```

Deja en `renders/`: `<marca>_final.mp4` (con música), `<marca>_final_sin_musica.mp4`, `<marca>_imagen.mp4` (mudo) y `<marca>_revision.mp4` (ligero para compartir). Di qué quedó sin verificar.

## Reglas del género

Vienen del análisis de referencias y de correcciones reales de un cliente. Pesan más que tu gusto.

1. **La construcción del logo es lenta y fluida, pero sin tiempos muertos.** Segundos por paso, con anclas y manejadores que se ven viajar; un trazo rápido que se dibuja solo se lee como efecto genérico, así que no bajes `ritmo` de 0.85. Lo que sí se recorta son las esperas entre un paso y el siguiente (`pausas`): si el usuario siente que "se espera mucho", encadena los pasos, no los aceleres. Para logos con muchas piezas dibujadas hay otra construcción, `"construccion": "linea"`: una retícula de logo y un paso a paso en el que una pluma dibuja cada parte del logo, con sus anclas y manejadores, antes de rellenarlo (`pasos` en `references/marca-json.md`). Ahí la regla es la misma: 4 a 5 s por pluma, nunca todo el logo en un suspiro.
2. **Todo barrido lleva suavizado** de entrada y salida. Nada entra de golpe salvo los cortes entre mockups.
3. **El detalle técnico va solo en el isotipo.** El nombre entra limpio, ya sólido. Si el isotipo pasa de unas 60 anclas, elige menos piezas.
4. **Un solo movimiento firma**, derivado del logo, repetido en transiciones y cierre. No mezcles tipos de barrido.
5. **Solo colores de la paleta y solo fuentes de la marca.**
6. **Imágenes originales, sin enfoque añadido.** Si una imagen es chica, pide otra o usa una toma de `tarjetas` o `partida`, donde se muestra más pequeña.
7. **Poco texto y con tiempo de lectura**: medio segundo más 0.3 s por palabra.
8. **Duración**: 36 a 50 s. Si se pasa, quita `espacios`, quita `degradado` o usa menos tomas antes que acelerar la construcción.
9. **No repitas el mismo barrido en todas las escenas**: el género se vuelve "PowerPoint". El motor ya alterna (franjas, llenado, corte, firma); no fuerces `"entrada": "firma"` en todo.
10. **Estilo propio**: aprende la gramática de una referencia, no copies sus escenas ni sus fondos.
11. **Cada marca, su animación.** Cambiar colores y logo sobre las mismas entradas, transiciones y fondos se nota y se rechaza ("se parece mucho al anterior"). Elige el `estilo` por la personalidad de la marca, da a cada escena su `fondo` y, si ninguna personalidad existente le queda, crea una nueva antes que reutilizar la más cercana (`references/personalizar.md`).

## Cuando el motor no alcanza

- Ninguna personalidad le queda a la marca: crea una (tres archivos pequeños). Guía: `references/personalizar.md`.
- Un paso de construcción hecho a mano (un corte, una extensión, una rotación propia del logo) o un adorno extra: `extra.js` y `extra.css` en el proyecto. API y contrato de HyperFrames: `references/personalizar.md`.
- Errores de instalación, de render o de `revisar`: `references/problemas.md`.
- Formato vertical 9:16: el motor compone a 1920x1080. No lo prometas como salida directa; ver `references/problemas.md`.

## Cierre de cada entrega

Di en pocas líneas: qué archivos quedaron y dónde, qué se verificó (revisión sin errores, capturas vistas, niveles medidos) y qué no (la mezcla a oído, imágenes pequeñas que quedaron, cualquier `AVISO` sin resolver).
