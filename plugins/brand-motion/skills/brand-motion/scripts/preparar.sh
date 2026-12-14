#!/bin/sh
# brand-motion · preparador para macOS y Linux. No necesita Python: lo busca y, si falta, lo instala.
#
# Uso:  sh "RUTA/scripts/preparar.sh" [--solo-python] [--forzar]
#
# 1. Busca un Python 3.9 o superior ya instalado.
# 2. Si no hay, baja un Python portátil (compilación de python-build-standalone, la misma que usa uv),
#    comprueba su suma SHA-256 y lo deja en ~/.brand-motion/python. No pide contraseña ni cambia el sistema.
# 3. Guarda la ruta en ~/.brand-motion/python.txt e imprime  PYTHON=<ruta>.
# 4. Corre "bm.py instalar --si" para el resto (Node, FFmpeg, HyperFrames, Chrome). --solo-python lo evita.
#
# --forzar ignora los Python del sistema e instala el portátil (sirve para probar).
set -eu

PY_VERSION="3.13.18"
PBS_TAG="20261211"

BASE="${BRAND_MOTION_HOME:-$HOME/.brand-motion}"
DEST="$BASE/python"
NOTA="$BASE/python.txt"
AQUI=$(cd "$(dirname "$0")" && pwd)
SOLO=0
FORZAR=0
for a in "$@"; do
  case "$a" in
    --solo-python) SOLO=1 ;;
    --forzar) FORZAR=1 ;;
  esac
done

sirve() {
  # Verdadero si $1 es un Python 3.9 o superior que arranca.
  [ -n "$1" ] || return 1
  [ -x "$1" ] || return 1
  # En macOS, /usr/bin/python3 sin las herramientas de Xcode es un señuelo que abre un diálogo de instalación.
  if [ "$(uname -s)" = "Darwin" ] && [ "$1" = "/usr/bin/python3" ] && ! xcode-select -p >/dev/null 2>&1; then
    return 1
  fi
  v=$("$1" -c 'import sys;print(sys.version_info[0]*100+sys.version_info[1])' 2>/dev/null) || return 1
  case "$v" in ''|*[!0-9]*) return 1 ;; esac
  [ "$v" -ge 309 ]
}

buscar() {
  if [ "$FORZAR" = 0 ]; then
    guardado=""
    if [ -f "$NOTA" ]; then guardado=$(head -n 1 "$NOTA"); fi
    for c in "$guardado" "$(command -v python3 2>/dev/null || true)" "$(command -v python 2>/dev/null || true)" \
             /opt/homebrew/bin/python3 /usr/local/bin/python3; do
      if sirve "$c"; then echo "$c"; return 0; fi
    done
  fi
  if sirve "$DEST/bin/python3"; then echo "$DEST/bin/python3"; return 0; fi
  return 1
}

instalar_python() {
  so=$(uname -s)
  arq=$(uname -m)
  case "$so-$arq" in
    Darwin-arm64)   t="aarch64-apple-darwin";      suma="137a78fae17e63f1e099bb4efb721bcdd71325ad56bb2d548611a641e794f26f" ;;
    Darwin-x86_64)  t="x86_64-apple-darwin";       suma="12948b9d71fc1e7818bb5087dd17a0a04fd8e293eab2d9a6603ad97c557c1430" ;;
    Linux-x86_64)   t="x86_64-unknown-linux-gnu";  suma="edb354775570823a7f1e9beb417e53fa74463e194540178808eb6392bce02277" ;;
    Linux-aarch64|Linux-arm64) t="aarch64-unknown-linux-gnu"; suma="59aac76a6fee75a5f3cfc02176f345cd1b92c2efface53d172c44844cb698d7a" ;;
    *)
      echo "ERROR: no hay Python portátil para $so $arq. Instala Python 3.9 o superior con el gestor de tu sistema y vuelve a correr esto."
      return 1 ;;
  esac
  url="https://github.com/astral-sh/python-build-standalone/releases/download/$PBS_TAG/cpython-$PY_VERSION%2B$PBS_TAG-$t-install_only.tar.gz"
  tmp=$(mktemp -d)
  arch="$tmp/python.tar.gz"

  echo "Bajando Python $PY_VERSION portátil (unos 25 a 70 MB)..."
  if command -v curl >/dev/null 2>&1; then
    curl -fsSL -o "$arch" "$url"
  elif command -v wget >/dev/null 2>&1; then
    wget -q -O "$arch" "$url"
  else
    rm -rf "$tmp"
    echo "ERROR: hace falta curl o wget para descargar Python."
    return 1
  fi

  if command -v sha256sum >/dev/null 2>&1; then
    real=$(sha256sum "$arch" | cut -d' ' -f1)
  elif command -v shasum >/dev/null 2>&1; then
    real=$(shasum -a 256 "$arch" | cut -d' ' -f1)
  else
    rm -rf "$tmp"
    echo "ERROR: no hay sha256sum ni shasum para verificar la descarga: no se instala sin verificar."
    return 1
  fi
  if [ "$real" != "$suma" ]; then
    rm -rf "$tmp"
    echo "ERROR: la suma SHA-256 de la descarga no coincide con la esperada: descarga descartada. Vuelve a intentarlo."
    return 1
  fi

  tar -xzf "$arch" -C "$tmp"
  mkdir -p "$BASE"
  rm -rf "$DEST"
  mv "$tmp/python" "$DEST"
  rm -rf "$tmp"
  echo "Python $PY_VERSION instalado en $DEST (suma verificada)."
}

mkdir -p "$BASE"
if PYTHON=$(buscar); then
  echo "Python ya está en este equipo: $PYTHON"
else
  echo "No hay Python 3.9 o superior en este equipo: se instala uno portátil en $DEST (no pide contraseña ni cambia el sistema)."
  instalar_python || exit 1
  if sirve "$DEST/bin/python3"; then
    PYTHON="$DEST/bin/python3"
  else
    echo "ERROR: Python se descargó pero no arranca en este equipo. Instala Python 3.9 o superior con el gestor de tu sistema."
    exit 1
  fi
fi
printf '%s\n' "$PYTHON" > "$NOTA"
echo "PYTHON=$PYTHON"

if [ "$SOLO" = 1 ]; then exit 0; fi

"$PYTHON" "$AQUI/bm.py" instalar --si
echo ""
echo "Equipo preparado. Usa este Python para los comandos de brand-motion:"
echo "PYTHON=$PYTHON"
