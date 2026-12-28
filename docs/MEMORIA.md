# Mapa de memoria, turnos y almacén

A pie y al volante no se usan nunca a la vez, así que su código y sus datos **comparten sitio**. Todo lo que no se está usando vive
comprimido en el **almacén** (memoria auxiliar) y se trae cuando toca. Los números de esta página salen de `tools/build.sh` (tabla
final) y de `tools/sizes.py`; si no coinciden, manda lo que digan ellos.

## Cuánto queda libre

| Segmento | Dónde | Usado | Libre | Qué va ahí |
|---|---|---:|---:|---|
| `CODE` + `PUERTAS` | $6000-$79FF | 6608 | **48** (*) | **Núcleo**: siempre en memoria. Mandos, texto, sonido, música de fondo, almacén y el motor de misiones (`src/mision.s`) |
| `PIE` | $7A00-$B7FF | 14561 | **1359** | Código y datos de a pie: ciudad (`src/mundo.s`), servicios, dibujo |
| `COCHE` | $7A00-$B7FF | 15378 | **542** | Código y datos del volante |
| `COCHELC` | $E800-$F8FF | 3746 | **606** | Más código del volante, en la tarjeta de lenguaje: se ve también con RAMRD activo |
| `AUXPIE` + `AUXD` | aux $3900-$5FFF | 9284 | **700** | De a pie: textos y combate (`AUXPIE`, código que corre en la auxiliar) y el compositor de pantallas con sus piezas (`AUXD`, `src/escenas.s`) |
| `AUXCOCHE` | aux $3900-$5AFF | 8604 | **100** | Lo mismo, del volante: bucle de la carretera, cielo por columnas, los seis distritos y textos. Detrás, hasta $5FFF, `guardlc` (abajo) |
| `SPRLC` `LC` | $D000-$E7FF | 6093 | **51** | Tarjeta de lenguaje: las imágenes de a pie que miran a la derecha y lo que se ejecuta con RAMRD activo. Al volante, $D000-$D5BF es el dibujo del coche |
| `LCALTA` `VECT` | $FF00-$FFFF | 247 | **9** | El descompresor y los vectores. Residen siempre, y se ven con cualquier banco de $D000 |
| `MUNDO1` | $0200-$03EF | 496 | **0** | Tablas y nombres de las misiones, para los dos turnos. Residen siempre |
| `MUNDO2` | $0400-$0703 | 772 | (**) | Descompresor de textos y tablas, igual |
| `GRABA` `GRABV` `TITLE` `TONO` | $2000-$3FFF | 5693 | **2499** | Portada con su música a dos voces, principio de partida, volver a leer la lámina y grabación en disquete. Se pierde al empezar a jugar y se trae al volver |
| `BSS` | $1A00-$1FFF | 1258 | **278** | Variables. A cero al arrancar (`frio`) |
| `BSSCOCHE` | $0704-$07FF | 236 | **16** | Variables del coche que se vuelven a preparar cada vez que se sube. No se ponen a cero |
| `BSSPIE` | $BE00-$BFFF | 147 | **365** | Lo mismo, de a pie |
| `ZEROPAGE` | $02-$86 | 133 | (***) | Variables de página cero comunes |
| `ZPPIE` | $87-$CD | 71 | **48** | Página cero solo de a pie |
| `ZPCOCHE` | $87-$BE | 56 | **63** | Página cero solo del volante |
| $B800-$BD61 a pie | $B800 | 1378 | **158** | Dibujos del combate (trozo `COMBATE`) y sus espejos, hasta `BSSPIE` |
| Almacén | 12 bloques y una ranura menuda | 48877 | **275** | Los turnos, la portada, los guiones de las 33 pantallas (`GUI0`-`GUI5`, uno por distrito) y los de las misiones (`MIS0`-`MIS15`), comprimidos |
| Sueltos de la cinta | $8000-$BFFF al cargar | 15552 | **832** | Lámina, núcleo y tarjeta comprimidos (tope: 4 bloques) |

(*) Hasta $79FF: si el núcleo pasa de ahí, los turnos empiezan una página más arriba y los dos pierden 256 octetos.
(**) Lo que crezca se lo quita a `BSSCOCHE`, que está casi lleno: pasa algo a `.bss` (así se hizo con `sc_`).
(***) Lo que crezca la común se les quita a las dos de los turnos.

Son los de la versión en español, que es la que más ocupa. En inglés cambian solo los textos: `AUXPIE` 743 libres, `AUXCOCHE` 113, almacén 314.

El código se comprime al 58-78 %, las tablas de la auxiliar al 55-77 %; los guiones de pantallas y misiones ya van apretados y no bajan de lo que
miden (90-110 %). La cinta usa ya sus 16 bloques y el disquete 20 de 35 pistas.

### El dibujo del coche, en el sitio de las figuras

El coche que se conduce se pinta con código que `gencar` escribe al subir y al cambiar de coche en marcha (`src/cochej.s`): hasta 1455 octetos en `pcdraw`
($D000-$D5BF, banco 2 de la tarjeta) y el resto en `pct` ($FDE4-$FEFF). A pie, en $D000-$D5BF están las parejas máscara/borde y las primeras imágenes de los
personajes, que **no están en el almacén**. Por eso:

- `driveinit` llama a `guardlc` cuando ya ha traído el turno: copia $D000-$D5BF a la auxiliar, $5B00-$5FFF y `cguarda` ($0A40-$0AFF).
- `ponpie` llama a `devuelc` antes de traer el turno de a pie, que cae encima de esa copia.
- La tecla G solo se usa en la portada, y `title` pasa siempre por `ponpie`: se graba la tarjeta de verdad.
- Una herramienta que compare la tarjeta de lenguaje al volante tiene que saltarse $D000-$D5BF o mirar la copia (`fijo`, en `tools/pruebas.py`; `tools/masivas/mapa.py`).

## Mapa: memoria principal

| Direcciones | A pie | Al volante | Portada |
|---|---|---|---|
| $0000-$00FF | página cero: común hasta $86 y desde ahí `ZPPIE`. $FE-$FF, del cargador | común y `ZPCOCHE` | común (y la de a pie como trabajo al grabar) |
| $0100-$01FF | $0100-$0127, `HFI`: fila por la que se entra en cada columna al reponer el fondo; el resto, pila | pila; $0100-$0193, dos columnas de tramado (`WB0`, `WB1`) | pila |
| $0200-$07FF | `MUNDO1` y `MUNDO2`, siempre. $03F0-$03F7, vectores de la ROM ($03F4 a 0 hace que Ctrl-Reset arranque de cero). $03F8-$03FF, la firma de la versión | = y, detrás de `MUNDO2`, `BSSCOCHE` | = |
| $0800-$19FF | `tabm`, tablas de desplazamiento | pintores y tablas de la carretera (`TCO`) | $0800-$17FF, búfer al grabar; $0900-$13FF, al volver a leer la lámina |
| $1A00-$1FFF | variables | = | = |
| $2000-$5FFF | las dos páginas de pantalla | = | $2000 código de la portada, $4000 dibujo |
| $6000-$79FF | núcleo | = | = |
| $7A00-$B7FF | turno `PIE` | turno `COCHE` | `PIE`. Al grabar, $B400-$B7FF son búferes |
| $B800-$BFFF | $B800-$BD61, dibujos del combate; $BE00-$BFFF, `BSSPIE` | código que se genera al subir: el fondo y la parte del coche que cambia con el arcén | búfer al grabar |
| $D000-$E7FF | tarjeta de lenguaje, banco 2: lo que reside siempre | $D000-$D5BF, dibujo del coche (`pcdraw`); el resto, = | como a pie |
| $E800-$F8FF | los espejos de las imágenes de a pie (los hace `espejos` al bajarse) | `COCHELC` | los espejos |
| $F900-$FEFF | `tabl`, tablas de desplazamiento | tablas de la carretera (`TLC`) y, desde $FDE4, el final del dibujo del coche (`pct`) | - |
| $FF00-$FFFF | `LCALTA` y los vectores | = | = |
| $D000-$DFFF banco 1 | almacén (el último bloque) | = | = |

Recién cargado, en el sitio de los espejos y de `tabl` vienen de paso cosas que `title` lleva a su sitio la primera vez, porque ninguna cabe en el
almacén ni la puede traer el cargador directamente: $E800-$E9FF, el cargador de disco (a la pila y la página cero auxiliares); $EA00-$EBFF, la ranura
menuda (a la auxiliar, $0900); $F900-$FEFF, `MUNDO1` y `MUNDO2` (a $0200). La tecla G hace el camino al revés.

## Mapa: memoria auxiliar

| Direcciones | Contenido |
|---|---|
| $0000-$01FF | página cero y pila alternativas: el **cargador de disco** (512 octetos, para la tecla G). Solo $FE-$FF (`PPLC`) son de trabajo: el puntero con el que `trozo` lee las ranuras de la tarjeta |
| $0200-$07FF | a pie, `afon` ($0200-$05C0, reposición del fondo de la página 1), `arl` y `arh` ($0600 y $0700), que se rehacen en cada pantalla porque el compositor trabaja ahí; al volante, rutinas de relleno que se generan |
| $0800-$08FF | guion de la misión en curso (`MVENT`, los dos turnos) |
| $0900-$0A3F | **ranura menuda** del almacén: 320 octetos para unos cuantos trozos pequeños (`tools/pack.py` elige qué guiones de misión la llenan mejor) |
| $0A40-$0AFF | a pie, lo que tapan las cajas (`cguarda`); al volante, los últimos 192 octetos de lo que guarda `guardlc` |
| $0B00-$0BFF | `UBUF`: una página de paso para leer las ranuras de la tarjeta de lenguaje. Cada `trozo` la puede pisar |
| $0C00-$0FC0 | a pie, `afon2`: reposición del fondo de la página 2; se rehace al bajarse. Al volante, `SKC`: copia del cielo por columnas |
| $1000-$1FFF | almacén |
| $2000-$38FF | a pie, fondo de la pantalla (antes de dibujarla, la lista de guiones del distrito); al volante, cielo y rutinas de relleno |
| $3900-$5FFF | turno: `AUXPIE` o `AUXCOCHE` (hasta $5AFF; $5B00-$5FFF, lo que tapa el dibujo del coche) |
| $6000-$BFFF | almacén (6 bloques) |
| $D000-$FFFF y banco 1 de $D000 | almacén (4 bloques) |

**Los 12 bloques del almacén no se tocan nunca mientras se juega.** Orden: $E0, $F0, $D0, $D1 (banco 1), $10, $60, $70, $80, $90, $A0, $B0 y $D3 (banco 1 de
la tarjeta principal), en `src/ranuras.inc`.

### Qué se rehace al cambiar de turno

- **Al bajarse** (`ponpie`, `src/turnos.s`): `devuelc`; trozos `PIE` y `AUXPIE`; y `ftables` (`src/render.s`): las tablas de desplazamiento (`mastab`), `COMBATE`, los
  espejos de todas las imágenes (`espejos`) y `afon2`. En cada pantalla, `fscene` rehace `afon`, `arl` y `arh`.
- **Al subirse** (`driveinit`): trozos `COCHE`, `COCHELC` y `AUXCOCHE`, `guardlc`, y lo que generan `setup` y `gencar`.
- **En cada cambio de distrito** (los viaductos): cielo, horizonte, arcén y edificios del siguiente (`src/viaducto.s`, `src/distritos.s`).
- La carretera puede usar sin preguntar: $0800-$19FF, `BSSCOCHE`, $B800-$BFFF, $F900-$FEFF, y de la auxiliar $0200-$07FF, $0C00-$0FFF y $2000-$5FFF. **No** puede
  escribir en la auxiliar $0800-$0A3F: el guion de la misión y la ranura menuda.
- Se puede llamar a `trozo` conduciendo (así llega el guion de la misión siguiente).

## Añadir código o datos

1. Escribe en un fichero nuevo, detrás de `.segment "PIE"`, `"COCHE"`, `"AUXPIE"` o `"AUXCOCHE"`, inclúyelo desde `src/main.s` y vuelve
   a `.code` al acabar. Las variables, en `.bss`; si se vuelven a preparar en cada cambio de turno, en `BSSPIE` o `BSSCOCHE`. Si `COCHE` se llena,
   `COCHELC` (lo que se ejecute o se lea desde `AUXCOCHE` va mejor ahí). No hay que hacer nada más: el turno se comprime y se trae solo.
2. **El núcleo no puede nombrar nada de un turno**, ni un turno nada del otro. `tools/turnos.py` lo comprueba en cada construcción y dice
   fichero y línea. Si algo lo usan los dos turnos, va en `.code` (cuesta espacio a los dos) o se duplica.
   Con la página cero, igual: `.segment "ZPPIE": zeropage` o `.segment "ZPCOCHE": zeropage`, y `.zeropage` para lo que deba conservarse o lo
   nombre el núcleo. Lo que haya en las de un turno se pierde al cambiar: hay que ponerlo a punto en `loadscene` o en `cocheentra`.
   `tools/sin_iniciar.py` juega al azar y dice qué se lee sin haberlo escrito, también tras un cambio de turno.
3. Para cambiar de turno se salta a una **puerta** (segmento `PUERTAS`, `src/turnos.s`): `footenter` (A = pantalla) o `driveinit`.
   Traen el turno si no está puesto y siguen en `pieentra` o `cocheentra`. Desde el núcleo, otra puerta igual si hace falta una entrada nueva.
4. Con RAMRD activo la CPU solo ve la página cero, la pila, la tarjeta de lenguaje y la auxiliar: `AUXPIE` y `AUXCOCHE` no pueden saltar a
   su turno ni al núcleo, ni leer tablas de `CODE` o variables de `.bss` (escribirlas sí). También lo comprueba `tools/turnos.py`.
   Una referencia que se haya comprobado a mano se marca con `; turno:ok` al final de la línea.
   Al revés, desde la principal se llama a la auxiliar con `ldx #XNOMBRE` / `jsr xaux`: la tabla `xtab` (tarjeta de lenguaje, `src/foot.s`) tiene
   una entrada por rutina. Las dos primeras son los textos: la línea de mensajes la pinta el núcleo (`showmsg`), pero cada turno lleva sus
   frases en su auxiliar (`amsg` en `src/lucha.s`, `cmsg` en `src/textos.s`). Un texto nuevo va en `MS` de `tools/assets.py`, y en `SOLOPIE` si
   al volante no sale nunca.
5. Los turnos se cargan enteros cada vez: **lo que se escriba dentro de un turno se pierde** al cambiar. Lo que deba durar, en `.bss`.
   Si el código de un turno se modifica a sí mismo, vuelve limpio en la siguiente carga.
   Hay tablas dentro del turno que se rellenan jugando: `xcu`, `xib` y `xdb` (arcén, en `AUXCOCHE`), que `anchl` rehace al subir y en cada distrito;
   las pruebas que comparan el código con el fichero las saltan (`fijo`, en `tools/pruebas.py`).
6. Lo que `tools/turnos.py` no puede ver leyendo el código (punteros guardados en variables, tablas de un turno leídas en el otro, un `jsr`
   que vuelve cuando ya se ha cambiado de turno, memoria sin inicializar) lo caza `tools/sombra.py`, que pasa las pruebas vigilando cada acceso.

### Un trozo nuevo en el almacén (dibujo, mapa, pantalla, música)

1. Una línea en `tools/trozos.py`: nombre, banco (0 principal, 1 auxiliar), dirección y fichero `build/<fichero>.bin`.
2. Crea ese fichero en `tools/assets.py` con `trozo('t_nombre', datos)`.
3. Para traerlo: `ldx #T_NOMBRE` / `jsr trozo`. Destruye A, X, Y y `vec`..`vec+10`; no usa ningún búfer de la principal ni toca otra cosa que
   su destino, `UBUF` y $06-$07 de la auxiliar. Se puede llamar entre dos fotogramas, desde el núcleo o desde un turno (mientras no caiga
   encima de quien llama), con RAMRD y RAMWRT apagados y la tarjeta de lenguaje en RAM y banco 2, como está siempre fuera del dibujo; así la deja.

`LOGO` tiene que ser el primero. Los cuatro primeros bloques son algo más lentos de leer (15 ciclos más por byte comprimido): deja delante
lo de la portada. Ningún trozo puede ir a $D000-$DFFF de la principal: el último bloque se lee con su banco 1 puesto. `trozoaux` hace lo mismo con un flujo que ya esté en la auxiliar (A y X, su dirección).

## Compresión

Formato propio, de la familia de ZX0: descrito en `tools/apreta.c` (compresor óptimo) y `src/unp.inc` (descompresor, en la tarjeta de lenguaje).
Con los mismos datos ocupa un 15 % menos que el LZ4 óptimo de antes. Cada elección lleva un peso de 1 bit (`PESO`) que la acelera: con 2 ocupa un
1,3 % más y va un 4 % más deprisa; con 0 solo se ganan 150 bytes más. Velocidad medida: 44-53 ciclos por byte de código.

**Diccionario previo.** Un trozo puede copiar también de lo que hay en la memoria delante de su destino, si es igual en todas las partidas: `PIE` y `COCHE`, del
núcleo; `COMBATE`, del núcleo y de `PIE`; `COCHELC`, del núcleo, de `COCHE` y de lo que reside en $E000-$E7FF. Lo decide `delante`, en `tools/pack.py`, que
deja fuera los números que rellena él mismo y los operandos automodificables. El descompresor no se entera. **Consecuencia: nada puede escribir en el
núcleo** (tampoco guardar variables en `.code`); lo vigilan `cien_idas_y_vueltas`, `azar_combate` y `tools/traviesos.py`.

| Cambio | Sin turnos | Solo la ciudad | Todo unido |
|---|---:|---:|---:|
| De la calle al coche, imagen quieta | 879 ms | 1389 ms | 2308 ms (1424 en traer el turno y 884 en preparar la carretera) |
| Del coche a la calle | 803 ms | 2384 ms | 2472 ms (1462 en traer el turno y 1010 en componer la pantalla) |
| De pantalla a pantalla a pie | 713 ms | 700 a 1091 ms, 942 de media | 708 a 1098 ms, 952 de media |
| De la portada a la calle | 713 ms | 972 ms | 980 ms |

Con los turnos llenos hasta arriba (`tools/lleno.py`): 2367 ms al subir y 2558 al bajar. La imagen se queda quieta con el último fotograma; solo se
pone en negro al salir a la portada. La música calla mientras y sigue después por la misma nota (docs/MUSICA.md). Volver a la portada: 0,35 s si la lámina se lee de
una tarjeta de bloques, 1,8 s del disquete y 1,5 s con la pantalla de la ciudad (hasta 2,9 si antes hay que ver que no está el disquete). Se miden con `tools/transicion.py`.

## La lámina de la portada

No está en el almacén: son 4,4 KB que solo hacen falta al encender.

- **Cinta**: viaja comprimida en los bloques sueltos, que suenan detrás de los `KLAM` (5) primeros del almacén, y se descomprime en la página 2 en cuanto llega
  entera, con la barra de progreso encima. Antes se ve el logotipo, unos 27 s.
- **Disquete**: sus dos últimas pistas, sin comprimir, directas a la página 2.
- `jugado` = 0 quiere decir que la página 2 tiene la lámina. `newgame` lo pone a $FF, porque la primera pantalla se dibuja encima.
- **Al volver de una partida** (`src/portada.s`): si el juego vino de un disco (`origen` = página de la ROM de su tarjeta), `relee` (`src/relee.s`) la vuelve
  a leer: con el Disk II, con un lector propio que tiene límite de tiempo y no se cuelga sin disquete; con una tarjeta de bloques, por su entrada. Sus búferes
  ($0900-$13FF) caen encima de `tabm`, y `ponpie` no la rehace si se viene de la calle: la rehace la portada (`jsr mastab`), también al volver sin disquete. Si no está
  el disquete, es otro o el juego vino por cinta, `palt` compone una de las 33 pantallas al azar, a una hora al azar, con el rótulo encima.
- **Firma**: 8 octetos distintos en cada versión, los últimos de la lámina (no se ven) y en $03F8. Así no se toma por buena la de otro disquete.
- **Tecla G**: graba la página 2 tal como esté, sin el menú. Antes de jugar sale un disquete idéntico a `build/golpe.po`, y `origen` pasa a ser esa unidad; después,
  un disquete que funciona igual con la otra portada, y se avisa antes (`SE GRABARÁ SIN EL DIBUJO DE PORTADA`). El menú de la primera vez, por cinta,
  propone grabar antes de jugar.

## Disquete y cinta

- **Disquete**: pista 0, cargador (los sectores físicos 1 y 2 son iguales: cada uno lleva lo de los dos); `NNUC` (2) pistas del núcleo sin comprimir; 3 de la tarjeta de
  lenguaje, con las imágenes ya preparadas; una por bloque del almacén; y las 2 de la lámina. Ahora 20 de 35.
- **Tecla G**: copia el núcleo, la tarjeta y la lámina de donde están y el almacén de sus ranuras. No necesita nada que se pierda al jugar, así que vale
  también después de haber jugado. Tras jugar pueden cambiar, sin consecuencias, la portada, los operandos que `src/render.s` modifica sobre la marcha
  (`lcini`..`imcel`), `BSSCOCHE`, `cguarda` y el hueco entre espejos: `disco`, en `tools/driver.py`, sabe cuáles son.
- **Cinta**: los bloques del almacén, a sus ranuras; y los sueltos (`NRES`, 4 como mucho), que esperan en $8000-$BFFF: la lámina, y detrás el núcleo y la
  tarjeta, que se descomprimen al final. Tope: 16 bloques, los 12 del almacén y esos 4 (probado: `tools/lleno.py cinta`). Las pausas se miden ciclo a
  ciclo en `tools/cinta.py`.
- El número de bloques sale solo (`build/nblk.inc`): no hay que tocar ningún fichero cuando el juego crece.

Cuidado con `src/graba.s`: los bucles que escriben y leen del disquete no pueden cruzar de página (`GRABA` y `GRABV` están alineados y
llevan su comprobación). Un cruce hace fallar la grabación solo con algunas velocidades de la unidad.

## De dónde sacar más si hiciera falta

- **Almacén**: con `PESO` 0, unos 150 bytes (y un 4 % más lento). Sin `LOGO` al arrancar de disquete no se gana: la tecla G lo necesita.
- **Lo que reside no ocupa almacén**: un trozo pequeño que quepa entero en un hueco permanente sale gratis. Quedan 44 octetos en la página cero auxiliar.
- **Turnos**: cada 256 octetos que salgan del núcleo dan 256 a los dos turnos y cuestan unos 180 de almacén.
- **Sueltos de la cinta**: limpiar de motas la lámina, unos cientos de octetos.
- **Tiempo al bajarse**: de 1462 ms, unos 1150 son descomprimir, 150 los espejos, 55 las tablas y 40 `COMBATE`.

- **Figuras** (`tools/figuras.py`): caben justas; la construcción se para si las parejas pasan de 256 (`tools/sprites.py`). Para verlas, `tools/ver_figuras.py`.
  Guardias, matones y Regina comparten cuerpo: `cabeza`, en `src/render.s`, cambia 20 celdas por imagen (las 10 filas de arriba, a dos celdas por fila: del
  espejo se encarga la rutina). `ftables` repone las del policía en las que residen antes de crear los espejos. La zancada de los enemigos no lleva cuenta:
  sale de su posición, un dibujo cada 8 puntos, y por eso el dibujo del paso tiene los pies a 16 puntos. Si se cambia una cosa hay que cambiar la otra.

## Comprobaciones

`tools/sin_iniciar.py`, `tools/pruebas.py` (incluye 200 cambios de turno con la memoria idéntica, grabar después de jugar, volver a leer la lámina en ocho situaciones y la otra portada), `tools/checkmem.py`,
`tools/probar_cinta.py rapido|seguro|danos|azar N -j 3`, `tools/transicion.py`, `tools/sombra.py` (accesos sospechosos y mapa real de uso; con `PROGRAMA=tools/historia.py` o `tools/pruebas_mision.py`, los de esas pruebas),
`tools/trozos_azar.py` (descompresor con trozos al azar), `tools/hw/validar.py b c d` (audios y disquete con la ROM real, después de
`tools/release.sh`), y `tools/lleno.py` para repetirlas con todo lleno.
De la ciudad y las misiones: `tools/pruebas_mision.py`, `tools/duelo_motor.py`, `tools/historia.py` y `tools/test_render.py` (docs/MISIONES.md, 9).

Pila más baja medida con `tools/sombra.py`: $C1 a pie, $AE al volante (el tramado acaba en $93), $C3 en la portada.

Partidas largas, solo con los mandos y al azar (con palanca, con teclado y con dos jugadores): `tools/media_hora.py todos 30 [semilla]` busca
cuelgues, memoria pisada y portada distinta al volver, y `tools/limites.py todos 10 [semilla]` juega lo mismo vigilando que ningún índice se salga
de su tabla. Pasar las dos después de tocar la persecución, el tráfico o los efectos: así salió que `beep` perdía X y la patrulla escribía en
la ranura de un edificio (cuelgue más o menos cada hora de juego, y las demás pruebas en verde).
`tools/masivas/masivas.py corre` (docs en `tools/masivas/LEEME.md`) es lo mismo a lo grande: unas 100 horas de juego por hora de ordenador, con jugadores de todas clases, vigilando
cada escritura, cada índice, los bancos, la pila y la pantalla. Es lo primero que hay que pasar después de cualquier cambio.
