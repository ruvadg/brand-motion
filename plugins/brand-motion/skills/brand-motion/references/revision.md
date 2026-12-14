# Revisión: qué mirar antes de renderizar

`python BM revisar PROYECTO` debe decir SIN ERRORES. Después se mira.

## Cómo leer `revisar`

El comando corre la revisión de HyperFrames y la resume en tres grupos. El informe completo queda en `renders/revisar.txt`.

- **ERROR**: se arreglan todos. Casi siempre vienen de `marca.json` (ruta que no existe, texto que desborda).
- **Normales en este motor**: `revisar` los lista con su motivo y no se tocan (un solo archivo, sonido que se añade después, rótulos pequeños, asentamientos de escala, escenas que se enciman durante una transición).
- Los mensajes originales de HyperFrames citan guías suyas (`references/sound.md`, `look.md`, `motion.md`) que no son de esta skill, y sugieren añadir música dentro de la composición: aquí el sonido va con `bm.py sonido`.
- **Para atender**:
  - `line_unread`: un texto está menos tiempo del que se tarda en leer. Sube `dur` de esa escena o acorta el texto. (En las cartas que se voltean de `jugueton` da falsos avisos sobre el rótulo pequeño de cada carta: mira la captura antes de cambiar nada.)
  - `text_occluded` u `overflow` sobre un titular: el texto es más largo que su caja. Acórtalo.
  - Contraste: cambia `papeles` (a menudo `suave` o `secundario`).

## Capturas

```
python BM fotogramas PROYECTO                         # dos momentos por escena -> renders/fotos/hoja.jpg
python BM fotogramas PROYECTO --de 0 --a 16 --cada 1  # la construcción del logo, segundo a segundo
python BM fotogramas PROYECTO --en 13.2,13.6,14 --nombre letras
```

La hoja de contacto se lee de izquierda a derecha y de arriba abajo, en el orden de tiempos que imprime el comando. Las capturas a tamaño completo quedan en `renders/fotos/<nombre>/`.

## Lista de control

**Logo**
- [ ] El primer cuadro ya muestra la retícula y los rótulos, y al segundo se ve el trazo avanzando con sus anclas. Durante el trazo el isotipo se ve entero; después la cámara se acerca.
- [ ] En "vértices" se ve la caja convertirse en la forma. Si casi no se mueve nada, el isotipo ya era un rectángulo: está bien, pero considera `etiquetas` que lo expliquen.
- [ ] En "curvas" los manejadores se ven y la cámara está sobre la curva más grande.
- [ ] La cota del ángulo queda dentro del cuadro. Si estorba o no aporta, `"cota": false`.
- [ ] Las letras salen de detrás del isotipo y terminan en su sitio; ninguna queda cortada.
- [ ] El logotipo final ocupa entre la mitad y dos tercios del ancho.
- [ ] ¿Se ve saturado de anclas? Menos piezas en `isotipo`.

**Paleta y tipografía**
- [ ] Los nombres caben en su franja (si no, nombres más cortos).
- [ ] El "Aa" no se corta; el nombre de la familia cabe en una línea.
- [ ] Los pesos listados existen de verdad (no se ven todos iguales: eso es que faltan archivos).

**Ventanas y mockups**
- [ ] Las fotos dentro del isotipo muestran algo reconocible (cara, producto). Si el recorte cae en nada, cambia el orden de `fotos` o usa `"modo": "silueta"`.
- [ ] Ninguna imagen se ve suave, pixelada o quemada. Si `construir` avisó de tamaño, cámbiala o pásala a `tarjetas`.
- [ ] Los titulares sobre imagen se leen.
- [ ] El corte entre tomas no deja un cuadro negro.

**Frase y cierre**
- [ ] La frase cabe en una línea y la palabra resaltada se lee sobre el fondo.
- [ ] El cierre muestra el logo completo, centrado, antes del fundido.
- [ ] Entre la frase y el cierre hay un respiro de unos 0.4 s sin nada en pantalla: es intencional (ahí cae el golpe de sonido). Más que eso es un hueco.

**Global**
- [ ] Duración entre 36 y 50 s (o la que pidió el usuario).
- [ ] La misma transición no se repite en todas las escenas.
- [ ] Con fondo claro: rótulos, pies y acento siguen legibles.

## Arreglos frecuentes

| Se ve | Causa | Arreglo |
|---|---|---|
| Fuente de sistema en vez de la de marca | Falta el archivo o la familia está mal escrita | `fuentes.titulos.archivos` con rutas reales; `familia` exacta |
| El isotipo sale relleno a medias o con huecos tapados | El SVG tiene trazos sin expandir o formas encimadas | Expandir trazos y unir formas en el programa de diseño |
| Las piezas del mapa no coinciden con lo esperado | Una letra con dos islas (i, j, ñ) son dos piezas | Lista ambas en `letras` |
| Titular enorme o diminuto | Longitudes muy distintas entre líneas | Iguala el largo de las líneas |
| Video de una toma congelado al final | El video dura menos que `desde` + `dur` | Baja `dur` o `desde` |
| El degradado tapa los rótulos | Colores muy claros en la mancha de luz | Cambia el orden de `colores` |
