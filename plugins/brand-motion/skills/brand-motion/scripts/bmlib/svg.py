"""Lee un SVG de logo y lo deja como PIEZAS con geometría absoluta.

Cada pieza es un contorno exterior con sus huecos. Todo queda en tres tipos de
segmento (L recta, C cúbica, cierre implícito), ya con las transformaciones
aplicadas, para que el motor pueda mover anclas y manejadores.

Soporta <path> (todos los comandos, arcos incluidos), <rect>, <circle>,
<ellipse>, <polygon>, <polyline>, grupos con transform y rellenos por atributo,
style o clase CSS. No soporta <text> (hay que convertir a curvas), <use> ni
piezas de solo trazo (hay que expandir el trazo).
"""
import math
import re
import xml.etree.ElementTree as ET

K = 0.5522847498  # constante para aproximar un cuarto de círculo con una cúbica
EPS = 0.02


# ------------------------------------------------------------------ transformaciones
def mmul(a, b):
    return [a[0] * b[0] + a[2] * b[1], a[1] * b[0] + a[3] * b[1],
            a[0] * b[2] + a[2] * b[3], a[1] * b[2] + a[3] * b[3],
            a[0] * b[4] + a[2] * b[5] + a[4], a[1] * b[4] + a[3] * b[5] + a[5]]


def mapply(m, p):
    return (m[0] * p[0] + m[2] * p[1] + m[4], m[1] * p[0] + m[3] * p[1] + m[5])


NUMS = re.compile(r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")


def parse_transform(s):
    m = [1, 0, 0, 1, 0, 0]
    for name, args in re.findall(r"(\w+)\s*\(([^)]*)\)", s or ""):
        a = [float(v) for v in NUMS.findall(args)]
        if name == "matrix" and len(a) == 6:
            t = a
        elif name == "translate":
            t = [1, 0, 0, 1, a[0], a[1] if len(a) > 1 else 0]
        elif name == "scale":
            t = [a[0], 0, 0, a[1] if len(a) > 1 else a[0], 0, 0]
        elif name == "rotate":
            r = math.radians(a[0])
            c, sn = math.cos(r), math.sin(r)
            t = [c, sn, -sn, c, 0, 0]
            if len(a) == 3:
                t = mmul(mmul([1, 0, 0, 1, a[1], a[2]], t), [1, 0, 0, 1, -a[1], -a[2]])
        elif name == "skewX":
            t = [1, 0, math.tan(math.radians(a[0])), 1, 0, 0]
        elif name == "skewY":
            t = [1, math.tan(math.radians(a[0])), 0, 1, 0, 0]
        else:
            continue
        m = mmul(m, t)
    return m


# ------------------------------------------------------------------ atributo d
def _arc(x1, y1, rx, ry, phi, fa, fs, x2, y2):
    """Arco elíptico de SVG convertido a cúbicas."""
    if rx == 0 or ry == 0 or (abs(x1 - x2) < 1e-9 and abs(y1 - y2) < 1e-9):
        return [("L", [(x2, y2)])]
    phi = math.radians(phi)
    cp, sp = math.cos(phi), math.sin(phi)
    dx, dy = (x1 - x2) / 2, (y1 - y2) / 2
    x1p, y1p = cp * dx + sp * dy, -sp * dx + cp * dy
    rx, ry = abs(rx), abs(ry)
    lam = x1p ** 2 / rx ** 2 + y1p ** 2 / ry ** 2
    if lam > 1:
        s = math.sqrt(lam)
        rx, ry = rx * s, ry * s
    num = rx * rx * ry * ry - rx * rx * y1p * y1p - ry * ry * x1p * x1p
    den = rx * rx * y1p * y1p + ry * ry * x1p * x1p
    co = math.sqrt(max(0.0, num / den)) if den else 0.0
    if fa == fs:
        co = -co
    cxp, cyp = co * rx * y1p / ry, -co * ry * x1p / rx
    cx = cp * cxp - sp * cyp + (x1 + x2) / 2
    cy = sp * cxp + cp * cyp + (y1 + y2) / 2

    def ang(ux, uy, vx, vy):
        d = math.hypot(ux, uy) * math.hypot(vx, vy)
        a = math.acos(max(-1, min(1, (ux * vx + uy * vy) / d)))
        return -a if ux * vy - uy * vx < 0 else a

    th1 = ang(1, 0, (x1p - cxp) / rx, (y1p - cyp) / ry)
    dth = ang((x1p - cxp) / rx, (y1p - cyp) / ry, (-x1p - cxp) / rx, (-y1p - cyp) / ry)
    if not fs and dth > 0:
        dth -= 2 * math.pi
    elif fs and dth < 0:
        dth += 2 * math.pi
    n = max(1, math.ceil(abs(dth) / (math.pi / 2) - 1e-9))
    d = dth / n
    t = 4 / 3 * math.tan(d / 4)
    out = []
    for i in range(n):
        a1, a2 = th1 + i * d, th1 + (i + 1) * d

        def pt(a):
            return (cx + rx * math.cos(a) * cp - ry * math.sin(a) * sp,
                    cy + rx * math.cos(a) * sp + ry * math.sin(a) * cp)

        def dv(a):
            return (-rx * math.sin(a) * cp - ry * math.cos(a) * sp,
                    -rx * math.sin(a) * sp + ry * math.cos(a) * cp)

        p1, p2, d1, d2 = pt(a1), pt(a2), dv(a1), dv(a2)
        out.append(("C", [(p1[0] + t * d1[0], p1[1] + t * d1[1]), (p2[0] - t * d2[0], p2[1] - t * d2[1]), p2]))
    return out


TOKEN = re.compile(r"([MmLlHhVvCcSsQqTtAaZz])|([-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?)")


def _leer_args(texto, cmd):
    """Números de un comando. En los arcos las banderas pueden venir pegadas (a1 1 0 011 2)."""
    if cmd.upper() != "A":
        return [float(n) for n in NUMS.findall(texto)]
    out, i, n = [], 0, len(texto)
    num = re.compile(r"\s*,?\s*([-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?)")
    flag = re.compile(r"\s*,?\s*([01])")
    while i < n:
        k = len(out) % 7
        m = (flag if k in (3, 4) else num).match(texto, i)
        if not m:
            break
        out.append(float(m.group(1)))
        i = m.end()
    return out


def parse_d(d):
    """Atributo d -> lista de subtrazados; cada uno es [('M',[p]), ('L',[p]) | ('C',[c1,c2,p]) ..., cerrado]."""
    subs, cur = [], None
    x = y = sx = sy = 0.0
    prev_c = prev_q = None
    for cmd, raw in re.findall(r"([MmLlHhVvCcSsQqTtAaZz])([^MmLlHhVvCcSsQqTtAaZz]*)", d):
        up, rel = cmd.upper(), cmd.islower()
        if up == "Z":
            if cur:
                cur["z"] = True
            x, y = sx, sy
            prev_c = prev_q = None
            continue
        a = _leer_args(raw, cmd)
        n = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7}[up]
        for i in range(0, len(a) - n + 1, n):
            v = a[i:i + n]
            ox, oy = (x, y) if rel else (0.0, 0.0)
            eff = "L" if (up == "M" and i > 0) else up
            if eff == "M":
                x, y = v[0] + ox, v[1] + oy
                sx, sy = x, y
                cur = {"m": (x, y), "s": [], "z": False}
                subs.append(cur)
                prev_c = prev_q = None
                continue
            if cur is None:
                cur = {"m": (x, y), "s": [], "z": False}
                subs.append(cur)
            if eff == "L":
                x, y = v[0] + ox, v[1] + oy
                cur["s"].append(("L", [(x, y)]))
                prev_c = prev_q = None
            elif eff == "H":
                x = v[0] + ox
                cur["s"].append(("L", [(x, y)]))
                prev_c = prev_q = None
            elif eff == "V":
                y = v[0] + oy
                cur["s"].append(("L", [(x, y)]))
                prev_c = prev_q = None
            elif eff in ("C", "S"):
                if eff == "C":
                    c1 = (v[0] + ox, v[1] + oy)
                    c2 = (v[2] + ox, v[3] + oy)
                    end = (v[4] + ox, v[5] + oy)
                else:
                    c1 = (2 * x - prev_c[0], 2 * y - prev_c[1]) if prev_c else (x, y)
                    c2 = (v[0] + ox, v[1] + oy)
                    end = (v[2] + ox, v[3] + oy)
                cur["s"].append(("C", [c1, c2, end]))
                x, y = end
                prev_c, prev_q = c2, None
            elif eff in ("Q", "T"):
                if eff == "Q":
                    q = (v[0] + ox, v[1] + oy)
                    end = (v[2] + ox, v[3] + oy)
                else:
                    q = (2 * x - prev_q[0], 2 * y - prev_q[1]) if prev_q else (x, y)
                    end = (v[0] + ox, v[1] + oy)
                c1 = (x + 2 / 3 * (q[0] - x), y + 2 / 3 * (q[1] - y))
                c2 = (end[0] + 2 / 3 * (q[0] - end[0]), end[1] + 2 / 3 * (q[1] - end[1]))
                cur["s"].append(("C", [c1, c2, end]))
                x, y = end
                prev_q, prev_c = q, None
            elif eff == "A":
                end = (v[5] + ox, v[6] + oy)
                cur["s"] += _arc(x, y, v[0], v[1], v[2], int(v[3]), int(v[4]), end[0], end[1])
                x, y = end
                prev_c = prev_q = None
    return subs


# ------------------------------------------------------------------ formas básicas
def _rect(x, y, w, h, rx, ry):
    if rx <= 0 and ry <= 0:
        return [{"m": (x, y), "s": [("L", [(x + w, y)]), ("L", [(x + w, y + h)]), ("L", [(x, y + h)])], "z": True}]
    rx = min(rx or ry, w / 2)
    ry = min(ry or rx, h / 2)
    kx, ky = rx * K, ry * K
    s = [("L", [(x + w - rx, y)]),
         ("C", [(x + w - rx + kx, y), (x + w, y + ry - ky), (x + w, y + ry)]),
         ("L", [(x + w, y + h - ry)]),
         ("C", [(x + w, y + h - ry + ky), (x + w - rx + kx, y + h), (x + w - rx, y + h)]),
         ("L", [(x + rx, y + h)]),
         ("C", [(x + rx - kx, y + h), (x, y + h - ry + ky), (x, y + h - ry)]),
         ("L", [(x, y + ry)]),
         ("C", [(x, y + ry - ky), (x + rx - kx, y), (x + rx, y)])]
    return [{"m": (x + rx, y), "s": s, "z": True}]


def _elipse(cx, cy, rx, ry):
    kx, ky = rx * K, ry * K
    s = [("C", [(cx + kx, cy - ry), (cx + rx, cy - ky), (cx + rx, cy)]),
         ("C", [(cx + rx, cy + ky), (cx + kx, cy + ry), (cx, cy + ry)]),
         ("C", [(cx - kx, cy + ry), (cx - rx, cy + ky), (cx - rx, cy)]),
         ("C", [(cx - rx, cy - ky), (cx - kx, cy - ry), (cx, cy - ry)])]
    return [{"m": (cx, cy - ry), "s": s, "z": True}]


def _poli(points):
    a = [float(v) for v in NUMS.findall(points or "")]
    pts = [(a[i], a[i + 1]) for i in range(0, len(a) - 1, 2)]
    if len(pts) < 3:
        return []
    return [{"m": pts[0], "s": [("L", [p]) for p in pts[1:]], "z": True}]


# ------------------------------------------------------------------ contornos normalizados
def _lazo(sub, m):
    """Subtrazado -> lazo cerrado: lista de segmentos {c, p:[...]}; el punto inicial es el final del último."""
    start = mapply(m, sub["m"])
    segs = [{"c": c, "p": [mapply(m, p) for p in pts]} for c, pts in sub["s"]]
    # quita segmentos de longitud cero
    out, prev = [], start
    for s in segs:
        end = s["p"][-1]
        if s["c"] == "L" and abs(end[0] - prev[0]) + abs(end[1] - prev[1]) < EPS:
            continue
        out.append(s)
        prev = end
    if not out:
        return None
    end = out[-1]["p"][-1]
    if abs(end[0] - start[0]) + abs(end[1] - start[1]) > EPS:
        out.append({"c": "L", "p": [start]})
    else:
        out[-1]["p"][-1] = start
    return out if len(out) >= 2 else None


def muestras(lazo, n=10):
    """Puntos a lo largo del contorno (para caja real, área y contención)."""
    pts, prev = [], lazo[-1]["p"][-1]
    for s in lazo:
        if s["c"] == "L":
            pts.append(s["p"][0])
        else:
            c1, c2, e = s["p"]
            for i in range(1, n + 1):
                t = i / n
                u = 1 - t
                pts.append((u ** 3 * prev[0] + 3 * u * u * t * c1[0] + 3 * u * t * t * c2[0] + t ** 3 * e[0],
                            u ** 3 * prev[1] + 3 * u * u * t * c1[1] + 3 * u * t * t * c2[1] + t ** 3 * e[1]))
        prev = s["p"][-1]
    return pts


def area(pts):
    return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))) / 2


def caja(pts):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return [min(xs), min(ys), max(xs), max(ys)]


def dentro(p, poly):
    x, y = p
    inside = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def d_de(lazos, nd=2):
    f = lambda p: f"{p[0]:.{nd}f},{p[1]:.{nd}f}"
    out = []
    for lz in lazos:
        out.append("M" + f(lz[-1]["p"][-1]))
        for s in lz:
            out.append(("L" + f(s["p"][0])) if s["c"] == "L" else ("C" + " ".join(f(p) for p in s["p"])))
        out.append("Z")
    return "".join(out)


# ------------------------------------------------------------------ lectura del documento
def _estilos_css(root):
    css = {}
    for el in root.iter():
        if el.tag.split("}")[-1] == "style" and el.text:
            for sel, body in re.findall(r"([^{}]+)\{([^}]*)\}", el.text):
                props = dict((k.strip(), v.strip()) for k, v in re.findall(r"([\w-]+)\s*:\s*([^;]+)", body))
                for s in sel.split(","):
                    s = s.strip()
                    if s.startswith("."):
                        css.setdefault(s[1:], {}).update(props)
    return css


def _prop(el, css, name, heredado):
    st = dict((k.strip(), v.strip()) for k, v in re.findall(r"([\w-]+)\s*:\s*([^;]+)", el.get("style", "")))
    if name in st:
        return st[name]
    if el.get(name) is not None:
        return el.get(name)
    for cls in (el.get("class") or "").split():
        if name in css.get(cls, {}):
            return css[cls][name]
    return heredado


def leer(path):
    """Devuelve {'viewBox': [x,y,w,h], 'piezas': [...], 'avisos': [...]}."""
    root = ET.parse(str(path)).getroot()
    css = _estilos_css(root)
    avisos = []
    vb = root.get("viewBox")
    if vb:
        vb = [float(v) for v in NUMS.findall(vb)]
    crudos = []   # (lazos, fill, orden)

    def num(el, k, d=0.0):
        v = NUMS.findall(el.get(k) or "")
        return float(v[0]) if v else d

    def walk(el, m, fill, stroke, visible):
        tag = el.tag.split("}")[-1]
        if tag in ("defs", "clipPath", "mask", "symbol", "pattern", "linearGradient", "radialGradient", "style", "metadata", "title", "desc"):
            return
        m2 = mmul(m, parse_transform(el.get("transform")))
        fill2 = _prop(el, css, "fill", fill)
        stroke2 = _prop(el, css, "stroke", stroke)
        if _prop(el, css, "display", "") == "none" or _prop(el, css, "visibility", "") == "hidden":
            return
        subs = None
        if tag == "path":
            subs = parse_d(el.get("d") or "")
        elif tag == "rect":
            subs = _rect(num(el, "x"), num(el, "y"), num(el, "width"), num(el, "height"), num(el, "rx"), num(el, "ry"))
        elif tag == "circle":
            subs = _elipse(num(el, "cx"), num(el, "cy"), num(el, "r"), num(el, "r"))
        elif tag == "ellipse":
            subs = _elipse(num(el, "cx"), num(el, "cy"), num(el, "rx"), num(el, "ry"))
        elif tag in ("polygon", "polyline"):
            subs = _poli(el.get("points"))
        elif tag in ("text", "tspan"):
            avisos.append("Hay <text> en el SVG: convierte los textos a curvas (contornos) y vuelve a exportar.")
        elif tag == "use":
            avisos.append("Hay <use> en el SVG: expande los símbolos antes de exportar.")
        elif tag == "image":
            avisos.append("Hay una imagen incrustada en el SVG: el logo debe ser vectorial.")
        elif tag == "line":
            avisos.append("Hay <line> sin área: expande los trazos a contornos.")
        if subs:
            if (fill2 or "").strip() == "none":
                avisos.append("Una pieza es solo trazo (fill none): expande el trazo a contorno. Se trata como relleno.")
            lazos = [lz for lz in (_lazo(s, m2) for s in subs) if lz]
            if lazos:
                crudos.append((lazos, fill2 or "#000000"))
        for ch in el:
            walk(ch, m2, fill2, stroke2, visible)

    walk(root, [1, 0, 0, 1, 0, 0], None, None, True)

    # separa cada elemento en contornos exteriores con sus huecos
    piezas = []
    for lazos, fill in crudos:
        info = []
        for lz in lazos:
            pts = muestras(lz)
            info.append({"lz": lz, "pts": pts, "bb": caja(pts), "a": abs(area(pts))})
        info = [i for i in info if i["a"] > 1e-6]
        for i in info:
            cont = [j for j in info if j is not i and j["a"] > i["a"] and dentro(i["pts"][0], j["pts"])]
            i["prof"] = len(cont)
            i["padre"] = min(cont, key=lambda j: j["a"]) if cont else None
        ext = [i for i in info if i["prof"] % 2 == 0]
        ext.sort(key=lambda i: (round(i["bb"][0], 1), i["bb"][1]))
        for e in ext:
            huecos = [i for i in info if i["prof"] % 2 == 1 and i["padre"] is e]
            grupo = [e] + huecos
            allpts = [p for g in grupo for p in g["pts"]]
            piezas.append({
                "lazos": [g["lz"] for g in grupo],
                "bbox": [round(v, 3) for v in caja(allpts)],
                "area": round(e["a"] - sum(h["a"] for h in huecos), 2),
                "fill": fill,
                "anclas": sum(len(g["lz"]) for g in grupo),
                "curvas": sum(1 for g in grupo for s in g["lz"] if s["c"] == "C"),
            })
    for i, p in enumerate(piezas):
        p["i"] = i
        p["d"] = d_de(p["lazos"])
    if not piezas:
        avisos.append("No se encontró ninguna forma con relleno en el SVG.")
    if not vb:
        allb = [p["bbox"] for p in piezas] or [[0, 0, 100, 100]]
        vb = [min(b[0] for b in allb), min(b[1] for b in allb), max(b[2] for b in allb), max(b[3] for b in allb)]
        vb = [vb[0], vb[1], vb[2] - vb[0], vb[3] - vb[1]]
    return {"viewBox": vb, "piezas": piezas, "avisos": sorted(set(avisos))}


def union_bbox(piezas):
    return [min(p["bbox"][0] for p in piezas), min(p["bbox"][1] for p in piezas),
            max(p["bbox"][2] for p in piezas), max(p["bbox"][3] for p in piezas)]
