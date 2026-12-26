#!/bin/sh
set -e
cd "$(dirname "$0")/.."
/tmp/a2venv/bin/python tools/assets.py
ca65 -g -I build -I src -o build/main.o src/main.s -l build/main.lst
ld65 -C src/game.cfg -Ln build/main.lbl build/main.o
ca65 -o build/boot.o src/boot.s && ld65 -C src/boot.cfg -o build/boot.bin build/boot.o
python3 - <<'P'
b=bytearray(143360); boot=open('build/boot.bin','rb').read(); m=open('build/main.bin','rb').read(); l=open('build/lc.bin','rb').read(); print('RAM alta',len(l),'de 8186'); q=open('build/title.bin','rb').read(); print('portada+musica',len(q),'de 8192'); g=q.ljust(0x2000,b'\0')+l.ljust(0x2000,b'\0')+m; open('build/golpe','wb').write(g)
b[:len(boot)]=boot; b[4096:4096+len(g)]=g  # carga en $2000; codigo en $6000
open('build/golpe.po','wb').write(b); print('codigo+datos',len(m),'de 24320 bytes')
P
