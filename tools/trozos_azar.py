#!/usr/bin/env python3
"""Prueba el descompresor (src/unp.inc, src/turnos.s) con trozos al azar, para cuando se toque el compresor, el formato o las ranuras.

Uso: tools/trozos_azar.py [N]      (despues de tools/build.sh; N llena N almacenes, 20 si no se dice: unos 2000 trozos en 10 s)
Llena el almacen de trozos de cualquier longitud, en cualquier frontera de pagina, bloque y banco, los trae con "trozo" (y con
"trozoaux" los que caen en $6000-$BFFF de la auxiliar) y comprueba que los datos son exactos, que la pila y los conmutadores
quedan como estaban y que no se ha tocado nada mas que vec..vec+10, UBUF y los octetos PPLC y PPLC+1 de la auxiliar. Uno de cada ocho copia ademas de lo que habia en la memoria delante del destino.
"""
import os, random, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); os.chdir(R); sys.path.insert(0, 'tools')
import pack
from driver import G
C = r'''
#define main emu_main
#include "../../tools/emu.c"
#undef main
static u8 pre[2][0x10000],prel[2][0x1000],b[1<<22]; static int g4(u8*p){ return p[0]|p[1]<<8|p[2]<<16|p[3]<<24; }
int main(int c,char**v){ FILE*f=fopen(v[1],"rb"); fread(b,1,sizeof b,f); fclose(f); f=fopen(v[2],"rb"); fread(ram,1,sizeof ram,f); fread(lcb1,1,sizeof lcb1,f); fclose(f);
  int w[7]; for(int i=0;i<6;i++)w[i]=strtol(v[3+i],0,16); int tro=w[0],tra=w[1],tl=w[2],th=w[3],vec=w[4],ubuf=w[5],na=c-9,n=g4(b); u8*q=b+4,*t=q+na*4096;
  for(int i=0;i<na;i++){ int r=strtol(v[9+i],0,16); memcpy(r&1?lcb1[r&2?0:1]:ram[1]+r*256,q+i*4096,4096); }
  for(int i=0;i<n;i++,t+=16+0x4000)for(int m=0;m<2;m++){ int p=g4(t),bk=g4(t+4)&255,lz=g4(t+4)>>8,a=g4(t+8),l=g4(t+12),x=0; u8*d=t+16;
    if(m){ int r=strtol(v[9+p/4096],0,16); if(r<0x60||r>=0xC0)continue; x=r*256+p%4096; if(x+lz>0xC000)continue; }
    ram[0][tl]=p; ram[0][th]=p>>8; lcread=lcwrite=lcbank2=1; memcpy(pre,ram,sizeof ram); memcpy(prel,lcb1,sizeof lcb1);
    S=0xFF; push(2); push(0xFF); A=x; X=x>>8; Y=i; PC=m?tra:tro; u64 c0=cyc; while(PC!=0x300&&!dead&&cyc-c0<20000000)step();
    if(PC!=0x300||S!=0xFF||ramrd||ramwrt||altzp||!lcread||!lcwrite||!lcbank2){ printf("mal estado: trozo %d (%d) PC=%04X S=%02X\n",i,m,PC,S); return 1; }
    for(int k=0;k<2;k++)for(x=0;x<0x10000;x++){ int en=k==bk&&x>=a&&x<a+l; if(en?ram[k][x]!=d[x-a]:ram[k][x]!=pre[k][x]&&!(k?x>>8==ubuf>>8||x==PPLC||x==1+PPLC:x>=vec&&x<=vec+10||x>>8==1)){ printf("%s: trozo %d (%d) en %d, %04X\n",en?"datos distintos":"toca otra cosa",i,m,k,x); return 1; } }
    if(memcmp(lcb1,prel,sizeof lcb1)){ printf("toca un banco 1: trozo %d (%d)\n",i,m); return 1; } }
  puts("bien"); return 0; }
'''
def dato(r):
    k = r.randrange(6); n = r.choice([1, 2, 3, 127, 128, 129, 255, 256, 257, 300, 511, 512, 513, 6000, r.randrange(1, 9000)]); az = lambda n: bytes(r.randrange(256) for _ in range(n))
    if k == 0: return az(1) * n
    if k == 1: return az(n)
    if k == 2: p = az(r.randrange(1, 700)); return (p * (n // len(p) + 1))[:n]
    if k == 3: a = az(r.randrange(2, 30)); return bytes(r.choice(a) for _ in range(n))
    if k == 4: s = open('build/coche.bin', 'rb').read(); i = r.randrange(len(s) - 1); return s[i:i + n]
    o = bytearray(az(1))
    while len(o) < n:
        if r.random() < .3: o += az(r.randrange(1, 300))
        else:
            d = r.randrange(1, len(o) + 1)
            for _ in range(r.choice([1, 2, 3, 10, 255, 256, 257, 300])): o.append(o[-d])
    return bytes(o[:n])
def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 20; ran = re.search(r'RANURAS (.*)', open('src/ranuras.inc').read()).group(1).replace('$', '').split(',')
    open('build/tools/trozos_azar.c', 'w').write(C.replace('PPLC', '0x' + re.search(r'^PPLC=\$(\w+)', open('src/ranuras.inc').read(), re.M).group(1))); subprocess.check_call(['clang', '-O2', '-w', '-o', 'build/tools/trozos_azar', 'build/tools/trozos_azar.c'])
    g = G(); g.c('run 400', 'dumpmem build/t/azar.mem'); g.regs(); g.close(); ubuf = int(re.search(r'^UBUF=\$(\w+)', open('src/turnos.s').read(), re.M).group(1), 16)
    arg = [f'{x:x}' for x in [*(g.L[n] for n in ('trozo', 'trozoaux', 'tzl', 'tzh', 'vec')), ubuf]]
    mem = open('build/t/azar.mem', 'rb').read()
    def uno(k):
        r = random.Random(k); alm = bytes(r.randrange(256) for _ in range(r.randrange(6000))); T = b''; n = 0
        while 1:
            d = dato(r); bk = r.randrange(2); a = r.randrange(0x2000, 0x6000 - len(d) + 1); a = r.choice([a, a & ~255, 0x6000 - len(d)]); z = b''
            if r.random() < .12: bk = 0; a = 0x2000; i = r.randrange(0x1000, 0x1F00); d = (mem[i:i + r.randrange(2, 200)] + d)[:0x3000]; z = pack.comprime(d, 0, a, mem[0x1000:0x2000], b'\1' * 0x1000)
            z = z or pack.comprime(d, bk, a)
            if len(alm) + len(z) > 4096 * len(ran): break
            T += b''.join(x.to_bytes(4, 'little') for x in (len(alm), bk | len(z) << 8, a, len(d))) + d.ljust(0x4000, b'\0'); alm += z; n += 1
        f = f'build/t/azar{k}'; open(f, 'wb').write(n.to_bytes(4, 'little') + alm.ljust(4096 * len(ran), b'\xaa') + T)
        o = subprocess.run(['build/tools/trozos_azar', f, 'build/t/azar.mem', *arg, *ran], capture_output=True, text=True); os.remove(f); return k, n, (o.stdout + o.stderr).strip()
    with ThreadPoolExecutor(int(os.environ.get('J', 3))) as ex: S = list(ex.map(uno, range(N)))
    mal = [x for x in S if x[2] != 'bien']; [print('  FALLO', x) for x in mal]; print(f'{sum(x[1] for x in S)} trozos en {N} almacenes:', 'mal' if mal else 'TODO BIEN'); sys.exit(bool(mal))
if __name__ == '__main__': main()
