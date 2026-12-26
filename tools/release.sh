#!/bin/sh
# Genera web/: imagenes de disco y audios para la entrada de cassette
set -e
cd "$(dirname "$0")/.."; tools/build.sh
python3 - <<'P'
po=open('build/golpe.po','rb').read(); d=bytearray(143360)
log=[0,7,14,6,13,5,12,4,11,3,10,2,9,1,8,15]
for t in range(35):
    for p in range(16):
        b=(4+(p>>2)) if p&1 else p>>2; s=t*4096+b*512+((p>>1)&1)*256; q=t*4096+log[p]*256; d[q:q+256]=po[s:s+256]
open('web/golpe.dsk','wb').write(d); open('web/golpe.po','wb').write(po)
P
build/tools/c2t -2bc8 build/golpe,2000 web/golpe-jugar-rapido.wav
build/tools/c2t -2b build/golpe,2000 web/golpe-jugar-seguro.wav
build/tools/c2t-96h web/golpe.dsk web/golpe-grabar-disco.wav
/tmp/a2venv/bin/python -c "
import sys; sys.path.insert(0, 'tools')
import scenes
scenes.view(scenes.enc(scenes.s_title())).resize((560, 384), 0).save('web/captura.png')"
