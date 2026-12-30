# GTA VI — VICE CITY (Apple IIe)

**English** · [Español](README.es.md)

A reimagining of *Grand Theft Auto VI* for the **128 KB Apple IIe Enhanced**, written in 65C02 assembly for a monochrome screen (280×192),
by **[ricardostudio.com](https://ricardostudio.com)** (Ricardo Graña, “G.RICH”). It fits on one 5.25" floppy.

**The whole game is available in two languages, English and Spanish**, each with its own disk and audio files.

> Unofficial tribute, made by a fan and based on *Grand Theft Auto* by Rockstar Games. Not affiliated with, sponsored by or approved by
> Rockstar Games or Take-Two Interactive. Trademarks, characters and music belong to their owners. Free and open project: not for sale.

![Title screen](web/en/cover.png)

## Play it

### In your browser, nothing to install

**[▶ Play in English](https://apple2ts.com/?machine=iie&boot=1&appmode=game&color=white&s6d1=https%3A%2F%2Fraw.githubusercontent.com%2Fricardogranar%2Fgta-vi-apple-iie%2Fmain%2Fweb%2Fen%2Fgta-en.dsk)** · **[▶ Play in Spanish](https://apple2ts.com/?machine=iie&boot=1&appmode=game&color=white&s6d1=https%3A%2F%2Fraw.githubusercontent.com%2Fricardogranar%2Fgta-vi-apple-iie%2Fmain%2Fweb%2Fes%2Fgta-es.dsk)**

The links open the game in [Apple2TS](https://apple2ts.com), an online Apple II emulator. **Click on the screen** so the browser lets the sound through.
On the title screen, `←` / `→` choose Lucia or Jason and `Space` starts. Then the arrows move, `Space` steals a car, enters or talks, and `Z` fires. The
line below the picture always tells you what to do; all the keys are in [Controls](#controls).

### On a real Apple IIe, through the audio cable

You need an **Apple IIe Enhanced with 128 KB**, a computer and a **3.5 mm audio cable**. A floppy is only needed if you want to keep a copy.

1. [Download the ZIP](https://github.com/ricardogranar/gta-vi-apple-iie/archive/refs/heads/main.zip), unzip it and double-click `web/index.html`. Pick your language: the page guides you through every step.
2. Connect the computer's headphone output to the **cassette input** of the Apple IIe. Turn the volume up to the maximum and silence notifications.
3. On the Apple, at the `]` prompt and with `Caps Lock` down, type `LOAD` and press `Return`.
4. Press Play on the page, under “Fast load”, and wait a minute and a half for the title screen.

If the Apple asks for the audio again, play it again from the beginning: it only picks up what is missing. If it keeps asking, use the “Safe load”
(seven minutes). To make a floppy that boots by itself, press `G` twice on the title screen; it erases the disk in drive 1.

### In another emulator, or with a card

| | `.dsk`, for emulators and disk-copy programs | `.po`, for the A2Pico card |
|---|---|---|
| English | [gta-en.dsk](https://github.com/ricardogranar/gta-vi-apple-iie/raw/main/web/en/gta-en.dsk) | [gta-en.po](https://github.com/ricardogranar/gta-vi-apple-iie/raw/main/web/en/gta-en.po) |
| Spanish | [gta-es.dsk](https://github.com/ricardogranar/gta-vi-apple-iie/raw/main/web/es/gta-es.dsk) | [gta-es.po](https://github.com/ricardogranar/gta-vi-apple-iie/raw/main/web/es/gta-es.po) |

Set the emulator to an Apple IIe Enhanced with 128 KB.

## The game

Lucia Caminos and Jason Duval steal cars, copy a tape they should not have and upset a very rich woman, in fifteen missions and six endless side jobs
across 33 screens and six neighborhoods. You explore on foot, seen from the side, and drive in third person. The police remember you (**WANTED**, 0 to 5
bars), money is in **$**, and one or two people can play. The title screen plays the chorus of “Flower in a Hurricane” (Justice feat. Tame Impala, SZA
and King Gizzard & The Lizard Wizard) in two voices plus percussion through the Apple's built-in speaker.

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

## If loading by audio fails

The page you load it from has a table of problems and fixes. Also, if you press Ctrl-Reset during the load and then `LOADING ERROR` appears, type `LOAD`
again; if nothing changes, restart with Open Apple + Ctrl + Reset, press Ctrl-Reset to get to BASIC and type `LOAD`
once more.

## Development

The source comments and the documents in `docs/` are in Spanish. To build it and play it on a Mac with your own copy of the emulator:

```sh
brew install cc65 node
tools/setup.sh      # only the first time in each clone
./PLAY.command      # opens the game in your browser, at localhost:6502
./JUGAR.command     # the same, in Spanish
```

- `IDIOMA=en tools/build.sh` builds the English version (without `IDIOMA`, the Spanish one); `tools/release.sh` regenerates `web/en` and `web/es`.
- All texts are written in Spanish and translated in `tools/ingles.py`; if one is missing, the English build stops and says which.
- `/tmp/a2venv/bin/python tools/bot.py floppy` (or `block`) plays the whole story by itself.
- [docs/PROMPT.md](docs/PROMPT.md): where to start, what each document covers and the known traps.

## Status

Tested on a real Apple IIe and written to a floppy from the game itself with `G`. The automatic tests run in emulators. Still to be confirmed on the real
machine: loading with the A2Pico card.

## License

The source code is under the [MIT license](LICENSE). It does not cover what belongs to others (the Grand Theft Auto names, logo, characters and title artwork,
and the songs), nor the disks, audio files and pictures that contain it: those are here only to play, free of charge. The details are in [LICENSE](LICENSE).
