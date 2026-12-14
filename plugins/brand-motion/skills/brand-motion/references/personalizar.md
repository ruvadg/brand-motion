# Personalizar: cuando hace falta algo que `marca.json` no describe

Orden de preferencia: (1) una opción de `marca.json`, (2) `extra.css`, (3) `extra.js`, (4) tocar el motor. Casi todo se resuelve en 1 o 2.

## Cómo está hecho el video

`construir` genera un solo `index.html`: una composición de HyperFrames de 1920x1080.

- Cada escena es un `<div class="clip">` con id `e0`, `e1`, `e2`... en el orden de `marca.json` (las tomas de `aplicaciones` cuentan como escenas). Dentro, `#eN-in` contiene todo lo visible.
- Una sola línea de tiempo GSAP, en pausa, registrada como `window.__timelines["main"]`.
- `DATA.esc[N]` trae los datos de cada escena: `id`, `tipo`, `t0`, `t1`, `tr` (transición) y `k` (tiempos absolutos de sus momentos clave).
- El motor está en `assets/motor/film.js` y `film.css`; el HTML de cada escena, en `scripts/bmlib/escenas.py`.

`datos/tiempos.json` lista las escenas con su id y sus tiempos: úsalo para saber a qué `eN` apuntar.

## `extra.css`

Archivo opcional en la carpeta del proyecto. Se inserta después de los estilos del motor.

```css
/* más aire en los titulares de la escena de ventanas (e4 en este proyecto) */
#e4 .ve-line { letter-spacing: 0.02em; }
/* retícula más visible en la construcción */
#e0 .gridbg { background-size: 64px 64px; }
```

Clases útiles: `.lg-stroke` (trazo del isotipo), `.lg-an` (anclas), `.lg-hd` (manejadores), `.lg-guide`, `.hud`, `.pal`, `.pal-name`, `.ty-aa`, `.ty-name`, `.ve-line`, `.ve-cap`, `.shot-img`, `.card`, `.fr-main`, `.fr-sub`, `.ci-txt`, `.glow`, `.stripes`.

Variables de color: `--fondo`, `--texto`, `--primario`, `--secundario`, `--suave`, `--hud`, `--acento`, `--tenue` (y `--primario-rgb`, etc. para transparencias).

## `extra.js`

Archivo opcional. Define una función que recibe la línea de tiempo ya armada y puede añadirle cosas.

```js
window.BM_EXTRA = function (tl, DATA, util) {
  const logo = DATA.esc[0];                    // la escena del logo
  // un destello sobre el isotipo justo en el revelado
  tl.fromTo("#e0 .glow", { scale: 1 }, { scale: 1.15, duration: 0.6, ease: util.SOFT, yoyo: true, repeat: 1 }, logo.k.rev);
};
```

`util` trae: `$` y `$$` (selectores), `SLOW` y `SOFT` (curvas del motor), `trazar(el, at, dur)` (dibuja un trazo SVG midiendo su largo), `revelar(el, tr, at, dur)` (descubre un elemento con la firma), `barrer(rect, origen, at, dur)` (abre un rectángulo de recorte desde un lado) y `vigia(valores, fn)`.

### Reglas que no se rompen (contrato de HyperFrames)

1. **Todo depende solo del tiempo de la línea de tiempo.** Nada de `setTimeout`, `requestAnimationFrame`, `Date.now()`, `Math.random()` ni peticiones de red. El render salta a cualquier instante y debe verse igual.
2. **Añade a `tl`**; no crees otra línea de tiempo ni la reproduzcas.
3. **Anima los hijos de un `.clip`, nunca el `.clip`** (el motor de render controla su visibilidad).
4. **Lo que dibujas tú a mano va con setters.** Si calculas un atributo (un `d` de SVG, un `clip-path`), guárdalo en un objeto con propiedades que redibujen al cambiar: es lo que hace `util.vigia`. Un `onUpdate` puede no ejecutarse cuando el render salta en el tiempo.
5. **No animes `letter-spacing` ni `font-size`**: el validador lo marca. Usa `scale` o `clip-path`.
6. **Trazos que se dibujan**: mide con `getTotalLength()` (lo hace `util.trazar`). El truco `pathLength="1"` no avanza de forma progresiva en el render.
7. **Videos**: un `<video>` con tiempo va en el nivel raíz y a cuadro completo. Para un video pequeño, compónlo antes a 1920x1080 con FFmpeg.

### Ejemplo: un paso de construcción propio

Si el logo tiene un gesto que la construcción universal no cuenta (una barra que se alarga, una pieza que gira), anímalo sobre un elemento tuyo:

```js
window.BM_EXTRA = function (tl, DATA, util) {
  const k = DATA.esc[0].k;
  const v = { giro: -90 };
  const pieza = util.$("#e0 .lg-bf:nth-of-type(2)");          // relleno de la segunda pieza del isotipo
  const o = util.vigia(v, () => pieza.setAttribute("transform", "rotate(" + v.giro + " 120 80)"));
  tl.fromTo(o, { giro: -90 }, { giro: 0, duration: 1.4, ease: util.SLOW }, k.rell);
};
```

Después de cualquier cambio: `construir`, `revisar`, `fotogramas`.

## Tocar el motor

Solo si un cambio debe valer para todas las marcas. `escenas.py` (HTML y tiempos), `film.js` (animación), `film.css` (estilos). Los tiempos que usa `film.js` y los efectos de sonido salen de los mismos números de `escenas.py`: si mueves un tiempo allí, el sonido lo sigue. Prueba con el ejemplo incluido (`python BM prueba`) antes de usarlo en un cliente.

## Crear una personalidad nueva

Cuando la marca no es ni técnica ni juguetona (lujo, artesanal, editorial, infantil, industrial...), se crea su personalidad. Son tres archivos con el mismo nombre, por ejemplo `elegante`:

| Archivo | Qué contiene |
|---|---|
| `scripts/bmlib/estilos/elegante.py` | Qué escenas cambia y cómo es su HTML. |
| `assets/motor/estilos/elegante.js` | Cómo se anima cada escena. |
| `assets/motor/estilos/elegante.css` | Estilos; todo bajo `.es-elegante` para no tocar a las demás. |

Copia `jugueton` como punto de partida y lee sus tres archivos: son cortos.

**En el `.py`:**

| Nombre | Para qué |
|---|---|
| `PIEL` | Cómo se mueve la construcción del logo: `easeVert`, `easeCurv`, `easePop` (curvas de GSAP para vértices, curvas y anclas), `ancla` (tamaño), `letras: "pop"` (las piezas del nombre saltan en vez de salir por máscara), `relleno: "pop"`, `mesa: "puntos"`, `sinBrillo`. |
| `TIPOS` | Diccionario `{tipo_de_escena: función}` con las escenas que sustituye. Cada función recibe `(M, sc, c)` y devuelve `(html, datos, cues, hitos)`, igual que las de `escenas.py`. |
| `ENTRADA` | Entrada por defecto de cada tipo de escena: `firma`, `corte` o `fundido`. |
| `PALETA_CON_FONDO` | `True` si su paleta trae fondo propio (no usa las franjas que suben y bajan). |
| `APILA` | Tipos de escena que se quedan en pantalla mientras entran las siguientes (las cartas). |
| `DURACION` | Duraciones por defecto que cambia. |

**En el `.js`:** se registra una función que recibe `ESC` (los animadores por tipo de escena) y la API del motor, y sustituye los que quiera:

```js
(window.BM_ESTILOS = window.BM_ESTILOS || []).push(function (ESC, m) {
  ESC.frase = function (e) {
    m.tl.fromTo("#" + e.id + " .fr-main .w", { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 1.4, ease: "power4.out", stagger: 0.2 }, e.k.entra);
  };
});
```

`m` trae `tl`, `$`, `$$`, `vigia`, `trazar`, `revelar`, `barrer`, `piezas`, `fichas`, `SLOW`, `SOFT`, `CX`, `CY` y `DATA`. Valen las mismas reglas del contrato de HyperFrames de arriba.

**Qué debe definir una personalidad para ser distinta de verdad:** (1) cómo entran las cosas, (2) la transición entre escenas, (3) los fondos, (4) el trazo y las anclas de la construcción, (5) cómo se muestran paleta y mockups. Si solo cambia curvas de movimiento, el video se seguirá pareciendo a los demás.

Una transición nueva es una firma nueva: se añade en `construir.py` (`_geo` y `planear`), su HTML en `escenas.py` (como `tablero`) y su animación en `film.js` (`entrada`).

Prueba la personalidad con `python BM prueba` cambiando `estilo` en una copia del ejemplo, y con una marca real antes de darla por buena.
