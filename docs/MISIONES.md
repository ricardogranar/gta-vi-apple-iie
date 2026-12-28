# MISIONES: guion, pasos y formato

Los datos están en `tools/guion.py`; el vocabulario, el compilador, el comprobador y el motor de referencia, en `tools/mundo.py`.
Sale `build/mundo.inc` (para `ca65`), `build/mundo.bin` (solo el guion) y `build/mundo.lst` (el guion legible, con direcciones).
Si este texto y la clase `Motor` de `tools/mundo.py` no dicen lo mismo, manda `Motor`: las pruebas se hacen con ella.

## 1. Cómo se juega

- La historia son 15 misiones seguidas, sin ir a buscar trabajo: Ray y los demás llaman por radio. Después, encargos sin fin.
- **Fila 21, siempre visible:** qué hacer (26 letras), por dónde se va (7) y el reloj (3). Con solo esa línea se acaba el juego:
  el jugador de prueba de `tools/mundo.py` no usa otra cosa.
- Cada misión tiene una situación que no se repite, un giro y una decisión. Siete decisiones se cobran en una misión posterior (marcas).
- Si se falla, se repite desde el último punto de control (●), con vida entera y al menos 12 balas. Repetir es siempre más fácil,
  hasta cuatro intentos: los relojes dan 10 s más, `AGUANTAR` y `SEGUIR` piden 3 s menos, `DERRIBAR` una patrulla menos, y en sigilo hay más aviso.
- Con dos jugadores las misiones son las mismas y valen los actos de cualquiera de los dos. Hay la mitad más de enemigos y solo
  se falla si caen los dos.

Ritmo previsto, con un jugador de prueba un 20 % más lento que el coche y las piernas del juego. **Es una estimación, no una
medida en el juego:**

<!-- ritmo: lo escribe tools/mundo.py docs -->
| # | Misión | Dif. | Dura | Acaba en | Formas de jugar |
|---|---|---|---|---|---|
| 1 | PRIMER GOLPE | 1 | 53 s | 0.9 min | conducir, andar, baile |
| 2 | LA CINTA | 3 | 164 s | 3.6 min | andar, conducir, sigilo, huida |
| 3 | DEUDAS | 4 | 146 s | 6.1 min | andar, huida, conducir, compras, combate |
| 4 | OCEAN DRIVE | 3 | 100 s | 7.7 min | andar, carrera, conducir, baile |
| 5 | CARGA | 5 | 112 s | 9.6 min | andar, conducir, plataformas |
| 6 | EL SOPLÓN | 4 | 97 s | 11.2 min | seguir, embestir, conducir |
| 7 | EL BANCO | 6 | 150 s | 13.7 min | combate, huida, conducir, compras |
| 8 | LA ANTENA | 6 | 104 s | 15.4 min | conducir, andar, plataformas |
| 9 | LA CAJA FUERTE | 5 | 76 s | 16.7 min | conducir, sigilo |
| 10 | LA AVIONETA | 7 | 122 s | 18.7 min | andar, conducir, combate |
| 11 | EL PANTANO | 4 | 77 s | 20.0 min | andar, conducir, plataformas |
| 12 | EMBOSCADA | 7 | 124 s | 22.1 min | conducir, andar, combate, plataformas |
| 13 | EL YATE | 6 | 148 s | 24.5 min | huida, conducir, andar, combate, plataformas |
| 14 | CERCO | 9 | 160 s | 27.2 min | andar, huida, combate, plataformas |
| 15 | LA MANSIÓN | 10 | 301 s | 32.2 min | andar, patrullas, huida, conducir, combate |
<!-- fin del ritmo -->

**Cambio respecto a `docs/DISENO.md`:** las misiones 9, 10 y 11 son ahora La caja fuerte, La avioneta y El pantano (antes Pantano,
Caja fuerte y Avioneta). La carretera es un anillo de un solo sentido, de unos 90 s la vuelta: con este orden cada misión empieza
cerca de donde acabó la anterior, y el pantano se entiende, porque el contable tira allí el libro.

## 2. Formato binario

`mguion` es una tira de pasos, una misión detrás de otra: tras el `FIN` de una viene el `TITULO` de la siguiente. No hay tabla
de misiones; las etiquetas `mis01`… `enc1`… de `mundo.inc` solo las necesitan `REPITE` (`enc1`) y las pruebas.

Un paso: `orden`, sus argumentos (`mnarg` dice cuántos), el reloj si lo lleva y el texto si lo lleva.

| Bits de `orden` | |
|---|---|
| 0-4 | tipo de paso (`OIR`, `OCOGER`…). Desde `OESPERA` el paso dura hasta que se cumple; los de antes son instantáneos |
| 5 `FTEXTO` | lleva su propio texto de objetivo; sin él vale el de `mobj` (el número `tipo - OIR`) |
| 6 `FTIEMPO` | detrás de los argumentos va un byte de reloj |
| 7 `FPUNTO` | punto de control |

`CHARLA`, `TITULO`, `HABLA` y `ELIGE` llevan siempre texto, sin `FTEXTO`.

**Byte de reloj:** `0` sigue corriendo el del paso anterior; `1-127` segundos; `128+m`, lo que se tarda en llegar más `m`
segundos de margen (apartado 5).

**Byte de sitio:** bits 0-5 pantalla (0-32; 63 ninguna; 62 `azar A`; 61 `azar B`); bits 6-7 dependen del paso.

**Textos:** cada byte es una letra (código de `tools/font.py`) si es menor que `MPAR0`, o una pareja de símbolos:
`mpl[s-MPAR0]` y luego `mpr[s-MPAR0]`, que pueden ser otra vez parejas (hasta 11 anidadas). 255 es el final. Como el final también
se empareja, **no se puede buscar el 255 para saltar un texto**: el texto acaba en el primer byte que sea `MFIN0` o mayor.
En los objetivos, `_` es el sitio del paso (`mnom`), `#` cuántos faltan y `*` el tipo de coche (`mtip`).
`src/mtexto.s` ya lo hace (`mtexto` y `msalta`); `tools/prueba_mtexto.py` lo prueba en el emulador con todos los textos.

**Tamaño:** 3070 bytes de datos (guion, textos, nombres y tablas), más los 27 de `mnarg` y los 161 de código de `src/mtexto.s`. La
meta era bajar de 3 KB y quedan 2 bytes: cada línea nueva cuesta unos 15, así que para añadir una hay que quitar otra o subir el
tope. `python3 tools/mundo.py` avisa si se pasa.

**Grupos de textos** (uno detrás de otro; para llegar al número n se saltan n): `mnom` nombres de las 33 pantallas, `mobj` objetivos por
defecto, `mfal` fallos, `mpis` pistas, `mtip` tipos de coche, `mavi` avisos, `mtie` artículos de la armería.

**Tablas**

| Etiqueta | Qué es |
|---|---|
| `mord` (33) | calle * 16 + puesto en la calle, de izquierda a derecha. Bit 7: es un interior o una azotea, y los bits 0-5 dicen por qué pantalla se entra |
| `mpar` (33) | bits 0-4: parada (0-23) donde bajarse para llegar. Bit 7: hay un coche aparcado |
| `mparl` (24) | pantalla de cada parada. Parada = tramo / 2 |
| `mcon` (5) | dónde está Ray, la Jefa, el Cubano, el Capitán y Regina |
| `mtpr` (8) | armería: precio en cientos y qué se lleva, por artículo |
| `mmul` (5) | multa en cientos de cada tipo de fallo |

## 3. Los pasos

### Instantáneos: se hacen y se lee el siguiente

| Paso | Argumentos | Qué hace |
|---|---|---|
| `FIN` | cientos (bit 7: créditos) | misión cumplida: paga (más $100 por ronda), quita regla y cuadrilla, y muestra el aviso y la musiquilla unos 3 s |
| `HORA` | 0 noche, 1 atardecer, 2 día | se nota en la siguiente pantalla o el siguiente horizonte que se dibuje |
| `BUSCA` | 0-5 | pone la señal de búsqueda en ese valor |
| `REGLA` | bits | 1 `SIGILO`: si un enemigo de la cuadrilla se alerta, fallo. 2 `AGUA`: al caer al agua se pierde la última caja cogida. 0: ninguna |
| `GUARDIAS` | sitio + (a la vez - 1) * 64; clase * 16 + cuántos | deja vigilancia en esa pantalla. No se reponen. Solo hay una cuadrilla: la nueva sustituye a la anterior |
| `MARCA` | 0-7 | recuerda una decisión |
| `SI` | marca, salto | si la marca **no** está puesta, salta |
| `SALTA` | salto | salta. En `SALTA`, `SI` y `ELIGE` el salto se suma a la dirección del propio byte de salto |
| `DAR` | 0 balas (+24), 1 metralleta (50), 2 escopeta (20), 3 botiquín, 128+n: n cientos | a los dos jugadores |
| `CHARLA` | — | una línea que se oye **mientras se juega**: el paso siguiente empieza ya. Varias seguidas hacen cola; cada una tapa la fila 21 lo que tarda en leerse, con 1,5 s de objetivo entre una y otra. Una charla nueva o un fallo cortan la cola |
| `REPITE` | — | ronda más uno (hasta 9) y vuelta a `enc1` |

### Modales: paran el reloj de la misión

| Paso | Se cumple | Se ve |
|---|---|---|
| `TITULO` | a los 2,5 s o con el botón 1 | `n. TÍTULO` centrado, con la musiquilla. Quita regla, cuadrilla, charla e intentos, sortea `azar A` y `azar B` y es punto de control |
| `HABLA` | a los 25 + 2 * letras fotogramas (a 25 por segundo) o con el botón 1 | la línea entera. A pie el mundo se para; al volante se sigue conduciendo y el botón 1 no la salta |
| `ELIGE` (coste, salto) | palanca o flecha a un lado durante medio segundo, habiendo pasado antes por el centro. Izquierda: paga y sigue. Derecha: salta | las dos opciones. Mundo parado, sin límite de tiempo. Si no llega el dinero, aviso y sigue esperando. Siempre toca a pie |

### De juego

«En el sitio» quiere decir a pie y en la pantalla del paso. Todos fallan si te matan, te detienen o se acaba el reloj, si lo hay.

| Paso | Argumentos | Lo cumple | Además falla | Notas |
|---|---|---|---|---|
| `IR` | sitio | estar en el sitio | | si ya se está, se cumple al empezar |
| `ROBAR` | sitio + tipo * 64; sitio 63: cualquier coche | estar al volante de ese tipo, aparcado o robado en marcha | | el sitio solo es la pista |
| `LLEVAR` | sitio + tipo * 64 | bajarse en el sitio | | **no deja bajarse en otro lado ni cambiar de coche** («AÚN NO»): por eso no se puede perder |
| `COGER` | sitio + (cajas - 1) * 64 | coger las cajas 0 a n-1 de la ficha | | lo cogido se conserva al salir; con `AGUA`, caer devuelve la última |
| `ELIMINAR` | sitio + (a la vez - 1) * 64; clase * 16 + cuántos | tumbarlos a todos | | llegan de refresco hasta acabar la cuenta; se conserva al salir y volver |
| `AGUANTAR` | igual, sin cuántos | que el reloj llegue a 0 | | el reloj solo corre en el sitio; no paran de llegar |
| `USAR` | sitio + puesto * 64 (0-2 cajas de la ficha, 3 contacto); cuartos de segundo | mantener el botón 1 en el puesto | | soltar no pierde lo hecho; salir de la pantalla, sí |
| `SERVICIO` | 0 armería, 1 taller, 2 bailar | abrir el mostrador, repintar o tres pasos de baile | | **no hace falta comprar**: sin dinero también se cumple |
| `PERDER` | sitio + barras * 64 | señal igual o menor | | el sitio solo es la pista (taller o club); 63, ninguna |
| `EMBESTIR` | tipo * 16 + golpes | darle esos golpes al coche marcado (o a tiros desde el coche) | | el coche nunca se escapa del todo: corre 7 puntos menos que el tope del tuyo y, a más de 130 de distancia, 18 menos |
| `SEGUIR` | segundos | sumar esos segundos dentro de la franja | 6 s seguidos fuera (muy cerca o muy lejos), y 2 s más por intento fallido; la pista dice `¡FRENA!` (muy cerca) o `¡CORRE!` (se te va) | la franja es `oz` de 25 a 65 (`MCMIN`, `MCMAX`); el coche corre de 8 a 16 puntos menos que el tope del tuyo y cambia a cada tramo (`kseg`): hay que ir pendiente |
| `META` | puertas + segundos por puerta * 16 | cruzar las puertas | | una cada 2 tramos, en carriles alternos; fallar una no cuenta ni resta |
| `DERRIBAR` | cuántas | tumbar patrullas | | la señal no baja de 2 mientras dura |

Clases de enemigo: 0 guardia (pistola), 1 matón (puños, corre), 2 metralleta, 3 blindado (escopeta y chaleco), 4 jefe (cuántos = veces que
hay que tumbarlo; con dos jugadores no aumenta). Cuántos = 15: 2 + ronda / 2. Si solo hay una clase programada, que valga para todas: el guion no depende de ello.
Sin balas se pega con los puños, así que `ELIMINAR` siempre se puede acabar.

## 4. Estado, puntos de control y fallos

**Foto** (lo que se guarda en cada ●, mejor en un bloque seguido para copiarlo de una vez): paso (2 bytes), regla, hora, marcas,
cuadrilla (2), señal, dinero (4), arma, balas y balas de pistola de cada jugador (6), y dónde estás: a pie o al volante, pantalla,
tramo y tipo de coche. Se hace **antes** de empezar el paso, y no al repetirlo.

**Fallo** (0 muerte, 1 detención, 2 reloj, 3 visto, 4 se escapa):
1. Aviso `mfal` y pantalla parada un momento.
2. Se resta `mmul` (muerte $100, detención $200, lo demás nada; nunca por debajo de 0) **del dinero de la foto**.
3. Se recupera la foto, vida entera, 12 balas de pistola como mínimo e intentos + 1 (hasta 4).
4. Se vuelve a cargar la pantalla o la carretera y empieza el paso. A pie se aparece en x = 60, apartado de cajas y puertas.
5. Con cada intento fallido (`mrep`, hasta 4) los enemigos descansan 8 fotogramas más entre disparos y avisan 2 más antes de cada uno
   (`src/lucha.s`), además de los 5 s de reloj. `AGUANTAR` y `SEGUIR` piden 3 s menos por intento (8 como poco; `mmen`), `SEGUIR` perdona 2 s más fuera de la
   franja y `DERRIBAR` pide una patrulla menos (queda una). Se quita al pasar el punto de control. Antes el asedio **se alargaba** 5 s con cada muerte.

En las misiones de `REGLA` 1 (sigilo) el guardia ve a 62 puntos, no a 90, y su ronda no se acerca a menos de 82 de donde se entra: en la
entrada se puede esperar mirando cómo anda, también con dos jugadores. Cuando ve a alguien se para y suena, y tarda 0,64 s en dar la alarma
(0,44 s fuera del sigilo) y 0,16 s más por intento fallido: da tiempo a quitarse. Al repetir hay un guardia menos (queda uno).

Si alguien está caído cuando se cumple el paso o empieza un diálogo, se levanta con dos corazones (`enpie`): lo ganado no se repite.

Comprar en la armería copia dinero y armas a la foto: lo comprado no se pierde al fallar.

**Por qué no hay misión sin salida.** Toda calle tiene un coche y un camino a pie hasta él; la pista lleva de cualquier pantalla a
cualquier otra; `LLEVAR` no deja quedarse sin el coche; `SERVICIO` no exige dinero; la señal siempre se puede bajar bailando, que es
gratis; y con el reloj a 0 se repite con más tiempo. `tools/mundo.py aguanta` lo prueba (apartado 9).

## 5. Pista y reloj automático

**Sitio del paso:** el del argumento; en `SERVICIO`, armería → ARMAS, taller → HAB3, bailar → CLUB.

**Al volante:** sin sitio, nada. Si `tramo/2` es la parada del sitio, o ya se ha pasado sin salir del distrito, `¡FRENA!` (al bajarse se vuelve a la parada
del sitio; `mllega` y `paref`); si no, `d KM`, con d = (2 * parada - tramo) módulo 48.

**A pie**, lo primero que se cumpla:
1. En el sitio: nada (en `ROBAR`, `COCHE`). El motor puede poner ahí una flecha hacia la caja o el puesto.
2. La pantalla actual está en el camino de entrada al sitio: `PUERTA`, o `SUBE` si es la azotea.
3. Se está en un interior: `SAL`; en la azotea, `BAJA`.
4. Misma calle: `n >` o `< n`, las pantallas que faltan.
5. Hay coche aquí: `COCHE`. Si no, `< COCHE` o `COCHE >` hacia el más cercano (empate: izquierda).

En `EMBESTIR`, `SEGUIR`, `META`, `DERRIBAR` y sin sitio, a pie se aplican solo 3 y 5.

**Reloj automático:** a pie y en la misma calle, 16 s; si no, 2,5 s por tramo (d * 2 + d / 2, sin decimales), y 12 s más si se está a pie.
Se le suma el margen menos 2 s por ronda (6 como mínimo) y 5 s por intento fallido; tope 250.

**Número de la derecha:** el reloj; sin reloj, en `USAR`, los segundos que quedan de mantener el botón.

**Una sola línea para todo** (fila 163): manda el aviso corto (`mtmr`), luego lo que diga el motor (aviso, diálogo, charla) y luego el objetivo.
Al entrar en una pantalla y al acabar un diálogo se lee primero el objetivo (1,2 s). Luego, delante de una puerta o de un coche, la oferta
(`BOTÓN 1: ...`) se turna con él: 2,4 s y 1,6 s (`ofrece`,
`src/mundo.s`). El texto se rehace en `mbuf` en un fotograma y se pinta entero en la página oculta en los dos siguientes (`pinpen`,
`src/foot.s`): nunca se ve medio texto de cada. Donde hay cuadrilla no se ofrece hablar, en `AGUANTAR` no se ofrece el coche, y recoger balas para el arma que ya se lleva no pone aviso:
tapaba el contador en plena pelea. `showmsg` hay que llamarlo en todos los fotogramas; con el mundo parado, `msgya` pinta las
dos páginas de una vez; quien borre las páginas pone `lpp` a 0.

## 6. Quién avisa al motor

| Suceso (`Motor`) | Dónde ocurre hoy |
|---|---|
| `pantalla(l)` | `loadscene`, al acabar de cargar |
| `al_volante(tipo)` | `steal`, y el robo en marcha |
| `puede_bajar`, `puede_cambiar` | antes de `footenter` en `drivelogic` y antes del robo en marcha |
| `tramo` | `seg` cambia |
| `senal` | cualquier cambio de `sig` |
| `caja(i)` | recogida de cajas |
| `baja` | `EVKO` |
| `visto` | `galerta`, con `REGLA` 1. Disparar en esa pantalla también alerta |
| `agua` | caída por un hueco con agua |
| `boton` | botón 1 mantenido en el puesto |
| `usa_servicio`, `compra`, `pinta` | puertas de servicio `$80`-`$82` |
| `golpe`, `puerta`, `patrulla`, `distancia` | objetos de la carretera |
| `segundo` | 50 campos |
| `fallo(0)`, `fallo(1)` | `caught`: vida a 0 o detenido |

`tools/mundo.py traza N` escribe los sucesos de la misión N y la fila 21 que debe verse detrás de cada uno: sirve para comparar.

## 7. Dinero

Se empieza con $350. Sin gastar nada se llega al final con unos $9700; el tope es $9999.
Armería: balas $100, metralleta $400, escopeta $600, botiquín $100. Repintar: $200 (con menos, «te lo pinto por lo que lleves»).

## 8. Lo que las misiones piden a las pantallas

Los coches son los que usan las pistas y `ROBAR`: si una pantalla no puede llevar el suyo, hay que cambiar `COCHES` en
`tools/mundo.py` y pasar el comprobador. Las cajas se numeran 0, 1 y 2, en el orden de la ficha.

<!-- pantallas: lo escribe tools/mundo.py docs -->
| Pantalla | Coche | Sitios de caja | Enemigos | Para qué |
|---|---|---|---|---|
| CEN1 | deportivo |  | guardia | CERCO: pelea |
| CEN2 | furgoneta |  | guardia | EL BANCO: pelea |
| CEN3 | patrulla |  |  |  |
| CEN5 |  | 3 | guardia | LA ANTENA: mantener botón en caja 0; LA ANTENA: mantener botón en caja 1; LA ANTENA: mantener botón en caja 2; LA ANTENA: pelea |
| CEN6 |  | 3 | matón, metralleta | EMBOSCADA: pelea; EMBOSCADA: mantener botón en caja 2; EMBOSCADA: coger 2 |
| PLA1 | deportivo |  |  |  |
| DESP |  | 1 | guardia | LA CAJA FUERTE: vigilancia; LA CAJA FUERTE: mantener botón en caja 0 |
| PUE1 | taxi | 3 |  | CARGA: mantener botón en caja 2 |
| PUE3 | furgoneta |  |  |  |
| NAVE |  | 3 | guardia | LA CINTA: vigilancia; LA CINTA: mantener botón en caja 2 |
| BARCO |  | 3 | blindado, guardia | CARGA: vigilancia; CARGA: coger 3; CERCO: vigilancia; CERCO: mantener botón en caja 2 |
| HAB1 | taxi |  |  |  |
| HAB2 | furgoneta |  |  |  |
| HAB3 | deportivo |  |  |  |
| HAB4 | deportivo |  | matón | DEUDAS: pelea |
| AER1 | taxi |  |  |  |
| AER2 |  |  | metralleta | LA AVIONETA: pelea |
| PAN1 |  | 3 |  | EL PANTANO: coger 3 |
| PAN2 | furgoneta | 3 | matón | EL PANTANO: vigilancia; EL PANTANO: coger 3; EL PANTANO: mantener botón en caja 0 |
| FAR1 | deportivo |  |  |  |
| FAR3 | taxi |  |  |  |
| FAR4 | deportivo |  | guardia | LA MANSIÓN: pelea |
| YATE |  | 3 | guardia | EL YATE: pelea; EL YATE: mantener botón en caja 2; EL YATE: coger 3 |
| SALON |  |  | jefe, metralleta | LA MANSIÓN: pelea |
<!-- fin de pantallas -->

- `NAVE` caja 2: la grabadora, en la planta alta. `PUE1` caja 2: el mando de la grúa, en lo alto. `CEN6` caja 2: el obrero, arriba.
- `CEN5` cajas 0, 1 y 2: las antenas, con los huecos en medio. `YATE` caja 2: el Capitán, en la cubierta alta.
- `BARCO`: una caja en cada altura. `PAN1`: cada caja detrás de un hueco, con agua.
- `HAB4`: los puestos de enemigo, en la pasarela de arriba. `YATE` y `CEN6`: repartidos por las alturas.
- Toda parada necesita al menos la caja 0 y un puesto de enemigo, por los encargos.

## 9. Pruebas

| Orden | Qué hace |
|---|---|
| `python3 tools/mundo.py` | compila y comprueba: anchos, letras, pantallas, coches, marcas, situaciones repetidas, y que la pista lleve de las 33 pantallas a las 33 |
| `… simula` | juega la historia entera y cada misión por todos sus caminos, con uno y dos jugadores y con uno un 35 % más lento; dice cuánto sobra en cada reloj |
| `… aguanta` | en cada paso de cada camino, 15 estropicios (morir, detenido, visto, irse, pasarse, bajarse, otro coche, sin balas, sin dinero, cinco barras, dormirse…) y comprueba que se acaba |
| `… docs` | reescribe las tablas y el guion de este documento |
| `… traza N` | apartado 6 |
| `python3 tools/prueba_mtexto.py` | `src/mtexto.s` en el emulador |
| `tools/duelo_motor.py [-n sucesos] [-s semilla] [--partidas N]` | `src/mision.s` contra la clase `Motor`, suceso a suceso, en partidas al azar |
| `tools/pruebas_mision.py [filtro]` | en el juego: `gana_NN` y `repite_NN` de cada misión y encargo, ciudad, servicios, textos, sigilo y ritmo |
| `tools/historia.py [-m N] [-2] [-t] [-e izq\|der\|azar] [-s semilla] [--modo floppy]` | un jugador automático (`tools/jugador.py`) juega la historia entera desde la portada con los mandos, sin escribir en la memoria |
| `tools/traviesos.py [-p persona,…] [-n N] [-s semilla] [-2\|-t] [-m hasta] [-d desde]` | siete jugadores imperfectos (`tools/personas.py`: normal, torpe, impaciente, desastre, seco, nervioso, caos) juegan la historia y los encargos; un vigía mira cada 20 s que código, almacén y pila sigan intactos, y a los 900 s sin avanzar se da por atascado |
| `tools/diario.py [-p persona] [-s semilla] [-m hasta] [--fotos SEG]` | cronómetro: qué hace el jugador minuto a minuto, con hojas de capturas en `build/t/diario` |
| `tools/bot.py [block\|floppy] [N]` | lo mismo, con una captura de cada pantalla en `build/t/bot` |

Las cuatro primeras prueban solo **los datos**; las demás juegan en el emulador con la ciudad y la carretera de verdad. Ninguna sustituye al Apple.

## 10. Guion

● = punto de control. En cursiva, el objetivo por defecto. Los bytes son direcciones dentro de `mguion`.

<!-- guion: lo escribe tools/mundo.py docs -->

#### 1. PRIMER GOLPE

Dificultad 1 de 10 · unos 53 s · conducir, andar, baile  
**Situación:** Robas el coche equivocado y te presentas con él ante su dueña.  
**Giro:** El coche era de la Jefa del club y la policía te ha seguido: hay que bailar para despistarla.  
**Decisión:** Devolverle el coche (la metralleta ahora, y su portero en LA MANSIÓN) o quedártelo ($300).

| Byte | Paso | Texto |
|---|---|---|
| 0000 | TITULO | PRIMER GOLPE |
| 0009 | HORA noche |  |
| 000B | HABLA | RAY: ¡EH! SOY RAY, DE VICE RADIO. |
| 001A | CHARLA | RAY: ROBA ESE COCHE. LUEGO TE CUENTO. |
| 002B | **●** ROBAR deportivo (hay uno en CEN1) | ROBA EL COCHE: BOTÓN 1 |
| 0035 | CHARLA | RAY: TURBO: BOTÓN 0. DE NADA. |
| 0043 | **●** LLEVAR deportivo a PLA2 | *LLÉVALO AL CLUB* |
| 0045 | **●** IR CLUB | *VE AL CLUB* |
| 0047 | HABLA | JEFA: BONITO COCHE. ES EL MÍO. |
| 0054 | HABLA | JEFA: Y TRAES A LA POLICÍA. ¡BAILA! |
| 0061 | BUSCA 2 barras |  |
| 0063 | **●** SERVICIO bailar | BAILA EN LA PISTA |
| 006D | ELIGE coste $0, salto 42 → 0099 | < DEVOLVER EL COCHE     QUEDÁRTELO > |
| 0082 | MARCA 0 (devolviste el coche a la Jefa) |  |
| 0084 | HABLA | JEFA: ¡Y CON MODALES! TOMA ESTO. |
| 0095 | DAR metralleta |  |
| 0097 | SALTA 15 → 00A7 |  |
| 0099 | HABLA | JEFA: YO ME LO APUNTO TODO. |
| 00A5 | DAR $300 |  |
| 00A7 | FIN $300 |  |

#### 2. LA CINTA

Dificultad 3 de 10 · unos 164 s · andar, conducir, sigilo, huida  
**Situación:** Entrar de noche en la nave sin que te vean y salir con la policía detrás.  
**Giro:** Regina lo sabía: te estaba grabando ella a ti.  
**Decisión:** Copiar la cinta (ocho segundos más con los guardias cerca, pero dos barras) o llevarte la original (al momento, cuatro barras; en LA ANTENA ahorra la mitad del asedio).

| Byte | Paso | Texto |
|---|---|---|
| 00A9 | TITULO | LA CINTA |
| 00AC | HABLA | RAY: REGINA HA COMPRADO A LA POLICÍA. |
| 00B6 | HABLA | RAY: HAY UNA CINTA QUE LO CUENTA TODO. |
| 00C6 | **●** IR PUE3 | *VE A LA ADUANA* |
| 00C8 | REGLA sigilo |  |
| 00CA | GUARDIAS NAVE: 2 guardia, de 1 en 1 |  |
| 00CD | CHARLA | RAY: POR LA ESPALDA: BOTÓN 1. CHSSS. |
| 00DE | **●** IR NAVE | *VE A LA NAVE 04* |
| 00E0 | USAR NAVE, sitio caja 2, 1 s | BUSCA LA CINTA |
| 00EA | ELIGE coste $0, salto 32 → 010C | < COPIAR LA CINTA     ROBAR LA CINTA > |
| 00FA | USAR NAVE, sitio caja 2, 8 s | COPIA LA CINTA: NO SUELTES |
| 0108 | BUSCA 2 barras |  |
| 010A | SALTA 5 → 0110 |  |
| 010C | MARCA 1 (te llevaste la cinta original) |  |
| 010E | BUSCA 4 barras |  |
| 0110 | REGLA ninguna |  |
| 0112 | HABLA | REGINA: SONRÍE. YO TAMBIÉN GRABO. |
| 0124 | **●** ROBAR cualquier coche | *ROBA UN COCHE* |
| 0126 | CHARLA | RAY: ¡AL FARO! LA ANTENA ES MÍA. CASI. |
| 0136 | HORA atardecer |  |
| 0138 | **●** IR FAR1 | *VE AL FARO* |
| 013A | BUSCA 0 barras |  |
| 013C | HABLA | RAY: SE LA OYE COMPRAR MEDIA CIUDAD. |
| 014E | HABLA | RAY: LA OTRA MEDIA YA ERA SUYA. |
| 015C | FIN $300 |  |

#### 3. DEUDAS

Dificultad 4 de 10 · unos 146 s · andar, huida, conducir, compras, combate  
**Situación:** Recuperar el taxi que el Cubano perdió al dominó, estrenar la armería y tiroteo en el piso alto del motel.  
**Giro:** El moroso ya no debe nada al Cubano: Regina ha comprado su deuda.  
**Decisión:** Perdonar a Tito (volverá en EMBOSCADA) o cobrarle $400.

| Byte | Paso | Texto |
|---|---|---|
| 015E | TITULO | DEUDAS |
| 0163 | HORA día |  |
| 0165 | HABLA | CUBANO: PERDÍ MI TAXI AL DOMINÓ. |
| 0178 | **●** ROBAR taxi (hay uno en FAR3) | *ROBA UN TAXI* |
| 017A | CHARLA | DUEÑO: ¡MI TAXI! ¡POLICÍA! |
| 0186 | BUSCA 3 barras |  |
| 0188 | **●** LLEVAR taxi a HAB1 · reloj: viaje + 35 s | *LLÉVALO A LA CALLE 8* |
| 018B | HABLA | CUBANO: TITO ME DEBE $800. O ERAN 80. |
| 01A0 | HABLA | CUBANO: TOMA $400 Y VE A LA ARMERÍA. |
| 01B2 | DAR $400 |  |
| 01B4 | **●** SERVICIO armería | *VE A LA ARMERÍA* |
| 01B6 | **●** ELIMINAR HAB4: 4 matón, de 2 en 2 | ECHA A LOS MATONES: # |
| 01C5 | HABLA | TITO: ¡REGINA HA COMPRADO MI DEUDA! |
| 01D2 | ELIGE coste $0, salto 42 → 01FE | < PERDONAR A TITO     COBRARLE $400 > |
| 01E7 | MARCA 2 (perdonaste a Tito) |  |
| 01E9 | HABLA | TITO: TE DEBO UNA. A TI Y A ONCE MÁS. |
| 01FC | SALTA 17 → 020E |  |
| 01FE | DAR $400 |  |
| 0200 | HABLA | TITO: ERA PARA MI PEZ... |
| 020E | FIN $300 |  |

#### 4. OCEAN DRIVE

Dificultad 3 de 10 · unos 100 s · andar, carrera, conducir, baile  
**Situación:** Carrera desde la Habana hasta la costa, cruzando puertas contra el reloj.  
**Giro:** El rival al que has ganado era la policía.  
**Decisión:** Apostar $300 (se cobran $600) o correr por deporte.

| Byte | Paso | Texto |
|---|---|---|
| 0210 | TITULO | OCEAN DRIVE |
| 021A | HORA atardecer |  |
| 021C | HABLA | CAPITÁN: ¿CARRERA? EN BARCO ME MAREO. |
| 022C | ELIGE coste $300, salto 21 → 0243 | < APOSTAR $300         POR DEPORTE > |
| 0241 | MARCA 3 (apostaste en la carrera) |  |
| 0243 | **●** ROBAR deportivo (hay uno en HAB3) | *ROBA UN DEPORTIVO* |
| 0245 | **●** META 12 puertas, +4 s cada una · reloj: 25 s | *CRUZA LAS PUERTAS: n* |
| 0248 | **●** IR PLA1 | APARCA EN OCEAN DRIVE |
| 0259 | HABLA | CAPITÁN: ¡GANAS! EL OTRO ERA POLICÍA. |
| 0267 | BUSCA 3 barras |  |
| 0269 | **●** PERDER hasta 0 barras (pista: CLUB) | VE AL CLUB Y BAILA |
| 0276 | SI marca 3 (apostaste en la carrera); si no, salta 3 → 027B |  |
| 0279 | DAR $600 |  |
| 027B | FIN $400 |  |

#### 5. CARGA

Dificultad 5 de 10 · unos 112 s · andar, conducir, plataformas  
**Situación:** Trepar por la grúa y por las tres alturas del carguero, bajo fuego, a por las cajas.  
**Giro:** Las cajas llevan patitos de goma con micrófono, y el barco zarpa contigo dentro.  
**Decisión:** Tirar los patitos al mar (Regina se queda sorda: un guardia menos en LA CAJA FUERTE) o venderlos por $500.

| Byte | Paso | Texto |
|---|---|---|
| 027D | TITULO | CARGA |
| 0281 | HORA noche |  |
| 0283 | **●** IR PLA4 | *VE AL PASEO* |
| 0285 | HABLA | CAPITÁN: HAY 3 CAJAS EN EL CARGUERO. |
| 0293 | HABLA | CAPITÁN: SUBE TÚ. YO VIGILO EL SUELO. |
| 02A2 | **●** USAR PUE1, sitio caja 2, 2 s | MANEJA LA GRÚA |
| 02AD | GUARDIAS BARCO: 4 guardia, de 2 en 2 |  |
| 02B0 | **●** COGER 3 cajas en BARCO | *COGE LAS CAJAS: n* |
| 02B2 | HABLA | CAPITÁN: ¿PATITOS CON MICRO? ¡CUAC! |
| 02C3 | ELIGE coste $0, salto 43 → 02F0 | < TIRARLOS AL MAR    VENDERLOS: $500 > |
| 02DB | MARCA 4 (tiraste los patitos al mar) |  |
| 02DD | HABLA | REGINA: ¿HOLA? SOLO OIGO PECES. |
| 02EE | SALTA 14 → 02FD |  |
| 02F0 | DAR $500 |  |
| 02F2 | HABLA | REGINA: TE OIGO MASTICAR. |
| 02FD | **●** IR PUE2 · reloj: 12 s | ¡ZARPA! VE _ |
| 0307 | FIN $400 |  |

#### 6. EL SOPLÓN

Dificultad 4 de 10 · unos 97 s · seguir, embestir, conducir  
**Situación:** Seguir un taxi sin asustarlo y, cuando te descubre, embestirlo hasta pararlo.  
**Giro:** El soplón es el becario de Ray.  
**Decisión:** Soltarlo (en LA AVIONETA te regala quince segundos) o entregarlo por $400.

| Byte | Paso | Texto |
|---|---|---|
| 0309 | TITULO | EL SOPLÓN |
| 030F | HORA día |  |
| 0311 | HABLA | RAY: ALGUIEN LE CUENTA TODO A REGINA. |
| 0321 | HABLA | RAY: VA EN TAXI. SÍGUELO DE LEJOS. |
| 0333 | **●** ROBAR cualquier coche | *ROBA UN COCHE* |
| 0335 | **●** SEGUIR 20 s | *SÍGUELO DE LEJOS: n* |
| 0337 | CHARLA | RAY: ¡TE HA VISTO! ¡Y ES MI BECARIO! |
| 0347 | **●** EMBESTIR taxi, 4 golpes · reloj: 60 s | *EMBÍSTELO: n* |
| 034A | **●** IR FAR3 | *VE AL PUENTE* |
| 034C | HABLA | BECARIO: ¡RAY PAGA EN PEGATINAS! |
| 035E | ELIGE coste $0, salto 37 → 0385 | < SOLTARLO        ENTREGARLO: $400 > |
| 0371 | MARCA 5 (soltaste al becario) |  |
| 0373 | HABLA | BECARIO: ¡TE DEBO UNA PEGATINA! |
| 0383 | SALTA 3 → 0387 |  |
| 0385 | DAR $400 |  |
| 0387 | FIN $300 |  |

#### 7. EL BANCO

Dificultad 6 de 10 · unos 150 s · combate, huida, conducir, compras  
**Situación:** Aguantar el asedio del banco, huir en el furgón blindado con cuatro barras y repintarlo.  
**Giro:** La caja está vacía: hay una nota de Regina. El botín es el propio furgón.  
**Decisión:** Sobornar al cajero (la mitad de asedio) o entrar a tiros.

| Byte | Paso | Texto |
|---|---|---|
| 0389 | TITULO | EL BANCO |
| 038E | HABLA | JEFA: EL BANCO GUARDA EL LIBRO NEGRO. |
| 03A0 | HABLA | JEFA: ENTRA, SALUDA Y CORRE. |
| 03AD | **●** IR CEN2 | *VE AL BANCO* |
| 03AF | ELIGE coste $300, salto 27 → 03CC | < SOBORNAR: $300     ENTRAR A TIROS > |
| 03C6 | **●** AGUANTAR CEN2: guardia, de 2 en 2 · reloj: 20 s | *AGUANTA SIN SALIR* |
| 03CA | SALTA 5 → 03D0 |  |
| 03CC | **●** AGUANTAR CEN2: guardia, de 2 en 2 · reloj: 40 s | *AGUANTA SIN SALIR* |
| 03D0 | HABLA | NOTA: TARDE. BESOS, REGINA. |
| 03DE | BUSCA 4 barras |  |
| 03E0 | **●** ROBAR furgoneta (hay uno en CEN2) | *ROBA UNA FURGONETA* |
| 03E2 | **●** PERDER hasta 0 barras (pista: HAB3) | PÍNTALO EN EL TALLER |
| 03EE | HABLA | JEFA: ¿SIN LIBRO? ¡PERO CON FURGÓN! |
| 0402 | FIN $500 |  |

#### 8. LA ANTENA

Dificultad 6 de 10 · unos 104 s · conducir, andar, plataformas  
**Situación:** Saltar de azotea en azotea para enderezar tres antenas antes de que acabe el tiempo.  
**Giro:** La azotea también es de Regina, y manda a la policía a cobrar el alquiler.  
**Decisión:** Bajar ya o quedarte a emitir la cinta ($600; con la original, la mitad de tiempo).

| Byte | Paso | Texto |
|---|---|---|
| 0404 | TITULO | LA ANTENA |
| 0408 | HORA noche |  |
| 040A | HABLA | RAY: ¡ME HAN TORCIDO LAS ANTENAS! |
| 0418 | HABLA | RAY: SOLO ME OYEN EN MARTE. |
| 0425 | **●** IR CEN4 | *VE AL CALLEJÓN* |
| 0427 | **●** USAR CEN5, sitio caja 0, 2 s · reloj: 50 s | GIRA LA ANTENA 1 |
| 0431 | USAR CEN5, sitio caja 1, 2 s · reloj: sigue | GIRA LA ANTENA 2 |
| 043C | USAR CEN5, sitio caja 2, 2 s · reloj: sigue | GIRA LA ANTENA 3 |
| 0447 | HABLA | REGINA: ESA AZOTEA ES MÍA. TÚ, CASI. |
| 0459 | BUSCA 3 barras |  |
| 045B | ELIGE coste $0, salto 20 → 0471 | < BAJAR YA     EMITIR LA CINTA: $600 > |
| 046F | SALTA 16 → 0480 |  |
| 0471 | SI marca 1 (te llevaste la cinta original); si no, salta 7 → 047A |  |
| 0474 | **●** AGUANTAR CEN5: guardia, de 1 en 1 · reloj: 15 s | *AGUANTA SIN SALIR* |
| 0478 | SALTA 5 → 047E |  |
| 047A | **●** AGUANTAR CEN5: guardia, de 1 en 1 · reloj: 30 s | *AGUANTA SIN SALIR* |
| 047E | DAR $600 |  |
| 0480 | **●** IR RADIO · reloj: 30 s | *VE A VICE RADIO* |
| 0483 | BUSCA 0 barras |  |
| 0485 | FIN $400 |  |

#### 9. LA CAJA FUERTE

Dificultad 5 de 10 · unos 76 s · conducir, sigilo  
**Situación:** La Jefa te contrata para robarle a ella: su despacho lo vigila la gente de Regina.  
**Giro:** En la caja hay un sobre: Regina y la Jefa son hermanas.  
**Decisión:** No abrirlo ($400 de la Jefa) o abrirlo (en LA MANSIÓN, Regina ya no se levantará para el segundo asalto).

| Byte | Paso | Texto |
|---|---|---|
| 0487 | TITULO | LA CAJA FUERTE |
| 048F | HABLA | JEFA: ROBA MI CAJA FUERTE. SÍ, LA MÍA. |
| 04A0 | HABLA | JEFA: LA VIGILA REGINA. TENGO SEGURO. |
| 04B0 | **●** IR PLA2 | *VE AL CLUB* |
| 04B2 | REGLA sigilo |  |
| 04B4 | SI marca 4 (tiraste los patitos al mar); si no, salta 6 → 04BC |  |
| 04B7 | GUARDIAS DESP: 1 guardia, de 1 en 1 |  |
| 04BA | SALTA 4 → 04BF |  |
| 04BC | GUARDIAS DESP: 2 guardia, de 1 en 1 |  |
| 04BF | **●** USAR DESP, sitio caja 0, 6 s | DESPACHO: ABRE LA CAJA |
| 04CD | HABLA | JEFA: ¿HAY UN SOBRE? NO LO ABRAS. |
| 04DC | ELIGE coste $0, salto 35 → 0501 | < NO ABRIRLO               ABRIRLO > |
| 04ED | HABLA | JEFA: GRACIAS. TOMA, DEL SEGURO. |
| 04FD | DAR $400 |  |
| 04FF | SALTA 16 → 0510 |  |
| 0501 | MARCA 7 (abriste el sobre) |  |
| 0503 | HABLA | SOBRE: TU HERMANA, REGINA. |
| 0510 | **●** IR PLA2 | SAL A LA CALLE |
| 0517 | FIN $300 |  |

#### 10. LA AVIONETA

Dificultad 7 de 10 · unos 122 s · andar, conducir, combate  
**Situación:** Cruzar media ciudad contra el reloj y tomar el hangar antes de que despegue.  
**Giro:** El contable no sabe pilotar: se alegra de verte. Y ha tirado el libro al pantano.  
**Decisión:** Protegerlo de la gente de Regina ($500) o dejarlo ahí.

| Byte | Paso | Texto |
|---|---|---|
| 0519 | TITULO | LA AVIONETA |
| 051F | HORA atardecer |  |
| 0521 | HABLA | RAY: ¡EL CONTABLE DE REGINA SE FUGA! |
| 052F | **●** ROBAR cualquier coche | *ROBA UN COCHE* |
| 0531 | SI marca 5 (soltaste al becario); si no, salta 23 → 054A |  |
| 0534 | CHARLA | BECARIO: ¡TENGO SUS LLAVES! |
| 0545 | **●** IR AER1 · reloj: viaje + 35 s | *VE AL AEROPUERTO* |
| 0548 | SALTA 4 → 054D |  |
| 054A | **●** IR AER1 · reloj: viaje + 20 s | *VE AL AEROPUERTO* |
| 054D | IR AER2 · reloj: sigue | *VE AL HANGAR* |
| 0550 | **●** ELIMINAR AER2: 3 metralleta, de 2 en 2 | *ACABA CON ELLOS: n* |
| 0553 | HABLA | CONTABLE: ¡GRACIAS! NO SÉ PILOTAR. |
| 0566 | HABLA | CONTABLE: TIRÉ EL LIBRO AL PANTANO. |
| 0578 | ELIGE coste $0, salto 27 → 0595 | < PROTEGERLO: $500      DEJARLO AHÍ > |
| 058F | **●** AGUANTAR AER2: metralleta, de 2 en 2 · reloj: 20 s | *AGUANTA SIN SALIR* |
| 0593 | DAR $500 |  |
| 0595 | FIN $400 |  |

#### 11. EL PANTANO

Dificultad 4 de 10 · unos 77 s · andar, conducir, plataformas  
**Situación:** Buscar bultos por pasarelas rotas, los últimos con dos matones detrás: si te caes, se te escapa el último.  
**Giro:** Uno de los bultos hace tic tac.  
**Decisión:** Darle el libro a Ray (escopeta) o vendérselo a Regina ($600... y una patrulla de regalo).

| Byte | Paso | Texto |
|---|---|---|
| 0597 | TITULO | EL PANTANO |
| 059D | HORA día |  |
| 059F | **●** IR PAN1 | *VE AL PANTANO* |
| 05A1 | REGLA agua |  |
| 05A3 | **●** COGER 3 cajas en PAN1 | *COGE LAS CAJAS: n* |
| 05A5 | CHARLA | RAY: ¡FALTA MEDIO LIBRO! SIGUE. |
| 05B4 | GUARDIAS PAN2: 2 matón, de 1 en 1 |  |
| 05B7 | **●** COGER 3 cajas en PAN2 | *COGE LAS CAJAS: n* |
| 05B9 | HABLA | RAY: ¿UNA HACE TIC TAC? ¡ESA NO ES! |
| 05CB | **●** USAR PAN2, sitio caja 0, 1 s · reloj: 20 s | TÍRALO _ |
| 05D4 | HABLA | RAY: ERA LA CABAÑA DE REGINA. ¡OLÉ! |
| 05E2 | ELIGE coste $0, salto 18 → 05F6 | < EL LIBRO, A RAY    A REGINA: $600 > |
| 05F2 | DAR escopeta |  |
| 05F4 | SALTA 18 → 0607 |  |
| 05F6 | DAR $600 |  |
| 05F8 | HABLA | REGINA: GRACIAS. SALUDA A LA POLICÍA. |
| 0603 | BUSCA 3 barras |  |
| 0605 | **●** PERDER hasta 0 barras | *DESPISTA A LA POLICÍA* |
| 0607 | FIN $300 |  |

#### 12. EMBOSCADA

Dificultad 7 de 10 · unos 124 s · conducir, andar, combate, plataformas  
**Situación:** Oleadas en la obra de noche, a tres alturas, y la grúa se viene abajo.  
**Giro:** Regina no pensaba ir. Si perdonaste a Tito, aparece él con una escopeta (y su pez).  
**Decisión:** Salvar al obrero o coger el dinero, con la grúa cayendo.

| Byte | Paso | Texto |
|---|---|---|
| 0609 | TITULO | EMBOSCADA |
| 0611 | HORA noche |  |
| 0613 | HABLA | REGINA: HABLEMOS EN LA OBRA. |
| 0621 | HABLA | REGINA: Y TRAE CASCO. |
| 062B | **●** IR CEN6 | *VE A LA OBRA* |
| 062D | HABLA | REGINA: YO NO PENSABA IR, CLARO. |
| 063C | **●** ELIMINAR CEN6: 4 matón, de 2 en 2 | *ACABA CON ELLOS: n* |
| 063F | SI marca 2 (perdonaste a Tito); si no, salta 20 → 0655 |  |
| 0642 | HABLA | TITO: ¡YO TE CUBRO! ¡Y MI PEZ! |
| 064E | DAR escopeta |  |
| 0650 | **●** ELIMINAR CEN6: 3 metralleta, de 2 en 2 | *ACABA CON ELLOS: n* |
| 0653 | SALTA 4 → 0658 |  |
| 0655 | **●** ELIMINAR CEN6: 5 metralleta, de 2 en 2 | *ACABA CON ELLOS: n* |
| 0658 | HABLA | OBRERO: ¡SE CAE LA GRÚA! |
| 0664 | ELIGE coste $0, salto 47 → 0695 | < SALVAR AL OBRERO   COGER EL DINERO > |
| 0677 | **●** USAR CEN6, sitio caja 2, 2 s · reloj: 25 s | SUELTA AL OBRERO |
| 0681 | HABLA | OBRERO: ¡GRACIAS! TOMA MI CASCO. |
| 0691 | DAR botiquín |  |
| 0693 | SALTA 14 → 06A2 |  |
| 0695 | **●** COGER 2 cajas en CEN6 · reloj: 25 s | COGE EL DINERO: # |
| 06A0 | DAR $600 |  |
| 06A2 | **●** IR CEN3 · reloj: 12 s | ¡CORRE! |
| 06AA | FIN $500 |  |

#### 13. EL YATE

Dificultad 6 de 10 · unos 148 s · huida, conducir, andar, combate, plataformas  
**Situación:** Huir en una patrulla robada y asaltar el yate por sus dos alturas.  
**Giro:** Regina escapa en helicóptero... con Ray.  
**Decisión:** Soltar al Capitán (en CERCO marea al helicóptero) o coger el oro ($700).

| Byte | Paso | Texto |
|---|---|---|
| 06AC | TITULO | EL YATE |
| 06B1 | HORA atardecer |  |
| 06B3 | HABLA | JEFA: REGINA DA UNA FIESTA EN SU YATE. |
| 06C4 | HABLA | JEFA: SOLO ENTRA LA POLICÍA. PUES ESO. |
| 06D0 | **●** ROBAR patrulla (hay uno en CEN3) | *ROBA UNA PATRULLA* |
| 06D2 | BUSCA 0 barras |  |
| 06D4 | CHARLA | CENTRAL: ¿QUIÉN LLEVA ESE COCHE? |
| 06E8 | CHARLA | CENTRAL: ¡ES ROBADO! ¡Y SIN MI CAFÉ! |
| 06FB | BUSCA 3 barras |  |
| 06FD | **●** LLEVAR patrulla a FAR2 | *LLÉVALO A LA MARINA* |
| 06FF | **●** ELIMINAR YATE: 6 guardia, de 2 en 2 | *ACABA CON ELLOS: n* |
| 0702 | HABLA | CAPITÁN: ¡SÁCAME DE AQUÍ! ¡ME MAREO! |
| 0713 | ELIGE coste $0, salto 30 → 0733 | < SOLTAR AL CAPITÁN    COGER EL ORO > |
| 0726 | **●** USAR YATE, sitio caja 2, 4 s · reloj: 25 s | SUELTA AL CAPITÁN |
| 072F | MARCA 6 (salvaste al Capitán) |  |
| 0731 | SALTA 12 → 073E |  |
| 0733 | **●** COGER 3 cajas en YATE · reloj: 25 s | COGE EL ORO: # |
| 073C | DAR $700 |  |
| 073E | HABLA | REGINA: ¡ME VOY VOLANDO! ¡Y CON RAY! |
| 074D | FIN $500 |  |

#### 14. CERCO

Dificultad 9 de 10 · unos 160 s · andar, huida, combate, plataformas  
**Situación:** Toda la policía a por ti: cinco barras, controles y helicóptero, dos veces.  
**Giro:** La radio está vacía: solo queda un patito con un mensaje.  
**Decisión:** Salir a tiros o por la azotea (contrarreloj, pero bajan dos barras).

| Byte | Paso | Texto |
|---|---|---|
| 074F | TITULO | CERCO |
| 0754 | HORA noche |  |
| 0756 | HABLA | REGINA: ¡$9999 POR TU CABEZA! |
| 0766 | SI marca 6 (salvaste al Capitán); si no, salta 22 → 077E |  |
| 0769 | HABLA | CAPITÁN: HE MAREADO AL HELICÓPTERO. |
| 077A | BUSCA 4 barras |  |
| 077C | SALTA 3 → 0780 |  |
| 077E | BUSCA 5 barras |  |
| 0780 | **●** ROBAR cualquier coche | *ROBA UN COCHE* |
| 0782 | **●** IR RADIO | *VE A VICE RADIO* |
| 0784 | HABLA | PATITO: ¡CUAC! RAY ESTÁ EN MI BARCO. |
| 0797 | BUSCA 5 barras |  |
| 0799 | ELIGE coste $0, salto 23 → 07B2 | < SALIR A TIROS      POR LA AZOTEA > |
| 07AD | **●** ELIMINAR CEN1: 4 guardia, de 2 en 2 | *ACABA CON ELLOS: n* |
| 07B0 | SALTA 6 → 07B7 |  |
| 07B2 | **●** IR CEN5 · reloj: 20 s | *VE A LA AZOTEA* |
| 07B5 | BUSCA 3 barras |  |
| 07B7 | **●** ROBAR cualquier coche | *ROBA UN COCHE* |
| 07B9 | GUARDIAS BARCO: 3 blindado, de 2 en 2 |  |
| 07BC | **●** IR PUE2 | *VE AL MUELLE* |
| 07BE | **●** USAR BARCO, sitio caja 2, 4 s | SUELTA A RAY |
| 07C6 | HABLA | RAY: ¿LO HAS GRABADO? ¡PUES REPITE! |
| 07D7 | BUSCA 0 barras |  |
| 07D9 | FIN $600 |  |

#### 15. LA MANSIÓN

Dificultad 10 de 10 · unos 301 s · andar, patrullas, huida, conducir, combate  
**Situación:** Asalto final, con Ray retransmitiéndolo en directo.  
**Giro:** Regina pelea en persona, y se levanta una y otra vez. Si abriste el sobre, dos menos.  
**Decisión:** Entregarla a la policía ($2000) o sentarla ante el micrófono.

| Byte | Paso | Texto |
|---|---|---|
| 07DB | TITULO | LA MANSIÓN |
| 07E0 | HORA atardecer |  |
| 07E2 | HABLA | RAY: ¡EN DIRECTO! ¡VE A POR REGINA! |
| 07EF | **●** ROBAR cualquier coche | *ROBA UN COCHE* |
| 07F1 | BUSCA 4 barras |  |
| 07F3 | CHARLA | REGINA: ¡QUE NO LLEGUE! |
| 07FD | **●** DERRIBAR 3 | *TUMBA PATRULLAS: n* |
| 07FF | CHARLA | RAY: MI MADRE DICE QUE FRENES. |
| 080E | **●** IR FAR4 | *VE A LA MANSIÓN* |
| 0810 | SI marca 0 (devolviste el coche a la Jefa); si no, salta 23 → 0829 |  |
| 0813 | HABLA | JEFA: MI PORTERO TE CUBRE. YO CUMPLO. |
| 0824 | **●** ELIMINAR FAR4: 3 guardia, de 2 en 2 | *ACABA CON ELLOS: n* |
| 0827 | SALTA 4 → 082C |  |
| 0829 | **●** ELIMINAR FAR4: 5 guardia, de 2 en 2 | *ACABA CON ELLOS: n* |
| 082C | **●** ELIMINAR SALON: 4 metralleta, de 2 en 2 | *ACABA CON ELLOS: n* |
| 082F | SI marca 7 (abriste el sobre); si no, salta 28 → 084D |  |
| 0832 | HABLA | REGINA: ¿MI HERMANA TE LO CONTÓ? |
| 0841 | **●** ELIMINAR SALON: 4 jefe, de 1 en 1 | ¡A POR REGINA! # |
| 084B | SALTA 25 → 0865 |  |
| 084D | HABLA | REGINA: ¿COMPRAS O SOLO MIRAS? |
| 085B | **●** ELIMINAR SALON: 6 jefe, de 1 en 1 | ¡A POR REGINA! # |
| 0865 | ELIGE coste $0, salto 31 → 0886 | < A LA POLICÍA       AL MICRÓFONO > |
| 0875 | HABLA | REGINA: SALDRÉ EN UNA HORA. |
| 0882 | DAR $2000 |  |
| 0884 | SALTA 32 → 08A5 |  |
| 0886 | HABLA | REGINA: ¿ESTO ESTÁ ENCENDIDO? |
| 0894 | HABLA | RAY: ¡CINCO MIL OYENTES! ¡Y MI MADRE! |
| 08A5 | FIN $1000 y créditos |  |

### Encargos sin fin

Van en rueda después de la historia; al acabar el último empieza otra ronda. Los sitios `azar A` y `azar B` se sortean en cada título.

#### Encargo 1: EL PASAJERO

Recoger a un cliente y llevarlo a tiempo.

| Byte | Paso | Texto |
|---|---|---|
| 08A7 | TITULO | EL PASAJERO |
| 08AF | **●** IR azar A | *VE …* |
| 08B1 | **●** IR azar B · reloj: viaje + 30 s | *VE …* |
| 08B4 | FIN $300 |  |

#### Encargo 2: REPARTO

Coger un paquete y entregarlo a tiempo.

| Byte | Paso | Texto |
|---|---|---|
| 08B6 | TITULO | REPARTO |
| 08BC | **●** COGER 1 cajas en azar A | *COGE LAS CAJAS: n* |
| 08BE | **●** IR azar B · reloj: viaje + 30 s | *VE …* |
| 08C1 | FIN $400 |  |

#### Encargo 3: COBROS

Echar a los matones de una calle cualquiera.

| Byte | Paso | Texto |
|---|---|---|
| 08C3 | TITULO | COBROS |
| 08C8 | **●** ELIMINAR azar A: según la ronda matón, de 2 en 2 | *ACABA CON ELLOS: n* |
| 08CB | FIN $400 |  |

#### Encargo 4: PATRULLAS

Tumbar patrullas y perderse.

| Byte | Paso | Texto |
|---|---|---|
| 08CD | TITULO | PATRULLAS |
| 08D4 | **●** ROBAR cualquier coche | *ROBA UN COCHE* |
| 08D6 | BUSCA 3 barras |  |
| 08D8 | **●** DERRIBAR según la ronda | *TUMBA PATRULLAS: n* |
| 08DA | **●** PERDER hasta 0 barras | *DESPISTA A LA POLICÍA* |
| 08DC | FIN $600 |  |

#### Encargo 5: EL CAPRICHO

Robar el furgón del banco y llevarlo al taller a tiempo.

| Byte | Paso | Texto |
|---|---|---|
| 08DE | TITULO | EL CAPRICHO |
| 08E5 | **●** ROBAR furgoneta (hay uno en CEN2) | *ROBA UNA FURGONETA* |
| 08E7 | BUSCA 2 barras |  |
| 08E9 | **●** LLEVAR furgoneta a HAB3 · reloj: viaje + 40 s | *LLÉVALO AL TALLER* |
| 08EC | FIN $500 |  |

#### Encargo 6: OTRO SOPLÓN

Embestir a un taxi a contrarreloj.

| Byte | Paso | Texto |
|---|---|---|
| 08EE | TITULO | OTRO SOPLÓN |
| 08F5 | **●** ROBAR cualquier coche | *ROBA UN COCHE* |
| 08F7 | **●** EMBESTIR taxi, según la ronda golpes · reloj: 60 s | *EMBÍSTELO: n* |
| 08FA | FIN $500 |  |
| 08FC | REPITE |  |

<!-- fin del guion -->
