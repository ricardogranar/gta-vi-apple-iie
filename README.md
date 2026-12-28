# GTA VI — VICE CITY (Apple IIe)

**English** · [Español](README.es.md)

A reimagining of *Grand Theft Auto VI* for the **128 KB Apple IIe Enhanced**, written in 65C02 assembly for a monochrome screen (280×192),
by **[ricardostudio.com](https://ricardostudio.com)** (Ricardo Graña, “G.RICH”). It fits on one 5.25" floppy, and it comes in English and Spanish.

> Unofficial tribute, made by a fan and based on *Grand Theft Auto* by Rockstar Games. Not affiliated with, sponsored by or approved by
> Rockstar Games or Take-Two Interactive. Trademarks, characters and music belong to their owners. Free and open project: not for sale.

![Title screen](web/en/cover.png)

Lucia Caminos and Jason Duval steal cars, copy a tape they should not have and upset a very rich woman, in fifteen missions and six endless side jobs
across 33 screens and six neighborhoods. You explore on foot, seen from the side, and drive in third person. The police remember you (**WANTED**, 0 to 5
bars), money is in **$**, and one or two people can play. The title screen plays the chorus of “Flower in a Hurricane” (Justice feat. Tame Impala, SZA
and King Gizzard & The Lizard Wizard) in two voices plus percussion through the Apple's built-in speaker.

## Try it on a Mac

```sh
brew install cc65 node
tools/setup.sh      # only the first time in each clone
./PLAY.command      # opens the game in your browser, at localhost:6502
./JUGAR.command     # the same, in Spanish
```

## Controls

| | On foot | Driving |
|---|---|---|
| Title: `1` / `2`, ← / → | one or two players; Lucia or Jason | |
| Title: button, `N` | start or resume the game; start a new one | |
| Title: `R`, `M` | next song; mute | |
| Title: `G` | copy the game to a floppy (the program, not your progress). Best done before playing: it also works afterwards, but the floppy gets a different title picture | |
| Stick / arrows | run, jump, climb down | accelerate, brake, steer |
| Button 0 / Z | fire (or punch, when out of ammo) | turbo |
| Button 1 / Space | enter, steal, use, talk, skip a line of dialogue | get out (almost stopped); on the move, jump to the car next to you or shoot at the police car |
| `R` | loop the music; `R` again, next song | same |
| `M` | mute; `M` again, back to normal | same (muted, you hear the engine) |
| `ESC` | pause; `Q`, back to the title (your game is kept until you switch off) | same |

With two players, the first uses the joystick and the second the keyboard; with one, both work (with no joystick connected, the title screen warns you
and does not start a two-player game). The line below the picture always says what to do and where to go.

## Music

Like the games of the time, each place plays one phrase of its song when you arrive and then goes quiet; the next place plays the phrase that follows.
`R` makes the song loop and `M` mutes it. The title screen always plays the whole song.

## In `web/`

`web/index.html` lets you pick a language. In `web/en` (and in `web/es`, with Spanish file names):

- `gta-en.dsk`, `gta-en.po`: disk image.
- `gta-en-play-fast.wav` (1 min 34 s), `gta-en-play-safe.wav` (6 min 59 s): to play through the cassette input (type `LOAD` on the Apple). If a part
  fails, do not restart: rewind the audio and play it again; it only picks up what is missing.
- `gta-en-make-floppy.wav`: writes the floppy straight from audio.

If you press Ctrl-Reset during the load and then `LOAD` does nothing or `LOADING ERROR` appears, type `LOAD` again; if nothing changes, restart with
Open Apple + Ctrl + Reset, press Ctrl-Reset to get to BASIC and type `LOAD` once more.

## Development

The source comments and the documents in `docs/` are in Spanish.

- `IDIOMA=en tools/build.sh` builds the English version (without `IDIOMA`, the Spanish one); `tools/release.sh` regenerates `web/en` and `web/es`.
- All texts are written in Spanish and translated in `tools/ingles.py`; if one is missing, the English build stops and says which.
- `/tmp/a2venv/bin/python tools/bot.py floppy` (or `block`) plays the whole story by itself.
- [docs/PROMPT.md](docs/PROMPT.md): where to start, what each document covers and the known traps.

## Status

An earlier version (Spanish only, with the music always playing) has been loaded on a real Apple IIe, with a good first impression. The current one (two
languages, music in phrases, new credits) has been tested in emulators, not on the real machine yet.
