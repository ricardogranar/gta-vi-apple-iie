# GOLPE ATLÁNTICO

Juego original de mundo abierto y robos para **Apple IIe Enhanced de 128 KB**, escrito en
ensamblador 65C02 y pensado para pantalla monocroma. Cabe en un disquete de 5,25".

![Portada](web/captura.png)

Nora, mensajera y mecánica, se enfrenta a OMNIA, la empresa que controla la red de una isla
volcánica. Se conduce en tercera persona y se recorre a pie en vista lateral.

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
