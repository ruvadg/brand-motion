"""Lectura de la marca: qué piezas tiene el logo, cuáles forman el isotipo y qué
movimiento firma sugiere su geometría. Es una propuesta: el agente la confirma
mirando el mapa de piezas."""
import math

from . import svg
from .util import H, W, dec, hf, escribir_json

COLORES_MAPA = ["#ff5964", "#35a7ff", "#ffe74c", "#6bf178", "#c77dff", "#ff9f1c", "#2ec4b6", "#f15bb5",
                "#9ef01a", "#00bbf9", "#fb5607", "#8338ec"]


def _filas(piezas):
    """Agrupa piezas en renglones: las que comparten altura quedan juntas."""
    filas = []
    for p in sorted(piezas, key=lambda q: q["bbox"][1]):
        b = p["bbox"]
        hit = [f for f in filas if min(b[3], f["y1"]) - max(b[1], f["y0"]) > 0.15 * min(b[3] - b[1], f["y1"] - f["y0"])]
        if hit:
            f = hit[0]
            for otra in hit[1:]:                      # la pieza une dos renglones (p. ej. una letra alta junto a barras)
                f["ps"] += otra["ps"]
                f["y0"], f["y1"] = min(f["y0"], otra["y0"]), max(f["y1"], otra["y1"])
                filas.remove(otra)
            f["ps"].append(p)
            f["y0"], f["y1"] = min(f["y0"], b[1]), max(f["y1"], b[3])
        else:
            filas.append({"ps": [p], "y0": b[1], "y1": b[3]})
    filas.sort(key=lambda f: f["y0"])
    for f in filas:
        f["ps"].sort(key=lambda q: q["bbox"][0])
    return filas


def sugerir(doc):
    """Propone isotipo, letras (en orden de lectura) y extras. Es un punto de partida: se confirma con el mapa."""
    piezas = doc["piezas"]
    if not piezas:
        return {"isotipo": [], "letras": [], "extras": [], "nota": "sin piezas"}
    bb = svg.union_bbox(piezas)
    Wd, Hd = bb[2] - bb[0], bb[3] - bb[1]
    extras = []
    for p in piezas:
        b = p["bbox"]
        chico = (b[3] - b[1]) < 0.3 * Hd and (b[2] - b[0]) < 0.1 * Wd
        esquina = (b[0] + b[2]) / 2 > bb[0] + 0.9 * Wd and (b[1] + b[3]) / 2 < bb[1] + 0.35 * Hd
        if chico and esquina and len(piezas) > 3:
            extras.append(p["i"])
    resto = [p for p in piezas if p["i"] not in extras]
    filas = _filas(resto)
    primera = filas[0]["ps"]
    # 1) primeras piezas del primer renglón que se enciman en X: un símbolo de varias piezas
    grupo, der = [primera[0]], primera[0]["bbox"][2]
    for p in primera[1:]:
        if p["bbox"][0] < der - 0.25 * (p["bbox"][2] - p["bbox"][0]):
            grupo.append(p)
            der = max(der, p["bbox"][2])
        else:
            break
    if len(resto) <= 4:
        iso, nota = resto, "pocas piezas: parece un símbolo solo, sin nombre"
    elif len(grupo) >= 2 and len(grupo) < len(primera):
        iso, nota = grupo, "las primeras piezas se enciman en horizontal: parecen un símbolo de varias piezas"
    elif len(filas) > 1 and (len(grupo) == len(primera) or len(primera) <= 2):
        iso, nota = primera, "el primer renglón es el símbolo y el nombre va debajo"
    else:
        # 2) el hueco horizontal más grande del primer renglón separa símbolo y nombre
        gaps, tope = [], primera[0]["bbox"][2]
        for k, p in enumerate(primera[1:], 1):
            gaps.append((p["bbox"][0] - tope, k))
            tope = max(tope, p["bbox"][2])
        pos = sorted((g for g in gaps if g[0] > 0), reverse=True)
        if pos and (len(pos) == 1 or pos[0][0] > 1.8 * pos[1][0]):
            k = pos[0][1]
            izq, dch = primera[:k], primera[k:]
            iso = izq if len(izq) <= len(dch) else dch
            nota = "el hueco horizontal más grande separa el símbolo del nombre"
        else:
            iso = [primera[0]]
            nota = "no hay separación clara: se propone la primera pieza; confirma con el mapa"
    ids = {p["i"] for p in iso}
    letras = [p["i"] for f in filas for p in f["ps"] if p["i"] not in ids]
    anclas = sum(p["anclas"] for p in iso)
    if anclas > 60:
        nota += f". OJO: ese isotipo suma {anclas} anclas (el límite práctico es 60): elige menos piezas"
    iso = sorted(iso, key=lambda p: (round(p["bbox"][1], 1), p["bbox"][0]))      # de arriba abajo, de izquierda a derecha
    return {"isotipo": [p["i"] for p in iso], "letras": letras, "extras": extras,
            "composicion": "apilada" if len(filas) > 1 else "horizontal", "renglones": len(filas), "nota": nota}


def firma(piezas):
    """Movimiento firma que sugiere la geometría del isotipo."""
    hist, recto, curvo, diag = {}, 0.0, 0.0, []
    for p in piezas:
        for lz in p["lazos"]:
            prev = lz[-1]["p"][-1]
            for s in lz:
                e = s["p"][-1]
                ln = math.hypot(e[0] - prev[0], e[1] - prev[1])
                if s["c"] == "C":
                    curvo += ln
                else:
                    recto += ln
                    dx, dy = e[0] - prev[0], e[1] - prev[1]
                    if dy > 0:
                        dx, dy = -dx, -dy
                    ang = math.degrees(math.atan2(dx, -dy))      # 0 = vertical; + = se inclina a la derecha (/)
                    if 6 < abs(ang) < 84:
                        k = round(ang / 2) * 2
                        hist[k] = hist.get(k, 0) + ln
                        diag.append((ang, ln))
                prev = e
    total = recto + curvo or 1.0
    redondez = curvo / total
    bb = svg.union_bbox(piezas)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    out = {"redondez": round(redondez, 2), "piezas": len(piezas), "proporcion": round(w / max(h, 1e-6), 2)}
    if hist:
        k = max(hist, key=hist.get)
        cerca = [(a, v) for a, v in diag if abs(a - k) <= 3]
        peso = sum(v for _, v in cerca) / total
        ang = sum(a * v for a, v in cerca) / sum(v for _, v in cerca)      # promedio exacto alrededor del pico
        out["diagonal"] = {"angulo": round(ang, 1), "peso": round(peso, 2)}
        if peso >= 0.08:
            if abs(ang) <= 60:
                out["sugerencia"] = {"tipo": "barrido", "angulo": round(ang), "desde": "izquierda"}
                out["porque"] = f"el isotipo tiene una diagonal dominante de {abs(ang):.0f}°: los barridos repiten ese corte"
            else:
                # diagonal casi horizontal (la punta de un escudo, un techo): el borde sube con esa pendiente
                pend = 90 - abs(ang)
                out["sugerencia"] = {"tipo": "barrido", "angulo": round(-pend if ang > 0 else pend), "desde": "abajo"}
                out["porque"] = f"el isotipo tiene una pendiente suave de {pend:.0f}° respecto a la horizontal: el barrido sube con esa inclinación"
            return out
    if redondez >= 0.6:
        out["sugerencia"] = {"tipo": "circulo"}
        out["porque"] = "el isotipo es sobre todo curvo: las transiciones se abren en círculo"
    elif w >= h * 1.25:
        out["sugerencia"] = {"tipo": "barrido", "angulo": 0, "desde": "izquierda"}
        out["porque"] = "el isotipo es recto y horizontal: barrido de borde vertical que entra por la izquierda"
    else:
        out["sugerencia"] = {"tipo": "barrido", "angulo": 0, "desde": "abajo"}
        out["porque"] = "el isotipo es recto y vertical: barrido que sube"
    return out


def resumen(doc):
    filas = []
    for p in doc["piezas"]:
        b = p["bbox"]
        filas.append({"i": p["i"], "bbox": [round(v, 1) for v in b], "anclas": p["anclas"], "curvas": p["curvas"],
                      "relleno": p["fill"], "area": p["area"]})
    return filas


def mapa(doc, carpeta, salida):
    """Dibuja el logo con cada pieza de un color y su número, y lo guarda como PNG."""
    carpeta.mkdir(parents=True, exist_ok=True)
    bb = svg.union_bbox(doc["piezas"])
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    s = min(1640 / w, 720 / h)
    tx, ty = (W - w * s) / 2 - bb[0] * s, 110 + (760 - h * s) / 2 - bb[1] * s
    shapes, labels, leyenda = "", "", ""
    for p in doc["piezas"]:
        c = COLORES_MAPA[p["i"] % len(COLORES_MAPA)]
        b = p["bbox"]
        cx, cy = ((b[0] + b[2]) / 2) * s + tx, b[1] * s + ty - 12
        shapes += f'<path d="{p["d"]}" fill="{c}" fill-rule="evenodd"/>'
        labels += (f'<circle cx="{cx:.1f}" cy="{cy - 8:.1f}" r="19" fill="#111" stroke="{c}" stroke-width="2"/>'
                   f'<text x="{cx:.1f}" y="{cy - 1:.1f}" text-anchor="middle" fill="#fff" font-size="20" font-family="Arial, sans-serif" font-weight="700">{p["i"]}</text>')
    html = f"""<!doctype html><html><head><meta charset="UTF-8"/>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>html,body{{margin:0;width:{W}px;height:{H}px;background:#1b1d24}}#root{{position:relative;width:{W}px;height:{H}px;overflow:hidden;background:#1b1d24}}.clip{{position:absolute;inset:0}}</style></head>
<body><div id="root" data-composition-id="main" data-start="0" data-duration="1" data-width="{W}" data-height="{H}">
<div class="clip" data-start="0" data-duration="1" data-track-index="0">
<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<text x="60" y="64" fill="#9aa3b5" font-size="26" font-family="Arial, sans-serif">Mapa de piezas del logo: cada número es un índice para marca.json (isotipo, letras, extras)</text>
<g transform="translate({tx:.2f} {ty:.2f}) scale({s:.4f})">{shapes}</g>{labels}</svg></div></div>
<script>window.__timelines=window.__timelines||{{}};window.__timelines["main"]=gsap.timeline({{paused:true}});</script></body></html>"""
    (carpeta / "index.html").write_text(html, encoding="utf-8")
    escribir_json(carpeta / "meta.json", {"id": "mapa", "name": "mapa"})
    escribir_json(carpeta / "hyperframes.json", {"paths": {"assets": "assets"}})
    out = carpeta / "cap"
    r = hf(["snapshot", "--at", "0", "--no-end", "--output", "cap"], cwd=carpeta, check=False, captura=True, quiet=True)
    pngs = sorted(out.glob("*.png")) if out.exists() else []
    if r.returncode != 0 or not pngs:
        dec("  (no se pudo dibujar el mapa; usa la tabla de piezas)")
        return None
    salida.write_bytes(pngs[0].read_bytes())
    return salida
