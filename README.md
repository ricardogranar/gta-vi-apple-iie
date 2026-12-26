# GTA VI — VICE CITY (Apple IIe)

Reinterpretación de *Grand Theft Auto VI* para **Apple IIe Enhanced de 128 KB**, en
ensamblador 65C02 y pantalla monocroma (280×192). Cabe en un disquete de 5,25".

![Portada](web/captura.png)

Lucía Caminos, con Jason Duval de aliado, roba coches y copia una cinta en Leonida /
Vice City: Downtown, el Malibu Club, el almacén Malibu 04 y el faro como final. La
portada suena a «Flower in a Hurricane» (Justice feat. Tame Impala, SZA y King Gizzard &
The Lizard Wizard): arreglo de 16 compases a dos voces y percusión por el altavoz `$C030`.
Se conduce en tercera persona y se recorre a pie en vista lateral. El nivel de búsqueda
es la **BUSCADA** (0–5 barras).

## Probarlo en el Mac

```sh
brew install cc65 node
tools/setup.sh      # solo la primera vez en cada clon
./JUGAR.command     # abre el juego en el navegador, en localhost:6502
```

## Controles

| | A pie | En coche |
|---|---|---|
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
