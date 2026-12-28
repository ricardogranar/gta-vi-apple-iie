#!/usr/bin/env python3
"""Busca variables que se leen sin haberlas escrito: en un Apple recien encendido la memoria trae cualquier cosa.

Construye build/tools/emu_i, el emulador con un mapa de lo escrito. El mapa empieza a cero al saltar a $6000, salvo lo que deja el
cargador (portada, nucleo, tarjeta de lenguaje y almacen), y desde ahi se apunta cada lectura de una posicion que nadie ha escrito.
Al cambiar de turno se da por perdido lo que los dos turnos comparten (su pagina cero, tablas, dibujos): asi se ve si uno cuenta con restos del otro.
Juega a pie y al volante, con uno y dos jugadores, la historia y los encargos, con mandos al azar.
Uso: tools/sin_iniciar.py [semillas]      Sale con 1 si encuentra alguna.
"""
import os, random, re, subprocess, sys
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); os.chdir(R); sys.path.insert(0, 'tools')
from driver import G
from jugador import fichas
from almacen import ranuras, sitio
FI = fichas()
EXE = 'build/tools/emu_i'
# lecturas que no importan: (etiqueta de quien lee, etiqueta leida)
VALE = {('newgame', 'rnd'): 'la semilla: cuanto mas al azar, mejor', ('una', 'pila'): 'src/escenas.s: un BIT que salta la instruccion siguiente'}
def emulador():
    s = open('tools/emu.c').read()
    for a, b in (('static u8 rd(u16 a){', '''static u8 es[0x22000]; static struct{u32 pc,d,n;} mal[4096]; static int nmal; static int vigila;
static int fis(u16 a,int b0,int bk){ if(a<0x200)return altzp<<16|a; if(a<0xC000)return bk<<16|a; if(a<0xE000&&!lcbank2)return 0x20000+altzp*0x1000+a-0xD000; return altzp<<16|a; }
static void leida(u16 a){ if(!vigila||(a>=0xC000&&(a<0xD000||!lcread)))return; int d=fis(a,0,ramrd); if(es[d])return;
  for(int i=0;i<nmal;i++)if(mal[i].pc==PC&&mal[i].d==d){mal[i].n++;return;} if(nmal<4096){mal[nmal].pc=PC;mal[nmal].d=d;mal[nmal++].n=1;} }
static struct{int pc,var,v,a,b;} olv[32]; static int nolv;
static void olvida(void){ for(int i=0;i<nolv;i++)if(olv[i].pc==PC&&ram[0][olv[i].var]!=olv[i].v)memset(es+olv[i].a,0,olv[i].b-olv[i].a); }
static u8 rd0(u16 a);
static u8 rd(u16 a){ leida(a); return rd0(a); }
static u8 rd0(u16 a){'''),
                 ('static void wr(u16 a,u8 v){', 'static void wr(u16 a,u8 v){ if(a<0xC000||(a>=0xD000&&lcwrite))es[fis(a,0,ramwrt)]=1;'),
                 ('static void step(void){','static void step0(void);\nstatic void step(void){ olvida(); step0(); }\nstatic void step0(void){'),
                 ('typedef uint64_t u64;', 'typedef uint64_t u64; typedef uint32_t u32;'),
                 ('    else if(sscanf(l,"poke %x %x",&n,&m)==2) ram[0][n]=m;', '''    else if(sscanf(l,"poke %x %x",&n,&m)==2) ram[0][n]=m;
    else if(sscanf(l,"escrito %x %x",&n,&m)==2) memset(es+n,1,m-n);
    else if(!strncmp(l,"vigila",6)) vigila=1;
    else if(!strncmp(l,"olvida ",7)) sscanf(l+7,"%x %x %d %x %x",&olv[nolv].pc,&olv[nolv].var,&olv[nolv].v,&olv[nolv].a,&olv[nolv].b)==5&&nolv++;
    else if(!strncmp(l,"sinini",6)){ for(k=0;k<nmal;k++)printf("%X:%X:%d ",mal[k].pc,mal[k].d,mal[k].n); printf("\\n"); }''')):
        assert s.count(a) == 1, ('tools/emu.c ha cambiado', a); s = s.replace(a, b)
    f = EXE + '.c'
    if not os.path.exists(EXE) or not os.path.exists(f) or open(f).read() != s: open(f, 'w').write(s); subprocess.check_call(['clang', '-O2', '-w', '-o', EXE, f])
def partida(k):
    r = random.Random(k); g = G(emu=EXE); g.c('until 6000 1500'); assert g.rd().startswith('hit')
    n = os.path.getsize('build/nucleo.bin')
    for a, z in [(0x4000, 0x6000), (0x6000, 0x6000 + n), (0xD000, 0x10000)] + [(sitio(v), sitio(v) + 4096) for v in ranuras()]: g.c(f'escrito {a:x} {z:x}')
    zp = min(v for x, v in g.L.items() if x in ('mov', 'idx', 'px', 'gx', 'rr'))      # pagina cero por turnos
    for q, t in (('footenter', 1), ('driveinit', 2)):
        for a, z in ((zp, 0xFE), (0x800, 0x1A00), (0xF900, 0xFF00), (0xB800, 0xC000), (g.L['__BCO_START__'], 0x800), (0x12000, 0x13900), (0x10200, 0x10800), (0x10C00, 0x11000), (g.L['__ESPEJOS__'], 0xF900)): g.c(f"olvida {g.L['traepie' if (q, a) == ('footenter', g.L['__ESPEJOS__']) else q]:x} {g.L['turno']:x} {t} {a:x} {z:x}")
    g.c('vigila'); g.boot(two=bool(k & 1), jason=bool(k & 2)); T = (0x15, 8, 0x5A, 0x0B, 0x0A, 0x20, 0)
    def suelta():
        g.joy(); g.c('hold 0', 'btn 0 0', 'btn 1 0')
        for _ in range(3): g.c('btn 1 1', 'run 14', 'btn 1 0', 'run 10')
    def al_azar(n, coche):
        for _ in range(n):
            g.joy(r.choice((0, 127, 255, 255)), r.choice((0, 0, 127) if coche else (0, 127, 127, 255))); g.c(f'btn 0 {r.randint(0, 1)}', f'btn 1 {int(r.random() < .3)}', f'hold {r.choice(T):x}', 'run 10', 'btn 1 0', 'run 2')
    for v in range(10):
        if g.pk('fmode') == 0:
            al_azar(25, 0); suelta(); g.po('dwn', 0); g.po('dwn2', 0); s = r.randrange(33); g.po('chg', s); g.c('run 60'); suelta(); al_azar(30, 0); suelta()
            for x in r.sample([n for n, f in FI.items() if f[10]], 3):
                g.po('chg', x); g.c('run 70'); suelta()
                g.po('dwn', 0); g.po('dwn2', 0); g.po('mavt', 0); g.po2('nx', 2 * FI[x][10]); g.po('ny', 148); g.c('run 6', 'btn 1 1', 'run 10', 'btn 1 0', 'run 150')
                if g.pk('fmode'): break
            suelta()
        if g.pk('fmode'):
            al_azar(40, 1); suelta(); g.po('seg', 2 * r.randrange(24)); g.po('spd', 0); g.c('run 8', 'btn 1 1', 'run 10', 'btn 1 0', 'run 120'); suelta()
        if v == 6: g.c('key 1b', 'run 30', 'key 51', 'run 300', 'btn 1 1', 'run 8', 'btn 1 0', 'run 80')     # a la portada y otra partida
        g.regs()
    g.c('sinini'); l = g.rd().split(); m = (g.pk('mhec'), g.pk('turno')); L = g.L; g.close(); return [tuple(int(x, 16 if i < 2 else 10) for i, x in enumerate(q.split(':'))) for q in l], L, m
def main():
    emulador(); todo = {}; S = []
    for k in range(int(sys.argv[1]) if len(sys.argv) > 1 else 4):
        q, L, m = partida(k); S.append(m)
        for pc, d, n in q: todo[pc, d] = todo.get((pc, d), 0) + n
    O = sorted((v, n) for n, v in L.items() if v < 0x10000 and '@' not in n and n[:2] != '__')
    def nombre(a): c = [(v, n) for v, n in O if v <= a]; return f'{c[-1][1]}+{a - c[-1][0]}' if c else hex(a)
    A = {}
    for (pc, d), n in sorted(todo.items()): A.setdefault((nombre(pc).split('+')[0], pc), []).append((d, n))
    malas = 0
    for (q, pc), v in A.items():
        d = [x[0] for x in v]; leido = 'pila' if 0x100 <= d[0] < 0x200 else nombre(d[0]) if d[0] < 0x10000 else f'aux {d[0] - 0x10000:04X}'
        if (q, leido.split('+')[0]) in VALE: continue
        if 0x3900 <= pc < 0x6000 and all(0x12000 <= x < 0x13900 for x in d): continue      # el compositor mezcla con lo que haya y luego lo tapa: lo comprueba tools/azar_escenas.py con la memoria sucia
        if q == 'relee' and max(d) < 0x800: continue                    # guarda la pagina cero entera y la devuelve
        malas += 1; print(f'  {q} (${pc:04X}) lee sin escribir {leido} (${min(d):05X}-${max(d):05X}, {len(d)} posiciones, {sum(x[1] for x in v)} veces)')
    print(f'{len(S)} partidas (mision, turno al acabar: {S}); ' + (f'{malas} lecturas sospechosas' if malas else 'nada se lee sin haberlo escrito')); sys.exit(malas > 0)
if __name__ == '__main__': main()
