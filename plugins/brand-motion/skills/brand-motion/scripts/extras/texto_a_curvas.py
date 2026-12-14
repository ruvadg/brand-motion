"""Convierte el texto vivo de un SVG (el eslogan del logo) a curvas con la fuente real.

Uso:  python texto_a_curvas.py logo/original.svg fuentes/Fuente-Bold.ttf logo/logo-en-curvas.svg
Lee cada <text> con sus <tspan> (x, letter-spacing por clase, tamaño de la clase del texto y
transform translate/scale) y lo sustituye por un <path> por letra. Necesita fontTools.
"""
import re
import sys

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

src, font_path, dst = sys.argv[1:4]
svg = open(src, encoding="utf-8").read()
font = TTFont(font_path)
upm = font["head"].unitsPerEm
cmap = font.getBestCmap()
gs = font.getGlyphSet()
adv = font["hmtx"].metrics

css = {}
for sel, body in re.findall(r"([^{}]+)\{([^}]*)\}", re.search(r"<style>(.*?)</style>", svg, re.S).group(1)):
    props = dict((k.strip(), v.strip()) for k, v in re.findall(r"([\w-]+)\s*:\s*([^;]+)", body))
    for s in sel.split(","):
        css.setdefault(s.strip().lstrip("."), {}).update(props)


def prop(clases, nombre, defecto=None):
    for c in clases.split():
        if nombre in css.get(c, {}):
            return css[c][nombre]
    return defecto


def em(v, size):
    v = (v or "0").strip()
    if v.endswith("em"):
        return float(v[:-2]) * size
    return float(re.sub(r"[a-z]+$", "", v) or 0)


def convertir(m):
    attrs, cuerpo = m.group(1), m.group(2)
    clases = re.search(r'class="([^"]*)"', attrs).group(1)
    size = float(prop(clases, "font-size").replace("px", ""))
    tr = re.search(r'transform="([^"]*)"', attrs)
    tx = ty = 0.0
    sx = sy = 1.0
    if tr:
        t = re.search(r"translate\(([-\d.]+)[ ,]+([-\d.]+)\)", tr.group(1))
        if t:
            tx, ty = float(t.group(1)), float(t.group(2))
        sc = re.search(r"scale\(([-\d.]+)(?:[ ,]+([-\d.]+))?\)", tr.group(1))
        if sc:
            sx = float(sc.group(1))
            sy = float(sc.group(2) or sc.group(1))
    k = size / upm
    out = []
    for cl, x, y, txt in re.findall(r'<tspan class="([^"]*)" x="([-\d.]+)" y="([-\d.]+)">([^<]*)</tspan>', cuerpo):
        esp = em(prop(cl, "letter-spacing", "0"), size)
        cx = float(x)
        for ch in txt:
            g = cmap.get(ord(ch))
            if g is None:
                continue
            if ch != " ":
                pen = SVGPathPen(gs)
                # unidades de fuente -> píxeles del SVG, con el eje Y invertido y la transformación del texto
                gs[g].draw(TransformPen(pen, (k * sx, 0, 0, -k * sy, tx + cx * sx, ty + float(y) * sy)))
                d = pen.getCommands()
                if d:
                    out.append(f'<path class="cls-4" d="{d}"/>')
            cx += adv[g][0] * k + esp
    return "<g>" + "".join(out) + "</g>"


nuevo, n = re.subn(r"<text([^>]*)>(.*?)</text>", convertir, svg, flags=re.S)
open(dst, "w", encoding="utf-8").write(nuevo)
print(f"{n} texto(s) convertidos a curvas -> {dst}")
