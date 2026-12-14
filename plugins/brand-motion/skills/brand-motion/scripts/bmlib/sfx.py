"""Kit de efectos de sonido sintetizado (sin archivos de terceros, sin dependencias).

Son efectos de diseño: ruido filtrado, barridos y golpes graves. Sirven para
que el video nunca salga mudo. Para un acabado más fino, sustituye cualquier
archivo de audio/sfx/ por una grabación propia con el mismo nombre (wav o mp3).
"""
import math
import random
import struct
import wave
from pathlib import Path

SR = 48000


def _ruido(n, seed):
    r = random.Random(seed)
    return [r.uniform(-1, 1) for _ in range(n)]


def _campana(i, n, ataque=0.35):
    """Envolvente suave: sube hasta `ataque` y baja."""
    x = i / n
    return math.sin(math.pi * x / (2 * ataque)) ** 2 if x < ataque else math.cos(math.pi * (x - ataque) / (2 * (1 - ataque))) ** 2


def _paso_banda(x, f0, f1, f2=None, q=1.4):
    """Filtro de estado variable con frecuencia central que viaja f0 -> f1 (-> f2)."""
    n = len(x)
    low = band = 0.0
    out = []
    for i, v in enumerate(x):
        t = i / n
        if f2 is None:
            fc = f0 * (f1 / f0) ** t
        elif t < 0.5:
            fc = f0 * (f1 / f0) ** (t * 2)
        else:
            fc = f1 * (f2 / f1) ** ((t - 0.5) * 2)
        f = 2 * math.sin(math.pi * min(fc, SR / 6.5) / SR)
        low += f * band
        high = v - low - band / q
        band += f * high
        out.append(band)
    return out


def _paso_bajo(x, fc):
    a = math.exp(-2 * math.pi * fc / SR)
    y, out = 0.0, []
    for v in x:
        y = (1 - a) * v + a * y
        out.append(y)
    return out


def _norm(x, pico=0.89):
    m = max(1e-9, max(abs(v) for v in x))
    return [v * pico / m for v in x]


def _whoosh(dur, f0, f1, f2, seed, ataque=0.45, q=1.3):
    n = int(SR * dur)
    y = _paso_banda(_ruido(n, seed), f0, f1, f2, q)
    return _norm([v * _campana(i, n, ataque) for i, v in enumerate(y)])


def tick():
    n = int(SR * 0.05)
    nz = _ruido(n, 1)
    return _norm([(nz[i] * math.exp(-i / (SR * 0.0012)) * 0.7 + math.sin(2 * math.pi * 3200 * i / SR) * math.exp(-i / (SR * 0.006))) for i in range(n)])


def pop():
    n = int(SR * 0.12)
    out, ph = [], 0.0
    for i in range(n):
        t = i / n
        ph += 2 * math.pi * (560 * (0.45 ** t)) / SR
        out.append(math.sin(ph) * math.exp(-i / (SR * 0.022)) * min(1, i / 40))
    return _norm(out)


def switch():
    n = int(SR * 0.16)
    nz = _ruido(n, 3)
    out = []
    for i in range(n):
        v = 0.0
        for t0, g in ((0, 1.0), (int(SR * 0.042), 0.7)):
            j = i - t0
            if j >= 0:
                v += g * (nz[i] * math.exp(-j / (SR * 0.0016)) * 0.8 + math.sin(2 * math.pi * 190 * j / SR) * math.exp(-j / (SR * 0.012)))
        out.append(v)
    return _norm(out)


def luz():
    """Tubo que enciende: chasquido, zumbido breve y brillo que se apaga."""
    n = int(SR * 0.55)
    brillo = _paso_banda(_ruido(n, 4), 5200, 4200, None, 3.0)
    out = []
    for i in range(n):
        t = i / SR
        clic = math.sin(2 * math.pi * 2400 * t) * math.exp(-t / 0.004)
        zum = (math.sin(2 * math.pi * 120 * t) + 0.5 * math.sin(2 * math.pi * 240 * t) + 0.3 * math.sin(2 * math.pi * 360 * t)) * math.exp(-t / 0.09) * 0.5
        out.append(clic + zum + brillo[i] * math.exp(-t / 0.16) * 0.8)
    return _norm(out)


def thump():
    n = int(SR * 0.5)
    out, ph = [], 0.0
    for i in range(n):
        t = i / SR
        ph += 2 * math.pi * (46 + 44 * math.exp(-t / 0.05)) / SR
        out.append(math.sin(ph) * math.exp(-t / 0.13) + math.sin(2 * math.pi * 1800 * t) * math.exp(-t / 0.002) * 0.25)
    return _norm(out)


def riser():
    dur = 5.0
    n = int(SR * dur)
    nz = _paso_banda(_ruido(n, 9), 220, 6500, None, 1.1)
    out, ph = [], 0.0
    for i in range(n):
        t = i / n
        ph += 2 * math.pi * (180 * (7 ** t)) / SR
        amp = t ** 2.4
        fin = min(1.0, (n - i) / (SR * 0.012))
        out.append((nz[i] * amp + math.sin(ph) * amp * 0.12) * fin)
    return _norm(out)


def impacto():
    n = int(SR * 1.8)
    nz = _paso_bajo(_ruido(n, 11), 900)
    out, ph = [], 0.0
    for i in range(n):
        t = i / SR
        ph += 2 * math.pi * (38 + 60 * math.exp(-t / 0.07)) / SR
        out.append(math.sin(ph) * math.exp(-t / 0.42) + nz[i] * math.exp(-t / 0.16) * 1.3 + math.sin(2 * math.pi * 2600 * t) * math.exp(-t / 0.003) * 0.2)
    # cola: dos ecos cortos para dar aire
    for d, g in ((int(SR * 0.083), 0.22), (int(SR * 0.151), 0.13)):
        for i in range(n - 1, d, -1):
            out[i] += out[i - d] * g
    return _norm(out)


KIT = {
    "tick": tick, "pop": pop, "switch": switch, "luz": luz, "thump": thump, "riser": riser, "impacto": impacto,
    "swish": lambda: _whoosh(0.28, 700, 4200, None, 21, 0.6, 1.6),
    "whip": lambda: _whoosh(0.2, 1400, 7500, 3000, 22, 0.4, 1.8),
    "whoosh_suave": lambda: _whoosh(0.7, 300, 1300, 450, 23, 0.5, 1.2),
    "whoosh": lambda: _whoosh(0.85, 220, 2600, 500, 24, 0.5, 1.1),
    "barrido": lambda: _whoosh(1.05, 180, 3200, 380, 25, 0.55, 1.0),
    "whoosh_largo": lambda: _whoosh(1.5, 160, 1900, 260, 26, 0.5, 1.0),
}
# nombres equivalentes en kits externos (para --kit o archivos puestos a mano)
ALIAS = {
    "whoosh_suave": ["whoosh_soft"], "whoosh_largo": ["whoosh_long"], "whoosh": ["whoosh_a"], "barrido": ["whoosh_b", "whoosh_a"],
    "swish": ["swish_up"], "whip": ["whoosh_fast"], "luz": ["light_on_a", "light_on"], "impacto": ["drop_impact", "impact"],
}


def _guardar(path, x):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, v)) * 32767)) for v in x))


def generar(carpeta, solo_faltantes=True):
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    hechos = 0
    for nombre, fn in KIT.items():
        if solo_faltantes and buscar(carpeta, nombre):
            continue
        _guardar(carpeta / f"{nombre}.wav", fn())
        hechos += 1
    print(f"Kit de efectos en {carpeta}: {hechos} generados, {len(KIT) - hechos} ya estaban.")


def buscar(carpeta, nombre):
    """Archivo de un efecto: nombre exacto o un alias, en wav/mp3/ogg/m4a."""
    for n in [nombre] + ALIAS.get(nombre, []):
        for ext in (".wav", ".mp3", ".ogg", ".m4a", ".flac"):
            p = Path(carpeta) / (n + ext)
            if p.exists():
                return p
    return None
