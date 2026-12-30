# GTA VI — VICE CITY (Apple IIe)

[English](README.md) · **Español**

Reinterpretación de *Grand Theft Auto VI* para **Apple IIe Enhanced de 128 KB**, en
ensamblador 65C02 y pantalla monocroma (280×192), de **[ricardostudio.com](https://ricardostudio.com)** (Ricardo Graña, «G.RICH»). Cabe
en un disquete de 5,25".

**El juego entero está disponible en dos idiomas, español e inglés**, cada uno con su disco y sus audios.

> Homenaje no oficial, hecho por un fan y basado en *Grand Theft Auto*, de Rockstar Games. Sin relación con Rockstar Games ni con Take-Two
> Interactive, que ni lo patrocinan ni lo han aprobado. Las marcas, los personajes y la música son de sus dueños. Proyecto abierto y gratuito: no se vende.

![Portada](web/es/portada.png)

## Jugar

### En el navegador, sin instalar nada

**[▶ Jugar en español](https://apple2ts.com/?machine=iie&boot=1&appmode=game&color=white&s6d1=https%3A%2F%2Fraw.githubusercontent.com%2Fricardogranar%2Fgta-vi-apple-iie%2Fmain%2Fweb%2Fes%2Fgta-es.dsk)** · **[▶ Jugar en inglés](https://apple2ts.com/?machine=iie&boot=1&appmode=game&color=white&s6d1=https%3A%2F%2Fraw.githubusercontent.com%2Fricardogranar%2Fgta-vi-apple-iie%2Fmain%2Fweb%2Fen%2Fgta-en.dsk)**

Los enlaces abren el juego en [Apple2TS](https://apple2ts.com), un emulador de Apple II en línea. **Haz clic en la pantalla** para que el navegador deje
sonar el juego. En la portada, `←` / `→` eligen a Lucía o a Jason y `Espacio` empieza. Después, las flechas mueven, `Espacio` roba un coche, entra o habla, y
`Z` dispara. La línea de debajo del dibujo dice siempre qué hay que hacer; todas las teclas están en [Controles](#controles).

### En un Apple IIe de verdad, por el cable de sonido

Hace falta un **Apple IIe Enhanced de 128 KB**, un ordenador y un **cable de minijack**. El disquete, solo si quieres guardar una copia.

1. [Descarga el ZIP](https://github.com/ricardogranar/gta-vi-apple-iie/archive/refs/heads/main.zip), descomprímelo y abre `web/index.html` con doble clic. Elige idioma: la página te guía paso a paso.
2. Conecta la salida de auriculares del ordenador a la **entrada de cassette** del Apple IIe. Sube el volumen al máximo y silencia los avisos.
3. En el Apple, con el símbolo `]` en pantalla y `Caps Lock` pulsado, escribe `LOAD` y pulsa `Return`.
4. Pulsa Reproducir en la página, en «Carga rápida», y espera un minuto y medio a que salga la portada.

Si el Apple pide que repitas el audio, ponlo otra vez desde el principio: solo recoge lo que falta. Si lo pide una y otra vez, usa la «Carga segura» (siete
minutos). Para hacer un disquete que arranque solo, pulsa `G` dos veces en la portada; borra el que haya en la unidad 1.

### En otro emulador o con una tarjeta

| | `.dsk`, para emuladores y programas de copia | `.po`, para la tarjeta A2Pico |
|---|---|---|
| Español | [gta-es.dsk](https://github.com/ricardogranar/gta-vi-apple-iie/raw/main/web/es/gta-es.dsk) | [gta-es.po](https://github.com/ricardogranar/gta-vi-apple-iie/raw/main/web/es/gta-es.po) |
| Inglés | [gta-en.dsk](https://github.com/ricardogranar/gta-vi-apple-iie/raw/main/web/en/gta-en.dsk) | [gta-en.po](https://github.com/ricardogranar/gta-vi-apple-iie/raw/main/web/en/gta-en.po) |

Configura el emulador como Apple IIe Enhanced de 128 KB.

## El juego

Lucía Caminos y Jason Duval roban coches, copian una cinta que no deberían tener y hacen enfadar a una mujer muy rica, en quince misiones y seis encargos sin
fin por 33 pantallas de seis barrios. A pie se ve de lado y al volante, en tercera persona. La policía se acuerda de ti (**SE BUSCA**, de 0 a 5 barras), el
dinero va en **$** y pueden jugar una o dos personas. En la portada suena el estribillo de «Flower in a Hurricane» (Justice feat. Tame Impala, SZA y King
Gizzard & The Lizard Wizard), a dos voces y percusión, por el altavoz del Apple.

## Controles

| | A pie | En coche |
|---|---|---|
| Portada: `1` / `2`, ← / → | uno o dos jugadores; Lucía o Jason | |
| Portada: botón, `N` | empezar o seguir la partida; empezar otra | |
| Portada: `R`, `M` | otra canción; sin música | |
| Portada: `G` | grabar el juego en un disquete (el programa, no tu partida). Mejor antes de jugar: después también vale, pero el disquete sale con otra portada | |
| Palanca / flechas | correr, saltar, descolgarse | acelerar, frenar, girar |
| Botón 0 / Z | disparar (o pegar, sin balas) | turbo |
| Botón 1 / Espacio | entrar, robar, usar, hablar, pasar un diálogo | bajar (casi parado); en marcha, saltar al coche de al lado o disparar a la patrulla |
| `R` | música en bucle; otra vez `R`, otra canción | igual |
| `M` | sin música; otra vez `M`, como al principio | igual (sin música se oye el motor) |
| `ESC` | pausa; `Q`, a la portada (la partida se conserva mientras no se apague) | igual |

Con dos jugadores, el primero usa la palanca y el segundo el teclado; con uno valen los dos (sin palanca conectada, la portada avisa y no
empieza una partida de dos). La línea de abajo dice siempre qué hay que hacer y hacia dónde.

## Música

Como en los juegos de la época, al llegar a cada sitio suena una frase de su canción y se calla; en el sitio siguiente suena la frase que viene
detrás. Con `R` la canción suena en bucle y con `M` se quita. En la portada suena siempre entera.

## Si falla la carga por audio

La página desde la que se carga trae una tabla de problemas y soluciones. Además, si pulsas Ctrl-Reset mientras carga y luego
aparece `ERROR DE CARGA`, repite `LOAD`; si sigue igual, reinicia con Manzana abierta + Ctrl + Reset, pulsa Ctrl-Reset para salir al BASIC y escribe `LOAD`
otra vez.

## Desarrollo

Para compilarlo y jugarlo en un Mac con tu propia copia del emulador:

```sh
brew install cc65 node
tools/setup.sh      # solo la primera vez en cada clon
./JUGAR.command     # abre el juego en el navegador, en localhost:6502
./PLAY.command      # lo mismo, en inglés
```

- `tools/build.sh` compila en español e `IDIOMA=en tools/build.sh` en inglés; `tools/release.sh` regenera `web/es` y `web/en`.
- Los textos se escriben en español y se traducen en `tools/ingles.py`; si falta alguno, la construcción en inglés se para y dice cuál.
- `/tmp/a2venv/bin/python tools/bot.py floppy` (o `block`) juega la historia entera sola; las pruebas, en docs/MISIONES.md y docs/MEMORIA.md.
- [docs/PROMPT.md](docs/PROMPT.md): por dónde empezar, qué documento cuenta cada cosa y las trampas conocidas.

## Estado

Probado en un Apple IIe real y grabado en un disquete desde el propio juego, con `G`. Las pruebas automáticas se hacen en emuladores. Por confirmar en el
Apple: la carga con la tarjeta A2Pico.

## Licencia

El código fuente tiene [licencia MIT](LICENSE). No cubre lo que es de otros (los nombres, el logotipo, los personajes y la ilustración de portada de Grand Theft
Auto, y las canciones), ni los discos, audios e imágenes que lo contienen: esos están aquí solo para jugar, gratis. El detalle, en [LICENSE](LICENSE).
