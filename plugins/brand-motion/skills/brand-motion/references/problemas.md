# Problemas y soluciones

## Instalación

| Síntoma | Causa | Qué hacer |
|---|---|---|
| `python` no se reconoce, o en Windows abre la Microsoft Store | El equipo no tiene Python | Corre el preparador, que no necesita Python: `powershell -NoProfile -ExecutionPolicy Bypass -File "RUTA/scripts/preparar.ps1"` en Windows o `sh "RUTA/scripts/preparar.sh"` en macOS y Linux. Después usa la ruta que imprime (`PYTHON=...`, guardada en `~/.brand-motion/python.txt`) en lugar de `python` |
| `doctor` dice que falta Node aunque está instalado | Es una versión menor a 22 | `python BM instalar --si` deja un Node 22 propio en `~/.brand-motion` sin tocar el del sistema |
| Tras `winget install`, sigue "no está" | La terminal no ha recargado el PATH | Vuelve a correr `doctor`; `bm.py` ya busca en las carpetas de winget. Si persiste, `instalar --si --sin-sistema` |
| `npm install ffmpeg-static` falla | Red con proxy o registro bloqueado | Instala FFmpeg con el gestor del sistema o descárgalo de ffmpeg.org y ponlo en el PATH |
| Chrome no arranca en Linux (`error while loading shared libraries`) | Contenedor mínimo sin bibliotecas gráficas | Como root: la línea `apt-get install -y ...` que imprime `instalar` |
| Chrome falla al arrancar en un contenedor o como root | El aislamiento de Chrome no está disponible ahí | HyperFrames lo detecta y arranca sin aislamiento por su cuenta. Si aun así falla, define `HYPERFRAMES_CHROME_SANDBOX=0` antes de correr `bm.py` |
| `npx` pide confirmación y se queda esperando | Terminal no interactiva | `bm.py` siempre pasa `--yes`; no llames a `npx hyperframes` a mano |

## Construcción

| Síntoma | Causa | Qué hacer |
|---|---|---|
| "marca.json todavía tiene campos por definir" | Quedan valores `PENDIENTE` | Complétalos o quita esa escena |
| "índices fuera de rango" | Cambió el SVG o se contó mal | `python BM analizar PROYECTO` y mira el mapa |
| "No se encontró ninguna forma con relleno" | El SVG es solo trazos, texto vivo o una imagen incrustada | Convertir textos a curvas, expandir trazos, exportar de nuevo |
| AVISO "Hay <text> en el SVG" (el eslogan no aparece en el logo) | El eslogan quedó como texto vivo | Lo mejor: exportar de nuevo con el texto en curvas. Si no se puede y tienes el archivo de la fuente: `pip install fonttools` y `python <skill>/scripts/extras/texto_a_curvas.py entrada.svg fuente.ttf salida.svg` (lee tamaño, espaciado y posición del propio SVG). Las letras quedan como piezas nuevas: vuelve a correr `analizar` porque los índices cambian. |
| El mapa muestra el logo como una sola pieza | Todo el logo es una imagen o un trazado sin separar | El lector ya separa islas; si aun así es una pieza, las formas están fusionadas: pide el archivo de trabajo |
| AVISO de imagen pequeña | La imagen mide menos de lo que ocupa en pantalla | Pide el original. No la escales ni la enfoques |
| AVISO de más de 70 anclas | Isotipo demasiado complejo | Menos piezas en `isotipo` |

## Render

| Síntoma | Causa | Qué hacer |
|---|---|---|
| El render falla al empezar y al repetir funciona | Chrome tardó en arrancar | Repite una vez. Si falla siempre, `python BM doctor` |
| Poco espacio en disco | El render usa temporales | Libera 3 GB o más |
| Render muy lento | Máquina con pocos núcleos o sin GPU | Aprueba con `--borrador`; el definitivo, una sola vez |
| Fuente distinta entre la captura y el render | Fuente del sistema, no del proyecto | Pon los archivos en `fuentes/` y decláralos |
| Franjas visibles en degradados oscuros | Bandeo de 8 bits | El grano del motor lo reduce; no lo quites |
| Quiero renderizar solo un tramo | | `python BM render PROYECTO --borrador --de 12 --a 20` |

## Sonido

| Síntoma | Causa | Qué hacer |
|---|---|---|
| "no existe el video ..._imagen.mp4" | Solo hay borrador | `python BM render PROYECTO` sin `--borrador` |
| La música no cae en el cierre | Pista sin pulso claro o sin golpe final | `python BM musica pista` y usa `--ancla M:V` |
| Se nota el empalme | El bucle cayó en un cambio de la pista | `--bucle A:B` sobre un tramo estable, en múltiplos del compás |
| Los efectos tapan la música o al revés | Niveles | `--nivel-musica` (0.4 a 0.9) |

## Formato vertical (9:16)

El motor compone a 1920x1080 y sus escenas están maquetadas para ese cuadro. No hay salida vertical directa. Opciones honestas, de mejor a peor:

1. Un segundo proyecto con menos escenas pensado para vertical requiere adaptar el motor (posiciones y tamaños en `escenas.py` y `film.css`): es trabajo de desarrollo, no una opción.
2. Entregar el 16:9 dentro de un lienzo 1080x1920 con el fondo de la marca arriba y abajo (FFmpeg: `scale=1080:-2,pad=1080:1920:0:(oh-ih)/2:color=<fondo>`). Sirve para historias; el video se ve pequeño.

Di cuál se hizo; no llames "versión vertical" a la opción 2 sin explicarlo.

## Límites conocidos del motor

- Logos de solo trazo (línea sin relleno): hay que expandirlos antes.
- Degradados dentro del logo: se construye en un color; `cierre` con `"color": "original"` respeta rellenos planos, no degradados.
- Una sola línea para la frase.
- Idiomas de derecha a izquierda: no probados.
