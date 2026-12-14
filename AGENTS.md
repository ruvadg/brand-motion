# brand-motion

Esta carpeta contiene una skill para crear videos de identidad de marca en motion graphics (brand motion).

Cuando el usuario pida un brand motion, un video de identidad de marca, animar la construcción de un logo o un showreel de marca:

1. Lee completo `plugins/brand-motion/skills/brand-motion/SKILL.md` y sigue sus pasos en orden.
2. Lee los archivos de `plugins/brand-motion/skills/brand-motion/references/` cuando `SKILL.md` te envíe a ellos.
3. Usa siempre `plugins/brand-motion/skills/brand-motion/scripts/bm.py` para instalar, construir, revisar, renderizar y montar el sonido. No llames a `npx hyperframes` directamente.

Antes del primer video en una máquina: `python plugins/brand-motion/skills/brand-motion/scripts/bm.py doctor` y, si falta algo, `... bm.py instalar --si` (dile antes al usuario qué se va a instalar).
