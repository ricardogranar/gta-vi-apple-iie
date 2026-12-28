# Proyecto: GTA VI — VICE CITY, juego para Apple IIe Enhanced

Trabaja en la raíz de este repositorio, en una rama nueva. En un clon recién hecho ejecuta
primero tools/setup.sh. Háblame en español y explica las cosas sin dar por hecho que sé de retro.

## Qué es
Reinterpretación de *Grand Theft Auto VI* en Leonida / Vice City, en ensamblador 65C02.
Lore y personajes de referencia GTA V: Michael en Malibu, Trevor en el faro.
- Protagonistas seleccionables en la portada (`←`/`→`): Lucía Caminos y Jason Duval. Créditos de inicio **RICARDO//STUDIO** (`tools/ricardostudio.png`), ricardostudio.com y Ricardo Graña «G.RICH». Emisora: VICE RADIO.
- El nivel de búsqueda es `SE BUSCA` (0-5 barras; HUD `s_hud2`) y el dinero en `$`.
- Dos vistas: conducción en tercera persona y parte a pie lateral, con animación fluida.
- Música de portada: estribillo real de «Flower in a Hurricane» (Justice feat. Tame Impala, SZA y King Gizzard & The Lizard Wizard), bucle de 8 compases / 64 corcheas en `tools/music.py` (C#m, 126 BPM, silencio real `-`) + fanfarria `jtab` a juego en `src/foot.s`.

## Mi equipo
- Apple IIe Enhanced europeo (PAL), 128 KB, pantalla MONOCROMA. Diseña para blanco y
  negro: 280x192 y tramado, no colores.
- Disquetera de 5,25", tarjeta A2Pico, entrada de cassette, joystick A2M2002 (2 botones).

## Por dónde empezar
| Documento | Cuenta |
|---|---|
| `PLAN.md` (arriba) | en qué punto está todo, qué pruebas pasar antes de entregar y qué falta |
| `docs/MEMORIA.md` | reparto de la memoria, turnos, almacén, bytes libres y tiempos de transición |
| `docs/MISIONES.md` | motor de misiones, órdenes, ciudad, reglas de dificultad, pruebas y guion entero |
| `docs/MUSICA.md` | emisoras, sonidos, relojes de música y cómo se calibran |
| `docs/ESCENAS.md` | las 33 pantallas y cómo se dibujan |
| `docs/DISENO.md` | la idea original de la ciudad grande |

## Comandos
- `tools/setup.sh`: herramientas, emulador de pruebas y Apple2TS en un clon nuevo (cc65, clang, node y Python con pillow y numpy en /tmp/a2venv).
- `tools/build.sh`: compila `build/golpe.po` en español (`IDIOMA=en tools/build.sh`, en inglés) y dice los bytes libres de cada sitio. Las pruebas van en el idioma de
  lo que haya compilado.
- `tools/release.sh`: regenera `web/es` y `web/en` (disco, audios y capturas); con `es` o `en`, solo ese. Las páginas se escriben a mano.
- Textos: se escriben en español donde siempre y se traducen en `tools/ingles.py` (los límites de letras, arriba del fichero). Si falta uno, la construcción en inglés se para.
- `./JUGAR.command` (`./PLAY.command`, en inglés): abre el juego en Apple2TS (puerto 6502; con `PORT=6517` usa otro).

## Trampas que ya nos han costado tiempo
- La ROM de disco deja encendida la fase 0 del motor: hay que apagarla antes de mover el
  cabezal. Mi emulador ya lo reproduce.
- Nombres prohibidos como etiqueta por ser instrucciones: sec, stp y similares.
- Una etiqueta normal corta el ámbito de las etiquetas @locales.
- Las listas .define deben ir antes de usarse (.lobytes / .hibytes).
- Inicializa toda variable en `newgame` o `driveinit`: la RAM arranca con basura.
- $C019: bit 7 = 0 durante el borrado vertical en el IIe.
- Al volante, el código del turno llega hasta $D5BF de la tarjeta: quien use esa zona a pie la guarda y la devuelve (`guardlc`, `devuelc`).
- Más de 7800 ciclos sin mirar $C019 pierden un campo: el juego va más lento y la música se alarga.
- Los botones, siempre con filtro (`pb0`, `botn`, `mbt`): en el Apple real hay pulsaciones fantasma.
- El Mac no distingue mayúsculas en los nombres de fichero.

## Cómo sabré que está bien
- Todas las pruebas de `PLAN.md` en verde, y a pie 25 fps y al volante 13,6 o más (`docs/MUSICA.md` trae la tabla).
- Di claramente qué no has probado en el Apple. No subas ni publiques nada sin preguntarme.
