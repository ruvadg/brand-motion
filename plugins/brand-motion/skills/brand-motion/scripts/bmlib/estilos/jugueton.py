"""Personalidad «juguetón»: para marcas lúdicas, cercanas, de comida, juego o infancia.

Qué cambia frente a la personalidad técnica:
  - fondos de color plano con puntos, distintos en cada escena (cada escena acepta `fondo`);
  - nada entra con barrido: las cosas caen, rebotan, saltan y giran;
  - la paleta son cartas que caen boca abajo y se voltean (con un ícono en cada una, si hay `iconos`;
    `"iconos": false` los quita) o, con `"formato": "franjas"`, franjas a todo lo alto que caen y llenan el cuadro;
  - `patron`: un mosaico de íconos que se arma y se mueve (necesita `iconos`);
  - los mockups son cartas premium que se desbloquean: entran boca abajo, tiemblan, se rompe el
    sello, giran con destello y después llenan la pantalla con un zoom leve;
  - la frase salta palabra por palabra con confeti de la paleta;
  - en el cierre el logo se arma pieza por pieza, a saltos.
La construcción del logo conserva sus pasos (caja, vértices, curvas) con curvas de rebote y los
pasos encadenados, sin tiempos muertos. Combina bien con la firma «tablero».
"""
import math

from .. import escenas as E
from .. import svg
from ..util import H, W, contraste, fallo, rgb, sobre

# cómo se mueve la construcción del logo (lo lee film.js) y cuánto se acortan sus pausas
PIEL = {"rebote": True, "letras": "pop", "relleno": "pop", "mesa": "puntos", "ancla": 13, "sinBrillo": True, "pausas": 0.35,
        "easeVert": "back.inOut(1.5)", "easeCurv": "back.out(2.4)", "easePop": "elastic.out(1, 0.5)"}
# todas las escenas tienen fondo propio: entran con la firma
ENTRADA = {"paleta": "firma", "degradado": "firma", "tipografia": "firma", "ventanas": "firma", "frase": "firma",
           "cierre": "firma", "patron": "firma", "versiones": "firma", "lamina": "firma"}
DURACION = {"toma_imagen": 2.6, "patron": 3.2, "paleta": 4.4}
PALETA_CON_FONDO = True
GIROS = (-3.0, 2.2, -1.6, 3.1, -2.4, 1.4, -2.9)


def _tinta(M, bg, sc=None):
    """Color de lo que va sobre un fondo: el que la escena pida con `tinta` o el que más contraste."""
    if sc and sc.get("tinta"):
        return M["color"](sc["tinta"])
    return sobre(bg, [M["col"]["texto"], M["col"]["fondo"]])


def _acento(M, bg, tinta):
    """Color para la palabra resaltada: debe distinguirse del fondo y también del resto del texto."""
    cand = [c["hex"] for c in M["paleta"] if c["hex"].lower() not in (bg.lower(), tinta.lower())]
    mejor = max(cand, key=lambda c: min(contraste(c, bg), contraste(c, tinta)), default=tinta)
    return mejor if min(contraste(mejor, bg), contraste(mejor, tinta)) >= 1.8 else tinta


def _rgba(hx, a):
    r, g, b = rgb(hx)
    return f"rgba({r},{g},{b},{a})"


def _ico(M, i, color, px, estilo=""):
    """Un ícono de la marca (de `iconos` en marca.json), del color y tamaño pedidos."""
    ics = M.get("iconos") or []
    if not ics:
        return ""
    j = i % len(ics)
    b = ics[j]["bbox"]
    return (f'<svg class="ico" viewBox="{b[0]:.2f} {b[1]:.2f} {b[2] - b[0]:.2f} {b[3] - b[1]:.2f}" '
            f'style="width:{px:.0f}px;height:{px:.0f}px;{estilo}"><use href="#ic{j}" fill="{color}"/></svg>')


# ====================================================================== PALETA
def _paleta_franjas(M, sc, c):
    """Franjas de color a todo lo alto que caen una tras otra, rebotan y llenan el cuadro. Sin íconos."""
    col, cols = M["col"], M["paleta"]
    n = len(cols)
    bg = M["color"](sc.get("fondo", "fondo"))
    w = W / n
    pad = 44 if n <= 5 else 34
    extra = 420                                        # la franja sobra por arriba: al rebotar nunca deja hueco ahí
    html = E.abrir(c, bg=bg)
    for i, cl in enumerate(cols):
        fg = sobre(cl["hex"], [col["texto"], col["fondo"], "#ffffff", "#000000"])
        palabras = str(cl.get("nombre", cl["hex"])).split()
        size = E.cabe(max(palabras, key=len), w - 2 * pad, 62, 0.6, 22)
        r, g, b = rgb(cl["hex"])
        html += (f'<div class="pf" data-layout-allow-occlusion data-layout-allow-overflow '
                 f'style="left:{i * w:.1f}px;top:-{extra}px;width:{w + 1:.1f}px;height:{H + extra}px;background:{cl["hex"]};color:{fg}">'
                 f'<div class="pf-in" style="top:{extra}px;height:{H}px">'
                 f'<div class="pf-num" style="left:{pad}px">{i + 1:02d}</div>'
                 f'<div class="pf-role" style="left:{pad}px">{E.e(cl.get("rol", ""))}</div>'
                 f'<div class="pf-name" style="left:{pad}px;font-size:{size}px">{"<br>".join(E.e(p) for p in palabras)}</div>'
                 f'<div class="pf-code txt" style="left:{pad}px">HEX {cl["hex"].upper()}<br>RGB {r}, {g}, {b}</div></div></div>')
    cae = round(c["t0"] + 0.2, 3)
    k = {"cae": cae, "ola": round(min(cae + 2.3, c["t1"] - 1.3), 3)}
    cues = E.cues_tr(c) + [(round(cae + 0.34 + i * 0.09, 3), "thump", -16) for i in range(n)]
    cues += [(round(cae + 0.85 + i * 0.09, 3), "pop", -17) for i in range(0, n, 2)] + [(k["ola"], "swish", -15)]
    return html + E.CERRAR, {"k": k, "formato": "franjas"}, cues, {}


def paleta(M, sc, c):
    """Cartas de color que caen boca abajo sobre la mesa y se voltean."""
    if sc.get("formato") == "franjas":
        return _paleta_franjas(M, sc, c)
    col, cols = M["col"], M["paleta"]
    n = len(cols)
    bg = M["color"](sc.get("fondo", "fondo"))
    tinta = _tinta(M, bg)
    dorso = M["color"](sc.get("dorso", "primario"))
    td = _tinta(M, dorso)
    gap = 26
    w = min(290, (W - 200 - (n - 1) * gap) / n)
    h = 600
    left, top = (W - (n * w + (n - 1) * gap)) / 2, (H - h) / 2 + 6
    con_ico = bool(M.get("iconos")) and sc.get("iconos", True) is not False
    html = E.abrir(c, bg=bg) + E.puntos(M, bg, tinta)
    for i, cl in enumerate(cols):
        fg = sobre(cl["hex"], [col["texto"], col["fondo"], "#ffffff", "#000000"])
        palabras = str(cl.get("nombre", cl["hex"])).split()
        size = E.cabe(max(palabras, key=len), w - 56, 48, 0.6, 20)
        r, g, b = rgb(cl["hex"])
        html += (f'<div class="pj" data-giro="{GIROS[i % len(GIROS)]}" data-layout-allow-overflow style="left:{left + i * (w + gap):.0f}px;top:{top:.0f}px;width:{w:.0f}px;height:{h}px">'
                 f'<div class="pj-flip">'
                 f'<div class="pj-cara pj-dorso" style="background:{dorso};border-color:{_rgba(td, 0.9)}">'
                 f'<div class="pj-marco" style="border-color:{_rgba(td, 0.55)}"></div>{_ico(M, 0, td, w * 0.4)}</div>'
                 f'<div class="pj-cara pj-frente" style="background:{cl["hex"]};color:{fg};border-color:{_rgba(tinta, 0.9)}">'
                 f'<div class="pj-role">{i + 1:02d} · {E.e(cl.get("rol", ""))}</div>'
                 + (f'<div class="pj-ico">{_ico(M, i, fg, w * 0.48)}</div>' if con_ico else "")
                 + f'<div class="pj-name" style="font-size:{size}px">{"<br>".join(E.e(p) for p in palabras)}</div>'
                 f'<div class="pj-code txt">HEX {cl["hex"].upper()}<br>RGB {r}, {g}, {b}</div></div></div></div>')
    cae = round(c["t0"] + 0.2, 3)
    gira = round(cae + 0.8, 3)
    k = {"cae": cae, "gira": gira, "sale": round(c["t1"] - 0.9, 3)}
    cues = E.cues_tr(c) + [(round(cae + 0.45 + i * 0.1, 3), "thump", -16) for i in range(n)]
    cues += [(round(gira + i * 0.13, 3), "whip" if i % 2 else "pop", -15) for i in range(n)]
    return html + E.CERRAR, {"k": k}, cues, {}


# ====================================================================== PATRÓN
def patron(M, sc, c):
    """Mosaico de íconos: se arma ficha por ficha y sus renglones se deslizan en sentidos opuestos."""
    if not M.get("iconos"):
        fallo("la escena `patron` necesita `iconos` en marca.json (una lista de SVG, uno por ícono).")
    pal = [M["color"](x) for x in sc.get("colores", ["primario", "secundario", "fondo", "texto"])]
    lado, filas, cols = 216, 5, 13
    html = E.abrir(c, bg=pal[0])
    for r in range(filas):
        x0 = -lado * 2 if r % 2 == 0 else -lado * 2.5
        html += (f'<div class="pt-fila" data-dir="{1 if r % 2 == 0 else -1}" data-layout-allow-overflow '
                 f'style="top:{r * lado}px;left:{x0:.0f}px;width:{cols * lado}px;height:{lado}px">')
        for q in range(cols):
            bg = pal[(q + r) % len(pal)]
            fg = pal[(q + r + 2) % len(pal)]
            if contraste(fg, bg) < 1.8:
                fg = max((x for x in pal if x != bg), key=lambda x: contraste(x, bg))
            html += (f'<div class="pt" data-o="{q + r}" data-layout-allow-occlusion data-layout-allow-overflow '
                     f'style="left:{q * lado}px;width:{lado + 1}px;height:{lado + 1}px;background:{bg}">{_ico(M, q + r * 2, fg, 116)}</div>')
        html += "</div>"
    t = round(c["t0"] + (0.1 if c["tr"] else 0.0), 3)
    cues = E.cues_tr(c) + [(round(t + 0.25, 3), "swish", -14), (round(t + 1.45, 3), "pop", -15), (round(t + 1.7, 3), "pop", -16), (round(t + 1.95, 3), "pop", -17)]
    return html + E.CERRAR, {"k": {"entra": t}}, cues, {}


# ====================================================================== MOCKUPS
def carta(M, sc, c):
    """Un mockup como carta premium que se desbloquea: entra boca abajo, tiembla, se rompe el sello,
    gira con destello y después llena la pantalla con un zoom leve."""
    col = M["col"]
    bg = M["color"](sc.get("fondo", "fondo"))
    tinta = _tinta(M, bg)
    dorso = M["color"](sc.get("dorso", "primario"))
    td = _tinta(M, dorso)
    ar = M["proporcion"](sc["src"]) or 9 / 16          # alto / ancho
    # la carta se dibuja al tamaño con que llena la pantalla (nítida ahí) y se muestra reducida mientras es carta
    w = max(W, H / ar) * 1.05
    h = w * ar
    s0 = min(1300, 760 / ar) / w
    n = c.get("ord", 0)
    html = E.abrir(c, bg=bg) + E.puntos(M, bg, tinta)
    html += (f'<div class="pr-rayos" data-layout-ignore data-layout-allow-overflow style="--r1:{_rgba(col["primario"], 0.22)};--r2:{_rgba(col["secundario"], 0.1)}"></div>'
             f'<div class="pr-halo" data-layout-ignore style="--h:{_rgba(col["primario"], 0.6)}"></div>')
    pal = [x["hex"] for x in M["paleta"] if x["hex"].lower() != bg.lower()] or [tinta]
    for i in range(14):
        ang = math.radians(i * 360 / 14 + 11 * n)
        rad = 520 + (i * 67) % 260
        s = 14 + (i * 5) % 20
        html += (f'<i class="pr-ch" data-layout-ignore data-dx="{math.cos(ang) * rad:.0f}" data-dy="{math.sin(ang) * rad * 0.62:.0f}" '
                 f'style="width:{s}px;height:{s}px;margin:-{s // 2}px 0 0 -{s // 2}px;background:{pal[i % len(pal)]};border-radius:{"50%" if i % 2 else "5px"}"></i>')
    pat = "".join(_ico(M, j, td, 96, "opacity:0.16") for j in range(28))
    sello = (f'<div class="pr-sello" style="background:{dorso};border-color:{td}">{_ico(M, 0, td, 160)}</div>' if M.get("iconos") else "")
    html += (f'<div class="pr-pos" data-layout-allow-overflow style="left:{(W - w) / 2:.0f}px;top:{(H - h) / 2:.0f}px;width:{w:.0f}px;height:{h:.0f}px"><div class="pr-flip">'
             f'<div class="pr-cara pr-dorso" style="background:{dorso}"><div class="pr-pat">{pat}</div>'
             f'<div class="pr-marco" style="border-color:{_rgba(td, 0.7)}"></div>{sello}</div>'
             f'<div class="pr-cara pr-frente" style="border-color:{col["texto"]}"><img src="{M["img"](sc["src"], 1600)}" alt=""/><i class="pr-brillo"></i></div>'
             f'</div></div><div class="pr-flash" data-layout-ignore></div>')
    entra = round(c["t0"] + (0.12 if c["tr"] else 0.0), 3)
    gira = round(entra + 0.48, 3)
    llena = round(gira + 0.35, 3)
    k = {"entra": entra, "gira": gira, "llena": llena}
    if not c.get("ult", True):
        k["sale"] = round(c["t1"] - 0.2, 3)
    cues = E.cues_tr(c) + [(entra, "swish", -14), (round(gira - 0.14, 3), "switch", -12), (round(gira + 0.1, 3), "thump", -10),
                           (round(gira + 0.26, 3), "pop", -14), (llena, "whoosh_suave", -13)]
    return html + E.CERRAR, {"k": k, "lado": 1 if n % 2 == 0 else -1, "s0": round(s0, 4)}, cues, {}


# ====================================================================== FRASE
def frase(M, sc, c):
    """La frase salta palabra por palabra, con confeti de la paleta."""
    bg = M["color"](sc.get("fondo", "primario"))
    tinta = _tinta(M, bg, sc)
    ac = _acento(M, bg, tinta)
    txt = sc.get("texto", M["nombre"])
    palabras, on = [], False
    for trozo in txt.split("*"):
        palabras += [(w, on) for w in trozo.split()]
        on = not on
    size = E.cabe(txt, 1640, 150, 0.5, 54)
    top = 540 - size * 0.62 - (34 if sc.get("sub") else 0)
    html = E.abrir(c, bg=bg) + E.puntos(M, bg, tinta)
    pal = [x["hex"] for x in M["paleta"] if x["hex"].lower() != bg.lower()] or [tinta]
    for i in range(18):
        ang = math.radians(i * 137.5 + 20)
        rad = 430 + (i * 53) % 330
        dx, dy = math.cos(ang) * rad * 1.25, math.sin(ang) * rad * 0.62
        if abs(dy) < 210:                               # nada de confeti encima del texto
            dy = math.copysign(210 + (i * 29) % 130, dy if dy else 1)
        s = 22 + (i * 7) % 26
        html += (f'<i class="cf" data-layout-ignore data-dx="{dx:.0f}" data-dy="{dy:.0f}" data-rot="{(i * 47) % 360 - 180}" '
                 f'style="width:{s}px;height:{s}px;margin:-{s // 2}px 0 0 -{s // 2}px;background:{pal[i % len(pal)]};border-radius:{"50%" if i % 3 else "7px"}"></i>')
    html += (f'<div class="fr-main fj" style="top:{top:.0f}px;font-size:{size}px;line-height:{size * 1.14:.0f}px;color:{tinta}">'
             + "".join(f'<span class="w"{f" style=color:{ac}" if kk else ""}>{E.e(w)}</span>' for w, kk in palabras) + "</div>")
    if sc.get("sub"):
        html += f'<div class="fr-sub txt" style="top:{top + size * 1.14 + 44:.0f}px;color:{tinta}">{E.e(sc["sub"])}</div>'
    t = round(c["t0"] + (0.25 if c["tr"] else 0.0), 3)
    cues = E.cues_tr(c) + [(round(t + 0.1 + i * 0.13, 3), "pop", -14) for i in range(min(len(palabras), 6))]
    return html + E.CERRAR, {"k": {"entra": t}}, cues, {}


# ====================================================================== CIERRE
def cierre(M, sc, c):
    """El logo se arma pieza por pieza, a saltos."""
    bg = M["color"](sc.get("fondo", "fondo"))
    tinta = _tinta(M, bg, sc)
    todo = M["iso"] + M["let"] + M["ext"]
    bb = svg.union_bbox(todo)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    S = min(0.66 * W / w, 0.46 * H / h)
    cy = 540 - (40 if sc.get("texto") else 0)
    tx, ty = W / 2 - (bb[0] + w / 2) * S, cy - (bb[1] + h / 2) * S
    original = sc.get("color") == "original"
    piezas = "".join(f'<g class="cj" data-i="{i}"><path fill="{p["fill"] if original else tinta}" fill-rule="evenodd" d="{p["d"]}"/></g>'
                     for i, p in enumerate(todo))
    html = E.abrir(c, bg=bg) + E.puntos(M, bg, tinta)
    html += (f'<svg class="ci-svg" viewBox="0 0 {W} {H}"><g class="ci-lock"><g transform="translate({tx:.2f} {ty:.2f}) scale({S:.4f})">{piezas}</g></g></svg>')
    if sc.get("texto"):
        html += f'<div class="ci-txt txt" style="top:{cy + h * S / 2 + 52:.0f}px;color:{tinta}">{E.e(sc["texto"])}</div>'
    html += '<div class="ci-fade"></div>' if sc.get("fundido", True) else ""
    golpe = round(c["t0"] + (0.3 if c["tr"] else 0.1), 3)
    cada = round(min(0.06, 1.3 / max(1, len(todo))), 4)
    k = {"entra": c["t0"], "golpe": golpe, "cada": cada}
    if sc.get("fundido", True):
        k["fade"] = round(c["t1"] - 0.7, 3)
    cues = E.cues_tr(c) + [(golpe, "thump", -9)] + [(round(golpe + 0.12 + i * 0.16, 3), "pop", -13) for i in range(6)]
    return html + E.CERRAR, {"k": k}, cues, {"golpe_final": golpe}


TIPOS = {"paleta": paleta, "patron": patron, "toma_imagen": carta, "frase": frase, "cierre": cierre}
