# RETOMAR AQUÍ (28-12-2026)

**Objetivo del usuario:** cargar el juego por audio en su Apple IIe, jugarlo sin fallos con uno o dos jugadores, grabarlo desde el propio juego en un
disquete, y que sea variado y divertido. Tenerlo en español y en inglés para enseñarlo en redes. Sin música nueva. **30-12-2026: ha pedido hacer público el repositorio**; lo demás, no publicarlo sin que lo pida.

## Un solo juego
Todas las ramas (ciudad y misiones, carretera viva, combate, música de fondo, espacio, figuras, pruebas masivas) están unidas aquí. Mandan `src/mundo.s` (mapa),
`src/mision.s` (motor de misiones), `src/mcoche.s` y la carretera viva (`src/motor.s`, `render` propio). Ya no existen `encargos.s`, `msimula.s` ni la historia fija.

- Quince misiones y seis encargos sin fin, 33 pantallas de seis barrios (`docs/MISIONES.md`, `docs/ESCENAS.md`).
- **Dos idiomas** con el mismo código: `tools/build.sh` (español) e `IDIOMA=en tools/build.sh`. Los textos se traducen en `tools/ingles.py`; la entrega, `web/es` y `web/en`.
- Música: una frase al llegar a cada sitio y silencio; R, en bucle; M, sin música (`docs/MUSICA.md`).
- Créditos del principio: homenaje no oficial, basado en GTA de Rockstar, abierto y gratuito. Desde una tarjeta de bloques esperan 5 s o una tecla.
- Memoria por turnos y almacén comprimido de 12 bloques; el reparto, los bytes libres y los tiempos de transición, en `docs/MEMORIA.md`.
- Cinta de 16 bloques (el máximo): 1 min 34 s la rápida, 7 min 1 s la segura. `G` graba 35 pistas (el juego ocupa 20).

## Antes de entregar cualquier cambio
En los dos idiomas (las pruebas van en el de lo que haya compilado; lo más cómodo, una copia del árbol para cada uno y a la vez):
`tools/build.sh`, `checkmem.py floppy|block`, `pruebas.py`, `pruebas_mision.py`, `pruebas_carretera.py`, `pruebas_musica_coche.py`, `test_render.py`, `sombra.py`,
`sin_iniciar.py`, `limites.py`, `media_hora.py`, `historia.py` (sin nada, `-2`, `-t`), `bot.py block|floppy`, `duelo_motor.py`, `tempo.py`, `afina.py` y, tras
`release.sh`, `probar_cinta.py rapido danos entrega`. Si se toca dibujo o bucles, `calibra.py coche` y `calibra.py pie` (`docs/MUSICA.md`).

## Inglés, frases de música y créditos nuevos (28-12-2026, PR #5)
**Hecho.** Código, textos, pruebas, audios, páginas y documentos en los dos idiomas; `web/es` y `web/en` salen de `tools/release.sh` y son lo que se ha probado, byte a byte.
- Música: `src/musica.s` (`mfr`, `mcal`, `mbuc`, `moff`; el largo de cada frase, `FRASE` en `tools/music.py`). La portada suena entera y en bucle; ahí R cambia de canción y
  M la quita. Jugando: una frase por sitio (al volante, una por distrito), R en bucle, R otra vez cambia de canción, M silencio. En el baile, entera; en los créditos finales, una frase.
- Pasado en español y en inglés: todo lo de arriba, incluida la cinta sobre los archivos de `web/`; los dos discos arrancan en Apple2TS.
- Partidas al azar, antes de esos últimos retoques: 53 h entre los dos idiomas (570 partidas), sin cuelgues ni fallos graves. Solo sale el atasco ya conocido de la misión 12 (decidir dentro del coche, abajo), en 5.
- El vigilante de `tools/masivas` sabe ya que el silencio entre frases es legal y avisa si una frase acaba sin sonar (`SONIDO frase`; error 22 de `autoprueba.py`).
- Última revisión, con prueba para cada cosa: el bombo del baile iba a otro paso que las flechas, M y R mantenidas se repetían en la armería y en los créditos del final, y la M de la
  portada no quitaba el bucle. El resultado final de las pruebas, en el PR.
- **Club por dentro:** gráficos nuevos que ha hecho el usuario con otro modelo (stripclub, bailarinas, cabina de G.RICH DJ; `tools/escenas/playa.py`). Son definitivos: NO tocarlos.
  Dejan el almacén casi lleno (21 octetos en español, 56 en inglés): cualquier texto o dibujo nuevo obliga a recortar antes en otro sitio.

## Prueba 3: ENTREGADA el 27-12-2026 (`build/prueba-3/`, no tocar)
Es el commit `24233c3` de `/tmp/gta_p3` (copia en `build/copias/gta_p3.bundle`), igual byte a byte que lo que compila esta carpeta. Pasó todo lo de arriba, tres
ciclos cinta → jugar → Ctrl-Reset → `G` → arrancar del disquete en el emulador fiel, arranque en Apple2TS y pruebas masivas al azar: 69 h sacaron un cuelgue real (morir en el aire encima de un hueco), arreglado, y otras 61 h ya sin ningún fallo grave.
Sin resolver, de poca monta: un resto de 7 puntos durante un fotograma en la carretera (visto dos veces en 130 h de partidas al azar) y, si uno se sube
al coche justo antes de una decisión, hay que bajarse para elegir.

## Probado en el Apple real
- `build/prueba-1/` y `build/prueba-2/` (no tocar): la carga por audio funcionó; la portada se iba sola por ruido en los botones (arreglado: todo botón pasa por
  `pb0`, `botn` o `mbt`).
- **Versión actual (30-12-2026): el usuario confirma que la ha probado en su Apple y la ha grabado en un disquete desde el juego.** Sin confirmar: A2Pico, joystick, dos jugadores y en qué idioma.
- Prueba 3: el usuario dice «parece que funciona bien» (28-12-2026).

## Herramientas y copias
`/tmp/a2venv` es un enlace a `build/venv` (macOS limpia `/tmp` cada noche; si falta: `ln -s $PWD/build/venv /tmp/a2venv`). `tools/copias.sh` guarda las copias de
trabajo de `/tmp` en `build/copias`. El árbol de antes de esta entrega está en `build/copias/antes-de-prueba-3.tgz`.

## Falta
1. Apuntar lo que cuente el usuario al seguir jugando, y confirmar lo de arriba en el Apple.
2. Si algún día se aloja la página, quitar `noindex` de los tres `index.html`.

**Licencia (30-12-2026):** MIT solo para el código; `LICENSE` dice qué queda fuera (lo de Rockstar, la portada, las canciones, y los discos y audios que lo llevan).
<!-- fin-retomar -->

# PLAN — GTA VI adaptado a Apple IIe

Estado al 26-12-2026: **conversión completa, portada 1-bit final, estribillo a 126 BPM, selección Lucía/Jason y verificación visual y técnica terminadas** (pendiente de decisión del usuario para commit/push/merge).
Commit `ca0e0a0` en rama `ricardogranar/modific-ux-ui-music`,
PR #2: https://github.com/ricardogranar/gta-vi-apple-iie/pull/2 (base `main`).
HEAD previo: `ca74ee0` (merge de `feat-gta-vi-apple`).
Claude queda solo para investigar (p. ej. `docs/REVISION-CLAUDE.md`); aquí se ejecuta.
Entorno verificado: `cc65`, `ld65`, `ca65`, `python3`, `/tmp/a2venv/bin/python`.

## Objetivo

Convertir el juego actual en **GTA VI adaptado a Apple IIe**, con lore, personajes, UX/UI y
música propios de esa reinterpretación, manteniendo la base jugable:

- Pantalla monocroma 280x192, ensamblador 65C02, Apple IIe Enhanced PAL, 128 KB.
- Dos vistas: conducción en tercera persona y parte a pie lateral.
- Intro/música reproducible en Apple IIe basada totalmente en **«Flower in a Hurricane»**
  (Justice feat. Tame Impala, SZA y King Gizzard & The Lizard Wizard, de *Grand Theft
  Auto VI*, 2026), con intro típica de juegos de la época.
- Responder y documentar en español.

## Juego actual (antes del rediseño)

**GOLPE ATLÁNTICO**. Protagonista Nora (mensajera/mecánica), villana/empresa OMNIA,
isla volcánica. Nivel de búsqueda **SEÑAL** (0–5 barras). Misión 1: robar coche >
puerto > almacén OMNIA > copiar la cinta > huir > mirador.

Escenas a pie: `0` calle, `1` puerto, `2` almacén, `3` mirador. Un guardia por escena
como máximo. A pie: palanca corre, arriba salta, abajo se descolga, botón 0 bengala
(3 por escena), botón 1 roba o usa. En coche: adelante acelera, atrás frena, botón 0
turbo, botón 1 baja. Teclado: flechas, Z = botón 0, Espacio = botón 1. Policía en
carretera con 2 barras o más; al sexto choque te atrapan.

Rendimiento actual: a pie unos 24 FPS, conduciendo unos 11. **No bajar de ahí.**
Sin probar todavía: carga por audio en Apple real, tarjeta A2Pico real y Apple IIe real.

## Archivos y rutinas relevantes

### `src/main.s` — arranque, conducción, HUD

- `start`: `sei/cld`, apila, apaga ROM de disco, RAM 16K, copia LC `$4000`→`$E000`,
  `jsr tables`, `jsr ftables`, `jmp title`.
- `tables`: tablas de línea `hlo/hhi` (192) y punteros de cielo `slo/shi` (HOR=85).
- `setup`: limpia una página y vuelca el cielo; termina en `hudsep`.
- `print` / `putc` / `laddr`: texto 5x7 en la página oculta `pg` (`$20`/`$40`),
  doble buffer `pi` (0/1).
- `input` / `pread`: joystick A2M2002 y teclado; `random`: LFSR.
- `physics`: aceleración, freno, turbo (`nit`, `cap`), curvas, avance `pos`/`seg`.
- `restore`: restaura cielo desde rectángulos sucios (`dn`, `dtop/dca/dcb`).
- `road`: carretera pseudo-3D, NL=75 líneas; `fill2/copy/fill` con tablas `f2tab/cptab/filltab`.
- `objects` / `drawobj`: mueve y pinta de lejos a cerca (NOBJ=7); edificios, farolas,
  `traffic` (coches, choques, luces de policía). `player`/`pcdraw`/`blit`.
- `turbohud`, `speedo` (km/h = `spd*4`, `dig`): HUD en vivo.
- `driveinit`: inicializa objetos (`iz/ik/it`), `pol`, `fmode=1`, `hudline`.
- `main` → `swap` (cambia `pi` y `pg`); si `busted`, `jmp caught`.
- `drivelogic` vive en `foot.s` (sirena, bajada de señal cada 8 `seg`, mensajes de zona
  `zmsg`, bajar del coche si `spd<14` y `act` pulsado).

### `src/foot.s` — a pie, guardias, misiones, portada y música

- `ftables`: tablas `d7q/d7r` (x/7 y x%7), `alo/ahi` (fondo en auxiliar), tablas
  `sht` normal y espejo.
- `newgame`: reinicia `mis`, `sig`, `seg`, `pos`, `cash` desde `cash0` (BCD €350:
  `0,3,5,0`), `nx=60`, entra en `NCALLE` (0).
- HUD: `hudsep`, `hudclr`, `hudline` (dinero, `s_hud2` + 5 barras, KM/H o bengalas).
  `showmsg` (fila 21): tabla `MSL/MSH` → `ms0…ms14`, máximo 38 caracteres.
- `footenter` / `loadscene`: descomprime escena LZ4 (`unlz`) a auxiliar `$2000`,
  restaura en ambas páginas, inicializa guardia (`ggx`, `gy=148`, `gon`), avanza
  misión al llegar: puerto `mis 1→2`, almacén `mis 2→3`, mirador `mis 5→6`
  (+€2000 con dos `inc cash`, `sig=0`, `jingle`).
- `fmain`: `input`, `getact`, `updnora`, `flare`, `updguard`, `actions`,
  `showmsg wantm`, `frestore`, `fdraw`, espera fin de fotograma, `swap`.
- `caught`: `misrev` (0,0,0,0,4,4,7,7), `cash=0`, vuelve a la calle.
- `getact`: botón 0 = `$C061` o Z; botón 1 = `$C062`, Espacio o Return; borde `act`.
- `updnora`: caminar (jx 80/176), bordes de escena (`exl/exr`), salto/gravedad/
  plataformas (`findplat` con `pfirst/pl0/pl1/ply_`), animación `nfr` (IDLE=8, JUMP=9).
  Tablas de suelo: `ply_` = 148/120/92/64; `pfirst` = 0,1,5,10,11.
- `flare`: bengala (botón 0), vuela 18 fotogramas, aturde al guardia (`gst=110`).
- `updguard`: patrulla, persecución (`gmode`), captura a distancia ≤11 (`busted`),
  señal sube a 2 al ver a la protagonista.
- `actions` / `steal`: robar coche si `ny=148`, cerca de `carx` (222,0,0,212);
  copiar cinta en almacén (`mis=3`, `ny=92`, x 184–241, mantener botón 1, `prog>=40`
  → `mis=4`, `sig=4`, `jingle`); KO al guardia por la espalda. `steal` sube
  `mis` si es 0, 4 o 6, sube señal y `jmp driveinit`.
- Dibujo: `frestore`, `fdraw` (bengala FLARE=14, guardia GUARD=10, protagonista),
  `drawspr` (espejo por `dm`, rectángulo sucio).
- `beep` / `jingle` (tabla `jtab` `90,80,75,80,101,120`, motivo en `C#m` del estribillo).
- `rrect` (fondo auxiliar → página visible) y `unlz`/`unlzto` + `len/gb/incd/decl`:
  descompresor LZ4. Están en segmento LC porque no se puede ejecutar código
  `< $C000` con RAMRD activo.
- Portada/música: `title` (descomprime `tpic` en `$4000` → pantalla, `unlzto`),
  `mstep` (dos voces + percusión en `$C030`, 16 subdivisiones por corchea,
  envolventes `env1/env2` de 48 pasos), `mcont`, `kick`, `snare`, `mnext`,
  `tdone` → `newgame`.

### `src/game.cfg` / `src/foot_zp.inc` / `src/boot.s`

- `TITLE $2000`, `LC $E000`, `CODE $6000` (`size=$5F00`).
- Página cero: `pg` ($20/$40), `pi` (0/1), `nx/ny` (16 bits), `gx/gy`, `fx/fy`,
  `spd`, `seg`, `mis`, `sig`, `cash` (4), `fam` (bengalas), `pol`, `hits`,
  `busted`, `wantm`, `curm`, `mst` (corchea), `e1/e2` (envolvente), `f1/f2`
  (frecuencias), `last`, `p1/p2` (fase), `rnd`, `ngr`, `vy`, `prog`, etc.
- `boot.s`: cargador propio (Disk II y dispositivo de bloques).

### Herramientas (`tools/`)

- `music.py`: partitura actual de 128 corcheas; genera `mlead`, `mbass`, `nlo`,
  `nhi`, `env1`, `env2`. Constantes `CY=80`, `CLK=1015625`.
- `assets.py`: genera `build/assets.inc`, `build/foot_assets.inc`,
  `build/lc_assets.inc`, `build/title_assets.inc`. Define textos `MS` (máx. 38
  caracteres), `s_obj`, `s_hud`, `s_hud2`, `s_kmh`, `s_ben`, y tablas de carretera.
- `scenes.py`: escenas a pie `SC` = calle/puerto/almacen/mirador (280x160),
  portada `s_title`, `logo()`, paleta monocroma, patrones de tramado `pat`.
  Textos actuales: «RADIO BRASA», «OMNIA», «OMNIA 04», logo «GOLPE» / «ATLÁNTICO»,
  «PULSA UN BOTÓN».
- `sprites.py`: personajes por esqueleto (`person`, `FR`, `pack`). `mock.py`:
  coche trasero y bocetos (usa «SEÑAL», «€0350»). `world.py`: compresor LZ4.
- `font.py`: fuente 5x7 por columnas, `ORDER` y `enc`. Acepta A–Z, dígitos,
  `! " # % ' ( ) * + , - . / : = > ? _`, `Ñ Á É Í Ó Ú ¿ ¡ €`. Sin acentos extra.
- `bot.py`: juega la misión completa en `build/emu`; lee etiquetas de
  `build/main.lbl`; debe terminar en `MISION COMPLETA` (con `mis>=6`).
  Secuencia: `run 700` → botón → llegar a x≈200 → robar → conducir → puerto
  → puerto/almacén → faro/mirador. Tolerante a reintentos si la atrapan.
- `build.sh` (cc65/ld65 → `build/golpe` y `build/golpe.po`, imprime memoria),
  `fixbr.py` (convertir ramas en largas; usar antes de build),
  `release.sh` (regenera `web/`), `setup.sh`, `prof.sh` (FPS),
  `checkwav.py` (valida audio lento), `patch3.py` (YA aplicado, no ejecutar),
  `emu.c` (emulador de pruebas por stdin).

## Memoria

| Bloque | Dirección | Uso | Ocupado |
|---|---|---|---|
| Imagen | desde `$2000` | carga seguida | — |
| TITLE | `$2000–$3FFF` | splash G.RICH + portada + música (se pierde al jugar: `$2000` es página gráfica 1) | 7874 / 8192 |
| LC | `$4000–$5FFF` → copiado a `$E000` | `rrect`, `unlz`, sprites `fr*` (Lucía 10 + Jason 6 + guardias 4 + bengala) | 8067 / 8186 |
| CODE | `$6000–$BEFF` (`size=$5F00`) | `main.s` + `foot.s` + assets | 22413 / 24320 |
| Página cero | — | variables (ver `foot_zp.inc`) | — |
| `$0800–$1EFF` | — | variables y tablas | — |
| Auxiliar `$2000–$38FF` | — | fondo de escena | — |
| Auxiliar `$3900–$BFFF` | — | sin usar (~34 KB libres) | — |

- Cargador: solo 10 pistas; sobra disco. El audio «jugar» es una única carga
  desde `$2000`; el audio rápido se descomprime encima de sí mismo (margen
  estimado 1063 bytes; recalcular si crece el juego).
- Trampas conocidas: la ROM de disco deja encendida la fase 0 del motor;
  nombres prohibidos como etiqueta (`sec`, `stp`); una etiqueta normal corta el
  ámbito de las `@locales`; listas `.define` antes de usarse; inicializar toda
  variable en `newgame`/`driveinit`; `$C019` bit 7 = 0 durante el borrado
  vertical en el IIe.

## Música — investigación y decisión

Fuente consultada: transcripciones de «Flower in a Hurricane» (Justice feat.
Tame Impala, SZA, King Gizzard & The Lizard Wizard).

- Tonalidad **C#m** (do♯ menor), tempo ~126 BPM. Progresión: C#m – C#sus4 –
  C#sus4/B – C#7sus4, con variantes A/C#, A/B, Amaj7, B, F#add9, A, F#.
- Melodía vocal (piano fácil): coro sobre **G# – F# – E – C#**; puente sobre
  F#–E; «I will die before I walk away» sobre G#–B–D#–E.
- Motor actual: 2 voces + percusión por `$C030`, 16 subdivisiones/corchea
  de 80 ciclos (`CY=80`, `CLK=1015625`), envolventes de 48 pasos. La partitura
  es de **128 corcheas = 16 compases de 8** (~30 s a 126 BPM), suficiente
  para el bucle de portada. El bajo se genera desde una lista `ROOT` de 16
  raíces con el patrón `[r, '.', +12, r, '.', r, +12, +7]`.

Decisión de arreglo (por escribir en `tools/music.py`, sin tocar `mstep`):

| Compases | Contenido | Bajo (raíces) | Lead |
|---|---|---|---|
| 1–4 | Intro: C#5 ascendente (C#5→D#5→F#5→G#5→A5), bajada a B4/A4 | C#2, C#2, B1, A1 | C#5 . . . G#5 . F#5 . / C#5 . D#5 . F#5 . G#5 . / A5 . G#5 . F#5 . E5 . / C#5 . . . B4 . A4 . |
| 5–8 | Coro 1: «Only love… / Only trust… / Like a flower… / We see the sun… Into another day» (compás 8 condensado a 8 notas) | C#2, C#2, C#2, F#2 | G#4×3 F#4×3 E4 . / ídem / G#4×3 F#4×3 E4 E4 / G#4 G#4 B4 D#5 D#5 E4 D#4 C#4 |
| 9–10 | Verso: «Thunder crashes / Floods and flashes… heart is aching» | C#2, A1 | F#4 E4 F#4 E4 F#4 E4 F#4 G#4 / F#4 E4 . . A4 . B4 F#4 |
| 11–14 | Coro 2: repetición de 5–7 y «I will die before I walk away» | C#2, C#2, C#2, F#2 | como 5–7 / G#4 B4 D#5×3 E5 D#5 C#5 |
| 15–16 | Outro: «Walk away» y cierre en C#m | A1, C#2 | D#5 C#5 C#5 . . . . . / C#5 . . G#5 . F#5 E5 D#5 |

## Lore, personajes y UX/UI — decisiones

Mantener geometría, plataformas (`pfirst/pl0/pl1/ply_`), `exl/exr`, `ggx`,
`carx`, `zscn`, `zx` y el flujo de `mis` para no romper `bot.py`. Cambiar solo
textos, letreros de escena, logo y comentarios.

- Protagonista: **Lucía Caminos** (de GTA VI); aliada: **Jason Duval**; referencias
  a GTA V en los mensajes (Michael De Santa en Malibu; Trevor en el faro).
- Escenario: **Leonida / Vice City**, puerto **Malibu Club**, almacén **Malibu 04**,
  faro como mirador final. Emisora «VICE RADIO».
- HUD: `s_hud2` «SEÑAL» → **«BUSCADA»** (las 5 barras de señal se leen como
  estrellas de búsqueda de GTA). Dinero en € y KM/H se conservan.
- Portada: logo **«GTA VI»** / **«VICE CITY»**; se mantiene «PULSA UN BOTÓN».
- `MS` propuestos (índice → texto, máx. 38 caracteres, solo caracteres de `font.py`):

  | # | Texto |
  |---|---|
  | 0 | ROBA UN AUTO Y ESCAPA |
  | 1 | CONDUCE A MALIBU CLUB |
  | 2 | JASON: INFILTRA EL ALMACÉN |
  | 3 | SUBE: COPIA LA CINTA |
  | 4 | ¡ESCAPA! ROBA OTRO COCHE |
  | 5 | LLEVA LA CINTA AL FARO |
  | 6 | MISIÓN COMPLETA: +€2000 |
  | 7 | MODO LIBRE: LEONIDA ES TUYA |
  | 8 | BOTÓN 1: ROBAR EL COCHE |
  | 9 | BOTÓN 1: COPIAR LA CINTA |
  | 10 | ¡TE HAN PILLADO! |
  | 11 | DOWNTOWN: FRENA Y PULSA BOTÓN 1 |
  | 12 | MALIBU: FRENA Y PULSA BOTÓN 1 |
  | 13 | FARO: FRENA Y PULSA BOTÓN 1 |
  | 14 | COPIANDO... |

  (Comprobado: el más largo, nº 11, tiene 34 caracteres.)
- `s_obj` («LLEVA EL ORDENADOR A LA RADIO») no aparece en `main.s`/`foot.s` al
  buscar por grep: probablemente sin uso; revisar al editar.

## Pasos completados (26-12-2026)

1. ✅ `tools/music.py`: 16 compases verificados (lead 128, bass 128, 24 notas, A1–A5).
2. ✅ `tools/assets.py`: `MS` nuevos, `s_hud2` → «BUSCADA», `s_obj` → «LLEVA LA CINTA
   AL FARO» (sin uso en el código), comentario de portada/música.
3. ✅ `tools/scenes.py`: logo «GTA VI» / «VICE CITY», letreros «VICE RADIO»,
   «MALIBU», «MALIBU 04».
4. ✅ `src/foot.s` y `src/main.s`: solo cabeceras y comentarios (Lucía, Jason,
   Leonida); sin cambios de lógica.
5. ✅ `tools/fixbr.py` + `tools/build.sh`: CODE 21971/24320, LC 5927/8186,
   TITLE 4910/8192.
6. ✅ `tools/bot.py floppy` y `block`: MISION COMPLETA, 0 atrapadas; a pie
   23.8 FPS, conduciendo 11.3–11.6 FPS. Capturas en `build/t/b*.ppm`.
7. ✅ `tools/setup.sh basico` (compila `c2t`, que faltaba), `tools/release.sh`
   (web/ regenerada, `web/captura.png` desde la portada nueva), `checkwav`
   seguro: VERIFICADO, checksum OK; `prof.sh`: 85370 ciclos/fotograma = 11.9 FPS.
   Ojo: `checkwav` no decodifica el audio rápido (otro formato, 48 kHz).
8. ✅ `README.md` y `docs/PROMPT.md` actualizados.

## Simulador, revisión visual y pulido final (26-12-2026)

- `tools/setup.sh` completo ejecutado: `emulador/` compilado (Apple2TS) y
  `JUGAR.command` probado (HTTP 200 en `:6502`). `web/index.html` y el comentario
  de `JUGAR.command` actualizados a GTA VI / Vice City.
- **Pantalla de créditos G.RICH + portada final (`tools/grich_splash.png`, `tools/title_art.png`, `tools/scenes.py`, `src/foot.s`)**:
  - Al arrancar muestra durante ~2,2 s (saltable con cualquier tecla/botón, esperando suelta en `@sdone` para no saltar la portada) el logo 1-bit **G.RICH** con esquinas Art Déco y `MADE BY RICARDO GRAÑA / AKA "G.RICH" / PRESENTS`.
  - A continuación revela la portada 1-bit `280×192` fiel al collage oficial de GTA VI con cabecera `MADE BY RICARDO GRAÑA - "G.RICH"`, `VICE CITY` y `PULSA UN BOTÓN (LUCÍA/JASON)`. Sin rutas locales externas.
- **Pulido integral de todas las escenas, tipografía, HUD y sprites**:
  - `tools/font.py`: glifos `Ó` (ya no parece `6`) y `Ñ` corregidos; moneda cambiada de `€` a **`$`** (`$0350`, `+$2000`).
  - `tools/scenes.py` + `tools/mock.py` + `tools/assets.py`: deportivo cupé ochentero con alerón (lateral y trasero con lamas y doble escape), remate Art Déco y neón doble en `VICE RADIO`, palmeras recolocadas sin solapes, lancha y cabina/gancho de grúa en `MALIBU`, consola `REC` + magnetófono de bobina abierta en `MALIBU 04`, sol OutRun + haces de luz del faro + palmera en el mirador, cielo de conducción unificado con 2 palmeras, etiqueta `T` de turbo (`s_kmh`) y HUD neutro `SE BUSCA` (`hcol=7`).
  - `tools/sprites.py` + `src/foot.s` + `src/main.s`: Jason tiene 4 frames propios de carrera (`FR[12..15]`, ya no muta a Lucía al correr), guardia en `16..19`, bengala en `20`, pitido de confirmación al pulsar `←`/`→`, semilla LFSR `rnd=$A7` y `p1/p2=0` en `title` (snare limpio en RAM vacía), `cash` de 4 dígitos limpiado entero en `caught`, y llamas de turbo con `ora` sin borrar el asfalto.
- **Música de portada y fanfarria (`tools/music.py` + `src/foot.s`)**:
  - Transcripción real verificada de oído del estribillo desde `1:05` (8 compases / 64 corcheas, ~15,24 s a 126,01 BPM exactos, `C#m`, lead octava 4–5, bajo octavas 1–2, silencio real `-`), y fanfarria `jtab` actualizada al motivo `G#5-B5-D#6-E6-D#6-C#6`.
  - WAV exacto del `$C030` en `build/revision/intro-melodia.wav` vía `tools/render_intro.py`.
- **Verificación final (26-12-2026)**:
  - `tools/fixbr.py`: `ramas OK`.
  - `tools/build.sh`: `RAM alta (LC)` **8067 / 8186**, `portada+música (TITLE)` **7874 / 8192**, `código+datos (CODE)` **22413 / 24320**.
  - `tools/bot.py floppy` y `block`: **MISION COMPLETA**, 0 atrapadas; a pie **23,8 FPS**, conduciendo **11,2–11,6 FPS**.
  - `tools/prof.sh`: **85478 ciclos/fotograma = 11,9 FPS** (mínimos 24 / 11 respetados).
  - `tools/release.sh` + `tools/checkwav.py`: `web/` regenerada (`web/captura.png` generada directamente desde `scenes.s_title()`, `golpe.dsk`, `golpe.po`, WAVs); `golpe-jugar-seguro.wav` **VERIFICADO, checksum OK**.
  - Revisión visual completada en `00-splash-grich.png`, `01-portada.png`, `web/captura.png`, `build/scenes.png`, `00-hoja-contacto.png`, `jason-idle.png` y `jason-run.png`.

## Pendiente (solo decisión del usuario / hardware real)

- Sin probar todavía en hardware real: carga por audio en un Apple IIe real, tarjeta A2Pico real
  y Apple IIe real.
- Decidir si hacer commit/push a PR #2 y merge a `main` (no se ha subido ni publicado nada sin preguntar).
