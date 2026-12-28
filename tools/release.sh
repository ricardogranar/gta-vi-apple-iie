#!/bin/sh
# Genera web/: imagenes de disco, audios para la entrada de cassette y capturas
set -e
cd "$(dirname "$0")/.."; tools/build.sh; mkdir -p web
/tmp/a2venv/bin/python - <<'P'
import sys; sys.path.insert(0,'tools')
po=open('build/golpe.po','rb').read(); d=bytearray(143360)
log=[0,7,14,6,13,5,12,4,11,3,10,2,9,1,8,15]
for t in range(35):
    for p in range(16):
        b=(4+(p>>2)) if p&1 else p>>2; s=t*4096+b*512+((p>>1)&1)*256; q=t*4096+log[p]*256; d[q:q+256]=po[s:s+256]
open('web/gta.dsk','wb').write(d); open('web/gta.po','wb').write(po)
from driver import G
from partida import a_pie
from PIL import Image
g=G(); g.c('run 400'); g.shot('build/t/w0.ppm'); g.close()
g=a_pie(8,two=True,nx=150,nx2=112); g.fl(2); g.shot('build/t/w1.ppm'); g.close()
g=a_pie(0,nx=214); g.fl(2); g.c('btn 1 1','run 10','btn 1 0','run 110','btn 1 1','run 10','btn 1 0'); g.joy(127,0); g.fl(60); g.shot('build/t/w2.ppm'); g.close()
for i,n in enumerate(('captura','captura-calle','captura-coche')): Image.open(f'build/t/w{i}.ppm').crop((0,0,560,384)).save(f'web/{n}.png')
P
/tmp/a2venv/bin/python tools/cinta.py web
# c2t -8: funciona con las dos polaridades de audio; alargar.py da margen al tono inicial que espera la ROM
build/tools/c2t -8 web/gta.dsk build/t/disquete.wav >/dev/null 2>&1
python3 tools/hw/alargar.py build/t/disquete.wav web/gta-grabar-disquete.wav 2
