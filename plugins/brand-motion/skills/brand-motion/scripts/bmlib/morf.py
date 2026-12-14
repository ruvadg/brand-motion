"""Construcción universal de un logo: caja -> vértices -> curvas.

Para cada contorno se calculan tres estados de la misma lista de puntos:
  R  la caja: todas las anclas repartidas sobre el rectángulo que envuelve la forma
  V  los vértices: las anclas en su sitio real, con los manejadores recogidos (tramos rectos)
  F  la forma final: los manejadores abiertos (curvas)
El motor interpola R -> V (p1) y V -> F (p2), así las anclas y los manejadores
se ven viajar. Funciona con cualquier contorno cerrado.
"""
import math

from .svg import area, caja, muestras


def _partir(lazo):
    """Divide cada segmento por la mitad (para contornos con menos de 4 anclas)."""
    out, prev = [], lazo[-1]["p"][-1]
    for s in lazo:
        if s["c"] == "L":
            e = s["p"][0]
            mid = ((prev[0] + e[0]) / 2, (prev[1] + e[1]) / 2)
            out += [{"c": "L", "p": [mid]}, {"c": "L", "p": [e]}]
        else:
            c1, c2, e = s["p"]
            lerp = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            a, b, c = lerp(prev, c1), lerp(c1, c2), lerp(c2, e)
            d, f = lerp(a, b), lerp(b, c)
            g = lerp(d, f)
            out += [{"c": "C", "p": [a, d, g]}, {"c": "C", "p": [f, c, e]}]
        prev = s["p"][-1]
    return out


def _perimetro(bb, horario):
    """Función u (0..1) -> punto del rectángulo, y los parámetros de sus 4 esquinas."""
    x0, y0, x1, y1 = bb
    w, h = max(x1 - x0, 1e-6), max(y1 - y0, 1e-6)
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)] if horario else [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
    lens = [w, h, w, h] if horario else [h, w, h, w]
    total = sum(lens)
    cum = [0.0]
    for ln in lens:
        cum.append(cum[-1] + ln / total)

    def R(u):
        u %= 1.0
        for k in range(4):
            if u <= cum[k + 1] + 1e-12:
                t = (u - cum[k]) / (cum[k + 1] - cum[k])
                a, b = corners[k], corners[(k + 1) % 4]
                return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        return corners[0]

    return R, cum[:4], corners


def _circ(a, b):
    d = abs(a - b) % 1.0
    return min(d, 1 - d)


def estados(lazo):
    """Devuelve (lazo, R) donde R[i] es la posición 'caja' del ancla i (fin del segmento i)."""
    while len(lazo) < 4:
        lazo = _partir(lazo)
    pts = muestras(lazo)
    bb = caja(pts)
    horario = area(pts) > 0            # con y hacia abajo, área positiva = sentido horario en pantalla
    anchors = [s["p"][-1] for s in lazo]
    n = len(anchors)
    # parámetro de cada ancla a lo largo del polígono de anclas
    d = [math.hypot(anchors[i][0] - anchors[i - 1][0], anchors[i][1] - anchors[i - 1][1]) for i in range(n)]
    total = sum(d) or 1.0
    u, acc = [], 0.0
    for i in range(n):
        acc += d[i]
        u.append(acc / total)
    R, cpar, corners = _perimetro(bb, horario)
    # giro que mejor alinea el polígono con la caja
    best, phi = None, 0.0
    for k in range(360):
        f = k / 360
        err = 0.0
        for i in range(n):
            r = R(u[i] + f)
            err += (anchors[i][0] - r[0]) ** 2 + (anchors[i][1] - r[1]) ** 2
        if best is None or err < best:
            best, phi = err, f
    m = [(u[i] + phi) % 1.0 for i in range(n)]
    # Cada esquina de la caja se queda con un ancla, respetando el orden del contorno
    # (emparejamiento monótono): así la caja sale exacta y sin cruces.
    INF = float("inf")
    mejor = (INF, None)
    for giro in range(4):
        cs = [(giro + k) % 4 for k in range(4)]
        # dp[k][j] = coste mínimo de asignar las esquinas 0..k con la k-ésima en el ancla j
        dp = [[INF] * n for _ in range(4)]
        back = [[-1] * n for _ in range(4)]
        for j in range(n):
            dp[0][j] = _circ(m[j], cpar[cs[0]]) ** 2
        for k in range(1, 4):
            bj, bv = -1, INF
            for j in range(n):
                if j > 0 and dp[k - 1][j - 1] < bv:
                    bv, bj = dp[k - 1][j - 1], j - 1
                if bv < INF:
                    dp[k][j] = bv + _circ(m[j], cpar[cs[k]]) ** 2
                    back[k][j] = bj
        j = min(range(n), key=lambda q: dp[3][q])
        if dp[3][j] < mejor[0]:
            idx = [0] * 4
            jj = j
            for k in range(3, -1, -1):
                idx[k] = jj
                jj = back[k][jj]
            mejor = (dp[3][j], list(zip(idx, cs)))
    asign = sorted(mejor[1])                    # [(índice de ancla, esquina)] en orden de contorno
    out = [None] * n
    for q in range(4):
        ia, ca = asign[q]
        ib, cb = asign[(q + 1) % 4]
        A, B = corners[ca], corners[cb]
        out[ia] = A
        # las anclas intermedias se reparten sobre el lado, según su distancia en el contorno
        span = (u[ib] - u[ia]) % 1.0 or 1.0
        i = (ia + 1) % n
        while i != ib:
            t = ((u[i] - u[ia]) % 1.0) / span
            out[i] = (A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t)
            i = (i + 1) % n
    return lazo, out, bb


def pieza_js(pieza):
    """Datos de una pieza para el motor: cada punto = [x, y, dvx, dvy, drx, dry].
    posición = (x, y) + (1 - p2) * dv + (1 - p1) * dr
    También devuelve estadísticas para encuadrar la cámara."""
    subs, mov, curv = [], [], []
    n_anclas = n_manej = 0
    tramos = []                      # por subtrazado: longitudes acumuladas de la caja, en el orden en que se dibuja
    for lz in pieza["lazos"]:
        lz, R, _ = estados(lz)
        n = len(lz)
        acc, cums = 0.0, []
        for i in range(n):
            acc += math.hypot(R[i][0] - R[i - 1][0], R[i][1] - R[i - 1][1])
            cums.append(acc)
        tramos.append(cums)
        dr = [(R[i][0] - lz[i]["p"][-1][0], R[i][1] - lz[i]["p"][-1][1]) for i in range(n)]
        segs = []
        for i, s in enumerate(lz):
            end = s["p"][-1]
            prev_i = (i - 1) % n
            prev = lz[prev_i]["p"][-1]
            pt = lambda p, dv, r: [round(p[0], 3), round(p[1], 3), round(dv[0], 3), round(dv[1], 3), round(r[0], 3), round(r[1], 3)]
            if s["c"] == "L":
                segs.append({"c": "L", "p": [pt(end, (0, 0), dr[i])]})
            else:
                c1, c2, _ = s["p"]
                segs.append({"c": "C", "p": [
                    pt(c1, (prev[0] - c1[0], prev[1] - c1[1]), dr[prev_i]),
                    pt(c2, (end[0] - c2[0], end[1] - c2[1]), dr[i]),
                    pt(end, (0, 0), dr[i]),
                ]})
                n_manej += 2
                h = math.hypot(prev[0] - c1[0], prev[1] - c1[1]) + math.hypot(end[0] - c2[0], end[1] - c2[1])
                curv.append((end[0], end[1], h))
            mov.append((end[0], end[1], math.hypot(*dr[i])))
            n_anclas += 1
        subs.append(segs)
    # fracción del trazo (0..1) en la que el dibujo de la caja llega a cada ancla
    total = sum(c[-1] for c in tramos) or 1.0
    pf, base = [], 0.0
    for cums in tramos:
        for i, c in enumerate(cums):
            pf.append(round((base if i == len(cums) - 1 else base + c) / total, 4))   # la última ancla es donde empieza
        base += cums[-1]
    return {"subs": subs}, {"anclas": n_anclas, "manejadores": n_manej, "mov": mov, "curv": curv, "pf": pf}


def centro_pesado(items, bb):
    """Centro de los puntos ponderado por su peso (movimiento o curvatura); si no hay peso, el centro de la caja."""
    tot = sum(w for _, _, w in items)
    if tot < 1e-6:
        return ((bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2), 0.0
    # se queda con la zona de mayor actividad: el 40 % de puntos con más peso
    top = sorted(items, key=lambda t: -t[2])[:max(1, int(len(items) * 0.4))]
    tw = sum(w for _, _, w in top)
    return (sum(x * w for x, _, w in top) / tw, sum(y * w for _, y, w in top) / tw), tot
