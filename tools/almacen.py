# Donde esta cada bloque: lo usan tools/pack.py y las pruebas. Las direcciones son las de un volcado (dumpmem de los emuladores):
# 64 KB principales, 64 auxiliares y los bancos 1 de $D000 (principal en $20000, auxiliar en $21000).
import re
BL=4096
def ranuras(): return [int(x,16) for x in re.search(r'define RANURAS (.*)',open('src/ranuras.inc').read()).group(1).replace('$','').split(',')]
def sitio(v):            # valor de src/ranuras.inc -> direccion en el volcado. Bit 0: banco 1 de la tarjeta; bit 1: memoria principal
    a=(v&0xFC)<<8; return (0x20000 if v&2 else 0x21000) if v&1 else a if v&2 else 0x10000+a
def mini():              # la ranura menuda: (numero de bloque, direccion en el volcado, octetos)
    v={k:int(x,16) if d else int(x) for k,d,x in re.findall(r'^(PMINI|MINI|NRAN)=(\$?)(\w+)',open('src/ranuras.inc').read(),re.M)}; return v['NRAN'],0x10100+(v['PMINI']<<8),v['MINI']
def nblk(): return {n:int(v) for n,v in re.findall(r'(\w+)=(\d+)',open('build/nblk.inc').read())}
def bloques():           # [(direccion en el volcado, 4096 bytes)] de los bloques del almacen
    d=open('build/almacen.bin','rb').read(); return [(sitio(v),d[k*BL:k*BL+BL]) for k,v in zip(range(nblk()['NALM']),ranuras())]
def quita(p):            # el menu de la portada (filas 176-191 de una pantalla de 8 KB) en negro: asi va la lamina en el disquete
    p=bytearray(p)
    for y in range(176,192): a=((y&7)<<10)+(((y>>3)&7)<<7)+(y>>6)*40; p[a:a+40]=bytes(40)
    return bytes(p)
def barra(a): return 0x350<=(a&0x3FF)<0x378      # la de progreso (src/barra.inc), dentro de la pagina 2
