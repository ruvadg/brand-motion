"""Arma index.html (composición de HyperFrames) a partir de marca.json.

Salidas en la carpeta del proyecto:
  index.html            la película
  datos/tiempos.json    inicio y fin de cada escena, momento del revelado y del golpe final
  datos/cues.json       efectos de sonido con su segundo exacto (los usa `bm.py sonido`)
"""
import importlib
import math
import shutil
from pathlib import Path
from urllib.parse import quote

from . import escenas, svg
from .util import (GSAP_VERSION, H, HOME, MOTOR, W, contraste, dec, escribir_json, fallo, ffmpeg, grano, leer_json,
                   luminancia, mezcla, rgb, saturacion, sondear)

ENTRADA = {"lamina": "firma", "versiones": "firma", "degradado": "firma", "tipografia": "firma", "ventanas": "firma", "frase": "fundido", "cierre": "fundido"}


def _roles(cfg):
    """Papeles de color: los que da marca.json o, si faltan, deducidos de la paleta."""
    pal = [c["hex"] for c in cfg.get("colores", [])]
    if not pal:
        fallo("marca.json necesita `colores` (al menos dos, con hex).")
    p = dict(cfg.get("papeles", {}))
    por_nombre = {str(c.get("nombre", "")).lower(): c["hex"] for c in cfg["colores"]}
    for k2, v in list(p.items()):
        p[k2] = por_nombre.get(str(v).lower(), v)
    osc = sorted(pal, key=luminancia)
    p.setdefault("fondo", osc[0])
    p.setdefault("texto", max(pal, key=lambda c: contraste(c, p["fondo"])))
    resto = [c for c in pal if c not in (p["fondo"], p["texto"])] or [p["texto"]]
    vivos = sorted(resto, key=lambda c: -(saturacion(c) * (0.35 + contraste(c, p["fondo"]) / 21)))
    p.setdefault("primario", vivos[0])
    p.setdefault("secundario", vivos[1] if len(vivos) > 1 else p["texto"])
    p.setdefault("suave", max(resto, key=luminancia) if luminancia(p["fondo"]) < 0.4 else p["texto"])
    return p


def _diagonal(iso):
    """El tramo recto inclinado más largo del isotipo: (vértice inferior, otro extremo, ángulo)."""
    best = None
    for p in iso:
        for lz in p["lazos"]:
            prev = lz[-1]["p"][-1]
            for s in lz:
                en = s["p"][-1]
                if s["c"] == "L":
                    a, b = (prev, en) if prev[1] > en[1] else (en, prev)
                    ang = math.degrees(math.atan2(b[0] - a[0], a[1] - b[1]))
                    ln = math.hypot(b[0] - a[0], b[1] - a[1])
                    if 6 < abs(ang) < 84 and (best is None or ln > best[0]):
                        best = (ln, a, b, ang)
                prev = en
    if not best:
        return None
    bb = svg.union_bbox(iso)
    return (best[1], best[2], best[3]) if best[0] > 0.12 * (bb[3] - bb[1]) else None


def _geo(firma):
    if firma["tipo"] == "circulo":
        return {"forma": "circulo", "c": [W / 2, H / 2], "rmax": 1120}
    if firma["tipo"] == "tablero":
        return {"forma": "tablero"}
    a = math.radians(float(firma.get("angulo", 0)))
    n = {"izquierda": (math.cos(a), math.sin(a)), "derecha": (-math.cos(a), -math.sin(a)),
         "arriba": (-math.sin(a), math.cos(a)), "abajo": (math.sin(a), -math.cos(a))}[firma.get("desde", "izquierda")]
    lim = abs(n[0]) * W / 2 + abs(n[1]) * H / 2 + 6
    return {"forma": "plano", "n": [round(n[0], 5), round(n[1], 5)], "dmin": round(-lim, 1), "dmax": round(lim, 1)}


def cargar(proy):
    """Lee marca.json y el logo; deja todo lo que las escenas necesitan."""
    proy = Path(proy)
    cfg_path = proy / "marca.json"
    if not cfg_path.exists():
        fallo(f"no existe {cfg_path}. Crea el proyecto con: bm.py nuevo <carpeta> --logo <logo.svg>")
    cfg = leer_json(cfg_path)
    pend = []

    def busca(o, ruta):
        if isinstance(o, dict):
            for k2, v in o.items():
                busca(v, f"{ruta}.{k2}")
        elif isinstance(o, list):
            for i, v in enumerate(o):
                busca(v, f"{ruta}[{i}]")
        elif isinstance(o, str) and o.strip().upper().startswith("PENDIENTE"):
            pend.append(f"{ruta}: {o}")

    busca(cfg, "marca")
    if pend:
        fallo("marca.json todavía tiene campos por definir:\n  " + "\n  ".join(pend))
    avisos = []
    lg = cfg.get("logo", {})
    ruta_svg = proy / lg.get("svg", "")
    if not lg.get("svg") or not ruta_svg.exists():
        fallo(f"no se encuentra el logo SVG: {ruta_svg}")
    doc = svg.leer(ruta_svg)
    avisos += doc["avisos"]
    n = len(doc["piezas"])

    def grupo(nombre, obligatorio=False):
        idx = lg.get(nombre, [])
        malos = [i for i in idx if not isinstance(i, int) or i < 0 or i >= n]
        if malos:
            fallo(f"logo.{nombre} tiene índices fuera de rango {malos}: el SVG tiene {n} piezas (0 a {n - 1}).")
        if obligatorio and not idx:
            fallo(f"logo.{nombre} no puede estar vacío: indica qué piezas forman el isotipo.")
        return [doc["piezas"][i] for i in idx]

    iso, let, ext = grupo("isotipo", True), grupo("letras"), grupo("extras")
    anclas = sum(p["anclas"] for p in iso)
    if anclas > 70:
        avisos.append(f"El isotipo tiene {anclas} anclas: la construcción se verá saturada. Elige menos piezas para `isotipo` "
                      f"(las demás pueden ir en `letras`) o simplifica el SVG.")
    col = _roles(cfg)
    for k2, v in col.items():
        try:
            rgb(v)
        except Exception:
            fallo(f"papeles.{k2} no es un color hex válido: {v}")
    if contraste(col["fondo"], col["texto"]) < 4.5:
        avisos.append("Poco contraste entre papeles.fondo y papeles.texto: el logo y los textos se leerán mal.")
    firma = dict(cfg.get("firma") or {"tipo": "barrido", "angulo": 0, "desde": "izquierda"})
    if firma.get("tipo") not in ("barrido", "circulo", "tablero"):
        fallo("firma.tipo debe ser 'barrido', 'circulo' o 'tablero'.")
    # personalidad de animación
    estilo = cfg.get("estilo", "tecnico")
    mod = None
    if estilo != "tecnico":
        try:
            mod = importlib.import_module(f".estilos.{estilo}", __package__)
        except ModuleNotFoundError:
            disp = sorted(p.stem for p in (Path(__file__).parent / "estilos").glob("*.py") if p.stem != "__init__")
            fallo(f"estilo desconocido: {estilo}. Disponibles: tecnico, " + ", ".join(disp))
    if firma["tipo"] == "barrido" and firma.get("desde", "izquierda") not in ("izquierda", "derecha", "arriba", "abajo"):
        fallo("firma.desde debe ser izquierda, derecha, arriba o abajo.")
    if abs(float(firma.get("angulo", 0))) > 60:
        fallo("firma.angulo debe estar entre -60 y 60 grados (0 = borde recto).")

    # fuentes
    fuentes = {}
    for rol, f in (cfg.get("fuentes") or {}).items():
        arch = {}
        for peso, ruta in (f.get("archivos") or {}).items():
            if not (proy / ruta).exists():
                fallo(f"fuentes.{rol}: no existe el archivo {ruta}")
            arch[int(peso)] = ruta
        if not arch:
            avisos.append(f"fuentes.{rol} ({f.get('familia')}) no trae archivos: solo se verá bien si la fuente está instalada en la máquina que renderiza.")
        fuentes[rol] = {"familia": f.get("familia", "sans-serif"), "archivos": arch, "pesos": sorted(arch) or [400, 700]}
    if "titulos" not in fuentes:
        fallo("marca.json necesita fuentes.titulos (familia y archivos por peso).")
    fuentes.setdefault("textos", fuentes["titulos"])

    gen = proy / "media" / "_gen"
    gen.mkdir(parents=True, exist_ok=True)

    def url(rel):
        return quote(str(rel).replace("\\", "/"), safe="/")

    def img(rel, min_w=0):
        p = proy / rel
        if not p.exists():
            fallo(f"no existe la imagen {rel}")
        info = sondear(p)
        if info and min_w and info[0] < min_w:
            avisos.append(f"{rel} mide {info[0]}x{info[1]} px: se verá suave (se muestra a ~{min_w} px de ancho o más). Pide el original; no la escales ni la enfoques.")
        return url(rel)

    def recorte(rel, caja):
        """Recorta una zona de una imagen (px del original) a un archivo propio, sin escalar. Devuelve (url, ancho, alto)."""
        p = proy / rel
        if not p.exists():
            fallo(f"no existe la imagen {rel}")
        x0, y0, x1, y1 = [int(round(float(v))) for v in caja]
        if x1 <= x0 or y1 <= y0:
            fallo(f"recorte de {rel}: debe ser [x0, y0, x1, y1] en px, con x1 > x0 e y1 > y0.")
        out = gen / f"{p.stem}_{x0}-{y0}-{x1}-{y1}.png"
        if not out.exists() or out.stat().st_mtime < p.stat().st_mtime:
            ffmpeg(["-i", str(p), "-vf", f"crop={x1 - x0}:{y1 - y0}:{x0}:{y0}", "-frames:v", "1", str(out)])
        return url(out.relative_to(proy)), x1 - x0, y1 - y0

    def proporcion(rel):
        info = sondear(proy / rel)
        return (info[1] / info[0]) if info else None

    def video(rel, desde, dur):
        p = proy / rel
        if not p.exists():
            fallo(f"no existe el video {rel}")
        out = gen / f"{p.stem}_{W}x{H}.mp4"
        if not out.exists() or out.stat().st_mtime < p.stat().st_mtime:
            dec(f"  normalizando video {rel} -> {out.name}")
            ffmpeg(["-i", str(p), "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=30,format=yuv420p",
                    "-an", "-c:v", "libx264", "-crf", "15", "-preset", "medium", str(out)])
        info = sondear(out)
        if info and info[2] and desde + dur > info[2] + 0.05:
            nuevo = max(0.0, round(info[2] - dur - 0.05, 2))
            avisos.append(f"{rel} dura {info[2]:.1f} s y la toma pide {desde}+{dur:.1f} s: se usa desde {nuevo} s. Acorta `dur` si se congela.")
            desde = nuevo
        src = sondear(p)
        if src and src[0] < 1600:
            avisos.append(f"{rel} mide {src[0]}x{src[1]} px: se verá suave a pantalla completa.")
        return url(out.relative_to(proy)), desde

    def color(x):
        x = str(x)
        if x in col:
            return col[x]
        for c in cfg["colores"]:
            if str(c.get("nombre", "")).lower() == x.lower():
                return c["hex"]
        try:
            rgb(x)
            return x
        except Exception:
            fallo(f"color desconocido: {x} (usa un papel, el nombre de un color de la paleta o un hex)")

    def rol_de(hx):
        for c in cfg["colores"]:
            if c["hex"].lower() == hx.lower():
                return c.get("rol") or c.get("nombre") or ""
        return ""

    # íconos de la marca (opcionales): un SVG por ícono
    iconos = []
    for ruta in cfg.get("iconos", []):
        if not (proy / ruta).exists():
            fallo(f"iconos: no existe {ruta}")
        d2 = svg.leer(proy / ruta)
        if d2["piezas"]:
            iconos.append({"d": "".join(x["d"] for x in d2["piezas"]), "bbox": svg.union_bbox(d2["piezas"])})

    idioma = cfg.get("idioma", "es")
    return {"iconos": iconos, "proy": proy, "cfg": cfg, "nombre": cfg.get("marca", "Marca"), "idioma": idioma,
            "T": escenas.ETIQ.get(idioma, escenas.ETIQ["es"]), "col": col, "paleta": cfg["colores"],
            "fuentes": fuentes, "firma": firma, "doc": doc, "iso": iso, "let": let, "ext": ext,
            "diag": _diagonal(iso), "avisos": avisos, "img": img, "medida": lambda rel: (sondear(proy / rel) or (0, 0, 0))[:2], "recorte": recorte, "video": video, "proporcion": proporcion,
            "color": color, "rol_de": rol_de, "gen": gen, "url": url,
            "estilo": estilo, "mod": mod, "piel": getattr(mod, "PIEL", {}), "geo": _geo(firma)}


def _aplanar(M):
    """Lista de escenas con las aplicaciones abiertas en tomas."""
    out = []
    for sc in M["cfg"].get("escenas", []):
        tipo = sc.get("tipo")
        if tipo == "aplicaciones":
            tomas = sc.get("tomas", [])
            if not tomas:
                fallo("la escena `aplicaciones` necesita al menos una toma.")
            for j, tm in enumerate(tomas):
                t2 = dict(tm)
                t2["tipo"] = "toma_" + tm.get("tipo", "imagen")
                t2.setdefault("entrada", sc.get("entrada", "firma") if j == 0 else "corte")
                if "fondo" in sc:
                    t2.setdefault("fondo", sc["fondo"])
                out.append(t2)
        else:
            out.append(dict(sc))
    validos = dict(escenas.TIPOS, **getattr(M["mod"], "TIPOS", {}))
    for sc in out:
        if sc.get("tipo") not in validos:
            nombres = sorted({t for t in validos if not t.startswith("toma_")} | {"aplicaciones"})
            fallo(f"tipo de escena desconocido: {sc.get('tipo')}. Válidos con la personalidad {M['estilo']}: " + ", ".join(nombres))
    if not out:
        fallo("marca.json no tiene escenas.")
    if out[0]["tipo"] != "logo":
        M["avisos"].append("La primera escena no es `logo`: el género abre con la construcción del logo.")
    return out


def planear(M):
    """Calcula tiempos, transiciones, capas y pistas de cada escena."""
    flat = _aplanar(M)
    geo = M["geo"]
    mod = M["mod"]
    ENT = dict(ENTRADA, **getattr(mod, "ENTRADA", {}))
    DUR = dict(escenas.DURACION, **getattr(mod, "DURACION", {}))
    apila = getattr(mod, "APILA", ())
    franjas = not getattr(mod, "PALETA_CON_FONDO", False)      # la paleta clásica sube y baja sin fondo propio
    n = len(flat)
    t = 0.0
    for sc in flat:
        if sc["tipo"] == "logo":
            _, base, _ = escenas.logo_tiempos(M, sc)
            sc["_dur"] = max(base - 1.2, float(sc.get("dur", base)))
        else:
            sc["_dur"] = float(sc.get("dur", DUR[sc["tipo"]]))
        sc["_t0"] = round(t, 3)
        t = round(t + sc["_dur"], 3)
        sc["_t1"] = t
    total = t
    plan, pista = [], 0

    def sig_pista():
        nonlocal pista
        pista += 1
        return pista % 6

    for i, sc in enumerate(flat):
        prev = flat[i - 1] if i else None
        nxt = flat[i + 1] if i + 1 < n else None
        c = {"id": f"e{i}", "t0": sc["_t0"], "t1": sc["_t1"], "cola": 0.0, "z": 10 + 2 * i, "pista": sig_pista(),
             "como": "inicio" if i == 0 else "corte", "tr": None, "banda": M["col"]["secundario"], "salida": False, "llenar": None,
             "prev": prev["tipo"] if prev else None, "pila": 0}
        # salidas propias
        if sc["tipo"] == "paleta" and nxt is not None and franjas:
            c["salida"] = bool(sc.get("salida", nxt["tipo"] in ("degradado", "tipografia", "ventanas", "frase")))
        if sc["tipo"] == "degradado" and nxt is not None and sc.get("llenar", nxt["tipo"] == "tipografia"):
            c["llenar"] = M["color"](nxt.get("fondo", "primario")) if nxt["tipo"] in ("tipografia", "toma_partida") else M["col"]["fondo"]
        sc["_c"] = c
        plan.append((sc, c))
    for i, (sc, c) in enumerate(plan):
        prev = plan[i - 1] if i else None
        if prev is None:
            continue
        psc, pc = prev
        if pc["salida"]:                       # la paleta baja y deja ver esta escena
            pc["z"] = 10 + 2 * i + 1
            pc["cola"] = 1.1 + 0.09 * len(M["paleta"]) + 0.15
            c["como"] = "las franjas de la paleta bajan"
            continue
        if pc["llenar"]:                       # el degradado llenó el cuadro: corte limpio
            c["como"] = "llenado de color"
            continue
        propia = sc["tipo"] == "paleta" and franjas
        modo = sc.get("entrada") or ("propia" if propia else ENT.get(sc["tipo"], "corte"))
        if sc["tipo"] == "cierre" and psc["tipo"] == "frase" and "entrada" not in sc and "cierre" not in getattr(mod, "ENTRADA", {}):
            modo = "corte"
        if sc["tipo"] == "tipografia" and psc["tipo"] == "tipografia" and geo["forma"] != "tablero":
            modo = "corte"                     # mismo diseño en las dos: un barrido las encimaría
        if propia:
            pc["cola"] = 1.15 + 0.13 * len(M["paleta"]) + 0.1
            c["como"] = "franjas que suben"
        elif modo == "firma":
            if geo["forma"] == "tablero":      # las fichas cubren, se corta debajo y se retiran
                c["tr"] = {"tipo": "tablero", "t": round(c["t0"] - 0.62, 3), "d": 1.3, "n": sum(1 for _, q in plan[:i] if q["tr"])}
                c["pista_tl"] = sig_pista()
                pc["cola"] = 0.04
                c["como"] = "firma (fichas)"
            elif sc["tipo"].startswith("toma_"):
                c["tr"] = dict(geo, tipo="telon", t=round(c["t0"] - 0.65, 3), d=1.3)
                c["pista_tl"] = sig_pista()
                pc["cola"] = 0.04
                c["como"] = "firma (cubre y descubre)"
            else:
                c["tr"] = dict(geo, tipo="revelar", t=c["t0"], d=1.05)
                pc["cola"] = 1.05 + 0.12 + 0.12
                c["como"] = "firma (revela)"
        elif modo == "fundido":
            c["tr"] = {"tipo": "fundido", "t": c["t0"], "d": 0.6}
            pc["cola"] = 0.68
            c["como"] = "fundido"
        elif modo != "corte":
            fallo(f"entrada desconocida en la escena {i} ({sc['tipo']}): {modo}. Usa firma, corte o fundido.")
    # escenas que se apilan (cartas sobre la mesa): cada una sigue visible hasta que acaba la pila
    i = 0
    while i < n:
        if plan[i][0]["tipo"] in apila:
            j = i
            while j + 1 < n and plan[j + 1][0]["tipo"] in apila and not plan[j + 1][1]["tr"]:
                j += 1
            fin = plan[j][1]["t1"] + plan[j][1]["cola"]
            for q in range(i, j + 1):
                plan[q][1]["cola"] = round(fin - plan[q][1]["t1"], 3)
                plan[q][1]["pila"] = q - i
                if q > i:
                    plan[q][1]["como"] = "cae sobre la anterior"
            i = j + 1
        else:
            i += 1
    # lugar de cada escena dentro de una racha del mismo tipo (p. ej. las tomas de un bloque de mockups)
    i = 0
    while i < n:
        j = i
        while j + 1 < n and plan[j + 1][0]["tipo"] == plan[i][0]["tipo"]:
            j += 1
        for q in range(i, j + 1):
            plan[q][1]["ord"] = q - i
            plan[q][1]["ult"] = q == j
        i = j + 1
    for sc, c in plan:
        c["pista2"] = sig_pista()
    return plan, total


def _css_vars(M):
    col, F = M["col"], M["fuentes"]
    faces = ""
    vistos = set()
    for f in F.values():
        for peso, ruta in sorted(f["archivos"].items()):
            if (f["familia"], peso) in vistos:
                continue
            vistos.add((f["familia"], peso))
            faces += f'@font-face {{ font-family: "{f["familia"]}"; font-weight: {peso}; src: url("{M["url"](ruta)}"); }}\n'
    pesos = F["titulos"]["pesos"]
    cerca = lambda w: min(pesos, key=lambda p: (abs(p - w), p))
    v = [f"--{k}: {x}; --{k}-rgb: {', '.join(str(n) for n in rgb(x))};" for k, x in col.items()]
    # derivados que cuidan el contraste en fondos claros u oscuros
    hud = col["secundario"] if contraste(col["secundario"], col["fondo"]) >= 3 else mezcla(col["texto"], col["fondo"], 0.38)
    acento = col["secundario"] if contraste(col["secundario"], col["fondo"]) >= 3 else max(
        (col["primario"], col["secundario"]), key=lambda c: contraste(c, col["fondo"]))
    tenue = col["suave"] if contraste(col["suave"], col["fondo"]) >= 4.5 else mezcla(col["texto"], col["fondo"], 0.3)
    v.append(f"--hud: {hud}; --acento: {acento}; --tenue: {tenue};")
    v.append(f"--f-tit: \"{F['titulos']['familia']}\"; --f-txt: \"{F['textos']['familia']}\";")
    v.append(f"--w-light: {cerca(300)}; --w-reg: {cerca(400)}; --w-med: {cerca(500)}; --w-semi: {cerca(600)}; --w-bold: {cerca(700)};")
    return faces + ":root { " + " ".join(v) + " }\n"


def construir(proy):
    M = cargar(proy)
    proy = M["proy"]
    plan, total = planear(M)
    gr = M["gen"] / "grano.png"
    if not gr.exists():
        grano(gr)
    bloques, esc_js, cues, hitos, tabla = [], [], [], {}, []
    TIPOS = dict(escenas.TIPOS, **getattr(M["mod"], "TIPOS", {}))       # la personalidad puede sustituir escenas
    for sc, c in plan:
        html, data, cu, extra = TIPOS[sc["tipo"]](M, sc, c)
        bloques.append(html + escenas.tablero(c, M))
        d = {"id": c["id"], "tipo": sc["tipo"], "t0": c["t0"], "t1": c["t1"], "tr": c["tr"]}
        d.update(data)
        esc_js.append(d)
        cues += cu
        hitos.update(extra)
        tabla.append({"id": c["id"], "tipo": sc["tipo"].replace("toma_", "toma: "), "t0": c["t0"], "t1": c["t1"], "entrada": c["como"]})
    cues = sorted((max(0.0, round(t, 3)), n, db) for t, n, db in cues if t < total)
    css = _css_vars(M) + (MOTOR / "film.css").read_text(encoding="utf-8")
    js = (MOTOR / "film.js").read_text(encoding="utf-8")
    estilo_js = ""
    if M["mod"] is not None:
        css += "\n" + (MOTOR / "estilos" / f"{M['estilo']}.css").read_text(encoding="utf-8")
        estilo_js = (MOTOR / "estilos" / f"{M['estilo']}.js").read_text(encoding="utf-8")
    extra_css = (proy / "extra.css").read_text(encoding="utf-8") if (proy / "extra.css").exists() else ""
    extra_js = (proy / "extra.js").read_text(encoding="utf-8") if (proy / "extra.js").exists() else ""
    local = HOME / f"gsap-{GSAP_VERSION}.min.js"
    if local.exists():
        shutil.copyfile(local, M["gen"] / "gsap.min.js")
        gsap_src = "media/_gen/gsap.min.js"
    else:
        gsap_src = f"https://cdn.jsdelivr.net/npm/gsap@{GSAP_VERSION}/dist/gsap.min.js"
    defs_iconos = ""
    if M["iconos"]:
        defs_iconos = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>'
                       + "".join(f'<path id="ic{i}" fill-rule="evenodd" d="{ic["d"]}"/>' for i, ic in enumerate(M["iconos"])) + "</defs></svg>")
    import json
    data = json.dumps({"W": W, "H": H, "dur": total, "estilo": M["estilo"], "esc": esc_js}, ensure_ascii=False, separators=(",", ":"))
    html = f"""<!doctype html>
<html lang="{M['idioma']}">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="{gsap_src}"></script>
    <style>
{css}
{extra_css}
    </style>
  </head>
  <body>
    <div id="root" class="es-{M['estilo']}" data-composition-id="main" data-start="0" data-duration="{total}" data-width="{W}" data-height="{H}" data-motion-blur="on">
{defs_iconos}
{chr(10).join(bloques)}
      <div id="grain"></div>
    </div>
    <script>
      gsap.config({{ nullTargetWarn: false }});
      const DATA = {data};
{extra_js}
{estilo_js}
{js}
    </script>
  </body>
</html>
"""
    (proy / "index.html").write_text(html, encoding="utf-8")
    escribir_json(proy / "datos" / "tiempos.json", {"duracion": total, "escenas": tabla, **hitos})
    escribir_json(proy / "datos" / "cues.json", [{"t": t, "sfx": n, "db": db} for t, n, db in cues])
    dec(f"index.html listo: {len(html) / 1024:.0f} KB · duración {total:.1f} s · {len(plan)} clips · {len(cues)} efectos de sonido · personalidad: {M['estilo']}")
    for r in tabla:
        dec(f"  {r['id']:<4}{r['t0']:6.2f} - {r['t1']:6.2f}  {r['tipo']:<15} entra por: {r['entrada']}")
    if "revelado" in hitos:
        dec(f"  revelado del logo en {hitos['revelado']} s · golpe final en {hitos.get('golpe_final', '-')} s")
    if total > 50:
        M["avisos"].append(f"Dura {total:.0f} s; el objetivo del género es 36 a 50 s. Para acortar: quita `espacios` del logo, "
                           f"quita `degradado`, usa menos tomas o baja `dur` en las escenas de texto.")
    for a in sorted(set(M["avisos"])):
        dec("AVISO: " + a)
    return total
