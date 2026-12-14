"""Empaqueta el plugin para repartirlo. Uso:  python empaquetar.py

Genera en dist/:
  brand-motion.plugin      el plugin (para la app de Claude y para instalar como plugin)
  brand-motion.skill       solo la skill (para subirla como skill o copiarla a una carpeta de skills)
  brand-motion-repo.zip    esta carpeta completa (para subirla a GitHub o a una nube)
Antes comprueba la estructura mínima del plugin.
"""
import json
import re
import sys
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
PLUGIN = RAIZ / "plugins" / "brand-motion"
SKILL = PLUGIN / "skills" / "brand-motion"
DIST = RAIZ / "dist"
FUERA = ("__pycache__", ".DS_Store", ".pyc", "Thumbs.db")


def validar():
    errores = []
    for man in (PLUGIN / "plugin.json", PLUGIN / ".claude-plugin" / "plugin.json", PLUGIN / ".codex-plugin" / "plugin.json",
                RAIZ / ".claude-plugin" / "marketplace.json", RAIZ / ".agents" / "plugins" / "marketplace.json"):
        try:
            d = json.loads(man.read_text(encoding="utf-8"))
        except Exception as ex:
            errores.append(f"{man.relative_to(RAIZ)}: JSON inválido o ausente ({ex})")
            continue
        nombre = d.get("name", "")
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", nombre):
            errores.append(f"{man.relative_to(RAIZ)}: `name` debe ir en minúsculas con guiones")
    versiones = {json.loads((PLUGIN / f).read_text(encoding="utf-8")).get("version")
                 for f in ("plugin.json", ".claude-plugin/plugin.json", ".codex-plugin/plugin.json")}
    if len(versiones) != 1:
        errores.append(f"los tres manifiestos tienen versiones distintas: {versiones}")
    sk = SKILL / "SKILL.md"
    if not sk.exists():
        errores.append("falta SKILL.md")
    else:
        txt = sk.read_text(encoding="utf-8")
        m = re.match(r"---\n(.*?)\n---\n", txt, re.S)
        if not m or not re.search(r"^name:\s*brand-motion\s*$", m.group(1), re.M) or "description:" not in m.group(1):
            errores.append("SKILL.md: el encabezado necesita `name: brand-motion` y `description`")
        for ref in re.findall(r"`(references/[\w\-./]+\.md)`", txt):
            if not (SKILL / ref).exists():
                errores.append(f"SKILL.md menciona {ref} y no existe")
        palabras = len(re.sub(r"---\n.*?\n---\n", "", txt, flags=re.S).split())
        print(f"SKILL.md: {palabras} palabras")
    for f in ("scripts/bm.py", "scripts/preparar.ps1", "scripts/preparar.sh", "assets/motor/film.js", "assets/motor/film.css", "assets/ejemplo/marca.json", "assets/ejemplo/logo/orbita.svg"):
        if not (SKILL / f).exists():
            errores.append(f"falta {f}")
    return errores


def comprimir(destino, base, prefijo=""):
    n = 0
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(base.rglob("*")):
            rel = p.relative_to(base)
            if p.is_dir() or any(x in str(rel) for x in FUERA) or rel.parts[0] in ("dist", ".git"):
                continue
            z.write(p, (Path(prefijo) / rel).as_posix())
            n += 1
    print(f"{destino.name}: {n} archivos, {destino.stat().st_size / 1024:.0f} KB")


def main():
    errores = validar()
    if errores:
        print("No se empaqueta. Corrige:\n  - " + "\n  - ".join(errores))
        sys.exit(1)
    DIST.mkdir(exist_ok=True)
    comprimir(DIST / "brand-motion.plugin", PLUGIN)
    comprimir(DIST / "brand-motion.skill", SKILL, "brand-motion")
    comprimir(DIST / "brand-motion-repo.zip", RAIZ, "brand-motion")
    print(f"Listo en {DIST}")


if __name__ == "__main__":
    main()
