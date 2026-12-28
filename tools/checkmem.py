# Comprueba que el cargador deja en memoria exactamente lo que empaqueto tools/pack.py: nucleo, tarjeta de lenguaje, almacen y la portada en la pagina 2
import subprocess,sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from almacen import bloques
R=lambda n: open(f'build/{n}.bin','rb').read()
lam=R('lamina'); po=open('build/golpe.po','rb').read(); assert lam in [po[i*4096:i*4096+8192] for i in range(1,34)]
for mode in ('floppy','block'):
    o=subprocess.run(['build/emu','build/golpe.po',mode],input='until 6000 1500\nregs\ndumpmem build/checkmem.mem\nregs\n',capture_output=True,text=True).stdout.split('\n')
    assert o[0]=='hit',o[:3]; mem=open('build/checkmem.mem','rb').read()   # 64 KB principales, 64 auxiliares y los bancos 1 de $D000 (4 y 4)
    for n,a in (('nucleo',0x6000),('lcprep',0xD000)): d=R(n); assert mem[a:a+len(d)]==d,(mode,n)
    assert mem[0x4000:0x6000]==lam,(mode,'portada')
    for i,(a,b) in enumerate(bloques()): assert mem[a:a+4096]==b,(mode,'bloque',i)
    print(mode,'memoria exacta;',o[1].split('cyc=')[1].split()[0],'ciclos hasta arrancar')
