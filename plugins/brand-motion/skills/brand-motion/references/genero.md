# El género: cómo está hecho un brand motion

Resumen del análisis cuadro por cuadro de dos piezas de referencia del género (36 s y 47 s, 16:9) y de las correcciones de un cliente real durante la primera producción con este motor.

## Estructura en ocho bloques

| # | Bloque | Qué pasa | Escena del motor |
|---|---|---|---|
| 1 | Vectores | Sobre una retícula oscura aparece el contorno del isotipo con anclas y manejadores; la cámara está muy cerca | `logo` (trazo, vértices, curvas) |
| 2 | Revelado | La cámara se aleja, el isotipo se rellena, entra el nombre, se limpia la mesa de trabajo | `logo` (logotipo) |
| 3 | Paleta | Los colores con nombre, hex y papel | `paleta`, `degradado` |
| 4 | Tipografía | La familia en grande, sus pesos, una frase | `tipografia` |
| 5 | Construcción aplicada | El isotipo como contenedor de fotos o como patrón | `ventanas` |
| 6 | Mockups | Producto, espacio, impresos, redes; cortes rápidos | `aplicaciones` |
| 7 | Frase | La promesa de la marca, sola | `frase` |
| 8 | Cierre | El logo completo vuelve con el gesto firma | `cierre` |

El primer bloque es el más largo (un tercio del video) y el más lento. Del 3 al 6 el ritmo sube. El 7 respira. El 8 golpea.

## Gramática

1. **La cámara virtual vive.** Nunca está del todo quieta: empuja despacio hacia donde algo está pasando y se aleja para revelar. El motor lo hace solo en `logo`.
2. **El dibujo técnico es de un solo color** y fino: trazo claro, anclas cuadradas, manejadores con punto, guías que cruzan el cuadro. Mide lo mismo en pantalla con cualquier zoom.
3. **Los rótulos son textura, no lectura**: pequeños, en mayúsculas espaciadas, en las esquinas.
4. **Cada transición hereda la geometría del logo.** Diagonal si el logo corta en diagonal, círculo si es redondo.
5. **Las entradas usan curvas de salida suave** (expo, power) y los barridos, curvas de entrada y salida.
6. **Las esperas existen**: tras cada entrada, entre 1 y 2.4 s sin que nada nuevo aparezca.
7. **El texto entra por máscara** (sube desde detrás de una línea invisible) o con desenfoque que se enfoca. Nunca aparece de golpe ni se escribe letra a letra.
8. **Las fotos se asientan**: entran un poco ampliadas y bajan a su tamaño en un segundo y medio.
9. **Solo paleta de marca.** Las luces, bandas y resplandores salen de sus colores.
10. **Grano fino encima de todo**: quita el bandeo de los degradados oscuros. El motor lo pone solo.
11. **El final repite el principio**: las piezas del isotipo vuelven a entrar con el gesto firma, ya sólidas.
12. **Sonido en cada acción visible**, no decorativo: un tic por ancla, un barrido por transición, un golpe en el revelado y otro en el cierre.

## Lo que el público criticó en las referencias

- **Efectos de sonido sintéticos y genéricos**: es la parte débil del género. Cuida la mezcla y, si hay un kit grabado, úsalo (`references/sonido.md`).
- **"Parece un PowerPoint"**: pasó cuando la misma cortina se repitió entre todas las escenas. Alterna: franjas que suben, llenado de color, corte, firma.

## Correcciones de cliente que ya están en el motor

| Lo que dijo | Qué se cambió |
|---|---|
| "La construcción de vectores se ve muy rápida; que se vea cómo se mueven los vectores" | Segundos por paso; la geometría se transforma (las anclas viajan), no solo se dibuja un trazo |
| "Los barridos deben tener suavizado" | Todos los barridos con curva de entrada y salida y más duración |
| "Esta imagen se ve muy quemada y de baja calidad" | Solo originales; sin enfoque añadido; el grano bajó a 0.3 |
| "Los vectores de las letras se ven saturados de tantos elementos" | El nombre entra sólido desde detrás del isotipo; el detalle técnico queda solo en el isotipo |
| "Agrega animación con el degradado y con los espacios y luces" | Escenas `degradado` y `espacios`, opcionales |
| "Al inicio se espera mucho tiempo; que no haya tanto tiempo de espera entre las animaciones vectoriales" | `pausas` en la escena `logo`: los pasos siguen lentos pero van encadenados |
| "El eslogan es parte del logo, no lo pongas aparte" | El eslogan va en curvas dentro del SVG y entra con el logo |
| "Debes poner todas las versiones del logo siendo animadas" | Escena `versiones` |
| "El borde blanco más ligero", "cartas que al girarse salgan los íconos", "un patrón con los íconos que genere movimiento", "mockups como cartas premium que se desbloquean" (marca lúdica) | Personalidad `jugueton`: bordes de 3 a 4 px, cartas de dos caras, escena `patron`, cartas que se desbloquean |
| "Se parece mucho al anterior; cada marca debe tener animación diferente según su personalidad: los elementos deben aparecer de forma diferente, los fondos..." (al ver la segunda marca hecha con el mismo lenguaje que la primera) | Personalidades de animación (`estilo`): la segunda marca, lúdica, pasó a `jugueton` con firma `tablero` y un fondo por escena |
| "Que la construcción se vea más estética: con una cuadrícula de logo y cómo se va construyendo como una línea para crear todo el logo completo" | `"construccion": "linea"` en la escena `logo`: retícula de construcción y una línea con punta que dibuja el logo entero antes de rellenarlo |
| "Al inicio va muy rápido, no se ven ni los vectores; todos los vectores un poco más pequeños; que se vea la construcción paso a paso del logo completo" (primera versión de `linea`, 2.5 s para el isotipo y 4 s para todo lo demás) | `pasos`: cada parte del logo con su encuadre y 4 a 5 s por pluma; anclas pequeñas en todas las piezas y manejadores que siguen a la punta |
| "El tagline del logo no tiene que ser estilo vectorizado, puede ser solo que va apareciendo, para hacer esa parte más rápida" | `"aparece": true` en ese paso de `pasos`: el lema aparece ya sólido mientras la cámara se aleja |
| "Los colores, que abarquen mejor toda la pantalla, y quítales los íconos" (paleta de cartas con íconos) | `"formato": "franjas"` en `paleta`: franjas a todo lo alto, sin íconos |
| "Esa pantalla debe animarse pieza por pieza y antes de que aparezcan los mockups" (un tablero con el escudo, los íconos y un estandarte, que iba como una imagen más entre los mockups) | Escena `lamina` antes de `aplicaciones`: el tablero rehecho en celdas que se despliegan una por una |

Si un cliente nuevo corrige algo que contradice esta tabla, gana el cliente en su video; no cambies el motor por una preferencia aislada.

## Números de referencia

- Barridos y entradas: 0.9 a 1.3 s. Fundidos: 0.5 a 0.8 s.
- Trazo de la caja: 2.7 s. Vértices: 2.1 s. Curvas: 1.9 s. Retiro de cámara: 1.8 s.
- Escalón entre piezas o líneas de texto: 0.1 a 0.25 s.
- Lectura: 0.5 s más 0.3 s por palabra.
