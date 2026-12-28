#!/bin/sh
# Prepara un clon nuevo: Python, c2t, emulador de pruebas y Apple2TS (carpeta emulador/)
# Uso: tools/setup.sh            todo
#      tools/setup.sh basico     sin Apple2TS (no hace falta node)
set -e
cd "$(dirname "$0")/.."; R="$PWD"
C2T=76c7a64c388c850db8bc9705be6ef52f04b2abd8
A2TS=92c51ef8309eef2ef5305c5bc6f2d8365b48cf86
for p in ca65 clang git python3 rsync; do
  command -v $p >/dev/null || { echo "Falta $p (ca65 se instala con: brew install cc65)"; exit 1; }
done
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
traer() { git init -q "$W/$1"; git -C "$W/$1" fetch -q --depth 1 "$2" "$3"; git -C "$W/$1" checkout -q FETCH_HEAD; }

[ -x /tmp/a2venv/bin/python ] || python3 -m venv /tmp/a2venv
/tmp/a2venv/bin/pip install -q pillow numpy
mkdir -p build/tools build/t
traer c2t https://github.com/datajerk/c2t.git $C2T
for n in c2t c2t-96h; do clang -w -Wno-strict-aliasing -I"$W/c2t" -O3 -o build/tools/$n "$W/c2t/$n.c" -lm; done
mkdir -p build/hw; clang -O2 -w -o build/emu tools/emu.c; clang -O2 -w -o build/hw/emuhw tools/hw/emuhw.c -lm
clang -O2 -w -o build/tools/apreta tools/apreta.c
tools/build.sh
[ "$1" = basico ] && exit 0

command -v npm >/dev/null || { echo "Falta node/npm para compilar Apple2TS"; exit 1; }
traer a2ts https://github.com/ct6502/apple2ts.git $A2TS
( cd "$W/a2ts" && npm ci --no-audit --no-fund && node tools/copy-wasm.mjs && node tools/i18n/ensure-catalogs.mjs \
  && NODE_OPTIONS=--max-old-space-size=8192 npx vite build )
mkdir -p emulador
rsync -a --delete --exclude disks --exclude collections --exclude '*.map' --exclude CNAME --exclude juego "$W/a2ts/dist/" emulador/
cp "$W/a2ts/LICENSE" emulador/LICENSE-Apple2TS.txt
python3 tools/hw/getroms.py   # ROM para las pruebas fieles; quedan en build/hw, fuera de git
echo "Listo. Abre JUGAR.command para jugar."
