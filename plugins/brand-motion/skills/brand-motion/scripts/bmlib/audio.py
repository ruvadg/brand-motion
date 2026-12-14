"""Sonido: análisis de la música, mezcla de efectos y masterizado.

Los efectos salen de datos/cues.json (los escribe `construir` con los mismos
tiempos que la imagen). La música es opcional: si se da, se alinea para que el
ritmo entre en el revelado del logo y el último golpe caiga en el cierre.
"""
import array
import math
import subprocess
from pathlib import Path

from . import sfx
from .util import cual, dec, entorno, escribir_json, fallo, ffmpeg, leer_json

FPS = 200          # cuadros de análisis por segundo
ATAQUE = 0.045     # el salto de energía se mide un poco después de que empieza el golpe


def _mono(path, sr=12000):
    exe = cual("ffmpeg")
    if not exe:
        fallo("falta ffmpeg. Corre: bm.py instalar")
    r = subprocess.run([exe, "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                       capture_output=True, env=entorno())
    if r.returncode != 0 or not r.stdout:
        fallo(f"no se pudo leer el audio {path}")
    a = array.array("h")
    a.frombytes(r.stdout[:len(r.stdout) // 2 * 2])
    return a, sr


def _envolvente(a, sr):
    hop = sr // FPS                      # 12000 / 200 = 60 muestras exactas
    env = []
    for i in range(0, len(a) - hop, hop):
        s = 0
        for v in a[i:i + hop]:
            s += v * v
        env.append(math.sqrt(s / hop) / 32768)
    return env


def analizar(path, silencioso=False):
    """Tempo, entrada y último golpe del ritmo. Devuelve un dict y lo guarda junto al archivo."""
    path = Path(path)
    if not path.exists():
        fallo(f"no existe {path}")
    a, sr = _mono(path)
    env = _envolvente(a, sr)
    n = len(env)
    dur = n / FPS
    logs = [math.log10(v + 1e-5) for v in env]
    onset = [0.0] + [max(0.0, logs[i] - logs[i - 1]) for i in range(1, n)]
    lin = [0.0] + [max(0.0, env[i] - env[i - 1]) for i in range(1, n)]   # saltos de energía: los golpes
    media = sum(onset) / n
    on = [v - media for v in onset]
    var = sum(v * v for v in on) / n or 1.0

    def ac(lag):
        lag = int(round(lag))
        if lag <= 0 or lag >= n:
            return 0.0
        s = 0.0
        for i in range(0, n - lag):
            s += on[i] * on[i + lag]
        return s / (n - lag) / var

    # pulso entre 70 y 180 por minuto
    lmin, lmax = int(FPS * 60 / 180), int(FPS * 60 / 70)
    vals = {lag: ac(lag) for lag in range(lmin, lmax + 1)}
    l0 = max(vals, key=vals.get)
    fuerza = vals[l0]
    lag = float(l0)
    for mult in (2, 4, 8, 16, 32):        # afina mirando múltiplos del pulso
        centro = lag * mult
        if centro + mult + 2 >= n / 2:
            break
        cand = range(int(centro - mult - 1), int(centro + mult + 2))
        lag = max(cand, key=ac) / mult
    bpm = 60.0 * FPS / lag
    while bpm < 80:
        bpm *= 2
    while bpm > 170:
        bpm /= 2
    if abs(bpm - round(bpm)) < 0.12:      # la música generada suele ir a tempo entero
        bpm = float(round(bpm))
    pulso = 60.0 / bpm
    compas = 4 * pulso

    def media_db(t0, t1):
        i0, i1 = max(0, int(t0 * FPS)), min(n, int(t1 * FPS))
        if i1 <= i0:
            return -100.0
        return 20 * math.log10(sum(env[i0:i1]) / (i1 - i0) + 1e-6)

    # tramo fuerte: dónde sube más la energía
    sube, sube_db = None, 0.0
    t = 2.0
    while t < dur - 2.0:
        d = media_db(t, t + 3.0) - media_db(t - 3.0, t)
        if d > sube_db:
            sube, sube_db = t, d
        t += 0.1
    res = {"archivo": str(path), "duracion": round(dur, 2), "bpm": round(bpm, 2), "confianza_tempo": round(fuerza, 3),
           "compas_s": round(compas, 4), "nivel_db": round(media_db(0, dur), 1)}

    def pico(tc, vent=0.035):
        i0, i1 = max(0, int((tc - vent) * FPS)), min(n, int((tc + vent) * FPS) + 1)
        return max(lin[i0:i1]) if i1 > i0 else 0.0

    if sube is not None and sube_db >= 4.0 and fuerza >= 0.05:
        # fase de la rejilla de pulsos dentro del tramo fuerte
        pasos = max(1, int(pulso * FPS))
        mejor, fase = -1.0, 0.0
        for k in range(pasos):
            f = k / FPS
            sc, tt = 0.0, sube + f
            while tt < min(dur - 1.0, sube + 24):
                sc += lin[int(tt * FPS)]
                tt += pulso
            if sc > mejor:
                mejor, fase = sc, f
        base = sube + fase
        rej = []
        tt = base - math.floor(base / pulso) * pulso
        while tt < dur:
            rej.append(tt)
            tt += pulso
        fuertes = sorted(pico(x) for x in rej if sube + 1 < x < min(dur - 2, sube + 24))
        ref = fuertes[len(fuertes) // 2] if fuertes else 0.0
        entra = next((x for x in rej if x > sube - 3.0 and pico(x) >= 0.6 * ref
                      and media_db(x, x + 1.5) - media_db(x - 1.5, x) > 2.0), None)
        if entra is not None:
            res["entra_ritmo"] = round(entra - ATAQUE, 2)
            res["salto_db"] = round(sube_db, 1)
        ultimo = next((x for x in reversed(rej) if pico(x) >= 0.6 * ref
                       and media_db(x - 2.0, x) > media_db(0, dur) - 3.0), None)
        if ultimo is not None and entra is not None:
            # los finales caen en primer tiempo: si el siguiente inicio de compás sigue sonando, ese es el golpe final
            barra = entra + math.ceil((ultimo - entra) / compas - 0.02) * compas
            if 0 < barra - ultimo <= pulso * 1.05 and media_db(barra, barra + 0.3) > media_db(sube, sube + 20) - 8.0:
                ultimo = barra
        if ultimo is not None and (entra is None or ultimo > entra + 4 * compas):
            res["termina_ritmo"] = round(ultimo - ATAQUE, 2)
    res["perfil_db_cada_2s"] = [round(media_db(t2, t2 + 2), 0) for t2 in range(0, int(dur), 2)]
    if not silencioso:
        dec(f"{path.name}: {res['duracion']} s · {res['bpm']} BPM (compás de {res['compas_s']} s, confianza {res['confianza_tempo']})")
        dec(f"  el ritmo entra en: {res.get('entra_ritmo', 'no se detecta un salto claro')} s"
            f" · último golpe en: {res.get('termina_ritmo', 'no se detecta')} s")
        dec("  perfil (dB cada 2 s): " + " ".join(str(int(v)) for v in res["perfil_db_cada_2s"]))
        if fuerza < 0.05:
            dec("  AVISO: tempo poco claro (música ambiental o sin pulso marcado): usa --ancla a mano o deja la música sin alinear.")
    return res


def _lufs(path):
    exe = cual("ffmpeg")
    r = subprocess.run([exe, "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True, env=entorno(), encoding="utf-8", errors="replace")
    tail = r.stderr[r.stderr.rfind("Summary:"):]
    try:
        return float(tail.split("I:")[1].split("LUFS")[0])
    except Exception:
        return -70.0


def _master(pistas, out, lufs, tmp):
    """Suma pistas y lleva la mezcla al nivel pedido con ganancia fija + limitador
    (loudnorm de una pasada levanta lo suave y aplana la dinámica)."""
    ins = []
    for p in pistas:
        ins += ["-i", str(p)]
    raw = tmp / "_cruda.wav"
    mix = "".join(f"[{i}:a]" for i in range(len(pistas)))
    ffmpeg([*ins, "-filter_complex", f"{mix}amix=inputs={len(pistas)}:normalize=0[o]", "-map", "[o]", "-ar", "48000", str(raw)])
    gan = lufs - _lufs(raw)
    ffmpeg(["-i", str(raw), "-af", f"volume={gan:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled", "-ar", "48000", str(out)])
    dec(f"  {out.name}: ganancia {gan:+.1f} dB -> {_lufs(out):.1f} LUFS")


def _pista_sfx(proy, dur, tmp, kit=None):
    cues = leer_json(proy / "datos" / "cues.json")
    carpeta = proy / "audio" / "sfx"
    sfx.generar(carpeta)
    nombres = sorted({c["sfx"] for c in cues})
    ins, idx, faltan = [], {}, []
    for n in nombres:
        p = sfx.buscar(carpeta, n)
        if not p:
            faltan.append(n)
            continue
        idx[n] = len(ins) // 2
        ins += ["-i", str(p)]
    if faltan:
        dec("  AVISO: sin archivo para estos efectos (se omiten): " + ", ".join(faltan))
    partes, etiquetas = [], []
    for k, c in enumerate(cues):
        if c["sfx"] not in idx:
            continue
        ms = int(c["t"] * 1000)
        partes.append(f"[{idx[c['sfx']]}:a]aresample=48000,aformat=channel_layouts=stereo,volume={c['db']}dB,adelay={ms}|{ms}[c{k}]")
        etiquetas.append(f"[c{k}]")
    # Una pista de silencio con la duración del video fija el largo: sin ella la pista termina
    # con el último efecto y el video final salía recortado.
    partes.append(f"anullsrc=r=48000:cl=stereo:d={dur}[base]")
    partes.append(f"[base]{''.join(etiquetas)}amix=inputs={len(etiquetas) + 1}:normalize=0:dropout_transition=0,"
                  f"atrim=0:{dur},afade=t=out:st={dur - 0.8:.2f}:d=0.8[s]")
    out = tmp / "_sfx.wav"
    ffmpeg([*ins, "-filter_complex", ";".join(partes), "-map", "[s]", "-ar", "48000", "-ac", "2", str(out)])
    return out, len(etiquetas)


def _plan_musica(a, T, an):
    """Decide qué tramos de la música se usan y cuánto se retrasa.
    Devuelve (segmentos [(ini, fin | None)], retraso en s, notas)."""
    notas = []
    golpe, rev = T.get("golpe_final"), T.get("revelado")
    fin, ent, compas = an.get("termina_ritmo"), an.get("entra_ritmo"), an.get("compas_s")
    claro = an.get("confianza_tempo", 0) >= 0.05
    quitar = None            # (A, B): tramo que se quita
    repetir = None           # (A, B): tramo que suena dos veces
    if a.bucle:
        A, B = (float(x) for x in a.bucle.split(":"))
        repetir = (A, B)
        notas.append(f"se repite a mano el tramo {A} a {B} s de la música")
    elif getattr(a, "quitar", None):
        A, B = (float(x) for x in a.quitar.split(":"))
        quitar = (A, B)
        notas.append(f"se quita a mano el tramo {A} a {B} s de la música")
    elif not a.ancla and golpe and rev and fin and ent and compas and claro:
        nb = round(((golpe - rev) - (fin - ent)) / compas)
        while nb > 0 and fin - (2 + nb) * compas < ent + compas:
            nb -= 1
        while nb < 0 and fin - (2 - nb) * compas < ent + compas:
            nb += 1
        if nb > 0:
            repetir = (round(fin - (2 + nb) * compas, 3), round(fin - 2 * compas, 3))
            notas.append(f"se repiten {nb} compases de la música ({repetir[0]} a {repetir[1]} s) para alargarla")
        elif nb < 0:
            quitar = (round(fin - (2 - nb) * compas, 3), round(fin - 2 * compas, 3))
            notas.append(f"se quitan {-nb} compases de la música ({quitar[0]} a {quitar[1]} s) para acortarla")
    extra = (repetir[1] - repetir[0]) if repetir else (-(quitar[1] - quitar[0]) if quitar else 0.0)
    if a.ancla:
        m, v = (float(x) for x in a.ancla.split(":"))
        # el ancla se da en segundos de la pista original: si cae después del tramo repetido o quitado, se desplaza con él
        despues = (repetir and m >= repetir[1]) or (quitar and m >= quitar[1])
        corr = m + (extra if despues else 0.0) - v
        notas.append(f"ancla manual: el segundo {m} de la música cae en el segundo {v} del video")
    elif golpe and fin and claro:
        corr = fin + extra - golpe          # prioridad: el último golpe cae en el cierre
        notas.append(f"el último golpe de la música cae en {golpe:.2f} s (cierre)")
        if ent and rev:
            cae = ent - corr
            notas.append(f"el ritmo entra en {cae:.2f} s; el logo se revela en {rev:.2f} s (diferencia {cae - rev:+.2f} s)")
            if abs(cae - rev) > 0.25:
                notas.append(f"para cuadrarlo exacto: cambia `dur` de la escena logo en {cae - rev:+.2f} s y quita lo mismo "
                             f"de una escena posterior; luego construir, render y sonido otra vez")
    elif ent and rev and ent >= rev:
        corr = ent - rev
        notas.append(f"el ritmo entra en el revelado del logo ({rev:.2f} s)")
    else:
        corr = 0.0
        notas.append("sin puntos claros en la música: va desde el inicio, con fundidos")
    ini = max(0.0, corr)
    if repetir or quitar:
        emp = (repetir[1] if repetir else quitar[0]) - corr
        notas.append(f"empalme de la música en el segundo {emp:.2f} del video: escúchalo ahí")
    if repetir:
        segs = [(ini, repetir[1]), (repetir[0], None)]
    elif quitar:
        segs = [(ini, quitar[0]), (quitar[1], None)]
    else:
        segs = [(ini, None)]
    return segs, max(0.0, -corr), notas


def mezclar(proy, a):
    tj = proy / "datos" / "tiempos.json"
    if not tj.exists():
        fallo("primero corre `bm.py construir` y `bm.py render`.")
    T = leer_json(tj)
    dur = T["duracion"]
    nombre = leer_json(proy / "meta.json").get("id", proy.name)
    video = Path(a.video) if a.video else proy / "renders" / f"{nombre}_imagen.mp4"
    if not video.exists():
        fallo(f"no existe el video {video}. Corre `bm.py render` (sin --borrador) o pasa --video.")
    tmp = proy / "renders" / "_tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    pista_sfx, n = _pista_sfx(proy, dur, tmp)
    salidas = []
    base = Path(a.salida) if a.salida else proy / "renders" / f"{nombre}_final.mp4"
    if a.musica:
        mus = Path(a.musica)
        if not mus.exists():
            mus = proy / a.musica
        an = analizar(mus, silencioso=True)
        segs, retraso, notas = _plan_musica(a, T, an)
        f = []
        for i, (ini, fin) in enumerate(segs):
            f.append(f"[0:a]atrim={ini}" + (f":{fin}" if fin is not None else "") + f",asetpts=PTS-STARTPTS[m{i}]")
        cadena = "[m0]"
        for i in range(1, len(segs)):
            f.append(f"{cadena}[m{i}]acrossfade=d=0.03:c1=tri:c2=tri[x{i}]")
            cadena = f"[x{i}]"
        ms = int(retraso * 1000)
        f.append(f"{cadena}adelay={ms}|{ms},afade=t=in:st={retraso:.2f}:d=0.9,apad=whole_dur={dur},atrim=0:{dur},"
                 f"afade=t=out:st={dur - 1.6:.2f}:d=1.6,volume={a.nivel_musica}[m]")
        pista_mus = tmp / "_musica.wav"
        ffmpeg(["-i", str(mus), "-filter_complex", ";".join(f), "-map", "[m]", "-ar", "48000", "-ac", "2", str(pista_mus)])
        dec(f"Música: {mus.name} · {an['bpm']} BPM")
        for nt in notas:
            dec("  " + nt)
        mix = tmp / "_mezcla.wav"
        _master([pista_mus, pista_sfx], mix, -14, tmp)
        salidas.append((mix, base))
        solo = tmp / "_solo_sfx.wav"
        _master([pista_sfx], solo, -20, tmp)
        salidas.append((solo, base.with_name(base.stem + "_sin_musica.mp4")))
    else:
        solo = tmp / "_solo_sfx.wav"
        _master([pista_sfx], solo, -18, tmp)
        salidas.append((solo, base))
        dec("Sin música: el video lleva solo efectos. Añade una pista con --musica cuando la tengas.")
    for audio, out in salidas:
        ffmpeg(["-i", str(video), "-i", str(audio), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                "-t", f"{dur}", "-movflags", "+faststart", str(out)])
        dec(f"Listo: {out}")
    dec(f"{n} efectos colocados. Nadie escuchó esta mezcla todavía: los niveles y los tiempos están medidos, el gusto se revisa a oído.")


def entregar(proy):
    nombre = leer_json(proy / "meta.json").get("id", proy.name)
    r = proy / "renders"
    final = r / f"{nombre}_final.mp4"
    if not final.exists():
        final = r / f"{nombre}_imagen.mp4"
    if not final.exists():
        fallo("todavía no hay render. Corre `bm.py render` y `bm.py sonido`.")
    ligero = r / f"{nombre}_revision.mp4"
    ffmpeg(["-i", str(final), "-vf", "scale=1280:-2", "-c:v", "libx264", "-crf", "27", "-preset", "medium",
            "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(ligero)])
    dec("Entregables:")
    for p in sorted(r.glob(f"{nombre}_*.mp4")):
        dec(f"  {p}  ({p.stat().st_size / 1e6:.1f} MB)")
