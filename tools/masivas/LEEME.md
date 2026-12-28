# Pruebas masivas

Juegan solas, muchas horas de juego por minuto real, y vigilan cada instrucción y cada escritura. Cada fallo queda con su semilla y se repite con una orden.
Sirven para lo que no se le ocurre a nadie probar; lo que sí se nos ha ocurrido está en `tools/pruebas.py` y `tools/pruebas_mision.py`.

## Uso (después de `tools/build.sh`)

| Orden | Qué hace |
|---|---|
| `tools/masivas/masivas.py corre [--horas H] [--tope S] [--procesos N] [--desde K] [--semillas N]` | juega las semillas que falten, durante S segundos (50 si no se dice) y con N procesos (2). Llamándola otra vez sigue por donde iba |
| `tools/masivas/masivas.py resumen` | todo lo acumulado con la construcción actual. Queda en `build/masivas/resumen.txt` |
| `tools/masivas/masivas.py repite SEMILLA...` | repite esas partidas y dice qué ha salido en cada una |
| `tools/masivas/masivas.py guion FICHERO.guion` | repite un fallo exactamente, instrucción a instrucción, sin el jugador: solo los mandos grabados |
| `tools/masivas/masivas.py cobertura` | qué código no se ha ejecutado nunca |
| `tools/masivas/autoprueba.py [números] [--tope S]` | mete 29 errores a propósito, uno por copia, y comprueba que el banco los caza (los dos últimos solo proceden si hay carretera viva; sirve también con `MASIVAS_RAIZ`) |

Con `MASIVAS_RAIZ=/otro/arbol` se prueba otro árbol sin copiar nada en él (salvo `build/masivas`).

Los resultados van por construcción (`build/masivas/<huella>/partidas`): si cambia el juego o el banco se empieza de cero. De cada fallo quedan
`<semilla>_<firma>.guion` (los mandos), `.ppm` (la pantalla) y `.log` (variables, pila y las 64 últimas instrucciones, con fichero y línea).
Una hora de juego son unos 40 segundos de un procesador.

## Quién juega

La semilla decide el jugador, si son dos, el teclado, si hay palanca, el disco o la tarjeta de bloques, la misión y la pantalla de partida y los parásitos de
los botones (`plan`, en `masivas.py`).

- **Con criterio** (`jugones.py`, sobre `tools/jugador.py` y `tools/personas.py`): bot, normal, torpe, impaciente, desastre, seco, nervioso, caos, ladrón de coches,
  el de las puertas, suicida y tacaño sin balas.
- **Al azar** (dentro de `vigia.c`, por eso van tan deprisa): azar, humano, teclado, palanca, dos, extremo, machacabotones, parado, pausas y ruido eléctrico.
- **Relevo**: al acabar cada partida un jugador normal la hereda tal como esté. Tiene 60 s para salir de la pantalla (`ATRAPADO`) y 300 s para que la misión avance
  (`NOAVANZA`, `DIFICIL` si es que muere, `ATASCO` si no encuentra camino).

## Qué vigila

| Clase | Fallo |
|---|---|
| `SALTO` `CPU` | ejecuta donde no empieza ninguna instrucción, una instrucción que no existe, o memoria que nadie ha escrito |
| `CUELGUE` `ARRANQUE` `PORTADA` | 6 s sin sacar fotogramas; no arranca; de la portada no se sale |
| `ESPERA` | una pausa, una tienda o un letrero del que no se sale pulsando |
| `ESCRIBE` | escribe en código, almacén, tablas fijas, la página que se está viendo, la pila o donde no es de nadie |
| `TROZO` | algo sale del almacén distinto de como entró (se comparan todas las descompresiones) |
| `PRESTADO` | con la carretera viva, el dibujo del coche ocupa un trozo de la tarjeta de lenguaje: alguien lo lee al volante, o no vuelve idéntico al bajarse |
| `PILA` `BANCOS` `PAGINA` `TURNO` | el bucle no vuelve con S=$FF, o con los conmutadores o el turno que no son |
| `RANGO` `TABLA` | variable imposible (`LIM`, en `mapa.py`); índice fuera de su tabla |
| `SININI` | lee memoria que nadie ha escrito, también tras un cambio de turno |
| `CONMUTADOR` | toca un $C0xx que no debe o llega a él con un índice que se sale |
| `PARASITO` | un pico eléctrico cuenta como pulsación |
| `SONIDO` | un efecto que no acaba; una frase que acaba sin haber sonado; en bucle, 8 s con el altavoz quieto. El silencio entre frases es legal (`mcal`) |
| `RESTOS` `MARCADOR` `TEXTO` | la pantalla no es la de un repintado completo, hecho aparte con una copia de la máquina |

`GRAVE` acaba la partida; lo demás se apunta y sigue. Si un aviso está mirado y no es un fallo, una línea en `conocidos.txt`: expresión, `  ;  ` y el porqué.

## De dónde salen las direcciones

De ninguna cifra fija. `mapa.py` lee `build/main.dbg`, los segmentos, `src/ranuras.inc`, `tools/trozos.py` y `tools/turnos.py` cada vez que cambia la construcción, y las
zonas se deciden por segmentos y etiquetas. Hay que tocarlo solo si:

- aparece una zona que no es un segmento ni tiene etiqueta (`Q(...)`, detrás de «de quien es cada zona»);
- un dato entre el código se cambia a propósito (`CAMBIAN`), una rutina cambia dibujos residentes (`ESCRIBANO`) o copia memoria entera (`COPIA`);
- hay un sitio nuevo que espera a que se pulse algo (`ESPERA`) o que pinta fuera del bucle (`TRANS`);
- una variable nueva tiene límites (`LIM`). Si una etiqueta no existe, su comprobación se salta y el resumen lo dice.

Dos zonas que se pisen salen solas: manda la que hay que conservar y se avisa de quien escribe en ella.

**Carretera viva y música de fondo.** Se activan si existen sus etiquetas: `pxl` y `pbaj`, el conductor que esquiva, toma las pancartas y para donde toca; `SKC`, el cielo por
columnas y el horizonte que cambia; `pcdraw`, el dibujo de los coches en las páginas de texto; `espini`, el retrovisor; `pte`, el cambio de distrito; `moff`, la
música. En un árbol sin motor de misiones juega un chófer con los perfiles de `tools/conductores.py`. `tools/emu.c` no se toca: `masivas.py` pone los ganchos en una copia.

## Límites

- El emulador es el de `tools/emu.c`: no hay ROM real, ni cinta, ni se graba el disquete (tecla G). Eso, en `tools/pruebas.py`, `tools/probar_cinta.py` y `tools/hw`.
- `RESTOS` y `MARCADOR` miran uno de cada 40 y 24 fotogramas, y no comparan la fila 22 de la carretera viva (distrito y daños).
- `SONIDO` dice si suena, no si suena bien.
- Quien empieza en una misión o cambia de pantalla escribe en las mismas variables que usa el juego: un fallo que solo salga así puede no darse jugando. El `.guion` lo enseña (`poke`).
