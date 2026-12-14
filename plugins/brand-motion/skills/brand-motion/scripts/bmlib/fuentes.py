"""Descarga de fuentes libres desde Fontsource (catálogo abierto de Google Fonts y otras)
y registro en marca.json. Las fuentes de pago o propias no se bajan: se copian a
mano en fuentes/ y se anotan en marca.json."""
import json
import re
import urllib.request

from .util import dec, escribir_json, fallo, leer_json


def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "brand-motion-setup"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def bajar(proy, familia, pesos, rol="titulos"):
    fid = re.sub(r"[^a-z0-9]+", "-", familia.lower()).strip("-")
    try:
        meta = json.loads(_get(f"https://api.fontsource.org/v1/fonts/{fid}"))
    except Exception:
        fallo(f"«{familia}» no está en Fontsource. Si es una fuente de pago o propia, copia sus archivos (otf/ttf/woff2) a "
              f"{proy / 'fuentes'} y anótalos en marca.json -> fuentes.{rol}.archivos")
    disp = [int(w) for w in meta.get("weights", [])]
    subset = "latin" if "latin" in meta.get("subsets", []) else meta.get("defSubset", "latin")
    arch = {}
    (proy / "fuentes").mkdir(exist_ok=True)
    for w in pesos:
        if w not in disp:
            cerca = min(disp, key=lambda x: abs(x - w))
            dec(f"  {familia} no tiene peso {w}; se usa {cerca}")
            w = cerca
        if str(w) in arch:
            continue
        try:
            url = meta["variants"][str(w)]["normal"][subset]["url"]["woff2"]
        except KeyError:
            continue
        dst = proy / "fuentes" / f"{fid}-{w}.woff2"
        dst.write_bytes(_get(url))
        arch[str(w)] = f"fuentes/{dst.name}"
        dec(f"  {dst.name}")
    if not arch:
        fallo("no se pudo bajar ningún peso.")
    cfg = leer_json(proy / "marca.json")
    cfg.setdefault("fuentes", {})[rol] = {"familia": meta.get("family", familia), "archivos": arch}
    escribir_json(proy / "marca.json", cfg)
    lic = meta.get("license")
    lic = lic.get("type") if isinstance(lic, dict) else lic
    dec(f"Fuente «{meta.get('family', familia)}» (licencia: {lic or 'ver fontsource.org'}) lista en fuentes.{rol}; pesos disponibles: {disp}")
