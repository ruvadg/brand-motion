#!/usr/bin/env python3
"""brand-motion · un solo comando para todo el proceso.

  python bm.py instalar [--si]            instala lo que falte (Node, FFmpeg, HyperFrames, Chrome)
  python bm.py doctor                     revisa que todo esté listo
  python bm.py prueba [CARPETA]           autoprueba: construye, revisa y renderiza 5 s del ejemplo incluido
  python bm.py nuevo CARPETA --logo L.svg [--nombre "Marca"]
  python bm.py analizar PROYECTO          lee el logo: piezas, isotipo sugerido, firma sugerida, mapa
  python bm.py fuente PROYECTO "Familia" [pesos...]   baja una fuente libre (Fontsource)
  python bm.py construir PROYECTO         marca.json -> index.html + tiempos + cues
  python bm.py revisar PROYECTO           lint + validación + diseño (hyperframes check)
  python bm.py fotogramas PROYECTO [--en 1,5,9 | --cada 2 | --de 10 --a 14]   capturas + hoja de contacto
  python bm.py render PROYECTO [--borrador] [--4k] [--de S --a S] [--salida archivo.mp4]
  python bm.py sfx PROYECTO               genera el kit de efectos de sonido
  python bm.py musica ARCHIVO             analiza una pista: tempo, entrada del ritmo, final
  python bm.py sonido PROYECTO [--musica pista.mp3] [--ancla M:V] [--bucle A:B | --quitar A:B] [--video v.mp4]
  python bm.py entregar PROYECTO          copia ligera para revisión + lista de entregables
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
for s in (sys.stdout, sys.stderr):
    try:
        s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from bmlib import comandos  # noqa: E402


def main():
    ap = argparse.ArgumentParser(prog="bm.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("instalar"); p.add_argument("--si", action="store_true", help="no preguntar: instalar lo que falte")
    p.add_argument("--sin-sistema", action="store_true", help="no usar gestores del sistema (winget/brew/apt); solo instalación local")
    sub.add_parser("doctor")
    p = sub.add_parser("prueba"); p.add_argument("carpeta", nargs="?")
    p = sub.add_parser("nuevo"); p.add_argument("carpeta"); p.add_argument("--logo", required=True); p.add_argument("--nombre")
    p = sub.add_parser("analizar"); p.add_argument("proyecto"); p.add_argument("--sin-mapa", action="store_true")
    p = sub.add_parser("fuente"); p.add_argument("proyecto"); p.add_argument("familia"); p.add_argument("pesos", nargs="*", type=int)
    p.add_argument("--rol", default="titulos")
    p = sub.add_parser("construir"); p.add_argument("proyecto")
    p = sub.add_parser("revisar"); p.add_argument("proyecto")
    p = sub.add_parser("fotogramas"); p.add_argument("proyecto"); p.add_argument("--en"); p.add_argument("--cada", type=float)
    p.add_argument("--de", type=float); p.add_argument("--a", type=float); p.add_argument("--nombre", default="hoja")
    p = sub.add_parser("render"); p.add_argument("proyecto"); p.add_argument("--borrador", action="store_true")
    p.add_argument("--de", type=float); p.add_argument("--a", type=float); p.add_argument("--salida")
    p.add_argument("--4k", dest="uhd", action="store_true")
    p = sub.add_parser("sfx"); p.add_argument("proyecto")
    p = sub.add_parser("musica"); p.add_argument("archivo")
    p = sub.add_parser("sonido"); p.add_argument("proyecto"); p.add_argument("--musica"); p.add_argument("--ancla")
    p.add_argument("--bucle"); p.add_argument("--quitar"); p.add_argument("--video"); p.add_argument("--salida"); p.add_argument("--nivel-musica", type=float, default=0.62)
    p = sub.add_parser("entregar"); p.add_argument("proyecto")
    a = ap.parse_args()
    getattr(comandos, a.cmd)(a)


if __name__ == "__main__":
    main()
