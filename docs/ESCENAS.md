# Compositor de escenas: manual del dibujante

Cada pantalla a pie es un guion corto (100-150 bytes) que el Apple IIe dibuja en 0,5-0,7 s con piezas compartidas. Aquí está
todo lo que hace falta para escribir una. El motor es `src/escenas.s`; el compilador, `tools/escenas.py`; el plano de la ciudad
(identificadores, vecinos, puertas) está en `docs/DISENO.md` y el compilador lo hace cumplir.

## 1. Cómo se trabaja
```
/tmp/a2venv/bin/python tools/ver_escenas.py HAB1               # las tres horas, con el personaje de pie
/tmp/a2venv/bin/python tools/ver_escenas.py HAB1 --hora dia --suelta    # además, un PNG x2 suelto en build/esc/
/tmp/a2venv/bin/python tools/ver_escenas.py HAB1 --marcas      # plataformas (rojo), huecos (azul), puertas (verde), cajas (amarillo), coche
/tmp/a2venv/bin/python tools/ver_escenas.py HAB1 --tiempos --hora dia   # ciclos y bytes de cada orden
/tmp/a2venv/bin/python tools/ver_escenas.py --catalogo         # todas las piezas, muebles y tramas: build/esc/catalogo.png y catalogo2.png
/tmp/a2venv/bin/python tools/pruebas.py escenas_todas          # antes de entregar
```
El visor dibuja en el emulador con el código de verdad. Avisa con `FALLO` si algo se escribe fuera de sitio, si queda algún punto
sin pintar o si la ficha no es la que toca, y con `LENTA` si pasa de 0,7 s.

**Ficheros.** Uno por distrito, para no pisarse: `tools/escenas/centro.py`, `playa.py`, `puerto.py`, `habana.py`, `aeropuerto.py`
(AER y PAN) y `faro.py`. Todos empiezan con `from escenas import *` y `from esc_comun import *`. Lo que use un solo distrito va en su
fichero; `comun.py` es de todos: se puede añadir al final, pero no cambiar lo que ya hay (saldría distinto en otras pantallas).
Los nombres de piezas, muebles, dibujos y tramas son únicos en todo el juego. Solo ocupa sitio lo que usa alguna pantalla.

## 2. Una pantalla de ejemplo
```python
@escena('FAR1',nombre='EL FARO')                      # id del plano; nombre de la calle (hasta 24 letras)
def far1():
    fondo(92,sol=140,lun=200,soly=74)                 # cielo de la hora que toque hasta y=91, con sol, luna o nubes
    mar(92,40,140)                                    # 40 filas de agua y el reflejo centrado en x=140
    with si(NOCHE): poligono([(40,24),(120,2),(120,40)],GRIS3)      # el haz del faro, solo de noche
    faro(36,82)                                       # pieza propia del distrito: pie en (36,82)
    acera(0,132)                                      # acera, bordillo y asfalto
    with repite(7,1,40): rect(18,114,4,18,BLANCO,CONTORNO)          # 7 postes cada 40 puntos
    palmera_alta(264,146); coche('deportivo',212)     # el coche queda apuntado en la ficha
    puestos(cajas=[(24,148),(136,148)])
```
Se pinta de atrás adelante: lo último tapa. Opciones de `@escena`: `contacto=x`, `agua=True` (bajo los huecos hay agua; si no, caída
con daño), `ronda=True` (policía). Los vecinos salen del plano; `izq=`, `der=` y `arriba=` los cambian.

**Coordenadas.** Puntos de pantalla: x 0-279, y 0-159, con (0,0) arriba a la izquierda. En las pantallas, x y anchos van de 2 en 2 (se
redondean); dentro de una pieza, de 1 en 1. Rectángulos, muebles, discos y dibujos se recortan solos por los cuatro lados. Los
polígonos y las líneas, solo por los costados y (los polígonos) por abajo: si pasan de y=0, o una línea baja de y=158, el compilador lo dice.

## 3. Las órdenes
| Orden | Bytes | Ciclos (miles) |
|---|---|---|
| `tinta(T)`: elige trama. También vale como último argumento de rect, disco y polígono | 1 (0 si ya estaba) | 3-4 si no es blanco ni negro |
| `rect(x,y,w,h,T,borde)` | 5 | 1 si es una raya; 4 si mide 40x20; 13 si mide 280x20 |
| `disco(x,y,rx,ry,T,borde)` | 5 | 12 con radio 8; 27 con radio 20 |
| `poligono([(x,y)...],T,borde)`: convexo, de 3 a 12 vértices | 2+2n | 0,6 por fila; el doble con CONTORNO |
| `linea(x0,y0,x1,y1,pluma)` | 5 | 0,06 por punto y pasada |
| `polilinea([...],pluma)` | 2+2n | igual |
| `texto('...',x,y,estilo,ancho,alto)` | 4+letras | 2,5 por letra; de tamaño 2x2, 5,5; NEON 2x2, 10 |
| dibujo de bits: `COPA(x,y,estilo)` | 4 | 45 la copa de palmera |
| `cielo(h,x,w,y)`; `fondo(...)` añade sol, luna y nubes | 5; 20 | 0,7 por fila entera |
| `ciudad(x,base,ancho,alto)` con x múltiplo de 8 | 5 | 29 con 80x46 |
| `mar(y,h,reflejo)` | 4 | 2 por fila |
| pieza: `farola(x,y)`; en espejo, `farola(x,y,espejo=True)` | 3 | lo que lleve dentro |
| mueble: `losa(x,y,w)`, `muro(x,y,w,h)` | 5 | un rect por franja |
| `with si(NOCHE,TARDE):` | 2 | 0 si no toca |
| `with repite(nx,ny,dx,dy):` UNA orden en rejilla; con ny=1, dy la lleva en diagonal | 4 | |
| `semilla(n)`: otro azar para ventanas, ciudad y mar | 2 | |
| `coche(tipo,x)`: deportivo, taxi, furgoneta, patrulla | 2 | 110-135 |
| `puerta(x,'DESTINO',y)`: solo la ficha; dibújala aparte | 4 | |
| `puestos(enemigos=[],cajas=[])` | 7 | 2 |

- **Tramas.** `NEGRO`, `GRIS1`...`GRIS7`, `BLANCO`; las de 8x8 de `comun.py` (ladrillos, teja, maderas, agua, arena, baldosa, césped, chapa,
  malla, toldo...); `LUZ`, que es una ventana encendida o apagada al azar según la hora; y `ACTUAL`, dentro de piezas y muebles, la que
  había al llamarlos: `tinta(GRIS4); berlina(140,146)`. Una nueva: `X=trama('X',['#...','..#.'])`, 8 bytes.
- **Bordes.** `FILO` = 1 punto blanco por dentro; `CONTORNO` = 1 punto negro por fuera; `FILO_CONTORNO` = los dos. Con filo, alto mínimo 2.
- **Plumas.** `BLANCA`, `NEGRA` (1 pasada); `NEGRA2`, `DOBLE` (2); `CON_SOMBRA`, `GOMA3` (3); `DOBLE_CON_SOMBRA`, `GOMA4` (4).
- **Estilos** de texto y dibujos: `LISO` blanco, `TINTA` negro, `RECORTADO` blanco con contorno negro, `NEON` tubo hueco. Para texto,
  además: `vertical=True`, `ancha=True` (un punto más entre letras) y `en=(x0,w)`, que lo centra en ese tramo.

## 4. Piezas y muebles
Una **pieza** es un guion con nombre y se llama en un punto. Un **mueble** es una pila de franjas que se estira al tamaño que le pidas.
Míralos en el catálogo; cada función de `comun.py` dice en su descripción dónde tiene el origen.
```python
@pieza
def boca():                       # origen (0,0) en el pie; las coordenadas negativas valen
    rect(-3,-11,7,11,BLANCO,CONTORNO); rect(-5,-8,11,2,BLANCO,CONTORNO)
losa=mueble('losa',[(BLANCO,CONTORNO,0,0,0,3),(RAYADO,FILO,0,0,3,H(-3))],9)   # (trama, borde, izquierda, derecha, y, alto), alto normal
```
En un mueble, `H(-3)` es «el alto pedido menos 3»; izquierda y derecha son lo que se mete (positivo) o sobresale (-8 a 7).
`grueso()` al principio de una pieza la pone en unidades de 2 puntos, para que llegue de lado a lado.
Una fachada entera: `fachada(x,ancho,arriba,trama,ventana,nx,ny)`, y encima `persiana`, `escaparate`, `toldo`, `rotulo` + `texto`,
`puerta_calle` o `puerta_doble`. Para hoteles, `hotel` + `bajo` + `ventana_deco` (véase PLA1).

## 5. Lo que se pisa
- El suelo está en y=148 (la acera se dibuja desde y=132). Plataformas solo a **120, 92 y 64**; huecos de hasta **40** puntos.
- Se declaran al dibujarlas, una sola vez, y vale cualquier mueble: de una plataforma cuentan su borde de arriba y su ancho; de un hueco, su ancho.
```python
losa(168,92,112,plataforma=True)                                  # plataforma de 112 puntos a 92 de alto
pasarela(0,148,280); foso_agua(88,148,36,hueco=True)              # suelo de tablas y, encima, el hueco de x=88 a 123
```
  `foso` es negro (caída con daño); `foso_agua`, agua (pon `agua=True` en `@escena`). PAN1 es un ejemplo completo con dos huecos.
- Topes: 6 plataformas, 2 huecos, 2 puertas, 1 coche, 3 enemigos y 3 cajas. Los puestos se redondean a 8 puntos en x.
- El coche mide 104x34: su x, entre 52 y 228, y nunca sobre un hueco.
- El compilador rechaza plataformas a otra altura o a las que no se llega, puertas que no están en el plano o que faltan,
  puestos en el aire y textos que no caben. El mensaje dice la pantalla y las medidas.

## 6. Que se vea bien en blanco y negro
1. **Tres planos con distinta claridad.** Fondo en gris medio (el cielo), edificios claros u oscuros, y un primer plano limpio. Dos cosas
   contiguas con la misma trama se funden: cambia de trama o sepáralas con `CONTORNO`.
2. **El personaje es blanco con borde negro y mide 41 puntos.** Entre y=105 y y=148 deja fondo oscuro o gris. Sobre blanco liso se
   sostiene solo por el contorno: pasa en la arena de día, y ahí nada más.
3. **De noche manda lo blanco**: poco y con intención (un neón, dos ventanas, el coche). De día manda el negro. Mira siempre las tres horas.
4. **Tramas de grano fino para lo grande** (`GRIS1`, `LADRILLO_O`, `LADRILLO_N`) y de dibujo marcado para lo pequeño (`CHAPA`, `TOLDO`, `BALDOSA`).
   `LADRILLO_L` en una pared entera se come todo lo que tenga delante.
5. **Las rayas de 1 punto sobre una trama desaparecen**: usa `CON_SOMBRA` o `CONTORNO`.
6. Un rótulo se lee sobre negro: `rotulo` o `caja` y encima `texto`. El `NEON` pide tamaño 2x2.
7. **Cada pantalla, una silueta propia**: un objeto que no salga en otra (la grúa, la bola, el faro) y un perfil de tejados distinto. Si tapas el
   rótulo y no sabes dónde estás, le falta.
8. Deja aire. Un hueco negro o de cielo descansa la vista y además es barato.

## 7. Presupuesto
- **Tiempo**: hasta 0,7 s (711 000 ciclos). El arranque gasta 20 000, el coche 115 000, cada palmera 55-65 000, la acera 34 000, el sol
  46 000. Mira siempre `--tiempos` antes de quitar nada. Ahorros:
  - `fondo(...,ve=[(x0,x1,y0,y1),...])` pinta solo el cielo que no tapan los edificios.
  - `CONTORNO` y `FILO` salen casi gratis en `rect`, pero en discos y polígonos cada uno repite la figura entera.
  - La palmera cuesta 9 000 menos en x = 12, 26, 40... (12 más múltiplos de 14).
  - Un polígono estrecho y alto cuesta casi lo mismo que uno ancho: paga por filas. Lo mismo un disco.
  - No pintes lo que luego se tapa: en PLA1 las paredes acaban en y=100, donde empieza la planta baja, y eso ahorra 25 000.
- **Bytes**: la suma de guiones de un distrito, hasta **1000**; media, 130 por pantalla. Lo compartido nuevo (piezas, muebles, tramas), hasta unos
  **250 por distrito**. Una pieza sale a cuenta si se usa dos veces o si necesita x impares; si no, escríbela en la pantalla.
- Topes del formato: 63 piezas, 32 muebles (están los 32 usados), **250 bytes por guion** (el juego le añade número, largo y la orden del coche propio, y
  todo tiene que caber en 256), 255 por bloque `si`, 49 puntos de ancho por dibujo.
- Un `rect` con `CONTORNO` cuesta una pasada más si su borde izquierdo cae en x%7 = 0 o el derecho en x%7 = 6: moverlo un punto ahorra hasta 16 000 ciclos.
- El límite se mira con el coche de la pantalla. Si el juego pone en su lugar el del jugador, la más lenta sube a 0,723 s.

### Repasar lo dibujado
- `tools/repaso.py ID...`: cada pantalla ampliada a sus tres horas (`build/dir/ID.png`), para mirarla de cerca.
- `tools/alcance.py`: calcula, con la física del juego, si se llega a pie y saltando a cada plataforma, caja, puesto y puerta, y si se sale de todas partes.
  `tools/alcance.py juega` lo hace de verdad en el emulador con los mandos (305 sitios).
- `tools/azar_escenas.py [veces] [semilla]`: dibuja pantallas, horas y coches en orden al azar con la memoria sucia; falla si algo se escribe fuera de su sitio
  o si una repetición sale distinta.
- `tools/laminas.py`: láminas finales en `laminas/`, una por distrito, `las33.png` y `marcas.png`.
- Las piezas de los distritos viven en `tools/escenas/piezas_a.py`, `piezas_b.py` y `piezas_c.py`, que se cargan antes que las pantallas.

## 8. Para quien lo une al juego
- `A = pantalla (0-32), X = hora (0 noche, 1 atardecer, 2 día): jsr escena`. Dibuja en aux $2000-$38FF y deja la ficha en `escd` (48 bytes, formato
  de `docs/DISENO.md`). Conserva la página cero; gasta A, X, Y. Usa aux $0200-$07FF, que a pie está libre. Después, `jsr fscene`.
- En esta copia `scn` sigue siendo 0-3; `splano` y `shora` (en `src/foot.s`) dan la pantalla y la hora de cada una. Al pasar `scn` a 0-32 sobran las dos, y `exl`/`exr`
  se sustituyen por `escd+1` y `escd+2`.
- `findplat` ya entiende huecos: sin suelo, el jugador cae por debajo de y=148. Falta decidir qué pasa entonces (agua o daño, bandera 2 de `escd`).
- **Memoria.** Las 33 pantallas no caben a la vez en $3900-$5FFF. Los guiones van al final, en la lista `guiones` (número, largo, bytes..., $FF), sin
  direcciones dentro: se puede copiar encima (`ESC::guiones`, en aux) la de otro distrito. El compilador las deja en `build/guiones_CEN.bin`, `PLA`,
  `PUE`, `HAB`, `AER` y `FAR`. A pie nunca se cambia de distrito (calles y puertas quedan dentro): basta cargarla al bajar del coche. La lista no puede
  estar vacía. En la copia de la historia (`gta_mision`) está hecho de otra manera, que ocupa menos: la lista del distrito se guarda en aux $2000, y a
  `ESC::guiones` se copia solo el guion que se va a dibujar (256 bytes reservados). En esta copia el juego solo lleva los guiones de `EN_JUEGO` (`tools/escenas.py`), y el visor carga el que dibuja. `ver_escenas.py` dice al final cuánto ocupa de las dos maneras.
- `build/escenas_nombres.inc` trae los nombres de las calles (`nom0`...), en el orden del byte 47 de la ficha; `build/escenas.json`, las fichas.
