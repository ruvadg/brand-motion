"""Escenas del brand motion. Cada función recibe la marca (M), la configuración
de la escena (sc) y su contexto (c: id, t0, t1, cola, z, pista, tr) y devuelve
(html, datos para el motor, cues de sonido).

Los tiempos que usa el motor (film.js) y los efectos de sonido salen de los
mismos números: si cambia una duración, el sonido se mueve con ella.
"""
import math
from html import escape

from . import morf, svg
from .util import H, W, contraste, mezcla, rgb, sobre

PESOS = {100: "Thin", 200: "Extralight", 300: "Light", 400: "Regular", 500: "Medium",
         600: "Semibold", 700: "Bold", 800: "Extrabold", 900: "Black"}

ETIQ = {
    "es": {"reticula": "Retícula", "isotipo": "Isotipo", "sistema": "Sistema de identidad", "construccion": "Isotipo · Construcción", "trazo": "Trazo",
           "vertices": "Vértices", "curvas": "Curvas", "logotipo": "Logotipo", "espacios": "Área de respeto",
           "tipografia": "Tipografía", "pesos": "pesos", "peso": "peso"},
    "en": {"reticula": "Grid", "isotipo": "Symbol", "sistema": "Identity system", "construccion": "Symbol · Construction", "trazo": "Outline",
           "vertices": "Vertices", "curvas": "Curves", "logotipo": "Logotype", "espacios": "Clear space",
           "tipografia": "Typeface", "pesos": "weights", "peso": "weight"},
    "pt": {"reticula": "Malha", "isotipo": "Símbolo", "sistema": "Sistema de identidade", "construccion": "Símbolo · Construção", "trazo": "Traço",
           "vertices": "Vértices", "curvas": "Curvas", "logotipo": "Logotipo", "espacios": "Área de respiro",
           "tipografia": "Tipografia", "pesos": "pesos", "peso": "peso"},
}


def e(txt):
    return escape(str(txt), quote=True)


def rico(txt):
    """Texto con *énfasis* -> HTML con <b>."""
    out, on = "", False
    for part in str(txt).split("*"):
        out += (f"<b>{e(part)}</b>" if on else e(part))
        on = not on
    return out


def plano(txt):
    return str(txt).replace("*", "").replace("~", "")


def cabe(txt, ancho, maximo, factor=0.56, minimo=24):
    """Tamaño de letra para que un texto de una línea quepa en `ancho` px (estimación por carácter)."""
    n = max(1, len(plano(txt)))
    return int(max(minimo, min(maximo, ancho / (factor * n))))


def franjas(color, fondo, n=48):
    r, g, b = rgb(color)
    out = ""
    for i in range(n):
        ex = abs(i - (n - 1) / 2) / ((n - 1) / 2)
        a = (0.12 + 0.78 * ex ** 1.6) * (0.55 + 0.45 * ((i * 7) % 5) / 4)
        h = 30 + 65 * ex * (0.5 + 0.5 * ((i * 3) % 4) / 3)
        out += (f'<i style="background:linear-gradient(to top, rgba({r},{g},{b},{a:.3f}) 0%, rgba({r},{g},{b},0) {h:.0f}%);'
                f'border-right:3px solid {fondo}"></i>')
    return out


def abrir(c, extra="", bg=None, banda=None):
    """Abre el clip de una escena: banda de transición + contenedor interior."""
    dur = c["t1"] - c["t0"] + c["cola"]
    s = (f'<div id="{c["id"]}" class="clip sc" data-start="{c["t0"]:.3f}" data-duration="{dur:.3f}" '
         f'data-track-index="{c["pista"]}" style="z-index:{c["z"]}" {extra}>')
    if c["tr"] and c["tr"]["tipo"] == "revelar":
        s += f'<div id="{c["id"]}-band" class="tr-band" data-layout-allow-occlusion data-layout-allow-overflow style="background:{banda or c["banda"]}"></div>'
    s += f'<div id="{c["id"]}-in" class="sc-in" data-layout-allow-occlusion'
    s += f' style="background:{bg}">' if bg else ">"
    return s


CERRAR = "</div></div>"


def telon(c, M):
    """Capa de transición que cubre y descubre (para tomas de imagen y video)."""
    tr = c["tr"]
    if not tr or tr["tipo"] != "telon":
        return ""
    return (f'<div id="{c["id"]}-tl" class="clip" data-start="{tr["t"] - 0.15:.3f}" data-duration="{tr["d"] + 0.4:.3f}" '
            f'data-track-index="{c["pista_tl"]}" style="z-index:800">'
            f'<div id="{c["id"]}-tla" class="tl-p" data-layout-allow-occlusion data-layout-allow-overflow style="background:{M["col"]["secundario"]}"></div>'
            f'<div id="{c["id"]}-tlb" class="tl-p" data-layout-allow-occlusion data-layout-allow-overflow style="background:{M["col"]["primario"]}"></div></div>')


def fichas_html(colores, modo=0, cols=8, filas=5):
    """Cuadrícula de fichas que cubre el cuadro (firma «tablero»).
    `modo` cambia por dónde empiezan: 0 esquina superior izquierda, 1 superior derecha, 2 desde el centro, 3 desde abajo.
    Cada ficha lleva su turno en data-d (0 a 11)."""
    w, h = W / cols, H / filas
    orden = {}
    for r in range(filas):
        for q in range(cols):
            orden[(q, r)] = (q + r, (cols - 1 - q) + r, abs(q - (cols - 1) / 2) + abs(r - (filas - 1) / 2), (filas - 1 - r) * 2 + q * 0.4)[modo % 4]
    tope = max(orden.values()) or 1
    out = ""
    for (q, r), o in orden.items():
        out += (f'<i class="tb" data-d="{o / tope * 11:.2f}" data-layout-allow-occlusion data-layout-allow-overflow '
                f'style="left:{q * w - 1:.1f}px;top:{r * h - 1:.1f}px;width:{w + 2:.1f}px;height:{h + 2:.1f}px;background:{colores[(q + r) % len(colores)]}"></i>')
    return out


def tablero(c, M):
    """Capa de transición de fichas (la añade `construir` a cualquier escena que entre con la firma «tablero»)."""
    tr = c["tr"]
    if not tr or tr["tipo"] != "tablero":
        return ""
    n = tr.get("n", 0)                               # cada transición cambia de colores y de dirección
    pal = [M["col"]["primario"], M["col"]["secundario"], M["col"]["texto"], M["col"]["fondo"]]
    return (f'<div id="{c["id"]}-tb" class="clip" data-start="{tr["t"] - 0.1:.3f}" data-duration="{tr["d"] + 0.3:.3f}" '
            f'data-track-index="{c["pista_tl"]}" style="z-index:800">{fichas_html([pal[n % 4], pal[(n + 1) % 4]], n)}</div>')


def puntos(M, bg, tinta):
    """Fondo de puntos, si la personalidad lo pide."""
    if M.get("piel", {}).get("mesa") != "puntos":
        return ""
    color = mezcla(bg, tinta, 0.1).replace("#", "%23")
    # el punto va como imagen SVG (no como degradado): muchos degradados radiales a la vez estorban al render
    return ('<div class="fill dots" style="background-image:url(&quot;data:image/svg+xml;utf8,'
            f"<svg xmlns='http://www.w3.org/2000/svg' width='96' height='96'><circle cx='48' cy='48' r='10' fill='{color}'/></svg>"
            '&quot;)"></div>')


def cues_tr(c):
    tr = c["tr"]
    if not tr:
        return []
    if tr["tipo"] in ("revelar", "telon"):
        return [(tr["t"], "barrido", -8)]
    if tr["tipo"] == "tablero":
        return [(tr["t"], "swish", -11), (round(tr["t"] + 0.3, 3), "pop", -14), (round(tr["t"] + 0.66, 3), "swish", -13)]
    return []


def entrada_piezas(M, escala_px):
    """Cómo entran las piezas del isotipo según la firma. `escala_px` = px por unidad del logo."""
    f = M["firma"]
    if f["tipo"] in ("circulo", "tablero"):
        return {"tipo": "escala"}
    dist = 2300 / escala_px
    dx, dy = {"izquierda": (-1, 0), "derecha": (1, 0), "arriba": (0, -1), "abajo": (0, 1)}[f.get("desde", "izquierda")]
    return {"tipo": "desliza", "x": round(dx * dist, 1), "y": round(dy * dist, 1)}


def barrido_de(M):
    """Eje y origen del relleno por barrido según la firma."""
    d = M["firma"].get("desde", "izquierda") if M["firma"]["tipo"] == "barrido" else "izquierda"
    return {"izquierda": ("x", "0% 50%"), "derecha": ("x", "100% 50%"),
            "arriba": ("y", "50% 0%"), "abajo": ("y", "50% 100%")}[d]


# ====================================================================== LOGO
def logo_tiempos(M, sc):
    """Tiempos (relativos al inicio de la escena) de la construcción del logo.
    `ritmo` estira o encoge los pasos; `pausas` (1 = completas, 0.3 = pasos encadenados) las esperas entre ellos."""
    if sc.get("construccion") == "linea":
        return _tiempos_linea(M, sc)
    r = float(sc.get("ritmo", 1.0))
    p = float(sc.get("pausas", M.get("piel", {}).get("pausas", 1.0)))
    iso = M["iso"]
    nI, nL = len(iso), len(M["let"])
    curvas = any(q["curvas"] for q in iso)
    esc = (min(0.25, 0.9 / max(1, nI - 1)) if nI > 1 else 0.0) * max(p, 0.5)
    k = {"trazo": 0.0, "dTrazo": 3.0 * r, "pop": 0.0, "escalon": esc}
    k["guias"] = k["dTrazo"] - 0.2
    k["vert"] = k["dTrazo"] + 0.3 * p
    k["dVert"] = 2.1 * r
    t = k["vert"] + k["dVert"] + esc * (nI - 1)
    if M["diag"] and sc.get("cota", True):
        k["ang"] = t - 0.5
        t = k["ang"] + 2.0
    else:
        t += 0.5 * p
    if curvas:
        k["cam2"] = t
        k["curv"] = t + max(0.3, 0.8 * p)
        k["dCurv"] = 1.9 * r
        t = k["curv"] + k["dCurv"] + esc * (nI - 1) + 0.4 * p
    k["abre"] = t
    k["rell"] = t + max(0.8, 1.4 * p)
    k["letras"] = k["rell"] + max(0.3, 0.75 * p)
    if nL:
        k["letraCada"] = min(0.11, 0.9 / nL)
        t = k["letras"] + 1.0 + (nL - 1) * k["letraCada"] + 0.5 * p
    else:
        k["letraCada"] = 0.1
        t = k["rell"] + 1.2 + 0.5 * p
    if sc.get("espacios"):
        k["esp"] = t
        k["luces"] = t + 0.9
        t = k["esp"] + 3.7
    k["rev"] = t
    return k, t + (1.9 if p >= 1 else 1.5), curvas


def _largo_seg(a, s):
    """Largo de un tramo (recta o curva) que sale del punto `a`."""
    if s["c"] == "L":
        b = s["p"][0]
        return math.hypot(b[0] - a[0], b[1] - a[1])
    c1, c2, b = s["p"]
    tot, prev = 0.0, a
    for i in range(1, 9):
        t = i / 8.0
        u = 1 - t
        x = u * u * u * a[0] + 3 * u * u * t * c1[0] + 3 * u * t * t * c2[0] + t * t * t * b[0]
        y = u * u * u * a[1] + 3 * u * u * t * c1[1] + 3 * u * t * t * c2[1] + t * t * t * b[1]
        tot += math.hypot(x - prev[0], y - prev[1])
        prev = (x, y)
    return tot


def _linea_plan(M, sc):
    """Plan del modo «línea»: la construcción paso a paso del logo completo.
    Cada paso es un grupo de piezas con su encuadre; lo dibujan una o varias plumas (una por lista de piezas),
    contorno tras contorno. Un paso con `"aparece": true` no se dibuja: sus piezas aparecen ya sólidas mientras
    la cámara se aleja (un lema, un texto pequeño). Devuelve (k, duración, grupos, piezas que aparecen)."""
    from .util import fallo
    r = float(sc.get("ritmo", 1.0))
    T = M["T"]
    iso, let = M["iso"], M["let"]
    cuerpo = iso + let
    por_i = {p["i"]: p for p in cuerpo}
    bbI = svg.union_bbox(iso)
    wI, hI = bbI[2] - bbI[0], bbI[3] - bbI[1]
    bbL = svg.union_bbox(cuerpo)
    wL, hL = bbL[2] - bbL[0], bbL[3] - bbL[1]
    s_full = min(0.70 * W / wL, 0.46 * H / hL) if let else min(0.36 * W / wI, 0.42 * H / hI)
    s_tope = min(0.60 * W / wI, 0.70 * H / hI) * 1.08          # nunca más cerca que el isotipo llenando el cuadro

    crudo, aparecen = [], []
    if sc.get("pasos"):
        usados = set()
        for g in sc["pasos"]:
            listas = g.get("piezas") or []
            if listas and not isinstance(listas[0], (list, tuple)):
                listas = [listas]
            if g.get("aparece"):
                ps = [por_i[i] for tr in listas for i in tr if i in por_i and i not in usados]
                usados |= {p["i"] for p in ps}
                if ps:
                    aparecen.append({"nombre": g.get("nombre") or T["logotipo"], "piezas": sorted(ps, key=lambda p: p["bbox"][0])})
                continue
            plumas = []
            for tr in listas:
                ps = [por_i[i] for i in tr if i in por_i and i not in usados]
                usados |= {p["i"] for p in ps}
                if ps:
                    plumas.append(ps)
            if plumas:
                crudo.append({"nombre": g.get("nombre") or T["logotipo"], "plumas": plumas, "dur": g.get("dur"), "seguir": g.get("seguir")})
        resto = [p for p in cuerpo if p["i"] not in usados]
        if resto:                                              # lo que no se nombró se dibuja en un último paso
            crudo.append({"nombre": T["logotipo"], "plumas": [resto], "dur": None})
    else:
        crudo.append({"nombre": T["isotipo"], "plumas": [iso], "dur": None})
        if let:                                                # el resto: una pluma por renglón
            filas = []
            for p in let:
                b = p["bbox"]
                for f in filas:
                    if min(b[3], f["y1"]) - max(b[1], f["y0"]) > 0.3 * min(b[3] - b[1], f["y1"] - f["y0"]):
                        f["ps"].append(p)
                        f["y0"], f["y1"] = min(f["y0"], b[1]), max(f["y1"], b[3])
                        break
                else:
                    filas.append({"ps": [p], "y0": b[1], "y1": b[3]})
            filas.sort(key=lambda f: f["y0"])
            plumas = [sorted(f["ps"], key=lambda p: p["bbox"][0]) for f in filas]
            while len(plumas) > 3:
                plumas[-2] += plumas.pop()
            crudo.append({"nombre": T["logotipo"], "plumas": plumas, "dur": None})

    if not crudo:
        fallo("logo: con `construccion: linea` al menos un paso debe dibujarse (no todos pueden llevar `aparece`).")
    t = 1.35                                                   # la retícula se tiende antes del primer trazo
    grupos = []
    for gi, g in enumerate(crudo):
        todas = [p for tr in g["plumas"] for p in tr]
        bb = svg.union_bbox(todas)
        w, h = max(1e-6, bb[2] - bb[0]), max(1e-6, bb[3] - bb[1])
        s = max(s_full, min(0.62 * W / w, 0.60 * H / h, s_tope))
        vista = [(bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2, s]
        # piezas pequeñas en un renglón largo (un lema): encuadrarlo entero las deja diminutas.
        # Una sola pluma lo recorre y la cámara la sigue de cerca, de izquierda a derecha.
        sigue = None
        seguir = g.get("seguir")
        if seguir is None:
            seguir = h * s < 0.13 * H
        if seguir:
            s2 = min(s_tope, 0.16 * H / h)
            vis = W / s2
            xa, xb = bb[0] + vis * 0.38, bb[2] - vis * 0.38
            if s2 > s * 1.25 and xb > xa:
                s = s2
                vista = [xa, (bb[1] + bb[3]) / 2, s]
                sigue = [xb, (bb[1] + bb[3]) / 2, s]
                g["plumas"] = [sorted(todas, key=lambda p: p["bbox"][0])]
        plumas = []
        for tr in g["plumas"]:
            subs = []
            for p in tr:
                for lz in p["lazos"]:
                    a = lz[-1]["p"][-1]
                    acc, an, hd = 0.0, [[a, 0.0]], []
                    for sg in lz:
                        largo = _largo_seg(a, sg)
                        b = sg["p"][-1]
                        if sg["c"] == "C":
                            hd.append([a, sg["p"][0], b, sg["p"][1], acc, acc + largo])
                        acc += largo
                        an.append([b, acc])
                        a = b
                    an.pop()                                   # el último punto es el de salida
                    subs.append({"d": svg.d_de([lz]), "L": max(acc, 1e-6), "an": an, "hd": hd})
            plumas.append(subs)
        l_max = max(sum(sb["L"] for sb in tr) for tr in plumas) * s
        dur = float(g["dur"]) if g.get("dur") else min(5.0, max(2.6, 1.4 + l_max / 2400.0)) * r
        cam = None if gi == 0 else t + 0.3                     # un respiro para ver los vectores, y la cámara pasa al siguiente
        ini = t if gi == 0 else cam + 0.8
        for tr in plumas:                                      # cada pluma reparte el tiempo del paso entre sus contornos
            pesos = [sb["L"] ** 0.8 for sb in tr]
            tot, acc = sum(pesos) or 1.0, 0.0
            for sb, pw in zip(tr, pesos):
                sb["t"] = ini + dur * acc / tot
                sb["dur"] = dur * pw / tot
                acc += pw
        grupos.append({"nombre": g["nombre"], "vista": vista, "sigue": sigue, "cam": cam, "t": ini, "dur": dur, "plumas": plumas, "piezas": todas})
        t = ini + dur

    k = {"trazo": grupos[0]["t"], "abre": t + 0.45}
    k["rell"] = k["abre"] + 1.55
    if aparecen:                                               # aparecen con la cámara ya casi abierta, y después se rellena lo demás
        k["apar"] = k["abre"] + 0.95
        k["aparCada"] = 0.75 / max(1, sum(len(a["piezas"]) for a in aparecen))
        k["rell"] = k["apar"] + 1.25
    k["letras"] = k["rell"]
    k["letraCada"] = min(0.03, 0.6 / max(1, len(cuerpo)))
    k["rev"] = k["rell"] + 1.35
    return k, k["rev"] + 1.7, grupos, aparecen


def _tiempos_linea(M, sc):
    k, dur = _linea_plan(M, sc)[:2]
    return k, dur, False


def _reticula(bbI, bbL, cuerpo, centro, s_full, diag):
    """Retícula de construcción en unidades del logo: módulo fino + guías mayores en los bordes de las piezas."""
    m = (bbI[2] - bbI[0]) / 6.0
    ex, ey = W / (2 * s_full) * 1.25, H / (2 * s_full) * 1.25
    while (2 * ex / m) + (2 * ey / m) > 150:
        m *= 2
    x0, x1, y0, y1 = centro[0] - ex, centro[0] + ex, centro[1] - ey, centro[1] + ey
    out = ""
    x = bbI[0] - math.ceil((bbI[0] - x0) / m) * m
    while x <= x1:
        out += f'<line class="lg-gr v" x1="{x:.2f}" y1="{y0:.1f}" x2="{x:.2f}" y2="{y1:.1f}"/>'
        x += m
    y = bbI[1] - math.ceil((bbI[1] - y0) / m) * m
    while y <= y1:
        out += f'<line class="lg-gr h" x1="{x0:.1f}" y1="{y:.2f}" x2="{x1:.1f}" y2="{y:.2f}"/>'
        y += m
    # guías mayores: bordes del isotipo, del conjunto y de cada renglón de piezas
    xs = {round(bbI[0], 1), round(bbI[2], 1), round(bbL[0], 1), round(bbL[2], 1)}
    ys = {round(bbI[1], 1), round(bbI[3], 1), round(bbL[1], 1), round(bbL[3], 1)}
    filas = []
    for p in cuerpo:
        b = p["bbox"]
        for f in filas:
            if min(b[3], f[1]) - max(b[1], f[0]) > 0.3 * min(b[3] - b[1], f[1] - f[0]):
                f[0], f[1] = min(f[0], b[1]), max(f[1], b[3])
                break
        else:
            filas.append([b[1], b[3]])
    for f in filas[:5]:
        ys |= {round(f[0], 1), round(f[1], 1)}
    for x in sorted(xs)[:8]:
        out += f'<line class="lg-gm v" x1="{x}" y1="{y0:.1f}" x2="{x}" y2="{y1:.1f}"/>'
    for y in sorted(ys)[:12]:
        out += f'<line class="lg-gm h" x1="{x0:.1f}" y1="{y}" x2="{x1:.1f}" y2="{y}"/>'
    if diag:                                         # la diagonal propia del isotipo, prolongada
        (va, vb, _) = diag
        dx, dy = vb[0] - va[0], vb[1] - va[1]
        ln = math.hypot(dx, dy) or 1.0
        far = 3 * (ex + ey)
        out += (f'<line class="lg-gm d" x1="{va[0] - dx / ln * far:.1f}" y1="{va[1] - dy / ln * far:.1f}" '
                f'x2="{va[0] + dx / ln * far:.1f}" y2="{va[1] + dy / ln * far:.1f}"/>')
    return out


def logo(M, sc, c):
    col, T = M["col"], M["T"]
    iso, let, ext = M["iso"], M["let"], M["ext"]
    k, _, curvas = logo_tiempos(M, sc)
    linea = sc.get("construccion") == "linea"
    t0 = c["t0"]
    piel = M.get("piel", {})
    papel = M["color"](sc["fondo"]) if sc.get("fondo") else col["fondo"]          # fondo de esta escena
    tinta = M["color"](sc["tinta"]) if sc.get("tinta") else sobre(papel, [col["texto"], col["fondo"]])
    hud_c = col["secundario"] if contraste(col["secundario"], papel) >= 3 else mezcla(tinta, papel, 0.38)
    bbI = svg.union_bbox(iso)
    wI, hI = bbI[2] - bbI[0], bbI[3] - bbI[1]
    cuerpo = iso + let
    bbL = svg.union_bbox(cuerpo)
    wL, hL = bbL[2] - bbL[0], bbL[3] - bbL[1]
    u = hI / 93.0                                    # unidad relativa para medidas de detalle

    # --- geometría y cámara
    pz, mov, curv, nA, nH, pf = [], [], [], 0, 0, []
    for p in iso:
        js, stt = morf.pieza_js(p)
        pz.append(js)
        pf += stt["pf"]
        mov += stt["mov"]
        curv += stt["curv"]
        nA += stt["anclas"]
        nH += stt["manejadores"]
    grupos, aparecen = [], []
    if linea:                                        # el modo línea no transforma la geometría: la dibuja paso a paso
        _, _, grupos, aparecen = _linea_plan(M, sc)
        pz, nA, nH, pf = [], sum(len(sb["an"]) for g in grupos for tr in g["plumas"] for sb in tr), 0, []
    s_ver = min(0.60 * W / wI, 0.70 * H / hI)        # el isotipo entero, con aire
    s_iso = s_ver * 1.12                             # referencia para los acercamientos
    ci = ((bbI[0] + bbI[2]) / 2, (bbI[1] + bbI[3]) / 2)
    (m1, peso1) = morf.centro_pesado(mov, bbI)
    (m2, peso2) = morf.centro_pesado(curv, bbI)
    z1 = 1.8 if peso1 > 0.02 * (wI + hI) * len(mov) / 6 else 1.25
    v_iso = [ci[0], ci[1], s_ver]
    v_c1 = [m1[0], m1[1], s_iso * z1]
    v_c2 = [m2[0], m2[1], s_iso * 1.6]
    if sc.get("encuadre") == "amplio":               # isotipo de una sola pieza con detalle dentro: no se parte en acercamientos
        v_c1 = [ci[0], ci[1], s_ver * 1.2]
        v_c2 = [ci[0], ci[1], s_ver * 1.34]
    if "ang" in k:                                   # la cota del ángulo debe quedar dentro del encuadre
        va = M["diag"][0]
        lx, ly = 0.30 * W / v_c1[2], 0.30 * H / v_c1[2]
        v_c1[0] = min(max(v_c1[0], va[0] - lx), va[0] + lx)
        v_c1[1] = min(max(v_c1[1], va[1] - ly), va[1] + ly)
    if let:
        s_full = min(0.70 * W / wL, 0.46 * H / hL)
        v_full = [(bbL[0] + bbL[2]) / 2, (bbL[1] + bbL[3]) / 2, s_full]
    else:
        v_full = [ci[0], ci[1], min(0.36 * W / wI, 0.42 * H / hI)]
    A = lambda t: round(t0 + t, 3)
    cam, cur = [], v_iso

    def seg(t, d, to, ease):
        nonlocal cur
        cam.append({"t": A(t), "d": round(d, 3), "e": ease, "a": [round(v, 3) for v in cur], "b": [round(v, 3) for v in to]})
        cur = to

    fin = c["t1"] - t0 + c["cola"]
    if linea:
        # la cámara encuadra cada paso, se acerca apenas mientras se dibuja y al final se aleja al logo completo
        cur = list(grupos[0]["vista"])
        for gi, g in enumerate(grupos):
            v = g["vista"]
            ini = 0.0
            if g["cam"] is not None:
                seg(g["cam"], 1.1, v, "power2.inOut")
                ini = g["cam"] + 1.1
            hasta = k["abre"] if gi == len(grupos) - 1 else g["t"] + g["dur"] + 0.3
            if g["sigue"]:                           # la cámara acompaña a la pluma a lo largo del renglón
                fin_g = g["t"] + g["dur"]
                seg(ini, max(0.3, fin_g - ini), g["sigue"], "sine.inOut")
                seg(fin_g, max(0.1, hasta - fin_g), [g["sigue"][0], g["sigue"][1], g["sigue"][2] * 1.02], "sine.inOut")
            else:
                seg(ini, max(0.3, hasta - ini), [v[0], v[1], v[2] * 1.05], "sine.inOut")
        seg(k["abre"], 1.8, v_full, "power3.inOut")
        seg(k["abre"] + 1.85, max(0.5, fin - k["abre"] - 1.85), [v_full[0], v_full[1], v_full[2] * 1.05], "sine.inOut")
    else:
        # el isotipo se ve entero mientras se dibuja la caja; después la cámara entra a donde se mueven las anclas
        abierto = k["dTrazo"] * 0.6
        seg(0, abierto, [v_iso[0], v_iso[1], v_iso[2] * 1.05], "sine.inOut")
        entra = k["vert"] + 0.5 - abierto
        seg(abierto, entra, v_c1, "power2.inOut")
        fin_vert = k.get("cam2", k["abre"])
        seg(k["vert"] + 0.5, fin_vert - k["vert"] - 0.5, [v_c1[0] - 0.04 * wI * (1 if m1[0] > ci[0] else -1), v_c1[1], v_c1[2] * 1.05], "sine.inOut")
        if curvas:
            seg(k["cam2"], 1.3, v_c2, "power3.inOut")
            seg(k["cam2"] + 1.3, k["abre"] - k["cam2"] - 1.3, [v_c2[0], v_c2[1], v_c2[2] * 1.05], "sine.inOut")
        seg(k["abre"], 1.8, v_full, "power3.inOut")
        seg(k["abre"] + 1.85, max(0.5, fin - k["abre"] - 1.85), [v_full[0], v_full[1], v_full[2] * 1.05], "sine.inOut")

    # --- guías
    ys = sorted({round(v, 2) for p in iso for v in (p["bbox"][1], p["bbox"][3])})
    if len(ys) > 8:
        paso = (len(ys) - 1) / 7
        ys = [ys[round(i * paso)] for i in range(8)]
    xs = sorted({round(bbI[0], 2), round(bbI[2], 2)} | {round(p["bbox"][0], 2) for p in iso})[:5]
    guias = ""
    far = 6 * max(wL, hL)
    for y in ys:
        keep = "out" if y in (ys[0], ys[-1]) else "in"
        guias += f'<line class="lg-guide h {keep}" x1="{bbL[0] - far:.1f}" y1="{y}" x2="{bbL[2] + far:.1f}" y2="{y}"/>'
    for x in xs:
        guias += f'<line class="lg-guide v in" x1="{x}" y1="{bbL[1] - far:.1f}" x2="{x}" y2="{bbL[3] + far:.1f}"/>'

    if linea:                                        # en vez de guías sueltas, la retícula de construcción
        guias = _reticula(bbI, bbL, cuerpo, (v_full[0], v_full[1]), v_full[2], M["diag"])

    # --- cota del ángulo dominante
    cota = ""
    if "ang" in k:
        (va, vb, ang) = M["diag"]
        r_arc = 7.0 * u
        ln = math.hypot(vb[0] - va[0], vb[1] - va[1])
        ax, ay = va[0] + (vb[0] - va[0]) / ln * r_arc, va[1] + (vb[1] - va[1]) / ln * r_arc
        sg = 1 if ang > 0 else -1
        cota = (f'<path class="lg-ref" d="M{va[0]:.2f},{va[1] - 30 * u:.2f} L{va[0]:.2f},{va[1] + 5 * u:.2f}"/>'
                f'<path class="lg-arc" d="M{va[0]:.2f},{va[1] - r_arc:.2f} A{r_arc:.2f},{r_arc:.2f} 0 0 {1 if ang > 0 else 0} {ax:.2f},{ay:.2f}"/>'
                f'<g class="lg-dimg lg-dim-a"><text class="lg-dim" x="{va[0] + sg * 2.3 * u:.2f}" y="{va[1] - r_arc - 1.3 * u:.2f}" text-anchor="middle">{abs(ang):.0f}°</text></g>')

    # --- relleno por barrido y letras
    eje, org = barrido_de(M)
    pad = 6 * u
    cp = (f'<clipPath id="{c["id"]}-cp"><rect id="{c["id"]}-cpr" x="{bbI[0] - pad:.2f}" y="{bbI[1] - pad:.2f}" '
          f'width="{wI + 2 * pad:.2f}" height="{hI + 2 * pad:.2f}"/></clipPath>')
    letras_html, puntas_html, subs_html = "", "", ""
    if linea:
        # rellenos (aparecen al final), un trazo por contorno y, por paso, la capa de vectores:
        # manejadores, anclas y la punta de cada pluma
        letras_html = '<g class="lg-lfs">' + "".join(f'<path class="lg-fill lg-lf" d="{p["d"]}"/>' for g in grupos for p in g["piezas"])
        letras_html += "".join(f'<path class="lg-fill lg-la" d="{p["d"]}"/>' for a in aparecen for p in a["piezas"]) + "</g>"
        subs_html = "".join(f'<path class="lg-stroke lg-ls" d="{sb["d"]}"/>' for g in grupos for tr in g["plumas"] for sb in tr)
        capa = '<path class="lg-vh"/><path class="lg-vc"/><path class="lg-va0"/><path class="lg-va"/><path class="lg-vn"/>'
        puntas_html = "".join('<g class="lg-vec">' + "".join(capa * len(tr) + '<circle class="lg-punta"/>' for tr in g["plumas"]) + "</g>"
                              for g in grupos)
    elif let and piel.get("letras") == "pop":          # cada pieza salta a su sitio: sin ventanas de recorte
        letras_html = "".join(f'<g class="lg-lt" data-i="{idx}" data-eje="pop" data-off="0"><path class="lg-fill" d="{p["d"]}"/></g>'
                              for idx, p in enumerate(let))
    elif let:
        g, big = 8 * u, 20 * u
        # renglones del nombre: letras que comparten altura
        filas = []
        for idx, p in enumerate(let):
            b = p["bbox"]
            for f in filas:
                if min(b[3], f["y1"]) - max(b[1], f["y0"]) > 0.3 * min(b[3] - b[1], f["y1"] - f["y0"]):
                    f["ps"].append((idx, p))
                    f["y0"], f["y1"] = min(f["y0"], b[1]), max(f["y1"], b[3])
                    break
            else:
                filas.append({"ps": [(idx, p)], "y0": b[1], "y1": b[3]})
        for nf, f in enumerate(filas):
            x0 = min(p["bbox"][0] for _, p in f["ps"])
            x1 = max(p["bbox"][2] for _, p in f["ps"])
            y0, y1 = f["y0"], f["y1"]
            comparte = min(y1, bbI[3]) - max(y0, bbI[1]) > 0.4 * (y1 - y0)       # mismo renglón que el isotipo
            encima_x = min(x1, bbI[2]) - max(x0, bbI[0]) > 0
            if comparte and x0 >= bbI[2] - 0.02 * wL:          # a la derecha del isotipo: salen de detrás de él
                lim = (bbI[2] + x0) / 2
                win = (lim, y0 - big, x1 - lim + big, y1 - y0 + 2 * big)
                mv = [("x", -(p["bbox"][2] - lim + g)) for _, p in f["ps"]]
            elif comparte and x1 <= bbI[0] + 0.02 * wL:        # a la izquierda
                lim = (x1 + bbI[0]) / 2
                win = (x0 - big, y0 - big, lim - x0 + big, y1 - y0 + 2 * big)
                mv = [("x", lim - p["bbox"][0] + g) for _, p in f["ps"]]
            elif len(filas) == 1 and encima_x and y0 >= bbI[3] - 0.02 * hL:   # un solo renglón bajo el isotipo: baja desde detrás
                lim = (bbI[3] + y0) / 2
                win = (x0 - big, lim, x1 - x0 + 2 * big, y1 - lim + big)
                mv = [("y", -(p["bbox"][3] - lim + g)) for _, p in f["ps"]]
            else:                                              # cualquier otro renglón: sube por máscara desde su base
                win = (x0 - big, y0 - g, x1 - x0 + 2 * big, y1 - y0 + 2 * g)
                mv = [("y", y1 - p["bbox"][1] + 2 * g) for _, p in f["ps"]]
            cp += f'<clipPath id="{c["id"]}-cpl{nf}"><rect x="{win[0]:.2f}" y="{win[1]:.2f}" width="{win[2]:.2f}" height="{win[3]:.2f}"/></clipPath>'
            letras_html += f'<g clip-path="url(#{c["id"]}-cpl{nf})">' + "".join(
                f'<g class="lg-lt" data-i="{idx}" data-eje="{eje_l}" data-off="{off:.2f}"><path class="lg-fill" d="{p["d"]}"/></g>'
                for (idx, p), (eje_l, off) in zip(f["ps"], mv)) + "</g>"
    ext_html = '<g class="lg-ext">' + "".join(f'<path class="lg-fill" d="{p["d"]}"/>' for p in ext) + "</g>"

    # --- espacios: retícula de respeto y luces
    esp_html, defs_luz, n_luz = "", "", 0
    if "esp" in k:
        X = 0.132 * hL
        vy0, vy1 = bbL[1] - 0.68 * hL, bbL[3] + 0.68 * hL
        hx0, hx1 = bbL[0] - 0.99 * hL, bbL[2] + 0.99 * hL
        v_luz = [bbL[0] - X, bbL[2]]
        orden = sorted(cuerpo, key=lambda p: p["bbox"][0])
        huecos, tope = [], orden[0]["bbox"][2]
        for p in orden[1:]:
            if p["bbox"][0] - tope > 0:
                huecos.append((p["bbox"][0] - tope, tope))
            tope = max(tope, p["bbox"][2])
        if huecos:
            gmax, gx = max(huecos)
            if gmax >= X * 1.2:
                v_luz.insert(1, gx + (gmax - X) / 2)
        xs_g, last = [], None
        for x in sorted({round(v, 2) for p in cuerpo for v in (p["bbox"][0], p["bbox"][2])} | {round(bbL[0] - X, 2), round(bbL[2] + X, 2)}):
            if last is None or x - last > X * 0.4:
                xs_g.append(x)
                last = x
        sgl = "".join(f'<line class="lg-sg v" x1="{x}" y1="{vy0:.2f}" x2="{x}" y2="{vy1:.2f}"/>' for x in xs_g[:20])
        sgl += "".join(f'<line class="lg-sg h" x1="{hx0:.2f}" y1="{y}" x2="{hx1:.2f}" y2="{y}"/>' for y in ys)
        luces = ""
        for x in v_luz:
            luces += (f'<g class="lg-light"><rect x="{x:.2f}" y="{vy0:.2f}" width="{X:.2f}" height="{vy1 - vy0:.2f}" fill="url(#{c["id"]}-gv)"/>'
                      f'<rect class="lg-cap" x="{x:.2f}" y="{vy0:.2f}" width="{X:.2f}" height="{0.03 * hL:.2f}"/>'
                      f'<rect class="lg-cap" x="{x:.2f}" y="{vy1 - 0.03 * hL:.2f}" width="{X:.2f}" height="{0.03 * hL:.2f}"/></g>')
        hy, hw = (bbL[1] + bbL[3]) / 2 - X / 2, 0.8 * hL
        luces += (f'<g class="lg-light"><rect x="{hx0:.2f}" y="{hy:.2f}" width="{hw:.2f}" height="{X:.2f}" fill="url(#{c["id"]}-ghl)"/>'
                  f'<rect class="lg-cap" x="{hx0:.2f}" y="{hy:.2f}" width="{0.03 * hL:.2f}" height="{X:.2f}"/></g>'
                  f'<g class="lg-light"><rect x="{hx1 - hw:.2f}" y="{hy:.2f}" width="{hw:.2f}" height="{X:.2f}" fill="url(#{c["id"]}-ghr)"/>'
                  f'<rect class="lg-cap" x="{hx1 - 0.03 * hL:.2f}" y="{hy:.2f}" width="{0.03 * hL:.2f}" height="{X:.2f}"/></g>')
        n_luz = len(v_luz) + 2
        xlab = '<g class="lg-dimg lg-xlab">' + "".join(
            f'<text class="lg-dim" x="{x + X / 2:.2f}" y="{vy0 - 0.075 * hL:.2f}" text-anchor="middle">X</text>' for x in v_luz) + "</g>"
        esp_html = f'<g class="lg-space">{sgl}{luces}{xlab}</g>'
        p, s2 = col["primario"], col["primario"]
        defs_luz = (
            f'<linearGradient id="{c["id"]}-gv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{p}"/>'
            f'<stop offset="0.36" stop-color="{s2}" stop-opacity="0.04"/><stop offset="0.64" stop-color="{s2}" stop-opacity="0.04"/>'
            f'<stop offset="1" stop-color="{p}"/></linearGradient>'
            f'<linearGradient id="{c["id"]}-ghl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{p}"/><stop offset="1" stop-color="{s2}" stop-opacity="0.03"/></linearGradient>'
            f'<linearGradient id="{c["id"]}-ghr" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{s2}" stop-opacity="0.03"/><stop offset="1" stop-color="{p}"/></linearGradient>')

    # --- pasos del HUD
    if linea:
        nombres = ([("reticula", 0.05)] + [(g["nombre"], g["t"] - 0.15) for g in grupos]
                   + [(a["nombre"], k["apar"] - 0.2) for a in aparecen[:1]] + [("logotipo", k["rell"] - 0.2)])
    else:
        nombres = [("trazo", k["trazo"] + 0.1), ("vertices", k["vert"])]
        if curvas:
            nombres.append(("curvas", k["curv"] - 0.3))
        nombres.append(("logotipo", k["abre"] + 0.2))
    if "esp" in k:
        nombres.append(("espacios", k["esp"] + 0.1))
    et = sc.get("etiquetas", {})
    pasos, hud = [], ""
    for i, (nm, tin) in enumerate(nombres):
        tout = (nombres[i + 1][1] - 0.35) if i + 1 < len(nombres) else k["rev"] - 0.2
        pasos.append([A(tin), A(tout)])
        hud += f'<div id="{c["id"]}-s{i}" class="hud hud-step" data-layout-ignore><b>{i + 1:02d}</b>{e(et.get(nm, T.get(nm, nm)))}</div>'

    n = 0 if linea else len(iso)
    mesa = "" if linea else (puntos(M, papel, tinta) or '<div class="gridbg"></div>')
    bg2_html, bg2 = "", None
    if sc.get("fondo_final"):                        # el fondo cambia de color en el revelado
        c2 = M["color"](sc["fondo_final"])
        fch = fichas_html([c2], 2) if M["firma"]["tipo"] == "tablero" else ""
        bg2_html = f'<div class="fill lg-bg2" data-layout-allow-occlusion data-layout-allow-overflow style="{"" if fch else "background:" + c2}">{fch}</div>'
        bg2 = {"tinta": M["color"](sc["tinta_final"]) if sc.get("tinta_final") else sobre(c2, [col["texto"], col["fondo"]])}
    html = abrir(c) + f"""
  <div class="fill" style="background:{papel}"></div>
  <div class="glow"></div>
  {mesa}{bg2_html}
  <div class="fill" style="--tinta:{tinta};--papel:{papel};--hud:{hud_c};--reja:{mezcla(papel, tinta, 0.14)}">
  <svg class="lg-svg" viewBox="0 0 {W} {H}">
    <defs>{cp}{defs_luz}</defs>
    <g class="lg-cam">
      <g class="lg-guides">{guias}</g>
      <g class="lg-isofill" clip-path="url(#{c['id']}-cp)">{'<path class="lg-fill lg-bf"/>' * n}</g>
      {letras_html}
      {ext_html}
      <g class="lg-strokes">{'<path class="lg-stroke lg-bs"/>' * n}{subs_html}</g>
      {esp_html}
      {cota}
      <g class="lg-handles">{'<g class="lg-hd"><line/><circle/></g>' * nH}</g>
      <g class="lg-anchors">{'<rect class="lg-an"/>' * nA}</g>
      {puntas_html}
    </g>
  </svg>
  <div class="hud hud-fix hud-tl" data-layout-ignore>{e(sc.get('rotulo', M['nombre'] + ' · ' + T['sistema']))}</div>
  <div class="hud hud-fix hud-tr" data-layout-ignore>{e(sc.get('rotulo2', T['construccion']))}</div>
  <div class="hud hud-fix hud-br" data-layout-ignore></div>
  {hud}
  </div>
""" + CERRAR

    kk = {a: (A(v) if a not in ("dTrazo", "dVert", "dCurv", "escalon", "letraCada", "dLinea", "lineaCada", "aparCada") else round(v, 4)) for a, v in k.items()}
    kk["popCada"] = round(min(0.07, 1.4 / max(1, nA)), 4)
    data = {"k": kk, "pz": pz, "pf": pf, "cam": cam, "pasos": pasos, "curvas": curvas, "barre": eje, "barreOrg": org,
            "gris": mezcla(tinta, papel, 0.42), "claro": tinta, "piel": piel, "bg2": bg2, "geo": M.get("geo"),
            "modo": "linea" if linea else "caja", "ci": [round(ci[0], 2), round(ci[1], 2)], "modulo": round((bbI[2] - bbI[0]) / 6.0, 3)}
    if linea:
        sv = sc.get("suavizado")
        if sv:                                         # la pluma acelera y frena en cada paso (True = sine.inOut, o el nombre de una curva de GSAP)
            data["easePluma"] = "sine.inOut" if sv is True else str(sv)
        r2 = lambda pt: [round(pt[0], 2), round(pt[1], 2)]
        data["ci"] = r2(grupos[0]["vista"])
        data["grupos"] = [{
            "t": A(g["t"]), "f": A(g["t"] + g["dur"]),
            "plumas": [[{"t": A(sb["t"]), "d": round(sb["dur"], 4),
                         "an": [r2(a) + [round(f / sb["L"], 4)] for a, f in sb["an"]],
                         "hd": [r2(h[0]) + r2(h[1]) + r2(h[2]) + r2(h[3]) + [round(h[4] / sb["L"], 4), round(h[5] / sb["L"], 4)] for h in sb["hd"]]}
                        for sb in tr] for tr in g["plumas"]]} for g in grupos]

    if linea:
        cues = [(A(0.05), "whoosh_suave", -15)]
        for g in grupos:
            if g["cam"] is not None:
                cues.append((A(g["cam"]), "whoosh_suave", -14))
            cues += [(A(g["t"] + 0.55 * i), "tick", -21) for i in range(max(1, int(g["dur"] / 0.55)))]
        if "apar" in k:
            cues += [(A(k["apar"]), "swish", -15), (A(k["apar"] + 0.4), "pop", -17)]
        cues += [(A(k["abre"]), "whoosh_largo", -12), (A(k["rell"]), "pop", -12), (A(k["rell"] + 0.18), "pop", -14), (A(k["rev"]), "thump", -8)]
    else:
        cues = [(A(k["dTrazo"] * f), "tick", -20) for f in (0.3, 0.45, 0.6, 0.75)]
        cues += [(A(k["vert"] + 0.1), "whoosh_suave", -14)]
        if "ang" in k:
            cues += [(A(k["ang"] + 0.35), "tick", -18)]
        if curvas:
            cues += [(A(k["cam2"]), "whoosh_suave", -13), (A(k["curv"] - 0.25), "switch", -16)]
        cues += [(A(k["abre"]), "whoosh_largo", -11), (A(k["rell"]), "whoosh", -9)]
        for i in range(min(3, len(let))):
            cues.append((A(k["letras"] + i * 0.11), "whip", -16))
        if "esp" in k:
            cues.append((A(k["esp"] + 0.05), "tick", -16))
            cues += [(A(k["luces"] + i * 0.24), "luz" if i < 3 else "switch", -14) for i in range(n_luz)]
            cues.append((A(k["rev"] - 0.1), "whoosh_suave", -12))
        cues.append((A(k["rev"]), "thump", -8))
    return html, data, cues, {"revelado": A(k["rev"]), "anclas": nA, "manejadores": nH}


# ====================================================================== PALETA
def paleta(M, sc, c):
    cols = M["paleta"]
    n = len(cols)
    w = W / n
    pad = 44 if n <= 5 else 28
    html = abrir(c, extra="data-layout-allow-occlusion")
    for i, cl in enumerate(cols):
        fg = sobre(cl["hex"], [M["col"]["texto"], M["col"]["fondo"], "#ffffff", "#000000"])
        palabras = str(cl.get("nombre", cl["hex"])).split()
        size = min(68, cabe(max(palabras, key=len), w - pad - 24, 68, 0.6, 22))
        r, g, b = rgb(cl["hex"])
        html += (f'<div class="pal" data-layout-allow-occlusion style="left:{i * w:.1f}px;width:{w + 1:.1f}px;background:{cl["hex"]};color:{fg}"><div class="pal-in" style="padding-left:{pad}px">'
                 f'<div class="pal-role">{i + 1:02d}<i></i>{e(cl.get("rol", ""))}</div>'
                 f'<div class="pal-name" style="left:{pad}px;font-size:{size}px">{"<br>".join(e(p) for p in palabras)}</div>'
                 f'<div class="pal-code txt" style="left:{pad}px">HEX {cl["hex"].upper()}<br>RGB {r}, {g}, {b}</div></div></div>')
    html += CERRAR
    k = {"sube": c["t0"]}
    if c["salida"]:
        k["baja"] = c["t1"]
    cues = [(c["t0"], "whoosh_largo", -10)] + [(round(c["t0"] + i * 0.13, 3), "swish", -17) for i in range(n)]
    if c["salida"]:
        cues.append((c["t1"], "whoosh_largo", -11))
    return html, {"k": k}, cues, {}


# ====================================================================== DEGRADADO
def degradado(M, sc, c):
    col = M["col"]
    cs = [M["color"](x) for x in sc.get("colores", ["primario", "secundario", "suave"])]
    while len(cs) < 3:
        cs.append(col["suave"])
    marcas = sc.get("marcas") or [M["rol_de"](cs[2]), M["rol_de"](cs[0]), M["rol_de"](col["fondo"])]
    pos = [(1040, 112, cs[2]), (1130, 640, cs[0]), (980, 930, col["fondo"])]

    def blob(cls, hx, a):
        r, g, b = rgb(hx)
        return (f'<div class="gr-blob {cls}" data-layout-allow-overflow data-layout-allow-occlusion style="background:'
                f'radial-gradient(closest-side, {hx} 0%, rgba({r},{g},{b},{a}) 38%, rgba({r},{g},{b},0) 100%)"></div>')

    mk = "".join(
        f'<div class="gr-mk" style="left:{x}px;top:{y}px;color:{sobre(bg, [col["texto"], col["fondo"]])}"><i class="gr-ring"></i><span class="gr-lab">{e(n)}</span></div>'
        for n, (x, y, bg) in zip(marcas, pos) if n)
    html = abrir(c) + f'<div class="fill" style="background:{col["fondo"]}"></div>'
    html += blob("gr-b1", cs[0], 0.92) + blob("gr-b2", cs[1], 0.85) + blob("gr-b3", cs[2], 0.95)
    html += f'<div class="gr-floor"></div>{mk}'
    if sc.get("pie"):
        html += f'<div class="gr-cap txt" style="color:{sobre(col["fondo"], [col["suave"], col["texto"]])}">{e(sc["pie"])}</div>'
    k = {"entra": c["t0"], "marcas": round(c["t0"] + 1.5, 3)}
    cues = cues_tr(c) + [(c["t0"], "whoosh_largo", -11)] + [(round(c["t0"] + 1.5 + i * 0.36, 3), "pop", -15) for i in range(len([m for m in marcas if m]))]
    if c["llenar"]:
        html += f'<div class="gr-fill" data-layout-allow-overflow data-layout-allow-occlusion style="background:{c["llenar"]}"></div>'
        k["llena"] = round(c["t1"] - 1.15, 3)
        cues.append((k["llena"], "whoosh", -9))
    return html + CERRAR, {"k": k}, cues, {}


# ====================================================================== TIPOGRAFÍA
def tipografia(M, sc, c):
    col, T = M["col"], M["T"]
    fam = M["fuentes"][sc.get("fuente", "titulos")]
    bg = M["color"](sc.get("fondo", "primario"))
    fg = sobre(bg, [col["texto"], col["fondo"]])
    pesos = sorted(fam["pesos"])[:6]
    nombre = fam["familia"]
    partes = nombre.split(" ", 1)
    w_claro, w_fuerte = pesos[0], pesos[min(len(pesos) - 1, max(0, len(pesos) - 2))]
    nom = e(partes[0]) + (f' <b style="font-weight:{w_fuerte}">{e(partes[1])}</b>' if len(partes) > 1 else "")
    rows = "".join(
        f'<div class="ty-row" style="top:{372 + i * 70}px"><div class="mask" data-layout-allow-overflow>'
        f'<div class="ty-w" style="font-weight:{w}">{PESOS.get(w, w)}</div></div><div class="ty-rule"></div></div>'
        for i, w in enumerate(pesos))
    cuenta = sc.get("cuenta") or f"{len(pesos)} {T['pesos'] if len(pesos) != 1 else T['peso']}"
    ff = f'font-family:\'{fam["familia"]}\', sans-serif'
    html = abrir(c, bg=bg) + puntos(M, bg, fg) + f"""
  <div style="position:absolute;inset:0;color:{fg};{ff}">
  <div class="ty-label">{e(sc.get('rotulo', T['tipografia']))}</div>
  <div class="ty-count" data-layout-ignore>{e(cuenta)}</div>
  <div class="ty-aa-m mask" data-layout-allow-overflow><div class="ty-aa" style="font-weight:{w_fuerte}">{e(sc.get('muestra', 'Aa'))}</div></div>
  <div class="ty-name-m mask" data-layout-allow-overflow><div class="ty-name" style="font-weight:{w_claro};font-size:{cabe(nombre, 760, 78, 0.55)}px">{nom}</div></div>
  {rows}
  {f'<div class="ty-par">{e(sc["texto"])}</div>' if sc.get('texto') else ''}
  </div>""" + CERRAR
    t = c["t0"]
    cues = cues_tr(c) + [(round(t + 0.15, 3), "thump", -10)] + [(round(t + 0.9 + i * 0.11, 3), "tick", -20) for i in range(len(pesos))]
    return html, {"k": {"entra": t}}, cues, {}


# ====================================================================== VENTANAS
def ventanas(M, sc, c):
    col, iso = M["col"], M["iso"]
    bb = svg.union_bbox(iso)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    fotos = [M["img"](f, 900) for f in sc.get("fotos", [])]
    tit = sc.get("titulares", [])
    ancho_caja = 1160 if tit or sc.get("pie") else 1600
    left = 90 if tit or sc.get("pie") else 160
    s = min(ancho_caja / w, 800 / h)
    sw, sh = w * s, h * s
    sx, sy = left + (ancho_caja - sw) / 2, 140 + (800 - sh) / 2
    modo = sc.get("modo") or ("piezas" if len(iso) <= 4 and len(fotos) >= 1 else "silueta")
    if modo == "piezas" and 0 < len(fotos) < len(iso):
        M["avisos"].append(f"`ventanas` tiene {len(fotos)} foto(s) para {len(iso)} piezas del isotipo: se repiten y se nota. "
                           f"Da {len(iso)} fotos o usa \"modo\": \"silueta\" (una sola foto recortada por todo el isotipo).")
    deriva = 0.1 * w
    defs, bars = "", ""
    if not fotos:
        bars = "".join(f'<g class="ve-bar"><path fill="{col["texto"]}" d="{p["d"]}"/></g>' for p in iso)
    elif modo == "piezas":
        for i, p in enumerate(iso):
            b = p["bbox"]
            mx, my = deriva * 1.3, 0.12 * (b[3] - b[1])
            defs += f'<clipPath id="{c["id"]}-c{i}"><path d="{p["d"]}" clip-rule="evenodd"/></clipPath>'
            bars += (f'<g class="ve-bar" clip-path="url(#{c["id"]}-c{i})"><image class="ve-ph" href="{fotos[i % len(fotos)]}" '
                     f'x="{b[0] - mx:.2f}" y="{b[1] - my:.2f}" width="{b[2] - b[0] + 2 * mx:.2f}" height="{b[3] - b[1] + 2 * my:.2f}" preserveAspectRatio="xMidYMid slice"/></g>')
    else:
        mx, my = deriva * 1.3, 0.05 * h
        defs = f'<clipPath id="{c["id"]}-c0">' + "".join(f'<path d="{p["d"]}" clip-rule="evenodd"/>' for p in iso) + "</clipPath>"
        bars = (f'<g class="ve-bar" clip-path="url(#{c["id"]}-c0)"><image class="ve-ph" href="{fotos[0]}" x="{bb[0] - mx:.2f}" y="{bb[1] - my:.2f}" '
                f'width="{w + 2 * mx:.2f}" height="{h + 2 * my:.2f}" preserveAspectRatio="xMidYMid slice"/></g>')
    largo = max((len(plano(t)) for t in tit), default=1)
    size = int(max(40, min(88, 560 / (0.62 * largo))))
    lineas, y = "", 540 - (len(tit) * size * 1.14 + (44 if any(str(t).startswith("~") for t in tit) else 0)) / 2 - 30
    for t in tit:
        ligera = str(t).startswith("~")
        if ligera:
            y += 44
        lineas += (f'<div class="ve-line-m mask" data-layout-allow-overflow style="top:{y:.0f}px;height:{size * 1.1:.0f}px">'
                   f'<div class="ve-line{" light" if ligera else ""}" style="font-size:{size}px;line-height:{size * 1.1:.0f}px">{e(plano(t))}</div></div>')
        y += size * 1.14
    pie = f'<div class="ve-cap txt" style="top:{y + 36:.0f}px">{e(sc["pie"])}</div>' if sc.get("pie") else ""
    html = abrir(c) + f"""
  <div class="fill" style="background:{col['fondo']}"></div>
  <div class="glow"></div>
  <svg class="ve-svg" style="left:{sx:.1f}px;top:{sy:.1f}px;width:{sw:.1f}px;height:{sh:.1f}px" viewBox="{bb[0]:.2f} {bb[1]:.2f} {w:.2f} {h:.2f}"><defs>{defs}</defs>{bars}</svg>
  {lineas}{pie}""" + CERRAR
    t = round(c["t0"] + (0.75 if c["tr"] and c["tr"]["tipo"] == "revelar" else 0.2), 3)
    nb = len(iso) if modo == "piezas" or not fotos else 1
    cues = cues_tr(c) + [(round(t + i * 0.12, 3), "whip", -12) for i in range(min(nb, 4))]
    return html, {"k": {"entra": t}, "ent": entrada_piezas(M, s), "deriva": round(deriva, 2)}, cues, {}


# ====================================================================== APLICACIONES
def _titulares(M, sc, c):
    tit = sc.get("titulares", [])
    if not tit:
        return "", 0
    largo = max(len(plano(t)) for t in tit)
    size = int(max(36, min(76, 1000 / (0.55 * largo))))
    y = 540 - len(tit) * size * 1.18 / 2
    out = f'<div id="{c["id"]}-tit" style="position:absolute;inset:0"><div class="to-scrim"></div>'
    for t in tit:
        out += (f'<div class="to-m mask" data-layout-allow-overflow style="top:{y:.0f}px;height:{size * 1.13:.0f}px">'
                f'<div class="to-t" style="font-size:{size}px;line-height:{size * 1.13:.0f}px">{rico(t)}</div></div>')
        y += size * 1.18
    return out + "</div>", len(tit)


def toma_imagen(M, sc, c):
    tit, n = _titulares(M, sc, c)
    html = telon(c, M) + abrir(c) + f'<img class="shot-img" src="{M["img"](sc["src"], 1600)}" alt=""/>{tit}' + CERRAR
    cues = cues_tr(c) + ([(c["t0"], "whip", -13)] if not c["tr"] else []) + ([(round(c["t0"] + 0.15, 3), "thump", -11)] if n else [])
    return html, {"nTit": n}, cues, {}


def toma_video(M, sc, c):
    src, desde = M["video"](sc["src"], sc.get("desde", 0), c["t1"] - c["t0"])
    dur = c["t1"] - c["t0"] + c["cola"]
    html = telon(c, M) + (f'<video id="{c["id"]}-v" class="clip" muted playsinline src="{src}" data-start="{c["t0"]:.3f}" '
                          f'data-duration="{dur:.3f}" data-media-start="{desde}" data-track-index="{c["pista"]}" style="z-index:{c["z"]}"></video>')
    tit, n = _titulares(M, sc, c)
    if n:
        html += (f'<div id="{c["id"]}" class="clip" data-start="{c["t0"]:.3f}" data-duration="{dur:.3f}" '
                 f'data-track-index="{c["pista2"]}" style="z-index:{c["z"] + 1}">{tit}</div>')
    cues = cues_tr(c) + ([(c["t0"], "whip", -13)] if not c["tr"] else []) + ([(round(c["t0"] + 0.15, 3), "thump", -9)] if n else [])
    return html, {"nTit": n}, cues, {}


def toma_partida(M, sc, c):
    col = M["col"]
    bg = M["color"](sc.get("fondo", "primario"))
    fg = sobre(bg, [col["texto"], col["fondo"]])
    bb = svg.union_bbox(M["iso"])
    iso = (f'<svg viewBox="{bb[0]:.2f} {bb[1]:.2f} {bb[2] - bb[0]:.2f} {bb[3] - bb[1]:.2f}">'
           + "".join(f'<path fill="{fg}" fill-rule="evenodd" d="{p["d"]}"/>' for p in M["iso"]) + "</svg>")
    html = telon(c, M) + abrir(c, bg=bg) + (
        f'<div class="sx-iso">{iso}</div>'
        f'<div class="sx-l"><img src="{M["img"](sc["izq"], 860)}" alt=""/></div>'
        f'<div class="sx-r"><img src="{M["img"](sc["der"], 860)}" alt=""/></div>') + CERRAR
    return html, {}, cues_tr(c) + [(c["t0"], "whip", -11)], {}


def toma_tarjetas(M, sc, c):
    col = M["col"]
    imgs = sc["imgs"]
    n = len(imgs)
    gap = 36
    ar = M["proporcion"](imgs[0]) or (16 / 9)          # alto / ancho
    w = min(400, (1700 - (n - 1) * gap) / n)
    hh = w * ar
    if hh > 820:
        hh = 820
        w = hh / ar
    left = (W - (n * w + (n - 1) * gap)) / 2
    top = (H - hh) / 2
    cards = "".join(
        f'<div class="card" style="left:{left + i * (w + gap):.0f}px;top:{top:.0f}px;width:{w:.0f}px;height:{hh:.0f}px">'
        f'<img src="{M["img"](s, int(w))}" alt=""/></div>' for i, s in enumerate(imgs))
    html = telon(c, M) + abrir(c) + (f'<div class="fill" style="background:{col["fondo"]}"></div><div class="glow"></div>'
                                     f'<div class="so-row fill" data-layout-allow-overflow>{cards}</div>') + CERRAR
    cues = cues_tr(c) + [(round(c["t0"] + 0.05 + i * 0.1, 3), "swish", -15) for i in range(n)]
    return html, {}, cues, {}


# ====================================================================== FRASE
def frase(M, sc, c):
    col = M["col"]
    txt = sc.get("texto", M["nombre"])
    palabras, on = [], False
    for trozo in txt.split("*"):
        palabras += [(w, on) for w in trozo.split()]
        on = not on
    size = cabe(txt, 1700, 132, 0.52, 54)
    top = 540 - size * 0.62 - (36 if sc.get("sub") else 0)
    deco = sc.get("fondo", "franjas")
    html = abrir(c) + f'<div class="fill" style="background:{col["fondo"]}"></div><div class="glow"></div>'
    if deco == "franjas":
        html += f'<div class="stripes">{franjas(col["primario"], col["fondo"])}</div>'
    html += (f'<div class="fr-main" style="top:{top:.0f}px;font-size:{size}px;line-height:{size * 1.14:.0f}px">'
             + "".join(f'<span class="w{" k" if k else ""}">{e(w)}</span>' for w, k in palabras) + "</div>")
    if sc.get("sub"):
        html += f'<div class="fr-sub txt" style="top:{top + size * 1.14 + 44:.0f}px">{e(sc["sub"])}</div>'
    t = round(c["t0"] + (0.1 if c["tr"] else 0), 3)
    cues = [(round(t + 0.1 + i * 0.16, 3), "pop", -16) for i in range(min(len(palabras), 4))]
    return html + CERRAR, {"k": {"entra": t}}, cues, {}


# ====================================================================== CIERRE
def cierre(M, sc, c):
    col = M["col"]
    iso, let, ext = M["iso"], M["let"], M["ext"]
    todo = iso + let + ext
    bb = svg.union_bbox(todo)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    S = min(0.70 * W / w, 0.42 * H / h)
    cy = 540 - (36 if sc.get("texto") else 0)
    tx, ty = W / 2 - (bb[0] + w / 2) * S, cy - (bb[1] + h / 2) * S
    original = sc.get("color") == "original"
    relleno = lambda p: (p["fill"] if original else col["texto"])
    bars = "".join(f'<g class="ci-bar"><path fill="{relleno(p)}" fill-rule="evenodd" d="{p["d"]}"/></g>' for p in iso)
    eje, org = "x", "0% 50%"
    cp, letras = "", ""
    if let:
        bbW, bbI = svg.union_bbox(let), svg.union_bbox(iso)
        pad = 0.06 * h
        if bbW[0] >= bbI[2] - 0.02 * w:
            eje, org = "x", "0% 50%"
        elif bbW[1] >= bbI[3] - 0.02 * h:
            eje, org = "y", "50% 0%"
        elif bbW[2] <= bbI[0] + 0.02 * w:
            eje, org = "x", "100% 50%"
        else:
            eje, org = "y", "50% 100%"
        cp = (f'<clipPath id="{c["id"]}-cp"><rect id="{c["id"]}-cpr" x="{bbW[0] - pad:.2f}" y="{bbW[1] - pad:.2f}" '
              f'width="{bbW[2] - bbW[0] + 2 * pad:.2f}" height="{bbW[3] - bbW[1] + 2 * pad:.2f}"/></clipPath>')
        letras = f'<g clip-path="url(#{c["id"]}-cp)">' + "".join(f'<path fill="{relleno(p)}" fill-rule="evenodd" d="{p["d"]}"/>' for p in let) + "</g>"
    extras = '<g class="ci-ext">' + "".join(f'<path fill="{relleno(p)}" fill-rule="evenodd" d="{p["d"]}"/>' for p in ext) + "</g>"
    deco = sc.get("fondo", "franjas")
    html = abrir(c) + f'<div class="fill" style="background:{col["fondo"]}"></div><div class="glow"></div>'
    if deco == "franjas":
        html += f'<div class="stripes">{franjas(col["primario"], col["fondo"])}</div>'
    html += (f'<svg class="ci-svg" viewBox="0 0 {W} {H}"><defs>{cp}</defs><g class="ci-lock">'
             f'<g transform="translate({tx:.2f} {ty:.2f}) scale({S:.4f})">{bars}{letras}{extras}</g></g></svg>')
    if sc.get("texto"):
        html += f'<div class="ci-txt txt" style="top:{cy + h * S / 2 + 56:.0f}px">{e(sc["texto"])}</div>'
    html += '<div class="ci-fade"></div>' if sc.get("fundido", True) else ""
    t = c["t0"]
    golpe = round(t + (0.1 if not c["tr"] else 0.45), 3)
    k = {"entra": t, "golpe": golpe}
    if sc.get("fundido", True):
        k["fade"] = round(c["t1"] - 0.75, 3)
    cues = [(round(golpe - 5.0, 3), "riser", -14), (golpe, "impacto", -10)]
    cues += [(round(golpe + i * 0.11, 3), "whip", -11) for i in range(min(len(iso), 3))]
    data = {"k": k, "ent": entrada_piezas(M, S), "barre": eje, "barreOrg": org, "franjas0": 0.5 if c["prev"] == "frase" else 0.0}
    return html + CERRAR, data, cues, {"golpe_final": golpe}


# ====================================================================== VERSIONES DEL LOGO
def versiones(M, sc, c):
    """Todas las versiones del logo en una retícula de marcos, cada una armándose."""
    from .util import fallo
    col = M["col"]
    bg = M["color"](sc["fondo"]) if sc.get("fondo") else col["fondo"]
    tinta = M["color"](sc["tinta"]) if sc.get("tinta") else sobre(bg, [col["texto"], col["fondo"]])
    logos = []
    for it in sc.get("logos", []):
        ruta = it["svg"] if isinstance(it, dict) else it
        p = M["proy"] / ruta
        if not p.exists():
            fallo(f"versiones: no existe el logo {ruta}")
        d2 = svg.leer(p)
        M["avisos"] += [f"{ruta}: {a}" for a in d2["avisos"]]
        if d2["piezas"]:
            bb = svg.union_bbox(d2["piezas"])
            logos.append({"pz": d2["piezas"], "bb": bb, "ar": (bb[2] - bb[0]) / max(bb[3] - bb[1], 1e-6),
                          "nombre": it.get("nombre", "") if isinstance(it, dict) else ""})
    if not logos:
        fallo("la escena `versiones` necesita `logos`: una lista de {\"svg\": ruta, \"nombre\": texto}.")
    n = len(logos)
    filas = [logos] if n <= 3 else [logos[:n // 2], logos[n // 2:]]
    ancho, gap = 1580, 26
    alto = 430 if len(filas) == 1 else 336
    top0 = (H - (len(filas) * alto + (len(filas) - 1) * gap)) / 2 + 6
    r_, g_, b_ = rgb(tinta)
    html = abrir(c, bg=bg) + puntos(M, bg, tinta)
    idx = 0
    for r, fila in enumerate(filas):
        pesos = [min(2.5, max(0.9, L["ar"])) for L in fila]
        disp = ancho - gap * (len(fila) - 1)
        x = (W - ancho) / 2
        for L, pw in zip(fila, pesos):
            w = disp * pw / sum(pesos)
            y = top0 + r * (alto + gap)
            bb = L["bb"]
            px, py = w * 0.15, alto * 0.21
            orden = sorted(L["pz"], key=lambda q: q["bbox"][0])
            ng = min(12, len(orden))
            grupos = [[] for _ in range(ng)]
            for j, q in enumerate(orden):
                grupos[j * ng // len(orden)].append(q)
            gs = "".join(f'<g class="vs-p" data-i="{j}">' + "".join(f'<path fill="{tinta}" fill-rule="evenodd" d="{q["d"]}"/>' for q in g) + "</g>"
                         for j, g in enumerate(grupos))
            html += (f'<div class="vs-celda" style="left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{alto}px;border-color:rgba({r_},{g_},{b_},0.4)">'
                     f'<svg viewBox="{bb[0]:.2f} {bb[1]:.2f} {bb[2] - bb[0]:.2f} {bb[3] - bb[1]:.2f}" preserveAspectRatio="xMidYMid meet" '
                     f'style="left:{px:.0f}px;top:{py:.0f}px;width:{w - 2 * px:.0f}px;height:{alto - 2 * py:.0f}px">{gs}</svg>'
                     + (f'<span class="vs-nom txt" data-layout-ignore style="color:{tinta}">{e(L["nombre"])}</span>' if L["nombre"] else "") + "</div>")
            x += w + gap
            idx += 1
    t = round(c["t0"] + (0.35 if c["tr"] else 0.1), 3)
    cues = cues_tr(c) + [(round(t + i * 0.2, 3), "pop", -14) for i in range(n)]
    return html + CERRAR, {"k": {"entra": t}}, cues, {}


# ====================================================================== LÁMINA
def _grupos_piezas(pz, tope=14):
    """Agrupa piezas para animarlas: cada pieza grande con las pequeñas que lleva dentro, en orden de lectura."""
    area = lambda q: (q["bbox"][2] - q["bbox"][0]) * (q["bbox"][3] - q["bbox"][1])
    grupos = []
    for p in sorted(pz, key=lambda q: -area(q)):
        b = p["bbox"]
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        for g in grupos:
            a = g[0]["bbox"]
            if a[0] <= cx <= a[2] and a[1] <= cy <= a[3] and area(p) < 0.5 * area(g[0]):
                g.append(p)
                break
        else:
            grupos.append([p])
    alto = max(g[0]["bbox"][3] - g[0]["bbox"][1] for g in grupos) or 1.0
    grupos.sort(key=lambda g: (round(g[0]["bbox"][1] / (alto * 0.6)), g[0]["bbox"][0]))
    if len(grupos) > tope:
        n, nuevo = len(grupos), [[] for _ in range(tope)]
        for j, g in enumerate(grupos):
            nuevo[j * tope // n] += g
        grupos = nuevo
    return grupos


def lamina(M, sc, c):
    """Una lámina de marca en mosaico (el logo, sus íconos, una versión, una foto) que se arma pieza por pieza.
    Cada celda: {"caja": [x, y, ancho, alto] en fracciones del cuadro, "fondo": color} y un contenido:
    "icono": número · "logo": ruta SVG (con "piezas", "colores", "color": "original") · "imagen": ruta (con "recorte" en px)."""
    from .util import fallo
    col = M["col"]
    bg = M["color"](sc["fondo"]) if sc.get("fondo") else col["fondo"]
    celdas = sc.get("celdas") or []
    if not celdas:
        fallo('la escena `lamina` necesita `celdas`: una lista de {"caja": [x, y, ancho, alto], "fondo": color, "icono" | "logo" | "imagen": ...}.')
    html = abrir(c, bg=bg) + puntos(M, bg, sobre(bg, [col["texto"], col["fondo"]])) + '<div class="lm-mesa" data-layout-allow-overflow>'
    puestas = []
    for i, ce in enumerate(celdas):
        try:
            fx, fy, fw, fh = [float(v) for v in ce["caja"]]
        except Exception:
            fallo(f"lamina: la celda {i + 1} necesita `caja`: [x, y, ancho, alto] en fracciones del cuadro (de 0 a 1).")
        x, y, w, h = fx * W, fy * H, fw * W, fh * H
        fondo = M["color"](ce.get("fondo", "fondo"))
        tinta = M["color"](ce["tinta"]) if ce.get("tinta") else sobre(fondo, [col["texto"], col["fondo"]])
        desde = ce.get("desde")
        if not desde:                                  # se despliega desde la celda vecina que llegó antes
            desde = "centro"
            for (qx, qy, qw, qh) in reversed(puestas):
                sol_v = min(y + h, qy + qh) - max(y, qy) > 0.3 * min(h, qh)
                sol_h = min(x + w, qx + qw) - max(x, qx) > 0.3 * min(w, qw)
                if abs(qx + qw - x) < 3 and sol_v:
                    desde = "izquierda"
                elif abs(qy + qh - y) < 3 and sol_h:
                    desde = "arriba"
                elif abs(x + w - qx) < 3 and sol_v:
                    desde = "derecha"
                elif abs(y + h - qy) < 3 and sol_h:
                    desde = "abajo"
                if desde != "centro":
                    break
        puestas.append((x, y, w, h))
        dentro = ""
        if "icono" in ce:
            ics = M.get("iconos") or []
            if not ics:
                fallo("lamina: una celda con `icono` necesita `iconos` en marca.json.")
            j = int(ce["icono"]) % len(ics)
            b = ics[j]["bbox"]
            lado = min(w, h) * float(ce.get("escala", 0.42))
            dentro = (f'<div class="lm-c"><svg class="ico lm-ic" viewBox="{b[0]:.2f} {b[1]:.2f} {b[2] - b[0]:.2f} {b[3] - b[1]:.2f}" '
                      f'style="width:{lado:.0f}px;height:{lado:.0f}px"><use href="#ic{j}" fill="{tinta}"/></svg></div>')
        elif "logo" in ce:
            ruta = M["proy"] / ce["logo"]
            if not ruta.exists():
                fallo(f"lamina: no existe el logo {ce['logo']}")
            pz = svg.leer(ruta)["piezas"]
            if ce.get("piezas"):
                quedan = set(ce["piezas"])
                pz = [q for q in pz if q["i"] in quedan]
            if not pz:
                fallo(f"lamina: {ce['logo']} no tiene piezas que dibujar.")
            tintas = {}
            for nombre, idx in (ce.get("colores") or {}).items():
                for q in idx:
                    tintas[q] = M["color"](nombre)
            original = ce.get("color") == "original"
            bb = svg.union_bbox(pz)
            esc = float(ce.get("escala", 0.62))
            gs = "".join('<g class="lm-p">' + "".join(
                f'<path fill="{tintas.get(q["i"], q["fill"] if original else tinta)}" fill-rule="evenodd" d="{q["d"]}"/>' for q in g) + "</g>"
                for g in _grupos_piezas(pz))
            dentro = (f'<div class="lm-c"><svg viewBox="{bb[0]:.2f} {bb[1]:.2f} {bb[2] - bb[0]:.2f} {bb[3] - bb[1]:.2f}" preserveAspectRatio="xMidYMid meet" '
                      f'style="width:{w * esc:.0f}px;height:{h * esc:.0f}px">{gs}</svg></div>')
        elif "imagen" in ce:
            if ce.get("recorte"):                      # cada recorte va a su propio archivo: más ligero y sin imágenes repetidas
                src, iw, ih = M["recorte"](ce["imagen"], ce["recorte"])
            else:
                src = M["img"](ce["imagen"])
                iw, ih = M["medida"](ce["imagen"])
            if not iw:
                fallo(f"lamina: no se pudo leer el tamaño de {ce['imagen']}")
            x0, y0, cw, ch = 0.0, 0.0, float(iw), float(ih)
            s = max(w / cw, h / ch)                    # el recorte cubre la celda
            if s > 1.08:
                M["avisos"].append(f"lamina: el recorte de {ce['imagen']} mide {cw:.0f}x{ch:.0f} px y se muestra a {w:.0f}x{h:.0f}: se verá suave. Usa un original más grande.")
            dentro = (f'<img class="lm-img" data-layout-allow-overflow data-layout-allow-occlusion src="{src}" alt="" '
                      f'style="left:{-x0 * s - (cw * s - w) / 2:.1f}px;top:{-y0 * s - (ch * s - h) / 2:.1f}px;width:{iw * s:.1f}px;height:{ih * s:.1f}px;'
                      f'transform-origin:{(x0 + cw / 2) * s:.0f}px {(y0 + ch / 2) * s:.0f}px"/>')
        html += (f'<div class="lm" data-desde="{desde}" data-layout-allow-occlusion data-layout-allow-overflow '
                 f'style="left:{x:.1f}px;top:{y:.1f}px;width:{w + 1:.1f}px;height:{h + 1:.1f}px;z-index:{i + 1}">'
                 f'<div class="lm-cara" style="background:{fondo}">{dentro}</div></div>')
    n = len(celdas)
    entra = round(c["t0"] + (0.3 if c["tr"] else 0.1), 3)
    cada = round(min(0.3, 2.2 / n), 3)
    k = {"entra": entra, "cada": cada, "listo": round(entra + (n - 1) * cada + 1.0, 3)}
    cues = cues_tr(c)
    for i in range(n):
        cues += [(round(entra + i * cada, 3), "swish" if i % 2 else "whip", -16), (round(entra + i * cada + 0.34, 3), "pop", -16)]
    return html + "</div>" + CERRAR, {"k": k, "rebote": bool(M.get("piel", {}).get("rebote"))}, cues, {}


# ====================================================================== LIBRE
def libre(M, sc, c):
    """Lienzo vacío con fondo y duración propios: se anima a mano desde extra.js (#eN-lienzo)."""
    col = M["col"]
    bg = M["color"](sc["fondo"]) if sc.get("fondo") else col["fondo"]
    tinta = M["color"](sc["tinta"]) if sc.get("tinta") else sobre(bg, [col["texto"], col["fondo"]])
    html = (abrir(c, bg=bg) + (puntos(M, bg, tinta) if sc.get("puntos", True) else "")
            + f'<div id="{c["id"]}-lienzo" class="fill lb-lienzo" data-layout-allow-overflow data-layout-allow-occlusion></div>')
    t = round(c["t0"] + (0.35 if c["tr"] else 0.0), 3)
    return html + CERRAR, {"k": {"entra": t}, "nombre": sc.get("nombre", ""), "fondo": bg, "tinta": tinta}, cues_tr(c), {}


TIPOS = {"logo": logo, "lamina": lamina, "libre": libre, "versiones": versiones, "paleta": paleta, "degradado": degradado, "tipografia": tipografia, "ventanas": ventanas,
         "toma_imagen": toma_imagen, "toma_video": toma_video, "toma_partida": toma_partida, "toma_tarjetas": toma_tarjetas,
         "frase": frase, "cierre": cierre}
DURACION = {"libre": 4.0, "lamina": 5.4, "versiones": 4.6, "paleta": 3.8, "degradado": 5.0, "tipografia": 4.6, "ventanas": 5.4, "frase": 3.6, "cierre": 4.2,
            "toma_imagen": 1.6, "toma_video": 2.3, "toma_partida": 2.0, "toma_tarjetas": 2.9}
