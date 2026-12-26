#!/bin/sh
# Compila, arranca desde disquete y desde bloques a la vez, mide FPS y monta capturas
cd "$(dirname "$0")/.."; tools/build.sh || exit 1
mkdir -p build/blk; sed 's#build/\(.\).ppm#build/blk/\1.ppm#' tools/t1.txt > build/t2.txt
build/emu build/golpe.po floppy < tools/t1.txt > build/f.log 2>&1 &
build/emu build/golpe.po block < build/t2.txt > build/b.log 2>&1 &
wait; echo "== disquete"; cat build/f.log; echo "== bloques"; cat build/b.log
/tmp/a2venv/bin/python - <<'P'
import re
from PIL import Image
for n in 'fb':
    r=[(int(a),int(b)) for a,b in re.findall(r'cyc=(\d+) flips=(\d+)',open(f'build/{n}.log').read())]
    print(n,['%.1f fps'%((q[1]-p[1])*1015625/(q[0]-p[0])) for p,q in zip(r,r[1:]) if q[0]>p[0]])
o=Image.new('RGB',(1128,776))
for i,n in enumerate('abcd'): o.paste(Image.open(f'build/{n}.ppm'),((i%2)*568,(i//2)*392))
o.save('build/run.png')
P
