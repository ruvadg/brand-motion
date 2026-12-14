# brand-motion

Plugin para agentes de IA que crea **videos de identidad de marca en motion graphics**: el logo se construye con vectores (anclas y manejadores que se mueven), después vienen la paleta, la tipografía, fotos dentro del isotipo, mockups en transición, una frase y el cierre. Cada marca recibe un movimiento firma derivado de la geometría de su logo. Sale en 1920x1080, con efectos de sonido y música alineada.

Le das al agente el logo en SVG, la paleta, las tipografías y las imágenes de la marca; el plugin trae las instrucciones, el motor y el instalador de todo lo necesario.

## Empezar en 3 pasos

1. **Instala el plugin** en Claude Code (terminal, app de escritorio o VS Code):

   ```
   /plugin marketplace add ruvadg/brand-motion
   /plugin install brand-motion@ruva-brand-motion
   ```

2. **Prepara tu computadora.** Pídele a Claude: *"Prepara mi equipo para brand-motion y haz la prueba."* Claude revisa qué falta, te dice qué va a instalar (Python si no lo tienes, Node.js, FFmpeg, HyperFrames y su Chrome) y renderiza 5 segundos de la marca de ejemplo para confirmar que todo funciona. No tienes que instalar nada a mano ni dar permisos de administrador.

3. **Pide tu video.** Junta en una carpeta el logo en SVG, la paleta, las tipografías y los mockups, y escribe:

   > Haz un brand motion de esta marca. El logo está en `marca/logo.svg`, la paleta y las fuentes en `marca/manual.pdf` y las fotos en `marca/img`.

### Lo que necesitas

- Una computadora (Windows, macOS o Linux) con Claude Code o la app de escritorio de Claude. El video se renderiza en tu máquina: desde el chat del teléfono Claude puede escribir el guion, pero no renderizar.
- El **logo en SVG**, con los textos convertidos a curvas y los trazos expandidos. Con un PNG o un logo vectorizado en automático la construcción se ve sucia.
- Paleta (nombres y hex), los archivos de las tipografías y las imágenes originales de los mockups.
- Unos 2 GB libres para las herramientas.

## Qué contiene

```
brand-motion/
├── README.md                       este archivo
├── AGENTS.md                       entrada para agentes que no leen skills
├── .claude-plugin/marketplace.json catálogo para Claude Code
├── .agents/plugins/marketplace.json catálogo para Codex y ChatGPT
└── plugins/brand-motion/
    ├── plugin.json                 manifiesto (formato abierto de plugins)
    ├── .claude-plugin/plugin.json  manifiesto para Claude
    ├── .codex-plugin/plugin.json   manifiesto para Codex
    └── skills/brand-motion/        LA SKILL (carpeta autocontenida)
        ├── SKILL.md                instrucciones para el agente
        ├── references/             guías: género, lectura de marca, marca.json, revisión, sonido...
        ├── scripts/bm.py           un solo comando para todo
        └── assets/                 motor (film.js, film.css) y un ejemplo completo
```

La carpeta `skills/brand-motion/` es un Agent Skill estándar: funciona sola, copiada en la carpeta de skills de cualquier agente compatible.

## Instalar

### Claude Code (terminal, escritorio o VS Code)

Desde GitHub, sin descargar nada (necesita [Git](https://git-scm.com/downloads) instalado):

```
/plugin marketplace add ruvadg/brand-motion
/plugin install brand-motion@ruva-brand-motion
```

Lo mismo desde la terminal del sistema, fuera de una sesión:

```
claude plugin marketplace add ruvadg/brand-motion
claude plugin install brand-motion@ruva-brand-motion
```

En la app de escritorio, pestaña Code: botón **+** junto al cuadro de mensaje y **Add plugins** (o **Plugins > Browse plugins**). Lo que instalas en la terminal aparece también en la app y en VS Code, porque comparten ajustes.

**Actualizar** cuando salga una versión nueva:

```
claude plugin marketplace update ruva-brand-motion
claude plugin update brand-motion@ruva-brand-motion
```

Desde una carpeta de tu computadora (si descargaste el repositorio en ZIP): `/plugin marketplace add RUTA/A/brand-motion`.

O solo la skill, sin plugin: copia `plugins/brand-motion/skills/brand-motion` a `~/.claude/skills/brand-motion` (para ti) o a `.claude/skills/brand-motion` dentro de un proyecto (para quien abra ese proyecto, también en la nube).

### Claude (app de escritorio o claude.ai)

Descarga `brand-motion.plugin` o `brand-motion.skill` de la [última versión publicada](https://github.com/ruvadg/brand-motion/releases/latest). Sube `brand-motion.plugin` en la sección de plugins, o `brand-motion.skill` en Ajustes > Capacidades > Skills.

### Codex (CLI, IDE o nube) y ChatGPT

Solo la skill: copia `plugins/brand-motion/skills/brand-motion` a `~/.agents/skills/brand-motion` (para ti) o a `.agents/skills/brand-motion` dentro de un repositorio.

Como plugin:

```
codex plugin marketplace add ruvadg/brand-motion        (o la ruta a esta carpeta)
```

y después instálalo desde el directorio de plugins de la app de escritorio de ChatGPT. Para uso personal también vale copiar `plugins/brand-motion` a `~/.codex/plugins/brand-motion` y `.agents/plugins/marketplace.json` a `~/.agents/plugins/marketplace.json`, y reiniciar la app.

En ChatGPT, las skills sueltas funcionan en la app de escritorio; en la web y el móvil hace falta instalarla como plugin. El video se renderiza donde haya una terminal: en un chat sin ejecución de comandos el agente puede dirigir (lectura de marca, guion, `marca.json`) pero no renderizar.

### Cualquier otro agente (Cursor, Gemini CLI, Copilot, un agente propio)

Si lee Agent Skills, copia la carpeta de la skill a donde ese agente las busque. Si no, deja esta carpeta en el proyecto: `AGENTS.md` le dice al agente que lea `SKILL.md` y siga sus pasos.

### En una nube o servidor

Sube esta carpeta al repositorio del proyecto (como `.claude/skills/brand-motion` o `.agents/skills/brand-motion`) y pon esto en el script de preparación del entorno:

```
python3 .agents/skills/brand-motion/scripts/bm.py instalar --si
```

## Programas que necesita

Python 3.9+, Node.js 22+, FFmpeg y HyperFrames con su Chrome sin cabeza. No hay que instalarlos a mano: el agente lo hace al preparar el equipo.

**Si el equipo no tiene Python**, el preparador lo instala (un Python portátil y verificado dentro de `~/.brand-motion`, sin administrador) y después instala todo lo demás:

```
powershell -NoProfile -ExecutionPolicy Bypass -File "plugins/brand-motion/skills/brand-motion/scripts/preparar.ps1"     (Windows)
sh plugins/brand-motion/skills/brand-motion/scripts/preparar.sh                                                         (macOS y Linux)
```

Si ya hay Python:

```
python plugins/brand-motion/skills/brand-motion/scripts/bm.py doctor
python plugins/brand-motion/skills/brand-motion/scripts/bm.py instalar --si
python plugins/brand-motion/skills/brand-motion/scripts/bm.py prueba
```

`instalar` usa winget (Windows), Homebrew (macOS) o apt (Linux) cuando existen; sin permisos de administrador deja Node y FFmpeg en `~/.brand-motion`. `prueba` construye y renderiza 5 segundos del ejemplo incluido para confirmar que la máquina está lista.

## Usarlo

Con el plugin instalado, pídele al agente algo como:

> Haz un brand motion de esta marca. El logo está en `marca/logo.svg`, la paleta y las fuentes en `marca/manual.pdf` y las fotos en `marca/img`.

El agente revisa el equipo, lee el logo, te propone el guion, construye, te enseña capturas, renderiza y monta el sonido. Te pide aprobación en tres momentos: guion, borrador y sonido.

## Novedades de la versión 1.2.0

- **El plugin instala Python cuando falta.** Ya no hay que instalar nada a mano antes de empezar: un preparador (`preparar.ps1` en Windows, `preparar.sh` en macOS y Linux) busca Python y, si no está, baja uno portátil y verificado a `~/.brand-motion`, sin permisos de administrador.

## Novedades de la versión 1.1.0

- **`suavizado`** en la construcción en línea del logo: cada paso acelera y frena, para una construcción más ágil sin perder lectura.
- **Render en 4K**: `bm.py render PROYECTO --4k` (3840x2160; los vectores salen nítidos, las fotos y videos se escalan).
- **Escena `libre`**: un lienzo vacío con fondo y duración propios para animar a mano desde `extra.js`.
- Corregido: sin música, el video final se cortaba en el último efecto de sonido y perdía el cierre.

## Estado de las pruebas (versión 1.2.0)

- Preparador sin Python: probado en Windows 11 simulando un equipo que solo tiene el atajo de la Microsoft Store. Instaló el Python portátil, preparó lo demás, renderizó la prueba, bajó una fuente y mezcló sonido con ese Python; una descarga con la suma alterada se rechazó. El preparador de macOS y Linux **no se ha ejecutado** en esos sistemas: solo se revisó su sintaxis y que los paquetes y sus sumas existan.

- Probado de punta a punta en Windows 11 con cuatro marcas distintas (horizontal oscuro con diagonal; el mismo en versión apilada, con el nombre en dos renglones; redondo apilado sobre fondo claro; escudo lúdico con la personalidad juguetona, entregado en 4K): revisión de HyperFrames sin errores, render y mezcla de sonido.
- Prueba a ciegas: un agente sin contexto previo, solo con esta skill, llevó una marca de cero a un borrador renderizado sin que fallara ningún comando. Los defectos que encontró (nombres en dos renglones, primer cuadro vacío, sugerencia de isotipo en logos apilados, huecos en las instrucciones) están corregidos en esta versión; la prueba a ciegas no se repitió después de corregir.
- Instalador: probada en Windows la ruta sin administrador (Node oficial con suma verificada y FFmpeg por npm). Las rutas de macOS y Linux están escritas con el mismo código pero **no se han ejecutado** todavía en esas plataformas.
- La mezcla de sonido se verificó con medidores (niveles y tiempos), no a oído.
- Formato: solo 16:9.

## Créditos y licencias

- Python portátil, solo si el equipo no tiene Python: en Windows el paquete oficial de [python.org](https://www.python.org/) (licencia PSF); en macOS y Linux la compilación de [python-build-standalone](https://github.com/astral-sh/python-build-standalone). Se descargan al preparar el equipo; no van dentro del plugin.
- Render: [HyperFrames](https://github.com/heygen-com/hyperframes) (Apache-2.0) y GSAP, que se descargan al instalar; no van dentro del plugin.
- El ejemplo usa la fuente Space Grotesk (SIL Open Font License; ver `assets/ejemplo/fuentes/OFL.txt`).
- Los efectos de sonido se sintetizan en la máquina; no hay audio de terceros.
