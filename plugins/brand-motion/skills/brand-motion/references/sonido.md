# Sonido

El sonido se monta después del render de imagen, con FFmpeg. No va dentro de la composición.

```
python BM sonido PROYECTO                                 # solo efectos (-18 LUFS)
python BM sonido PROYECTO --musica audio/pista.mp3        # efectos + música (-14 LUFS) y versión sin música
```

Necesita `renders/<marca>_imagen.mp4` (el render definitivo, sin `--borrador`). Si cambias tiempos en `marca.json`: `construir`, `render` y `sonido` otra vez, en ese orden.

## Efectos

`construir` escribe `datos/cues.json`: cada efecto con su segundo, calculado con los mismos números que mueven la imagen. No se escriben a mano.

| Efecto | Dónde suena |
|---|---|
| `tick` | aparecen anclas, cotas, filas de texto |
| `switch`, `luz` | salen los manejadores; se encienden las luces del área de respeto |
| `whoosh_suave`, `whoosh`, `whoosh_largo` | movimientos de cámara, relleno, retiro de cámara, paleta |
| `barrido` | transición firma |
| `swish`, `whip` | franjas, tarjetas, cortes entre tomas, letras, piezas |
| `pop` | marcas del degradado, palabras de la frase |
| `thump` | revelado del logo, titulares |
| `riser`, `impacto` | subida de 5 s hasta el cierre y golpe final |

### Kit

La primera vez, `sonido` genera un kit sintetizado en `audio/sfx/` (también `python BM sfx PROYECTO`). Es correcto y libre de derechos, pero es el punto débil del género: los efectos sintéticos suenan genéricos.

**Para subir el nivel**, pon en `audio/sfx/` un archivo con el mismo nombre (wav, mp3, ogg, m4a o flac) y se usará en lugar del sintetizado. También se reconocen estos nombres de kits habituales: `whoosh_soft`, `whoosh_long`, `whoosh_a`, `whoosh_b`, `swish_up`, `whoosh_fast`, `light_on_a`, `drop_impact`. Fuentes válidas: grabaciones propias, bibliotecas con licencia, o un generador de efectos si el usuario lo aprueba (di el costo antes).

## Música

**Qué pedir o generar**: instrumental, 60 a 70 s, con una introducción ambiental de unos 20 s (acompaña la construcción), una entrada de ritmo clara (cae en el revelado del logo) y un final con golpe, no con fundido. Tempo entre 100 y 130. El carácter sale de la marca: electrónica limpia para tecnología y deporte, piano y texturas para lujo y bienestar, orgánica para gastronomía.

Si la generas con una herramienta de pago: pregunta antes, di el costo y genera **una** pista. No regeneres por tu cuenta.

**Analizar una pista**:

```
python BM musica audio/pista.mp3
```

Da tempo, duración de compás, dónde entra el ritmo y dónde cae el último golpe. Si avisa de "tempo poco claro", la pista es ambiental: se coloca con fundidos y no hay nada que alinear.

**Qué hace `sonido` con la música**:

1. Coloca el último golpe de la música en el `golpe_final` del video (el isotipo entra en el cierre).
2. Si entre la entrada del ritmo y el final sobran o faltan compases respecto al video, repite o quita compases enteros a mitad de la pista, con un empalme de 30 ms.
3. Informa en qué segundo entra el ritmo y a cuánto queda del `revelado`. Si la diferencia pasa de un cuarto de segundo, dice cuánto mover `dur` de la escena `logo` (y compensar en otra) para que cuadre exacto.
4. Lleva la mezcla a -14 LUFS con ganancia fija y limitador. No usa normalización dinámica: aplana la introducción.

**Control manual**:

| Opción | Uso |
|---|---|
| `--ancla M:V` | El segundo `M` de la música (de la pista original, antes de repetir o quitar nada) cae en el segundo `V` del video. Desactiva la alineación automática. |
| `--bucle A:B` | Repite una vez el tramo `A` a `B` de la música (en segundos de la pista; usa múltiplos del compás). |
| `--quitar A:B` | Quita el tramo `A` a `B` de la música, para acortarla. Corta en inicios de compás y, si puedes, a mitad de una sección que se repite: es donde menos se nota. |
| `--nivel-musica 0.62` | Volumen de la música antes del masterizado. Bájalo si tapa los efectos. |
| `--video archivo.mp4` | Usa otro render de imagen. |

## Lo que no se puede verificar sin oídos

El motor mide niveles y tiempos; no juzga si el empalme del bucle se nota, si un efecto molesta o si la música le va a la marca. Al entregar, di qué se midió y pide que alguien lo escuche, señalando el segundo del empalme si lo hubo.
