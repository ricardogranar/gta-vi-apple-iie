# Música de fondo, efectos y portada

La música suena mientras se juega, sin parar nada, y por defecto a trozos: una frase al llegar a cada sitio y luego silencio. No hay interrupciones ni tarjeta de sonido, solo el altavoz de un bit. Todo está en
`src/musica.s`; la portada tiene su propio motor, exacto al ciclo, en `src/portada_musica.s`.

## Qué hace el jugador

- **Sin tocar nada**, al llegar a cada sitio (otra pantalla, un interior, el coche, otro barrio al volante, volver tras una caída o una detención) suena una frase de su canción, de 2,4 a 4,3 s, y se calla. En el sitio
  siguiente suena la frase que viene detrás, así que la canción se va oyendo entera a lo largo de la partida.
- **R** pone en bucle la canción del sitio, desde el principio, y el bucle sigue al cambiar de sitio. Otra vez **R**, la canción siguiente, también en bucle.
- **M** la quita. Otra vez **M**, y vuelve a sonar una frase en cada sitio (el bucle se ha quitado). R también la pone si estaba quitada.
- Valen a pie, al volante, en la armería y en los créditos del final. El baile del club suena siempre en bucle, porque las flechas van con el compás, y M lo deja
  con el bombo solo, que sigue al paso de las flechas (`bmt`, `bmp`). En la pausa no hay música. Al volver a la portada y seguir la partida, el bucle y el silencio siguen como estaban.
- Ninguna tecla para el juego y ningún botón corta la música.
- Cada sitio recuerda su emisora: la calle y los interiores (Flower), el coche (Amanece) y el club (EOO).
- El letrero con el nombre de la emisora sale en la línea de texto unos segundos: al pulsar M o R, y la primera vez que suena cada una en la partida
  (antes salía en cada cambio de calle a coche y tapaba la orden de la misión). Si lo pide el jugador con M o R sale enseguida, también delante de una puerta,
  de un coche o en una parada; si sale solo, espera a que no haya oferta. Los avisos y las charlas de la misión van siempre antes.
- Al volante, con la música quitada o con la frase acabada, se oye el motor.
- En la portada la canción suena entera y en bucle; R pone otra y M la quita. Si se empieza a jugar con la música quitada, sigue quitada.

## Cómo funciona

- `mclk` sube 1 por cada 16 ciclos. Cada tramo de código suma lo que tarda (`MRELOJ`, `MRELOJC` o `mreloj`) y al pasar de 255 el altavoz se
  mueve (`mclic`) y se le suma `256 - semiperiodo` de la nota con su fracción. Un golpe puede llegar tarde lo que dure el tramo en curso,
  pero el retraso no se acumula: la nota queda afinada y lo que sufre es la limpieza. **Cuanto más cortos los tramos, más limpia.**
- La partitura y los efectos avanzan por campos de pantalla (50 por segundo), no por fotogramas: `musfr`, una vez por campo. A pie la llama
  `vpoll` (`src/render.s`); al volante, `mcampo`.
- **Las cargas** (0,7-1,1 s entre pantallas, 2,3-2,5 s al subir o bajar del coche) son una pausa y nada más: el compositor y el descompresor no pueden atender el
  altavoz. `mcalla` apunta en `mnsg` lo que sonaba y, si al acabar el sitio tiene la misma emisora, `muslug` sigue con la misma nota por donde iba, sin perder
  ni un campo de la partitura (prueba `musica_en_los_cambios`). Entre la calle, el coche y el club cambia la emisora, y cada una recuerda por dónde iba
  (`mmem`, `mguar`, `mrecu`; prueba `cada_emisora_sigue`): al bajar del coche sigue la de la calle, no empieza otra vez.
- **La frase** (`mbuc`=0): `mfr` cuenta los pasos que han sonado y, pasados los de `tmin` (`FRASE` en `tools/music.py`), `mpart` se para en el primer silencio
  de la melodía, que es donde respira el que canta: `mcal`=1 y silencio, o el motor. `mst` se queda ahí para la frase siguiente. `frases(k)`, en
  `tools/music.py`, calcula dónde cae cada corte y cuánto dura; la prueba `musica_una_frase` lo compara con lo que suena de verdad. Al volante, `viaducto.s` pone `mfr` y `mcal` a cero al entrar en otro barrio.
- Hay **una sola cola de sonidos**. Un efecto sustituye a la nota mientras dura y la partitura sigue contando por debajo: no se pierde el compás.

## Interfaz

| Qué | Cómo | Destruye |
|---|---|---|
| Contar un tramo | `MRELOJ #n` o `MRELOJC #n` (n = ciclos/16; también una variable) | A; deja C=0 |
| Contar un tramo que depende de los datos | `MRELOJD n` suma n + A; `MRELOJA #n`, n + A + C, para cuentas que siempre pasan de 255 | A; deja C=0 |
| Lo mismo, 2 bytes menos | `lda #n` / `jsr mreloj` (o `jmp mreloj` al final de una rutina) | A |
| Vigilar el borrado al volante | `CAMPO` (`src/coche_zp.inc`) o `jsr mcampq`, cada 7000 ciclos o menos | A y C / A, X, Y |
| Avanzar la partitura al volante | `jsr mcampo`, varias veces por fotograma, con la memoria principal a la vista | A, X, Y |
| Teclas M y R | `jsr mtecla`, una vez por fotograma y después de `input` | A, X |
| Letrero de la radio | A = mensaje que toca, `jsr radmsg`: vuelve con el que hay que enseñar | A, X, t0 |
| Un tono (80 ms), sin parar el juego | `lda #periodo` / `jsr beep`. Hasta 7 seguidos, uno detrás de otro. Conserva X (la ranura del coche del que se trata) | A, t0 |
| Un tono que sí para (detención, arranque) | `jsr beepb`; `beepx`, con la duración en X e Y el periodo | A, X, Y |
| Efecto propio | `lda #<lista` / `ldy #>lista` / `jsr efecto` | A, X, Y |
| Efectos de a pie | en `lucha.s`, número en `sfx` (`SPIST`...`SSALTO`); fuera, `lda #n` / `jsr suena` | A, X, Y |
| Callarlo todo (cargar, cambiar de turno) | `jsr mcalla` | A no |
| Emisora de un sitio | `lda #sitio` / `jsr muslug` (0 a pie, 1 coche, 2 Malibu) | A, X |
| Escribir mucho en el marcador | `jsr hpoll` cada 2000 ciclos: ni la música ni el paso pierden campos | A, X, Y |

- `MRELOJC`, `MRELOJD` y `mclicp` hacen lo mismo que `MRELOJ` y `mclic` y, cuando toca golpe, vigilan `$C019` (cuentan los campos en `vfa`): son los
  del volante. `mcampo` mira y atiende todo lo pendiente; `mcampq` es la rápida para los bucles (25 ciclos si no hay nada); `mcampa` solo atiende.
- Un efecto es una lista de pasos `MEF tipo,campos,semiperiodo,cae` acabada en `.byte 0`. Tipo `TON`, `RUI` o 0 (silencio); semiperiodo en
  unidades de 16 ciclos (menos es más agudo); `cae`, lo que se le suma en cada campo (positivo: cada vez más grave). El que llega sustituye al que
  suena. Los de a pie están en `efs1`...`efs11`; los de la carretera van en el turno `COCHE`, con sus etiquetas.
- **Ruido, nunca por debajo de 28 unidades.** El dibujo mira el reloj cada 100-400 ciclos, así que no suena más agudo, y cada golpe cuesta
  40 ciclos: y con 13-18 la metralleta se llevaba un campo entero en los fotogramas más cargados.
- **Nadie más toca `$C030`** mientras suena la música, salvo `tic` (dos cambios seguidos: no da la vuelta a la nota).
- Lo que está en la tarjeta de lenguaje (`mreloj`, `mclic`) se ve también con RAMRD activo y con el banco 1. 

## En la carretera

La música suena entera también al volante, en marcha y parado, con la sirena, los golpes y el motor encima, y no pierde el compás al robar un coche.
Reglas para tocar ese código (`src/motor.s`, `coche.s`, `trafico.s`, `policia.s` y los demás del turno `COCHE`):

- **La cuenta va detrás del tramo, no delante.** Si se suma antes, el golpe sale adelantado lo que dure el tramo; con las dos formas mezcladas el altavoz
  tiembla el doble. Un punto cada 200-400 ciclos en lo que se repite.
- **Nada tarda más de 7000 ciclos sin mirar `$C019`**: el borrado dura 7800 y si se pasa uno entero se pierden un campo de música y uno de física.
  Las órdenes `gap`, `huecos` y `pares` (entre qué dos sitios) de `tools/emu.c` dicen dónde pasa. A pie, igual: una figura grande tarda más que un borrado, y por
  eso `fclic` (`src/render.s`) mira el campo con cada golpe; antes se perdía uno de cada veinte fotogramas y el paso se alargaba. Los bucles que generan código llevan `CAMPO` o `gcampo` en cada fila.
- **Los costes que cambian con los datos van en tablas**: `xcu` (arcén, 76 bytes, se rellena en `anchl` con `KXCU`) y `bltay` (dibujos, según el ancho).
- `palanca` la usan los dos turnos: su constante es la de a pie y lo que falta al volante lo pone `main`. `calibra.py coche` no la toca.
- **El cambio de página** (`paso`, `src/ritmo.s`) cae en el borrado vertical. Si el dibujo acaba justo después, con el haz todavía en las 50 primeras filas
  (cielo), también vale y se ahorra esperar un campo entero: `mira` apunta en `vfu` cómo iba `vfa` unos 2800 ciclos antes. Lo que tarda más de la
  cuenta entre `mira` y `paso` (letras, mensajes, fogonazos) hace `stz vfu`. Código nuevo ahí, lo mismo.
- Donde se ponga `vfa` a mano hay que poner también `mcv`, y antes `jsr mcampo`; si no, `mcampo` cree que faltan más de cien campos.
- La sirena y los golpes son efectos de la cola (`efsir`, `efchapa`... en `policia.s`): la sirena solo entra si `efn` es 0, para no tapar un tiro.

Lo que cuesta, en imágenes por segundo, con la misma carretera sin música y las mismas situaciones (`tools/mide_carretera.py`):

| Situación | Sin música | Con música | |
|---|---:|---:|---:|
| Recta (centro, La Habana), parado, patrulla detrás | 16,69 | 16,69 | 0 % |
| Curva | 16,47 | 16,17 | -1,8 % |
| Coche al lado | 15,42 | 14,99 | -2,8 % |
| Patrulla al lado | 16,57 | 16,47 | -0,6 % |
| Helicóptero | 16,64 | 15,90 | -4,4 % |
| Conducción normal, 2 barras | 14,64 | 14,19 | -3,1 % |
| Conducción, 5 barras | 13,49 | 13,04 | -3,3 % |
| Viaducto | 13,99 | 14,29 | +2,1 % |
| Con una valla de control delante | 14,37 | 13,45 | **-6,4 %** |

Queda por afinar: el viaducto tiene uno o dos tramos sueltos de unos 4000 ciclos sin reloj por cambio de distrito, y la emisora EOO, la más aguda, es la
que peor sale al volante.

## Calibrar

`tools/calibra.py` mide con el emulador lo que tarda de verdad cada tramo entre dos puntos de reloj y ajusta las constantes por mínimos cuadrados.

```
/tmp/a2venv/bin/python tools/calibra.py pie aplica      # o coche aplica
tools/build.sh
```

- Se repite hasta que ninguna constante cambie más de 1: tres veces. **Hay que hacerlo cada vez que se toque el dibujo, el combate o el bucle.**
- La tabla dice, por punto: veces por fotograma, ciclos que faltan, valor de ahora y cambio. «Parejas que no se arreglan con una constante» son los
  tramos que cuestan distinto según los datos: piden una tabla o una cuenta con una variable. «Tramos que más ensucian» son los largos: conviene
  partirlos. Lo cómodo es un punto cada 400 ciclos o menos.
- `mborde` y `espera` cuentan ellas solas (una unidad por vuelta) y no se calibran; `calibra.py` las conoce por su nombre.
- Lo que solo pasa a veces lleva su propio punto dentro de la rama (`MRELOJ` en `actions`, `guardia`, `cajas`, `tic` y el segundo jugador en `frestore`): con una
  sola constante para los dos casos la nota tiembla el doble. `tools/calibra.py` lo enseña en «parejas que no se arreglan con una constante».
- Primero `coche` y al final `pie`, una pasada, y se comprueba que a pie `afina.py calle_corre` no pasa de 5 cents.
- Con «los golpes se mueven» por debajo de 500 ciclos suena bien. Ahora: a pie, 66-156; al volante, 280-370 y 470 en el viaducto.
- Hay constantes que no están en el código: `cst0`-`cst3` (coste de cada fila de un personaje, `tools/assets.py`) y `xcu` (arcén, en `motor.s`).

Medir el resultado, sobre los golpes de altavoz que da el emulador:

- `tools/afina.py [situación...]`: fps, error en cents, energía en la nota y duración del paso. Al volante, `coche_` y una escena de
  `tools/mide_carretera.py`, con `_e0`, `_e1` o `_e2` para la emisora: `coche_conduce_e1`.
- `tools/pruebas.py musica` y `tools/pruebas.py efectos`.
- `tools/tempo.py`: la portada. Tiene que dar 0 inexactos en las tres pistas.

| Situación | fps | Error medio | Energía en la nota | Paso (nominal) |
|---|---:|---:|---:|---:|
| Calle, quieto | 25,0 | -1 cents | 96 % | 239,6 ms (239,6) |
| Calle, corriendo | 25,0 | -3 cents | 89 % | 239,6 ms (239,6) |
| Calle, los dos corriendo | 25,0 | +3 cents | 84 % | 239,6 ms (239,6) |
| Club, con guardia | 25,0 | +4 cents | 84 % | 294,5 ms (294,5) |
| Club, dos jugadores en pleno tiroteo | 25,0 | -4 cents | 76 % | 294,5 ms (294,5) |
| Puerto, con guardia | 25,0 | +8 cents | 86 % | 239,6 ms (239,6) |
| Coche parado: Flower / Amanece / EOO | 16,7 | +4 / +3 / +3 cents | 58 / 70 / 57 % | 239,6 / 159,8 / 294,7 ms (239,6 / 159,7 / 294,5) |
| Conduciendo, 2 barras: las tres | 14,9-15,1 | -7 / -8 / -8 cents | 55 / 66 / 47 % | 239,4 / 159,7 / 294,7 ms |
| Conduciendo, 5 barras: Amanece | 13,6 | -2 cents | 64 % | 159,8 ms |
| Patrulla detrás: Amanece | 16,5 | -15 cents | 66 % | 159,8 ms |
| Helicóptero: las tres | 16,0-16,1 | 0 / +2 / -1 cents | 60 / 71 / 56 % | 239,6 / 159,7 / 294,8 ms |
| Viaducto y cambio de distrito: las tres | 14,3-14,6 | +9 / +9 / +12 cents | 53 / 64 / 48 % | 239,7 / 159,7 / 294,8 ms |

El error es la mediana; al volante cada nota suelta se desvía de 1 (parado) a 24 cents de media (EOO en el viaducto), y todas las notas están. Un semitono son 100.
El reloj cuesta entre un 15 y un 20 % del dibujo a pie. Lo peor medido: dos jugadores con metralleta y sin soltar el gatillo delante de un guardia,
22,5 fps (24 antes de la música). Son medidas del emulador: **nadie ha escuchado esto en un Apple IIe real.**

## La portada

`src/portada_musica.s` hace dos voces a la vez: dos trenes de pulsos sin repartir el altavoz, con todos los caminos del código igualados al ciclo. El
bucle (segmento `TONO`) empieza en página y lleva `MEN` donde un salto no debe cruzarla: **no se le puede añadir nada dentro**. Se trae con la portada
y sus variables viven en `ZPTIT`, que se solapan con las de los turnos: `playtitle` pone a punto las que hacen falta. Las teclas las atiende `tkey`
(`src/foot.s`), que sí puede tardar: en ese momento la música espera. Con la música quitada, en lugar de `playtrack` corre `callada`, que solo mira botones y
teclas.
