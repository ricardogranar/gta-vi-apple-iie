#!/usr/bin/env python3
"""Juega partidas largas (tools/media_hora.py) en un emulador que vigila los indices: avisa de cada "sta tabla,x" (o lda, inc...) que cae
fuera de la variable cuyo nombre lleva la instruccion. Asi se ve un indice perdido aunque el juego no se cuelgue.

Uso: tools/limites.py [palanca|teclado|dos] [minutos] [primera semilla] [partidas]      (despues de tools/build.sh)
Cubre las variables de BSS ($1A00-$1FFF) y las de pagina cero, a pie y al volante. SABIDAS son accesos a proposito a la variable vecina; los bloques
de los dos jugadores (p1blk y p2blk, a PLEN bytes) se recorren con X=0 o X=PLEN.
"""
import collections, os, re, subprocess, sys
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); os.chdir(R); sys.path.insert(0, 'tools')
import sombra, turnos
SABIDAS = {('lastseg', 'mbuf'), ('ccv', 'ord'), ('hl_', 'hr_'), ('psf', 'bzf')}      # mbuf-1,x; ord-1,x; bordes izquierdo y derecho; las dos plazas de lej
# rutinas que copian o borran de una vez un bloque entero de variables seguidas (el enemigo; la foto de la partida: mpc a mron; por donde iba cada emisora: mcnt a mnf). El compositor de pantallas (AUXD)
# tampoco se mira: usa la pagina cero de a pie como suya, con sus nombres, mientras no se juega (lo vigilan tools/masivas, clase TABLA, y azar_escenas.py)
BLOQUES = {'swapg', 'enemini', 'mfoto', 'mnueva', 'mrest', 'mguar', 'mrecu'}
NUEVO = r'''
static u16 vi_[2][65536],vf_[2][65536]; static u8 vq_[1<<20]; static FILE*vg_; static int fase=0,tro,tx[5],pu[3];
static void limites(void){ vg_=fopen(getenv("LIMITES"),"a"); FILE*f=fopen(getenv("LIMITES_T"),"r"); int t,a,n; if(fscanf(f,"%x %d %d %d %d %d %x %x %x",&tro,tx,tx+1,tx+2,tx+3,tx+4,pu,pu+1,pu+2)!=9)exit(9);
  while(fscanf(f,"%d %d %d",&t,&a,&n)==3) for(int i=a;i<a+n;i++){ vi_[t][i]=a; vf_[t][i]=a+n; } fclose(f); }
static void lim(void){ if(PC==pu[0])fase=1; else if(PC==pu[1])fase=2; else if(PC==pu[2])fase=3;
  if(PC==tro){ if(X==tx[0]||X==tx[1])fase=1; else if(X==tx[2]||X==tx[3])fase=2; else if(X==tx[4])fase=3; }
  if(fase!=1&&fase!=2)return; if(PC>=0xC000&&PC<0xD000||PC>=0x2000&&PC<0x4000)return;     // (ahi solo hay codigo en la portada)
  u8 o=rd(PC); u16 b,e; int lo=o&31;
  if(lo==0x1D||lo==0x1E||lo==0x19||o==0xBC){ if(lo==0x19&&0)return; b=rd(PC+1)|rd(PC+2)<<8; int y=lo==0x19||o==0xBE; e=b+(y?Y:X); }
  else if(lo==0x15||lo==0x16||o==0x74||o==0x94||o==0xB4||o==0x34){ b=rd(PC+1); e=(u8)(b+((o==0x96||o==0xB6)?Y:X)); }
  else return;
  if(b>=0x2000)return; int t=fase-1; if(!vf_[t][b]||(e>=vi_[t][b]&&e<vf_[t][b]))return;
  unsigned h=((unsigned)PC*16u+(e&15)+t*8191u)&0xFFFFF; if(vq_[h])return; vq_[h]=1; fprintf(vg_,"%d %04X %02X %04X %04X %llu\n",fase,PC,o,b,e,(unsigned long long)cyc); fflush(vg_); }
'''
def emulador():
    s = open('tools/emu.c').read(); a = 'static void step1(void){'; assert s.count(a) == 1; s = s.replace(a, NUEVO + a + ' lim();')
    a = '  char l[512]; while(fgets'; assert s.count(a) == 1; s = s.replace(a, '  limites();' + a); open('build/tools/emu_lim.c', 'w').write(s)
    subprocess.check_call(['clang', '-O2', '-w', '-o', 'build/tools/emu_lim', 'build/tools/emu_lim.c'])
def tabla(f, cfg):
    D = turnos.lee('build/main.dbg'); seg = {s['id']: s['name'] for s in D['seg']}; o = [cfg]
    for t, zp in enumerate(('ZPPIE', 'ZPCOCHE')):
        for x in D['sym']:
            if x.get('type') == 'lab' and seg.get(x.get('seg')) in ('BSS', 'ZEROPAGE', zp) and x['name'][0] != '@' and int(x.get('size', 0)): o.append(f"{t} {int(x['val'], 16)} {x['size']}")
    open(f, 'w').write('\n'.join(o) + '\n')
def main():
    a = (sys.argv[1:] + [''] * 4)[:4]; emulador(); d = os.path.abspath('build/t'); reg, tab = f'{d}/limites.txt', f'{d}/limites.tab'; os.path.exists(reg) and os.remove(reg)
    L = {n: int(x, 16) for x, n in re.findall(r'al ([0-9A-F]{6}) \.(\w+)', open('build/main.lbl').read())}; T = {n: int(v) for n, v in re.findall(r'T_(\w+)=(\d+)', open('build/trozos.inc').read())}
    tabla(tab, ' '.join([f"{L['trozo']:x}", *(str(T[x]) for x in ('PIE', 'AUXPIE', 'COCHE', 'AUXCOCHE', 'TITULO')), *(f'{L[x]:x}' for x in ('footenter', 'driveinit', 'title'))]))
    r = subprocess.run([sys.executable, 'tools/media_hora.py', a[0] or 'todos', a[1] or '10', a[2] or '0', a[3] or '1'], env={**os.environ, 'EMU': os.path.abspath('build/tools/emu_lim'), 'LIMITES': reg, 'LIMITES_T': tab}, capture_output=True, text=True)
    print(r.stdout.strip() + r.stderr[-800:]); nom = sombra.nombres(); V = collections.OrderedDict()
    D = turnos.lee('build/main.dbg'); seg = {s['id']: s['name'] for s in D['seg']}; var = sorted((int(x['val'], 16), x['name'], seg[x['seg']]) for x in D['sym'] if x.get('type') == 'lab' and seg.get(x.get('seg')) in ('BSS', 'ZEROPAGE', 'ZPPIE', 'ZPCOCHE') and x['name'][0] != '@')
    def v(q, f): return max(x for x in var if x[0] <= q and x[2] != ('ZPCOCHE' if f == 1 else 'ZPPIE'))[:2]
    p1, p2 = (next(x[0] for x in var if x[1] == n) for n in ('p1blk', 'p2blk')); pl = p2 - p1
    for l in open(reg) if os.path.exists(reg) else ():
        f, pc, o, b, e, c = l.split(); f = int(f); b, e = int(b, 16), int(e, 16); p, q = v(b, f), v(e, f)
        if (p[1], q[1]) in SABIDAS or p1 <= b < p2 and (e == b + pl or b == p1 and e < p2 + pl): continue
        if re.split(r'[ +]', nom(int(pc, 16), f))[0] == 'AUXD' or re.split(r'[ +]', nom(int(pc, 16), f) + ' ')[1] in BLOQUES: continue
        k = (sombra.FASE[f], nom(int(pc, 16), f), o, f'{p[1]}+{b - p[0]}'); V.setdefault(k, []).append((f'{q[1]}+{e - q[0]}', c))
    mal = 0
    for k, s in sorted(V.items()):
        mal += 1; print(f'  {k[0]}: {k[1]} ({k[2]}) con {k[3]} cae en', ' '.join(x[0] for x in s[:6]), f'(ciclo {s[0][1]})')
    print('LIMITES: ' + (f'{mal} avisos' if mal else 'nada fuera')); sys.exit(bool(mal) or r.returncode)
if __name__ == '__main__': main()
