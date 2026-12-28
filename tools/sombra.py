#!/usr/bin/env python3
"""Pasa las pruebas en un emulador que vigila cada acceso a memoria, para cazar lo que tools/turnos.py no puede ver leyendo el codigo.

Uso: tools/sombra.py [filtro de pruebas.py] [mapa]      (despues de tools/build.sh; unos 20 s con J=3)
     PROGRAMA=tools/historia.py tools/sombra.py -m 15      lo mismo con otro programa que juegue (pruebas_mision.py, historia.py, bot.py)
Avisa de:
  sin inicializar   se lee o se ejecuta RAM en la que nadie ha escrito desde el encendido (salvo INOCUAS)
  de otro turno     se lee o se ejecuta algo que escribio otro turno en una zona que comparten (la portada cuenta con el de a pie)
  vuelta perdida    un RTS vuelve a codigo de un turno que ya se ha cambiado por el otro
  pila              el punto mas bajo en cada turno (al volante, por debajo de $94 pisa el tramado)
(las tablas que la portada rehace con mastab, tras volver a leer la lamina, cuentan como del turno de a pie)
"mapa" escribe ademas que memoria se escribe, se lee y se ejecuta en cada turno (con eso se comprueba docs/MEMORIA.md).
No vigila lo que ocurre dentro de tools/hw (cassette y grabacion).
"""
import bisect, os, re, subprocess, sys
import numpy as np
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); os.chdir(R); sys.path.insert(0, 'tools')
import driver, turnos
FASE = ['arranque', 'a pie', 'volante', 'portada']; NF = 0x22000     # principal, auxiliar y los bancos 1 de $D000 (principal y auxiliar)
INOCUAS = {'rnd': 1, 'gfr': 1, 'fcnt': 1, 'tm': 1, 'vec': 11, 'p2blk': 13}     # semilla, contadores, registros de desplazamiento y swapp
NUEVO = r'''
#include <fcntl.h>
#include <unistd.h>
#include <sys/mman.h>
#define NF 0x22000
static u8 ini_[NF],tag_[NF],(*mp_)[4][NF],vis_[1<<20]; static int fase=0,gen=0,ncl,esp_,dev_,tro,tx[5],pu[3],mS[4]={255,255,255,255},ta[2],sgen[256],sfd=-1; static u16 pc0,sret[256];
static void avisa(char k,int ad,int t){ unsigned h=(pc0*31u+k*7+fase*5+t+(ad>>8)*1031u)&0xFFFFF; if(k!='S'){ if(vis_[h])return; vis_[h]=1; } char b[99]; int n=snprintf(b,99,"%c %04X %05X %d %d\n",k,pc0,ad,fase,t); if(write(sfd,b,n)!=n)exit(9); }
static int fis(u16 a,int w){ if(a<0x200)return altzp<<16|a; if(a<0xC000)return (w?ramwrt:ramrd)<<16|a; if(a<0xD000||!(w?lcwrite:lcread))return -1; return a<0xE000&&!lcbank2?0x20000+altzp*0x1000+a-0xD000:altzp<<16|a; }
static int comun(int i){ return i<0x800||(i>=0x1A00&&i<0x2000)||(i>=0x6000&&i<ncl)||(i>=0xD000&&i<esp_)||(i>=0xFF00&&i<0x10000)||(i>=0x10000&&i<0x10200)||(i>=0x10800&&i<0x10B00)||(i>=0x11000&&i<0x12000)||(tag_[i]==3&&i>=0x2000&&i<0x4000)||(tag_[i]==0&&fase==3&&((i>=0xF900&&i<0xFF00)||(i>=esp_&&i<esp_+0x400)))||(i>=0x16000&&i<0x1C000)||i>=0x1D000; }
static void sombra(void){ sfd=open(getenv("SOMBRA"),O_WRONLY|O_APPEND|O_CREAT,0644); int fd=open(getenv("MAPA"),O_RDWR|O_CREAT,0644); if(ftruncate(fd,12*NF))exit(9); mp_=mmap(0,12*NF,PROT_READ|PROT_WRITE,MAP_SHARED,fd,0);
  sscanf(getenv("SOMBRA_CFG"),"%x %x %d %d %d %d %d %x %x %x %x %x %x %x",&ncl,&tro,tx,tx+1,tx+2,tx+3,tx+4,pu,pu+1,pu+2,&esp_,ta,ta+1,&dev_); }
'''
def emulador():
    s = open('tools/emu.c').read()
    def r(a, b):
        nonlocal s
        assert s.count(a) == 1, ('tools/emu.c ha cambiado', a); s = s.replace(a, b)
    r('static u8 io(u16 a,int wr,u8 v){', NUEVO + 'static u8 io(u16 a,int wr,u8 v){')
    r('static u8 rd(u16 a){', 'static u8 rd0(u16 a){')
    r('static void wr(u16 a,u8 v){', '''static u8 rd(u16 a){ int i=fis(a,0); if(i>=0){ int e=(u16)(a-pc0)<3; mp_[1+e][fase][i]=1; if(pc0<0xC000||pc0>=0xD000){ if(!ini_[i])avisa('U',i,e); else if(tag_[i]!=fase&&!(fase==3&&tag_[i]==1)&&!comun(i))avisa('T',i,tag_[i]); } } return rd0(a); }
static void wr(u16 a,u8 v){ { int i=fis(a,1); if(i>=0){ ini_[i]=1; tag_[i]=fase==3&&pc0>=ta[0]&&pc0<ta[1]?1:fase; mp_[0][fase][i]=1; } }''')
    r('static void push(u8 v){ wr(0x100+S,v); S--; }', 'static void push(u8 v){ wr(0x100+S,v); S--; if(S<mS[fase]){ mS[fase]=S; avisa(\'S\',S,0); } }')
    r(' if(prof==1) hist[PC]++;', ''' pc0=PC; if(PC==pu[0])fase=1; else if(PC==pu[1])fase=2; else if(PC==pu[2])fase=3; else if(PC==dev_)fase=2;     // devuelc es lo ultimo que hace el coche: deshace guardlc antes de que llegue el turno de a pie
  if(PC==tro){ if(X==tx[0]||X==tx[1]){ fase=1; gen+=X==tx[0]; } else if(X==tx[2]||X==tx[3]){ fase=2; gen+=X==tx[2]; } else if(X==tx[4])fase=3; }
  if(prof==1) hist[PC]++;''')
    r('ram[1][n]=m;', '{ram[1][n]=m;ini_[0x10000+n]=1;tag_[0x10000+n]=fase;}')
    r('case 0x20:e=a16();PC--;', 'case 0x20:e=a16();PC--;sgen[S]=gen;sret[S]=PC;')
    r('case 0x60:PC=pull();PC|=pull()<<8;PC++;break;', "case 0x60:PC=pull();PC|=pull()<<8;if(PC>=ncl&&PC<0xC000&&sret[S]==PC&&sgen[S]!=gen)avisa('R',PC,0);PC++;break;")
    r('ram[0][n]=m;', '{ram[0][n]=m;ini_[n]=1;tag_[n]=fase;}'); r('  char l[512]; while(fgets', '  sombra(); char l[512]; while(fgets')
    open('build/tools/emu_sombra.c', 'w').write(s); subprocess.check_call(['clang', '-O2', '-w', '-o', 'build/tools/emu_sombra', 'build/tools/emu_sombra.c'])
def nombres():                       # direccion -> etiqueta, segun el turno
    D = turnos.lee('build/main.dbg'); seg = {s['id']: s['name'] for s in D['seg']}; S = {}
    for x in D['sym']:
        if x.get('type') == 'lab' and 'seg' in x and x['name'][0] != '@' and not x['name'].startswith('LOCAL'): S.setdefault(seg[x['seg']], []).append((int(x['val'], 16), x['name']))
    for v in S.values(): v.sort()
    otros = [set(), {'COCHE', 'AUXCOCHE', 'COCHELC'}, {'PIE', 'AUXPIE', 'ESPEJOS', 'TITLE', 'GRABA', 'GRABV'}, {'COCHE', 'AUXCOCHE', 'COCHELC'}]
    def f(a, fase):
        q = [(a - l[i - 1][0], s, l[i - 1][1]) for s, l in S.items() if s not in otros[fase] for i in [bisect.bisect(l, (a, '~'))] if i]
        d, s, n = min(q) if q else (0, '', '?'); return f'{s} {n}+{d}' if d < 0x800 else f'${a:04X}'
    return f
def main():
    a = sys.argv[1:]; mapa = 'mapa' in a; a = [x for x in a if x != 'mapa']; emulador(); d = os.path.abspath('build/t'); reg, mp = f'{d}/sombra.txt', f'{d}/mapa.bin'
    for f in (reg, mp): os.path.exists(f) and os.remove(f)
    L = {n: int(x, 16) for x, n in re.findall(r'al ([0-9A-F]{6}) \.(\w+)', open('build/main.lbl').read())}; T = {n: int(v) for n, v in re.findall(r'T_(\w+)=(\d+)', open('build/trozos.inc').read())}
    cfg = ' '.join([f"{driver.turnos()['pie'][0]:x} {L['trozo']:x}", *(str(T[x]) for x in ('PIE', 'AUXPIE', 'COCHE', 'AUXCOCHE', 'TITULO')), *(f'{L[x]:x}' for x in ('footenter', 'driveinit', 'title', '__ESPEJOS__', 'mastab', 'ftables', 'devuelc'))])
    r = subprocess.run([sys.executable, os.environ.get('PROGRAMA', 'tools/pruebas.py'), *a], env={**os.environ, 'EMU': os.path.abspath('build/tools/emu_sombra'), 'SOMBRA': reg, 'MAPA': mp, 'SOMBRA_CFG': cfg}, capture_output=True, text=True)
    print('\n'.join(l for l in r.stdout.split('\n') if '  ok ' not in l).strip()); nom = nombres(); V = {}; pila = {}
    for l in open(reg) if os.path.exists(reg) else ():      # hay pruebas que solo usan tools/hw
        k, pc, ad, f, t = l.split(); pc, ad, f, t = int(pc, 16), int(ad, 16), int(f), int(t)
        if k == 'S': pila[f] = min(pila.get(f, (999,)), (ad, pc)); continue
        if k == 'U' and (any(L[n] <= ad < L[n] + m for n, m in INOCUAS.items()) or nom(pc, f).startswith('AUXD') and (0x12000 <= ad < 0x13900 or ad == 0x1A9)): continue
        # el compositor mezcla con lo que haya y luego lo tapa (tools/azar_escenas.py lo prueba con la memoria sucia), y tiene un BIT que salta una instruccion
        if ad < 0x800 and nom(pc, f).startswith('TITLE relee'): continue     # guarda la pagina cero entera y la devuelve
        if k == 'T' and nom(pc, f).startswith('AUXD') and 0x12000 <= ad < 0x13900: continue
        if k != 'R' and 0x2000 <= ad < 0x6000 and ad & 0x7F >= 0x78 and nom(pc, f).startswith('SPRLC'): continue     # una figura a medio salir lee la columna de fuera, que no se ve ni se escribe
        q = {'U': 'sin inicializar', 'T': f'de otro turno ({FASE[t]})', 'R': 'vuelta perdida'}[k]; V.setdefault((q, FASE[f], nom(pc, f)), set()).add(ad)
    for (q, f, n), s in sorted(V.items()): print(f'  {q}, {f}: {n} lee', ' '.join(f'{"" if x < 65536 else "aux " if x < 0x20000 else "banco 1 "}${x & 0xFFFF:04X}' for x in sorted(s)[:4]))
    print('  pila:', ', '.join(f'{FASE[f]} ${v[0]:02X} ({nom(v[1], f)})' for f, v in sorted(pila.items())))
    if mapa:
        M = np.fromfile(mp, np.uint8).reshape(3, 4, NF)
        for f in range(4):
            for k, n in enumerate(('escribe', 'lee', 'ejecuta')):
                g = []
                for x in np.nonzero(M[k, f])[0].tolist():
                    if g and x - g[-1][1] <= 64 and x >> 16 == g[-1][1] >> 16: g[-1][1] = x
                    else: g.append([x, x])
                print(f'  {FASE[f]}, {n}:', ' '.join(f'{("", "aux:", "b1:" if x < 0x21000 else "auxb1:")[x >> 16]}{x & 0xFFFF if x < 0x20000 else 0xD000 + (x & 0xFFF):04X}-{y & 0xFFFF if x < 0x20000 else 0xD000 + (y & 0xFFF):04X}' for x, y in g))
    mal = bool(V) or r.returncode != 0 or pila.get(2, (255,))[0] < 0x94; print('SOMBRA: ' + ('hay avisos' if mal else 'nada raro')); sys.exit(mal)
if __name__ == '__main__': main()
