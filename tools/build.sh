#!/bin/sh
set -e
cd "$(dirname "$0")/.."
[ -n "$PY" ] || { PY=/tmp/a2venv/bin/python; [ ! -x build/venv/bin/python ] || PY=build/venv/bin/python; }   # el Python que tenga numpy y pillow
mkdir -p build/tools build/t
IDIOMA=${IDIOMA:-es}; export IDIOMA     # IDIOMA=en tools/build.sh: en ingles (tools/idioma.py)
[ build/tools/apreta -nt tools/apreta.c ] || clang -O2 -w -o build/tools/apreta tools/apreta.c
[ build/emu -nt tools/emu.c ] || clang -O2 -w -o build/emu tools/emu.c
$PY tools/idioma.py
$PY tools/trozos.py
$PY tools/assets.py
$PY tools/mundo.py     # misiones: guion, tablas y textos
$PY tools/ciudad.py    # fichas de las pantallas
$PY tools/fixbr.py
ca65 -g -I build -I src -o build/main.o src/main.s -l build/main.lst
ld65 -D $(cat build/espejos.txt) -C src/game.cfg -Ln build/main.lbl --dbgfile build/main.dbg -o build/nada build/main.o 2>build/ld.log || { cat build/ld.log; exit 1; }
grep -v 'needs fill bytes' build/ld.log || true
$PY tools/turnos.py   # nadie nombra codigo de un turno que puede no estar puesto
$PY tools/pack.py
