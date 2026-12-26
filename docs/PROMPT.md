# Proyecto: GTA VI — VICE CITY, juego para Apple IIe Enhanced

Trabaja en la raíz de este repositorio, en una rama nueva. En un clon recién hecho ejecuta
primero tools/setup.sh. Háblame en español y explica las cosas sin dar por hecho que sé de retro.

## Qué es
Reinterpretación de *Grand Theft Auto VI* en Leonida / Vice City, en ensamblador 65C02.
Lore y personajes de referencia GTA V: Michael en Malibu, Trevor en el faro.
- Protagonistas seleccionables en la portada (`←`/`→`): Lucía Caminos y Jason Duval. Créditos de inicio **G.RICH** (Ricardo Graña). Emisora: VICE RADIO.
- El nivel de búsqueda es `SE BUSCA` (0-5 barras; HUD `s_hud2`) y el dinero en `$`.
- Dos vistas: conducción en tercera persona y parte a pie lateral, con animación fluida.
- Música de portada: estribillo real de «Flower in a Hurricane» (Justice feat. Tame Impala, SZA y King Gizzard & The Lizard Wizard), bucle de 8 compases / 64 corcheas en `tools/music.py` (C#m, 126 BPM, silencio real `-`) + fanfarria `jtab` a juego en `src/foot.s`.

## Mi equipo
- Apple IIe Enhanced europeo (PAL), 128 KB, pantalla MONOCROMA. Diseña para blanco y
  negro: 280x192 y tramado, no colores.
- Disquetera de 5,25", tarjeta A2Pico, entrada de cassette, joystick A2M2002 (2 botones).

## Tu tarea
1. 2 o 3 misiones nuevas con diálogos breves entre personajes, variadas entre sí
   (por ejemplo: persecución, sigilo, contrarreloj). Continúan la historia tras la misión 1.
2. Peatones en las escenas a pie, que reaccionen (se apartan, huyen, avisan a la policía).
3. Cruces en carretera para elegir ruta. Hoy las zonas pasan en orden fijo según `seg`.
Inspírate en lo que hace buenos a los mejores juegos, sin copiar contenido: objetivos
claros, control inmediato, riesgo y recompensa, reintentos rápidos, ritmo variado.
Hazlo por partes jugables y enséñame capturas de cada una.

## Lo que ya funciona
- Portada con música a dos voces y percusión.
- Misión 1: robar auto > Malibu Club > almacén Malibu 04 > copiar la cinta > huir > faro.
- Escenas: 0 calle (Downtown), 1 puerto (Malibu Club), 2 almacén (Malibu 04), 3 mirador
  (faro). Nombres internos `sc_calle/sc_puerto/sc_almacen/sc_mirador` y geometría sin cambios.
  Un guardia por escena como máximo.
- A pie: palanca corre, arriba salta, abajo se descuelga, botón 0 bengala (3 por escena),
  botón 1 roba o usa. En coche: adelante acelera, atrás frena, botón 0 turbo, botón 1 baja.
  Teclado: flechas, Z = botón 0, Espacio = botón 1.
- Policía en carretera con 2 barras o más; al sexto choque te atrapan.

## Archivos
- src/main.s: arranque, conducción, HUD. src/foot.s: a pie, guardias, misiones (`mis`),
  mensajes, descompresor LZ4, portada y música. src/foot_zp.inc: variables de página cero.
- src/boot.s: cargador propio (Disk II y dispositivo de bloques). src/game.cfg: memoria.
- tools/scenes.py: escenarios y portada. tools/sprites.py: personajes por esqueleto.
  tools/music.py: partitura. tools/assets.py: genera los .inc y los textos (`MS`, máx. 38
  caracteres). tools/mock.py (coche trasero) y tools/world.py (lz4) también se usan.
- tools/emu.c: emulador de pruebas por stdin. tools/bot.py: juega la misión entera.
- tools/patch3.py: parche YA aplicado. No lo ejecutes.
- tools/setup.sh: prepara herramientas, emulador de pruebas y Apple2TS en un clon nuevo.
- web/: página, golpe.dsk, golpe.po y audios. emulador/: Apple2TS (ignorado por git).

## Comandos
- tools/build.sh: compila build/golpe.po e imprime la memoria usada.
- python3 tools/fixbr.py: convierte en largas las ramas fuera de rango. Úsalo antes de build.
- /tmp/a2venv/bin/python tools/bot.py floppy (o block): partida automática y capturas
  en build/t/. Debe acabar en "MISION COMPLETA".
- tools/prof.sh: FPS y reparto de ciclos al conducir.
- tools/release.sh: regenera web/ (disco y audios).
- python3 tools/checkwav.py web/golpe-jugar-seguro.wav build/golpe: valida el audio lento.
- ./JUGAR.command: abre el juego en Apple2TS (puerto 6502; con PORT=6517 usa otro).

## Dependencias frágiles
Necesita cc65, clang, node y Python con pillow y numpy en /tmp/a2venv. c2t se compila en
build/tools. /tmp puede borrarse y build/ y emulador/ están ignorados por git: tools/setup.sh
lo vuelve a crear todo. Mejora pendiente: mover el entorno Python a una ruta estable y
ajustar setup.sh, build.sh, release.sh y run.sh.

## Memoria (es el límite principal)
- La imagen se carga seguida desde $2000: TITLE $2000-$3FFF, LC $4000-$5FFF (se copia a
  $E000), CODE desde $6000 hasta $BEFF.
- Ocupado (estado actual): CODE 22413 de 24320, LC 8067 de 8186, TITLE 7874 de 8192 (splash G.RICH + portada + música). TITLE se pierde al empezar a jugar, porque $2000 es la página gráfica 1.
- $0800-$1EFF son variables y tablas. En memoria auxiliar, $2000-$38FF guarda el fondo de
  la escena; el código actual no usa $3900-$BFFF auxiliar (unos 34 KB).
- El cargador lee solo 10 pistas, así que sobra disco. Idea sin probar: cargar al arrancar
  más pistas con escenas y textos en auxiliar. Ojo: el audio de "jugar" es una única carga
  desde $2000. Si ya no cabe, dímelo antes de sacrificar esa opción.
- El código situado por debajo de $C000 no puede ejecutarse con RAMRD activado: por eso
  `rrect` y `unlz` viven en LC.

## Trampas que ya nos han costado tiempo
- La ROM de disco deja encendida la fase 0 del motor: hay que apagarla antes de mover el
  cabezal. Mi emulador ya lo reproduce.
- Nombres prohibidos como etiqueta por ser instrucciones: sec, stp y similares.
- Una etiqueta normal corta el ámbito de las etiquetas @locales.
- Las listas .define deben ir antes de usarse (.lobytes / .hibytes).
- Inicializa toda variable en `newgame` o `driveinit`: la RAM arranca con basura.
- $C019: bit 7 = 0 durante el borrado vertical en el IIe.
- El audio rápido se descomprime encima de sí mismo: el margen estimado era de 1063 bytes.
  Recalcúlalo si crece el juego.

## Rendimiento actual
Medido con el bot: a pie 23.8 FPS, conduciendo 11.2–11.6 FPS
(`tools/prof.sh`: 85478 ciclos/fotograma = 11.9 FPS). No bajes de ahí; si puedes, sube la conducción.

## Cómo sabré que está bien
- El bot, ampliado, completa todas las misiones desde floppy y desde block.
- Arranca y se juega en Apple2TS (con color=white), no solo en tools/emu.c.
- web/ regenerada, audio lento con checksum OK, y FPS y memoria finales en tu resumen.
- Di claramente qué no has probado. Aún sin probar: la carga por audio, la A2Pico real y
  mi Apple IIe. No subas ni publiques nada sin preguntarme.
