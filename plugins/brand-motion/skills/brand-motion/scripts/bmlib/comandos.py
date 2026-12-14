"""Comandos de bm.py."""
import re
import shutil
from pathlib import Path

from . import analisis, svg
from .util import HF_VERSION, dec, escribir_json, fallo, ffmpeg, hf, hf_filtrado, leer_json


def _proy(a):
    p = Path(a.proyecto).resolve()
    if not p.is_dir():
        fallo(f"no existe la carpeta del proyecto: {p}")
    return p


# ------------------------------------------------------------------ instalación
def instalar(a):
    from . import instalar as inst
    inst.instalar(si=a.si, sin_sistema=a.sin_sistema)


def doctor(a):
    from . import instalar as inst
    raise SystemExit(0 if inst.doctor() else 1)


# ------------------------------------------------------------------ proyecto
def nuevo(a):
    dst = Path(a.carpeta).resolve()
    logo = Path(a.logo).resolve()
    if not logo.exists():
        fallo(f"no existe el logo: {logo}")
    if logo.suffix.lower() != ".svg":
        fallo("el logo debe ser un SVG vectorial (con los textos convertidos a curvas).")
    if (dst / "marca.json").exists():
        fallo(f"ya hay un proyecto en {dst} (existe marca.json). Usa otra carpeta o edita ese.")
    for d in ("logo", "fuentes", "img", "video", "audio", "datos", "renders", "media/_gen"):
        (dst / d).mkdir(parents=True, exist_ok=True)
    shutil.copyfile(logo, dst / "logo" / logo.name)
    slug = re.sub(r"[^a-z0-9]+", "-", (a.nombre or dst.name).lower()).strip("-") or "marca"
    escribir_json(dst / "meta.json", {"id": slug, "name": slug})
    escribir_json(dst / "hyperframes.json", {"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
                                             "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "media"},
                                             "media": {"autoProxy": True}})
    escribir_json(dst / "package.json", {"name": slug, "private": True, "type": "module", "scripts": {
        "check": f"npx --yes hyperframes@{HF_VERSION} check", "render": f"npx --yes hyperframes@{HF_VERSION} render"}})
    doc = svg.leer(dst / "logo" / logo.name)
    sug = analisis.sugerir(doc)
    iso = [doc["piezas"][i] for i in sug["isotipo"]]
    fir = analisis.firma(iso) if iso else {"sugerencia": {"tipo": "barrido", "angulo": 0, "desde": "izquierda"}}
    rellenos = []
    for p in doc["piezas"]:
        f = p["fill"].lower()
        if re.fullmatch(r"#[0-9a-f]{3}([0-9a-f]{3})?", f) and f not in rellenos:
            rellenos.append(f)
    marca = {
        "marca": a.nombre or "PENDIENTE: nombre de la marca",
        "idioma": "es",
        "logo": {"svg": f"logo/{logo.name}", "isotipo": sug["isotipo"], "letras": sug["letras"], "extras": sug["extras"]},
        "colores": "PENDIENTE: lista de colores de la marca, p. ej. [{\"nombre\": \"Azul Volt\", \"rol\": \"Primario\", \"hex\": \"#2457FF\"}, ...]"
                   + (f" (rellenos encontrados en el SVG: {', '.join(rellenos)})" if rellenos else ""),
        "fuentes": {"titulos": {"familia": "PENDIENTE: familia tipográfica de la marca", "archivos": {}}},
        "firma": fir["sugerencia"],
        "_ayuda": "Solo lo marcado PENDIENTE es obligatorio. Lo demás es opcional: quita la escena o el campo que no aplique. "
                  "Todas las opciones: references/marca-json.md",
        "escenas": [
            {"tipo": "logo"},
            {"tipo": "paleta"},
            {"tipo": "tipografia"},
            {"tipo": "ventanas", "fotos": [], "titulares": []},
            {"tipo": "aplicaciones", "tomas": "PENDIENTE: lista de tomas con los mockups, p. ej. [{\"tipo\": \"imagen\", \"src\": \"img/mockup-1.jpg\"}]; si no hay mockups, quita esta escena"},
            {"tipo": "frase", "texto": "PENDIENTE: frase de marca con *énfasis*"},
            {"tipo": "cierre"},
        ],
    }
    escribir_json(dst / "marca.json", marca)
    dec(f"Proyecto creado en {dst}")
    a.proyecto = str(dst)
    a.sin_mapa = False
    analizar(a)
    dec("\nSiguiente: completa marca.json (colores, fuentes, textos, imágenes) y corre `bm.py construir`.")


def analizar(a):
    proy = _proy(a)
    cfg = leer_json(proy / "marca.json")
    doc = svg.leer(proy / cfg["logo"]["svg"])
    sug = analisis.sugerir(doc)
    idx = cfg["logo"].get("isotipo") or sug["isotipo"]
    iso = [doc["piezas"][i] for i in idx if 0 <= i < len(doc["piezas"])]
    fir = analisis.firma(iso) if iso else {}
    filas = analisis.resumen(doc)
    dec(f"Logo: {cfg['logo']['svg']} · viewBox {doc['viewBox']} · {len(filas)} piezas")
    dec("  i   caja (x0, y0, x1, y1)                 anclas curvas relleno")
    for f in filas:
        dec(f"  {f['i']:<3} {str(f['bbox']):<38} {f['anclas']:<6} {f['curvas']:<6} {f['relleno']}")
    actual = cfg["logo"]
    dec(f"En marca.json ahora: isotipo {actual.get('isotipo')} · letras {actual.get('letras')} · extras {actual.get('extras')}")
    if (actual.get("isotipo"), actual.get("letras"), actual.get("extras")) != (sug["isotipo"], sug["letras"], sug["extras"]):
        dec(f"Propuesta automática (solo referencia): isotipo {sug['isotipo']} · letras {sug['letras']} · extras {sug['extras']}")
    dec(f"  ({sug.get('nota', '')})")
    if fir:
        dec(f"Geometría del isotipo {idx} ({sum(p['anclas'] for p in iso)} anclas): redondez {fir['redondez']} · {fir['piezas']} piezas · proporción {fir['proporcion']}"
            + (f" · diagonal de {fir['diagonal']['angulo']}° que ocupa {fir['diagonal']['peso'] * 100:.0f} % del contorno" if "diagonal" in fir else ""))
        dec(f"Firma sugerida para ese isotipo: {fir['sugerencia']}  ->  {fir['porque']}")
        if cfg.get("firma") != fir["sugerencia"]:
            dec(f"  (marca.json tiene firma {cfg.get('firma')}; cámbiala si esta te convence más)")
    for av in doc["avisos"]:
        dec("AVISO: " + av)
    escribir_json(proy / "datos" / "logo.json", {"viewBox": doc["viewBox"], "piezas": filas, "sugerencia": sug, "firma": fir, "avisos": doc["avisos"]})
    if not getattr(a, "sin_mapa", False):
        out = analisis.mapa(doc, proy / "datos" / "_mapa", proy / "datos" / "mapa-logo.png")
        if out:
            dec(f"Mapa de piezas: {out}  (míralo para confirmar isotipo / letras / extras)")


def fuente(a):
    from . import fuentes
    fuentes.bajar(_proy(a), a.familia, a.pesos or [400, 700], a.rol)


def construir(a):
    from . import construir as c
    c.construir(_proy(a))


NORMALES = {
    "nested_structure_needs_subcomposition": "el motor arma todo en un solo archivo a propósito",
    "composition_file_too_large": "la geometría del logo va dentro del archivo",
    "timeline_track_too_dense": "muchas escenas cortas seguidas: es el bloque de mockups",
    "film_silent": "el sonido se añade después con `bm.py sonido`",
    "audio_none": "el sonido se añade después con `bm.py sonido`",
    "text_below_floor": "los rótulos técnicos pequeños son textura",
    "container_overflow": "asentamiento de escala de fotos y franjas",
    "content_overlap": "dos escenas se enciman durante una transición",
    "panel_out_of_canvas": "manchas del degradado y paneles de transición más grandes que el cuadro",
    "canvas_overflow": "las franjas de la paleta ya bajaron y esperan fuera del cuadro",
    "escaped_container": "las franjas de la paleta ya bajaron y esperan fuera del cuadro",
}


def revisar(a):
    """Corre `hyperframes check` y lo resume: errores, avisos que hay que atender y avisos normales del motor."""
    import re
    proy = _proy(a)
    r = hf(["check"], cwd=proy, check=False, captura=True, quiet=True)
    txt = r.stdout or ""
    (proy / "renders").mkdir(exist_ok=True)
    log = proy / "renders" / "revisar.txt"
    log.write_text(txt, encoding="utf-8")
    grupos = {}
    for ln in txt.splitlines():
        m = re.match(r"^\s*([⚠✗×✖ℹ])\s+(?:t=[\d., ]+s\s+)?([a-z][a-z0-9_]+)[: ]\s*(.*)$", ln)
        if not m:
            continue
        nivel = "error" if m.group(1) in "✗×✖" else ("aviso" if m.group(1) == "⚠" else "nota")
        g = grupos.setdefault((nivel, m.group(2)), [])
        g.append(re.sub(r";? ?see references/\S+\.md\.?", "", m.group(3)).strip())
    errores = [(c, v) for (n, c), v in grupos.items() if n == "error"]
    atender = [(c, v) for (n, c), v in grupos.items() if n != "error" and c not in NORMALES]
    normales = [(c, v) for (n, c), v in grupos.items() if n != "error" and c in NORMALES]
    paso = "Check passed" in txt and r.returncode == 0 and not errores
    dec(f"Revisión de {proy.name}: {'SIN ERRORES' if paso else 'CON ERRORES'}  (informe completo: {log})")
    for c, v in errores:
        dec(f"  ERROR {c} (x{len(v)}): {v[0][:300]}")
    if atender:
        dec("  Para atender (guía en references/revision.md):")
        for c, v in atender:
            dec(f"    - {c} (x{len(v)}): {v[0][:300]}")
            for extra in v[1:3]:
                dec(f"        · {extra[:220]}")
    if normales:
        dec("  Normales en este motor (no se tocan):")
        for c, v in normales:
            dec(f"    - {c} (x{len(v)}): {NORMALES[c]}")
    m = re.search(r"(\d+)/(\d+) text checks pass", txt)
    if m:
        dec(f"  Contraste: {m.group(1)} de {m.group(2)} textos pasan")
    if not paso:
        if not errores:
            dec(txt[-1500:])
        dec("Corrige los errores antes de renderizar.")
        raise SystemExit(1)


def _tiempos(a, proy):
    if a.en:
        return [float(x) for x in a.en.split(",") if x.strip()]
    tj = proy / "datos" / "tiempos.json"
    if not tj.exists():
        fallo("primero corre `bm.py construir`.")
    T = leer_json(tj)
    if a.cada or a.de is not None or a.a is not None:
        de = a.de if a.de is not None else 0.0
        hasta = a.a if a.a is not None else T["duracion"] - 0.05
        paso = a.cada or max(0.25, (hasta - de) / 11)
        out, t = [], de
        while t <= hasta + 1e-6:
            out.append(round(t, 2))
            t += paso
        return out
    out = []                                   # por defecto: dos momentos por escena
    for e in T["escenas"]:
        d = e["t1"] - e["t0"]
        out += [round(e["t0"] + min(1.2, d * 0.45), 2), round(e["t0"] + d * 0.85, 2)]
    return out


def fotogramas(a):
    """Capturas en momentos concretos y una hoja de contacto para revisarlas de un vistazo."""
    proy = _proy(a)
    ts = _tiempos(a, proy)
    out = proy / "renders" / "fotos" / a.nombre
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    rel = out.relative_to(proy).as_posix()
    args = ["snapshot", "--at", ",".join(str(t) for t in ts), "--no-end", "--keep", "--output", rel]
    if hf(args, cwd=proy, check=False, captura=True, quiet=True).returncode != 0:
        hf(args, cwd=proy)          # a veces el primer intento falla al arrancar Chrome: se repite una vez, ya con salida visible
    pngs = []
    for t in ts:
        nombre = f"at-{('%.3f' % t).rstrip('0').rstrip('.')}s.png"
        if (out / nombre).exists():
            pngs.append(out / nombre)
    if not pngs:
        pngs = sorted(out.glob("*.png"))
    if not pngs:
        fallo("no se generaron capturas.")
    cols = 4 if len(pngs) > 6 else 3 if len(pngs) > 2 else len(pngs)
    filas = -(-len(pngs) // cols)
    lista = out / "_lista.txt"
    lista.write_text("".join(f"file '{p.as_posix()}'\nduration 1\n" for p in pngs), encoding="utf-8")
    hoja = proy / "renders" / "fotos" / f"{a.nombre}.jpg"
    ffmpeg(["-f", "concat", "-safe", "0", "-i", str(lista), "-vf", f"scale=640:-1,tile={cols}x{filas}:padding=6:margin=6:color=0x202020",
            "-frames:v", "1", "-q:v", "3", str(hoja)])
    dec(f"Hoja de contacto: {hoja}")
    dec("Orden (izquierda a derecha, arriba a abajo), en segundos: " + ", ".join(str(t) for t in ts[:len(pngs)]))
    dec(f"Capturas a tamaño completo: {out}")


def render(a):
    proy = _proy(a)
    nombre = leer_json(proy / "meta.json").get("id", proy.name)
    salida = a.salida or f"renders/{nombre}_{'borrador' if a.borrador else 'imagen'}.mp4"
    args = ["render", "--output", salida]
    if a.borrador:
        args += ["--quality", "draft"]
    if getattr(a, "uhd", False):
        args += ["--resolution", "landscape-4k"]
    if a.de is not None:
        args += ["--start", str(a.de)]
    if a.a is not None:
        args += ["--end", str(a.a)]
    hf_filtrado(args, cwd=proy)
    if not (proy / salida).exists():
        fallo("el render no generó el archivo. Corre `bm.py doctor` y mira references/problemas.md")
    dec(f"Render listo: {proy / salida}")


# ------------------------------------------------------------------ sonido
def sfx(a):
    from . import sfx as s
    s.generar(_proy(a) / "audio" / "sfx")


def musica(a):
    from . import audio
    audio.analizar(Path(a.archivo))


def sonido(a):
    from . import audio
    audio.mezclar(_proy(a), a)


def entregar(a):
    from . import audio
    audio.entregar(_proy(a))


def prueba(a):
    """Autoprueba: copia el ejemplo incluido, lo construye, lo revisa y renderiza unos segundos."""
    import tempfile
    from . import construir as c
    from . import instalar as inst
    from .util import SKILL
    if not inst.doctor():
        raise SystemExit(1)
    dst = Path(a.carpeta).resolve() if a.carpeta else Path(tempfile.mkdtemp(prefix="brand-motion-prueba-"))
    if (dst / "marca.json").exists():
        fallo(f"ya hay un proyecto en {dst}; usa otra carpeta.")
    shutil.copytree(SKILL / "assets" / "ejemplo", dst, dirs_exist_ok=True)
    for d in ("img", "video", "audio", "datos", "renders", "media/_gen"):
        (dst / d).mkdir(parents=True, exist_ok=True)
    escribir_json(dst / "meta.json", {"id": "orbita", "name": "orbita"})
    escribir_json(dst / "hyperframes.json", {"paths": {"assets": "media"}})
    dec(f"Proyecto de prueba en {dst}")
    c.construir(dst)
    a.proyecto = str(dst)
    revisar(a)
    hf_filtrado(["render", "--output", "renders/orbita_prueba.mp4", "--quality", "draft", "--start", "9", "--end", "14"], cwd=dst)
    out = dst / "renders" / "orbita_prueba.mp4"
    if not out.exists() or out.stat().st_size < 20000:
        fallo("el render de prueba no se generó.")
    from . import sfx as s
    s.generar(dst / "audio" / "sfx")
    dec(f"PRUEBA SUPERADA: esta máquina construye, revisa y renderiza. Video de 5 s: {out}")
