"""Utilidades comunes de brand-motion. Solo biblioteca estándar de Python."""
import json
import os
import shutil
import struct
import subprocess
import sys
import zlib
from pathlib import Path

HF_VERSION = "0.9.88"          # versión de HyperFrames probada con este motor
GSAP_VERSION = "3.15.0"
HOME = Path(os.environ.get("BRAND_MOTION_HOME", Path.home() / ".brand-motion"))
SKILL = Path(__file__).resolve().parent.parent.parent      # carpeta de la skill
MOTOR = SKILL / "assets" / "motor"
W, H = 1920, 1080


def dec(msg):
    print(msg, flush=True)


def fallo(msg, code=1):
    print("ERROR: " + msg, file=sys.stderr, flush=True)
    sys.exit(code)


def entorno():
    """Entorno para todo lo que se ejecuta: telemetría apagada y herramientas locales en PATH."""
    env = dict(os.environ)
    env.setdefault("HYPERFRAMES_NO_TELEMETRY", "1")
    env.setdefault("DO_NOT_TRACK", "1")
    env.setdefault("HYPERFRAMES_SKIP_SKILLS", "1")
    extra = [str(p) for p in rutas_locales() if p.exists()]
    # carpetas donde winget deja Node y FFmpeg: una terminal ya abierta todavía no las tiene en PATH
    sistema = []
    if os.name == "nt":
        for base, sub in (("ProgramFiles", "nodejs"), ("LOCALAPPDATA", "Microsoft/WinGet/Links")):
            if os.environ.get(base) and (Path(os.environ[base]) / sub).exists():
                sistema.append(str(Path(os.environ[base]) / sub))
    env["PATH"] = os.pathsep.join(extra + [env.get("PATH", "")] + sistema)
    return env


def rutas_locales():
    """Carpetas donde `instalar` deja binarios cuando no hay permisos de administrador."""
    out = [HOME / "bin"]
    nm = HOME / "node_modules"
    out.append(nm / "ffmpeg-static")
    for sub in ("win32/x64", "win32/ia32", "linux/x64", "linux/arm64", "darwin/x64", "darwin/arm64"):
        out.append(nm / "ffprobe-static" / "bin" / sub)
    node = HOME / "node"
    out += [node, node / "bin"]
    return out


def cual(nombre):
    """Ruta de un ejecutable, mirando también las carpetas locales de brand-motion."""
    return shutil.which(nombre, path=entorno()["PATH"])


def correr(cmd, cwd=None, check=True, captura=False, quiet=False):
    """Ejecuta un comando. En Windows resuelve .cmd/.exe (npx, npm) sin usar shell."""
    exe = cual(cmd[0]) or cmd[0]
    full = [exe] + [str(c) for c in cmd[1:]]
    if not quiet:
        dec("$ " + " ".join(str(c) for c in cmd))
    r = subprocess.run(full, cwd=cwd, env=entorno(), text=True, encoding="utf-8", errors="replace",
                       stdout=subprocess.PIPE if captura else None,
                       stderr=subprocess.STDOUT if captura else None)
    if check and r.returncode != 0:
        if captura and r.stdout:
            print(r.stdout[-4000:])
        fallo(f"el comando terminó con código {r.returncode}: {' '.join(str(c) for c in cmd[:4])} ...")
    return r


def hf(args, cwd, **kw):
    """Llama a la CLI de HyperFrames fijada a la versión probada."""
    return correr(["npx", "--yes", f"hyperframes@{HF_VERSION}", *args], cwd=cwd, **kw)


RUIDO = ("[Render:trace]", "[motion-blur]", "Framey", "@hf-result", "hyperframes.studio", "Encoded frames while capturing")


def hf_filtrado(args, cwd):
    """Como hf(), pero deja fuera el ruido del render (trazas internas y publicidad de la app)."""
    exe = cual("npx") or "npx"
    dec("$ npx hyperframes " + " ".join(str(a) for a in args))
    p = subprocess.Popen([exe, "--yes", f"hyperframes@{HF_VERSION}", *[str(a) for a in args]], cwd=cwd, env=entorno(),
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    cola = []
    for ln in p.stdout:
        if not ln.strip() or any(r in ln for r in RUIDO):
            continue
        cola.append(ln.rstrip())
        print(ln.rstrip(), flush=True)
    if p.wait() != 0:
        fallo(f"hyperframes {args[0]} terminó con código {p.returncode}")


def ffmpeg(args, quiet=True):
    return correr(["ffmpeg", "-v", "error", "-y", *args], quiet=quiet)


def sondear(path):
    """(ancho, alto, duración) de una imagen o video con ffprobe. None si no se puede leer."""
    exe = cual("ffprobe")
    if not exe:
        return None
    r = subprocess.run([exe, "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height:format=duration", "-of", "json", str(path)],
                       capture_output=True, text=True, env=entorno())
    try:
        j = json.loads(r.stdout)
        s = j["streams"][0]
        dur = float(j.get("format", {}).get("duration", 0) or 0)
        return int(s["width"]), int(s["height"]), dur
    except Exception:
        return None


def leer_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def escribir_json(path, data, compacto=False):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    txt = json.dumps(data, ensure_ascii=False, separators=(",", ":")) if compacto else json.dumps(data, ensure_ascii=False, indent=2)
    Path(path).write_text(txt, encoding="utf-8")


# ------------------------------------------------------------------ color
def rgb(hexa):
    h = hexa.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def hexa(c):
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(round(v)))) for v in c)


def luminancia(hx):
    def lin(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(v) for v in rgb(hx))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contraste(a, b):
    la, lb = luminancia(a), luminancia(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def saturacion(hx):
    r, g, b = (v / 255 for v in rgb(hx))
    mx, mn = max(r, g, b), min(r, g, b)
    return 0 if mx == 0 else (mx - mn) / mx


def mezcla(a, b, t):
    ca, cb = rgb(a), rgb(b)
    return hexa([ca[i] + (cb[i] - ca[i]) * t for i in range(3)])


def sobre(fondo, opciones):
    """De varias opciones de color de texto, la que más contrasta con el fondo."""
    return max(opciones, key=lambda c: contraste(fondo, c))


# ------------------------------------------------------------------ PNG mínimo (para el grano)
def png_rgba(path, w, h, pix):
    """Escribe un PNG RGBA. `pix` son bytes de largo w*h*4."""
    raw = b"".join(b"\x00" + pix[y * w * 4:(y + 1) * w * 4] for y in range(h))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    out = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
    out += chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    Path(path).write_bytes(out)


def grano(path, lado=256, semilla=7):
    """Textura de grano fina: quita el bandeo de los degradados oscuros."""
    import random
    rnd = random.Random(semilla)
    buf = bytearray(lado * lado * 4)
    for i in range(lado * lado):
        if rnd.random() < 0.5:
            buf[i * 4:i * 4 + 4] = bytes((255, 255, 255, int(rnd.random() * 20)))
        else:
            buf[i * 4:i * 4 + 4] = bytes((0, 0, 0, int(rnd.random() * 34)))
    png_rgba(path, lado, lado, bytes(buf))
