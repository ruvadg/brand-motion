# Instalación

## Qué hace falta

| Programa | Para qué | Versión |
|---|---|---|
| Python | ejecutar `bm.py` (solo biblioteca estándar, sin `pip install`). Si falta, lo instala el preparador (abajo) | 3.9 o superior |
| Node.js con npm/npx | ejecutar HyperFrames | 22 o superior |
| FFmpeg y FFprobe | codificar video, medir imágenes, mezclar sonido | 5 o superior |
| HyperFrames | motor de render (se baja con `npx`, versión fijada en `scripts/bmlib/util.py`) | la fijada |
| Chrome sin cabeza | lo descarga HyperFrames en su caché | el que pida HyperFrames |

Espacio: unos 600 MB entre Chrome, Node y cachés, más los renders.

## Si el equipo no tiene Python

`bm.py` es Python, así que no puede instalarse a sí mismo. Para eso está el preparador, que corre con lo que el sistema ya trae:

```
powershell -NoProfile -ExecutionPolicy Bypass -File "RUTA/scripts/preparar.ps1"     (Windows)
sh "RUTA/scripts/preparar.sh"                                                       (macOS y Linux)
```

1. Busca un Python 3.9 o superior ya instalado (en Windows descarta el atajo de la Microsoft Store; en macOS, el señuelo `/usr/bin/python3` cuando no están las herramientas de Xcode).
2. Si no hay, baja uno portátil a `~/.brand-motion/python`, sin instalador, sin administrador y sin tocar el PATH ni el registro:
   - **Windows**: el paquete oficial "embeddable" de python.org. Comprueba la suma SHA-256 y que `python.exe` lleve la firma digital de la Python Software Foundation.
   - **macOS y Linux**: la compilación portátil de [python-build-standalone](https://github.com/astral-sh/python-build-standalone) (la que usa `uv`), con su suma SHA-256 comprobada. python.org no publica un Python que se instale sin contraseña en estos sistemas.
3. Guarda la ruta en `~/.brand-motion/python.txt` e imprime `PYTHON=<ruta>`.
4. Corre `bm.py instalar --si` con ese Python.

Opciones: `-SoloPython` / `--solo-python` se detiene tras el paso 3; `-Forzar` / `--forzar` ignora los Python del sistema e instala el portátil.

Después, llama a `bm.py` con esa ruta completa: el `python` del sistema sigue sin existir. El Python portátil de Windows no trae `pip`; al motor no le hace falta, pero `scripts/extras/texto_a_curvas.py` (que usa fontTools) necesita un Python completo.

## Un comando

```
python BM doctor            # qué hay y qué falta
python BM instalar --si     # instala lo que falte, sin preguntar
python BM prueba            # construye, revisa y renderiza 5 s del ejemplo incluido
```

Sin `--si`, `instalar` muestra el plan y pregunta (o, sin terminal interactiva, solo lo muestra). Antes de correrlo con `--si`, di al usuario qué se va a instalar.

### Qué hace `instalar` en cada sistema

| Sistema | Node | FFmpeg | Si no hay permisos |
|---|---|---|---|
| Windows | `winget install OpenJS.NodeJS.LTS` | `winget install Gyan.FFmpeg` | Node oficial (zip de nodejs.org, con suma SHA-256 verificada) y FFmpeg por npm (`ffmpeg-static`, `ffprobe-static`), todo en `~/.brand-motion` |
| macOS | `brew install node` | `brew install ffmpeg` | igual: Node oficial y FFmpeg por npm en `~/.brand-motion` |
| Linux y contenedores | Node oficial en `~/.brand-motion` (las distribuciones suelen traer uno viejo) | `apt-get`, `dnf` o `apk` si es root o hay `sudo` sin contraseña; si no, por npm | todo en `~/.brand-motion` |

Después, en todos: apaga la telemetría de HyperFrames, descarga su Chrome (`hyperframes browser ensure`) y guarda GSAP en caché para renderizar sin red. En Linux, si a Chrome le faltan bibliotecas del sistema, las instala con `apt-get` cuando puede; si no, imprime la línea exacta para que la corra alguien con permisos.

`--sin-sistema` evita winget, brew y apt: instala solo en `~/.brand-motion`. La variable `BRAND_MOTION_HOME` cambia esa carpeta.

Nada de esto modifica el PATH del sistema: `bm.py` añade sus carpetas solo para sus propios procesos.

## Dónde funciona

| Entorno | Estado |
|---|---|
| Computadora propia (Windows, macOS, Linux) con un agente con terminal: Claude Code, Codex, Cursor, Gemini CLI y similares | Completo. |
| Sesiones en la nube con terminal y red (Claude Code en la web, Codex en la nube, Codespaces, un servidor) | Completo. Corre `instalar --si` al empezar cada sesión nueva: esos entornos se crean limpios. En Codex en la nube, ponlo en el script de preparación del entorno, que es cuando hay red. |
| App de escritorio de ChatGPT o Claude con acceso a la computadora | Completo: los comandos corren en la máquina del usuario. |
| Chat sin terminal (web o móvil sin ejecución de código) | Solo dirección: lectura de marca, guion y `marca.json`. El render necesita una máquina con terminal. |
| Entorno de código sin red | Construye si ya están instalados Node, FFmpeg y la caché de HyperFrames; no puede instalar nada. |

## Privacidad

- HyperFrames trae telemetría de uso: `bm.py` la apaga en cada llamada (`HYPERFRAMES_NO_TELEMETRY=1`, `DO_NOT_TRACK=1`) e `instalar` la desactiva de forma persistente.
- No se instalan las skills de HeyGen ni se inicia sesión en ningún servicio. El render es local.
- Lo único que sale a la red: las descargas de instalación (nodejs.org, npm, jsDelivr, el Chrome de HyperFrames y, si faltaba Python, python.org o GitHub) y, si se usa, `bm.py fuente` (Fontsource). El logo, las imágenes y los videos de la marca no salen de la máquina.

## Actualizar HyperFrames

La versión está fijada para que un proyecto se vea igual meses después. Para subirla: cambia `HF_VERSION` en `scripts/bmlib/util.py`, corre `python BM prueba` y revisa las capturas antes de usarla con un cliente.

## Desinstalar

Borra `~/.brand-motion` (ahí está también el Python portátil, si se instaló) y, si quieres, la caché de Chrome de HyperFrames (`~/.cache/hyperframes`). Node y FFmpeg instalados con winget, brew o apt se quitan con su propio gestor.
