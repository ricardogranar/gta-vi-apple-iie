# GTA VI — VICE CITY (Apple IIe)

[English](README.md) · **Español**

Reinterpretación de *Grand Theft Auto VI* para **Apple IIe Enhanced de 128 KB**, en
ensamblador 65C02 y pantalla monocroma (280×192), de **[ricardostudio.com](https://ricardostudio.com)** (Ricardo Graña, «G.RICH»). Cabe
en un disquete de 5,25". Está en español y en inglés.

> Homenaje no oficial, hecho por un fan y basado en *Grand Theft Auto*, de Rockstar Games. Sin relación con Rockstar Games ni con Take-Two
> Interactive, que ni lo patrocinan ni lo han aprobado. Las marcas, los personajes y la música son de sus dueños. Proyecto abierto y gratuito: no se vende.

![Portada](web/es/portada.png)

Al arrancar muestra la pantalla de créditos con el logo de **RICARDO//STUDIO** (saltable) seguida de la
portada de **GTA VI / Vice City**. Lucía Caminos y Jason Duval (seleccionables en la
portada con `←` / `→`) roban coches y copian una cinta en Leonida / Vice City: Downtown
(`VICE RADIO`), Malibu Club, almacén `MALIBU 04` y el faro como final. La portada suena
al estribillo de «Flower in a Hurricane» (Justice feat. Tame Impala, SZA y King Gizzard &
The Lizard Wizard): bucle de 8 compases / 64 corcheas (~15,2 s a 126 BPM) a dos voces y
percusión por el altavoz `$C030`, con fanfarria de objetivo a juego. Se conduce en tercera
persona y se recorre a pie en vista lateral. El nivel de búsqueda aparece como **SE BUSCA**
(0–5 barras) y el dinero en **$**.

## Probarlo en el Mac

```sh
brew install cc65 node
tools/setup.sh      # solo la primera vez en cada clon
./JUGAR.command     # abre el juego en el navegador, en localhost:6502
./PLAY.command      # lo mismo, en inglés
```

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

Con dos jugadores, el primero usa la palanca y el segundo el teclado; con uno valen los dos (sin palanca conectada la portada avisa y no empieza). La
línea de abajo dice siempre qué hay que hacer y hacia dónde. Quince misiones y seis encargos, en 33 pantallas de seis barrios.

## Música

Como en los juegos de la época, al llegar a cada sitio suena una frase de su canción y se calla; en el sitio siguiente suena la frase que viene
detrás. Con `R` la canción suena en bucle y con `M` se quita. En la portada suena siempre entera.

## En `web/`

`web/index.html` da a elegir idioma. En `web/es` (y en `web/en`, con los nombres en inglés):

- `gta-es.dsk`, `gta-es.po`: imagen de disco.
- `gta-es-jugar-rapido.wav` (1 min 34 s), `gta-es-jugar-seguro.wav` (6 min 59 s): para jugar por la entrada de cassette
  (escribe `LOAD` en el Apple). Si falla un trozo, no reinicies: rebobina el audio y vuelve a ponerlo; solo se recogen los que faltan.
- `gta-es-grabar-disquete.wav`: graba el disquete desde el audio.

Si pulsas Ctrl-Reset mientras carga y luego `LOAD` no hace nada o sale `ERROR DE CARGA`, repite `LOAD`; si sigue igual, reinicia con
Manzana abierta + Ctrl + Reset, pulsa Ctrl-Reset para salir al BASIC y escribe `LOAD` otra vez.

## Desarrollo

- `tools/build.sh` compila en español e `IDIOMA=en tools/build.sh` en inglés; `tools/release.sh` regenera `web/es` y `web/en`.
- Los textos se escriben en español y se traducen en `tools/ingles.py`; si falta alguno, la construcción en inglés se para y dice cuál.
- `/tmp/a2venv/bin/python tools/bot.py floppy` (o `block`) juega la historia entera sola; las pruebas, en docs/MISIONES.md y docs/MEMORIA.md.
- [docs/PROMPT.md](docs/PROMPT.md): por dónde empezar, qué documento cuenta cada cosa y las trampas conocidas.

## Estado

La prueba 3 (27-12-2026, solo en español y con la música sonando siempre) se ha cargado en un Apple IIe real y la primera impresión fue buena. Lo que
hay ahora (dos idiomas, frases de música y créditos nuevos) está probado en emulador, no en el Apple. Por confirmar en el Apple: grabar un disquete
con `G` y arrancar de él, y la carga con la A2Pico.
