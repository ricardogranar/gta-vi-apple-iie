# GTA VI — VICE CITY (Apple IIe)

Reinterpretación de *Grand Theft Auto VI* para **Apple IIe Enhanced de 128 KB**, en
ensamblador 65C02 y pantalla monocroma (280×192), por **Ricardo Graña («G.RICH»)**. Cabe
en un disquete de 5,25".

![Portada](web/captura.png)

Al arrancar muestra la pantalla de créditos **G.RICH** (~2,2 s, saltable) seguida de la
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
```

## Controles

| | A pie | En coche |
|---|---|---|
| Flechas ← / → en la portada | elegir Lucía (por defecto) o Jason | — |
| Palanca / flechas | correr, saltar, descolgarse | acelerar, frenar, girar |
| Botón 0 / Z | bengala (aturde al guardia) | turbo |
| Botón 1 / Espacio | robar o usar | bajar (casi parado) |

## En `web/`

- `golpe.dsk`, `golpe.po`: imagen de disco.
- `golpe-jugar-seguro.wav`, `golpe-jugar-rapido.wav`: para jugar por la entrada de cassette
  (escribe `LOAD` en el Apple).
- `golpe-grabar-disco.wav`: graba el disquete desde el audio.

## Desarrollo

- `tools/build.sh` compila; `tools/release.sh` regenera `web/`.
- `/tmp/a2venv/bin/python tools/bot.py floppy` (o `block`) juega la misión entera sola.
- [docs/PROMPT.md](docs/PROMPT.md): arquitectura, memoria, trampas conocidas y trabajo
  pendiente, listo para dárselo a otro agente.

## Sin probar todavía

La carga por audio en un Apple, la tarjeta A2Pico real y un Apple IIe real.
