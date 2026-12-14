"""Instalación y diagnóstico. Funciona en Windows, macOS y Linux (también en
contenedores y máquinas en la nube), con o sin permisos de administrador.

Qué hace falta:
  - Python 3.9+ (ya está, si esto se está ejecutando)
  - Node.js 22+ con npm/npx
  - FFmpeg y FFprobe
  - HyperFrames (se baja con npx, versión fijada) y su Chrome sin cabeza
Todo lo que se instala sin administrador queda en ~/.brand-motion (o en
BRAND_MOTION_HOME) y solo lo usa este plugin: no cambia el PATH del sistema.
"""
import hashlib
import os
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import urllib.request
import zipfile
from pathlib import Path

from .util import GSAP_VERSION, HF_VERSION, HOME, cual, dec, entorno

NODE_MIN = 22
LIBS_CHROME = ("libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxkbcommon0 libxcomposite1 libxdamage1 "
               "libxfixes3 libxrandr2 libgbm1 libasound2 libpango-1.0-0 libcairo2 fonts-liberation fonts-noto-color-emoji")
FORZAR = set(filter(None, os.environ.get("BM_FORZAR", "").split(",")))    # solo para pruebas: trata algo como ausente


def _sale(cmd, t=120):
    exe = cual(cmd[0])
    if not exe:
        return None
    try:
        r = subprocess.run([exe, *cmd[1:]], capture_output=True, text=True, env=entorno(), timeout=t, encoding="utf-8", errors="replace")
        return (r.stdout or "") + (r.stderr or "") if r.returncode == 0 else None
    except Exception:
        return None


def version_node():
    if "node" in FORZAR:
        return None
    out = _sale(["node", "--version"])
    m = re.search(r"v(\d+)\.", out or "")
    return int(m.group(1)) if m else None


def hay_ffmpeg():
    if "ffmpeg" in FORZAR:
        return False
    return bool(_sale(["ffmpeg", "-version"])) and bool(_sale(["ffprobe", "-version"]))


def ruta_chrome():
    if "chrome" in FORZAR:
        return None
    out = _sale(["npx", "--yes", f"hyperframes@{HF_VERSION}", "browser", "path"], t=300)
    if not out:
        return None
    for ln in out.splitlines():
        ln = ln.strip()
        if ln and Path(ln).exists():
            return ln
    return None


def doctor(verbose=True):
    """Devuelve True si se puede construir y renderizar."""
    ok = True
    filas = []

    def fila(bien, nombre, detalle, arreglo=""):
        nonlocal ok
        ok = ok and bien
        filas.append((bien, nombre, detalle, arreglo))

    fila(sys.version_info >= (3, 9), "Python", platform.python_version(), "instala Python 3.9 o más reciente")
    nv = version_node()
    fila(bool(nv and nv >= NODE_MIN), "Node.js", f"v{nv}" if nv else "no está", f"hace falta Node {NODE_MIN}+ : bm.py instalar --si")
    fila(bool(cual("npx")), "npx", cual("npx") or "no está", "viene con Node: bm.py instalar --si")
    fila(hay_ffmpeg(), "FFmpeg / FFprobe", cual("ffmpeg") or "no está", "bm.py instalar --si")
    if nv and nv >= NODE_MIN and cual("npx"):
        ch = ruta_chrome()
        fila(bool(ch), f"HyperFrames {HF_VERSION} + Chrome", ch or "no está descargado", "bm.py instalar --si")
    else:
        fila(False, f"HyperFrames {HF_VERSION} + Chrome", "necesita Node primero", "bm.py instalar --si")
    libre = shutil.disk_usage(Path.home()).free / 1e9
    fila(libre > 3, "Disco libre", f"{libre:.0f} GB", "libera al menos 3 GB (el render usa archivos temporales)")
    gs = HOME / f"gsap-{GSAP_VERSION}.min.js"
    filas.append((True, "GSAP local (opcional)", str(gs) if gs.exists() else "no: se cargará desde jsDelivr al renderizar", ""))
    if verbose:
        dec(f"brand-motion · diagnóstico ({platform.system()} {platform.machine()})")
        for bien, nombre, detalle, arreglo in filas:
            dec(f"  {'OK ' if bien else 'FALTA'}  {nombre:<28} {detalle}" + (f"\n         -> {arreglo}" if not bien and arreglo else ""))
        dec("Listo para construir y renderizar." if ok else "Falta instalar cosas: corre `python bm.py instalar --si`.")
    return ok


# ------------------------------------------------------------------ instaladores
def _correr(cmd, t=1800):
    dec("$ " + " ".join(cmd))
    exe = shutil.which(cmd[0], path=entorno()["PATH"]) or cmd[0]
    try:
        return subprocess.run([exe, *cmd[1:]], env=entorno(), timeout=t).returncode == 0
    except Exception as ex:
        dec(f"  no se pudo ejecutar: {ex}")
        return False


def _es_admin():
    if os.name == "nt":
        return False
    try:
        return os.geteuid() == 0
    except AttributeError:
        return False


def _sudo():
    """Prefijo para instalar paquetes del sistema en Linux, o None si no se puede sin contraseña."""
    if _es_admin():
        return []
    if shutil.which("sudo") and subprocess.run(["sudo", "-n", "true"], capture_output=True).returncode == 0:
        return ["sudo"]
    return None


def _bajar(url, dst):
    dec(f"  descargando {url}")
    req = urllib.request.Request(url, headers={"User-Agent": "brand-motion-setup"})
    with urllib.request.urlopen(req, timeout=120) as r, open(dst, "wb") as f:
        shutil.copyfileobj(r, f)


def node_local():
    """Baja el binario oficial de Node (nodejs.org), verifica su SHA-256 y lo deja en ~/.brand-motion/node."""
    sistema, maq = platform.system(), platform.machine().lower()
    arq = "arm64" if maq in ("arm64", "aarch64") else "x64"
    so = {"Windows": "win", "Darwin": "darwin", "Linux": "linux"}.get(sistema)
    if not so:
        return False
    ext = "zip" if so == "win" else ("tar.gz" if so == "darwin" else "tar.xz")
    base = f"https://nodejs.org/dist/latest-v{NODE_MIN}.x/"
    try:
        sums = urllib.request.urlopen(urllib.request.Request(base + "SHASUMS256.txt", headers={"User-Agent": "brand-motion-setup"}), timeout=60).read().decode()
    except Exception as ex:
        dec(f"  no se pudo consultar nodejs.org: {ex}")
        return False
    m = re.search(rf"^([0-9a-f]{{64}})\s+(node-v[\d.]+-{so}-{arq}\.{re.escape(ext)})$", sums, re.M)
    if not m:
        dec("  no hay binario de Node para esta plataforma.")
        return False
    sha, nombre = m.groups()
    HOME.mkdir(parents=True, exist_ok=True)
    arch = HOME / nombre
    _bajar(base + nombre, arch)
    if hashlib.sha256(arch.read_bytes()).hexdigest() != sha:
        dec("  la suma SHA-256 no coincide: descarga descartada.")
        arch.unlink()
        return False
    dest = HOME / "node"
    if dest.exists():
        shutil.rmtree(dest)
    tmp = HOME / "_node_tmp"
    if tmp.exists():
        shutil.rmtree(tmp)
    if ext == "zip":
        with zipfile.ZipFile(arch) as z:
            z.extractall(tmp)
    else:
        with tarfile.open(arch) as t:
            try:
                t.extractall(tmp, filter="tar")
            except TypeError:                 # Python sin el parámetro `filter`
                t.extractall(tmp)
    inner = next(p for p in tmp.iterdir() if p.is_dir())
    shutil.move(str(inner), str(dest))
    shutil.rmtree(tmp, ignore_errors=True)
    arch.unlink()
    dec(f"  Node instalado en {dest}")
    FORZAR.discard("node")
    return True


def ffmpeg_local():
    """FFmpeg y FFprobe como paquetes de npm (binarios estáticos), en ~/.brand-motion/node_modules."""
    HOME.mkdir(parents=True, exist_ok=True)
    FORZAR.discard("ffmpeg")
    return _correr(["npm", "install", "--prefix", str(HOME), "--no-fund", "--no-audit", "ffmpeg-static", "ffprobe-static"])


def instalar(si=False, sin_sistema=False):
    sistema = platform.system()
    nv = version_node()
    falta_node = not (nv and nv >= NODE_MIN)
    falta_ff = not hay_ffmpeg()
    plan = []
    if falta_node:
        plan.append(f"Node.js {NODE_MIN}+")
    if falta_ff:
        plan.append("FFmpeg y FFprobe")
    plan.append(f"HyperFrames {HF_VERSION} (por npx) y su Chrome sin cabeza, si no están en caché")
    plan.append(f"GSAP {GSAP_VERSION} en caché local (para renderizar sin red)")
    dec("brand-motion · instalación\nSe va a instalar o comprobar:\n  - " + "\n  - ".join(plan))
    dec(f"Lo que no pueda instalarse con el gestor del sistema queda en {HOME} (no toca el PATH del sistema).")
    if not si:
        if sys.stdin and sys.stdin.isatty():
            if input("¿Continuar? [s/N] ").strip().lower() not in ("s", "si", "sí", "y", "yes"):
                dec("Cancelado.")
                return
        else:
            dec("Para instalar sin preguntar, vuelve a correr: python bm.py instalar --si")
            return

    # ---- Node
    if falta_node:
        hecho = False
        if not sin_sistema:
            if sistema == "Windows" and shutil.which("winget"):
                hecho = _correr(["winget", "install", "-e", "--id", "OpenJS.NodeJS.LTS", "--accept-source-agreements", "--accept-package-agreements"])
            elif sistema == "Darwin" and shutil.which("brew"):
                hecho = _correr(["brew", "install", "node"])
        nv = version_node()
        if not (hecho and nv and nv >= NODE_MIN):
            node_local()
        nv = version_node()
        if not (nv and nv >= NODE_MIN):
            dec("No se pudo instalar Node automáticamente. Instálalo a mano desde https://nodejs.org (versión 22 o superior) y vuelve a correr esto.")
            return
    # ---- FFmpeg
    if falta_ff:
        hecho = False
        if not sin_sistema:
            if sistema == "Windows" and shutil.which("winget"):
                hecho = _correr(["winget", "install", "-e", "--id", "Gyan.FFmpeg", "--accept-source-agreements", "--accept-package-agreements"])
            elif sistema == "Darwin" and shutil.which("brew"):
                hecho = _correr(["brew", "install", "ffmpeg"])
            elif sistema == "Linux":
                pre = _sudo()
                if pre is not None and shutil.which("apt-get"):
                    _correr([*pre, "apt-get", "update", "-y"])
                    hecho = _correr([*pre, "apt-get", "install", "-y", "ffmpeg"])
                elif pre is not None and shutil.which("dnf"):
                    hecho = _correr([*pre, "dnf", "install", "-y", "ffmpeg"])
                elif pre is not None and shutil.which("apk"):
                    hecho = _correr([*pre, "apk", "add", "ffmpeg"])
        if not (hecho and hay_ffmpeg()):
            ffmpeg_local()
        if not hay_ffmpeg():
            dec("No se pudo instalar FFmpeg automáticamente. Instálalo a mano (https://ffmpeg.org/download.html) y vuelve a correr esto.")
            return
    # ---- HyperFrames + Chrome
    _correr(["npx", "--yes", f"hyperframes@{HF_VERSION}", "telemetry", "disable"], t=600)
    okc = _correr(["npx", "--yes", f"hyperframes@{HF_VERSION}", "browser", "ensure"], t=1800)
    if sistema == "Linux":
        # el Chrome sin cabeza necesita bibliotecas del sistema que los contenedores mínimos no traen
        exe = ruta_chrome()
        faltan = False
        if exe and shutil.which("ldd"):
            r = subprocess.run(["ldd", exe], capture_output=True, text=True)
            faltan = "not found" in (r.stdout or "")
        if faltan or not okc:
            pre = _sudo()
            if pre is not None and shutil.which("apt-get"):
                _correr([*pre, "apt-get", "update", "-y"])
                _correr([*pre, "apt-get", "install", "-y", "--no-install-recommends", *LIBS_CHROME.split()])
            else:
                dec("Chrome necesita bibliotecas del sistema. Con permisos de administrador corre:\n  apt-get install -y " + LIBS_CHROME)
    # ---- GSAP en caché
    gs = HOME / f"gsap-{GSAP_VERSION}.min.js"
    if not gs.exists():
        try:
            HOME.mkdir(parents=True, exist_ok=True)
            _bajar(f"https://cdn.jsdelivr.net/npm/gsap@{GSAP_VERSION}/dist/gsap.min.js", gs)
        except Exception as ex:
            dec(f"  (GSAP no se pudo guardar en caché: {ex}; se cargará desde jsDelivr al renderizar)")
    dec("")
    doctor()
