#!/usr/bin/env python3
"""Validacion de la carga real con emuhw: BASIC, cassette, grabacion de disquete y margenes.
Uso: validar.py [a b c d e] [--web DIR] [--bin FICHERO] [--dsk FICHERO] [--entrada HEX] [-j N]
  a  arranca la ROM real y ejecuta BASIC            b  LOAD del WAV 'seguro' y comparacion byte a byte
  c  WAV 'rapido' y control de 20 KB comprimido     d  WAV que graba el disco: sin formatear -> identico -> arranca
  e  barridos de robustez de todos los audios"""
import argparse, concurrent.futures as cf, os, re, subprocess, sys, tempfile, wave
from alargar import cabeceras
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(os.path.join(D, '..', '..')); HW = os.path.join(R, 'build', 'hw')
sys.path.insert(1, os.path.join(R, 'tools')); import idioma; W = idioma.WEB[idioma.IDIOMA]
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('pruebas', nargs='*', default=list('abcde')); ap.add_argument('--web', default=os.path.join(R, idioma.web())); ap.add_argument('--bin', default=os.path.join(R, 'build', 'nucleo.bin'))
ap.add_argument('--dsk'); ap.add_argument('--entrada', default='6000', help='direccion a la que salta el cargador'); ap.add_argument('--carga', default='6000', help='direccion en la que debe estar --bin en ese momento'); ap.add_argument('-j', type=int, default=4); ap.add_argument('--solo', help='en e, solo los audios cuyo nombre contenga este texto')
a = ap.parse_args(); a.dsk = a.dsk or os.path.join(a.web, W['dsk']); T = tempfile.mkdtemp(prefix='hwval-'); C2T = os.path.join(R, 'build', 'tools')
FU = [os.path.join(D, f) for f in ('emuhw.c', 'cpu65c02.h', 'disk2.h', 'tape.h')]; EXE = os.path.join(HW, 'emuhw')
if not os.path.exists(os.path.join(HW, 'disk2_p5a.rom')): subprocess.run([sys.executable, os.path.join(D, 'getroms.py')], check=True)
if not os.path.exists(EXE) or os.path.getmtime(EXE) < max(map(os.path.getmtime, FU)): subprocess.run(['clang', '-O2', '-w', '-o', EXE, FU[0], '-lm'], check=True)
INI = 'run 100\nreset\nrun 20\n'; fallos = 0

def emu(orden, *args):
    p = subprocess.run([EXE, '--roms', HW, *args], input=orden, capture_output=True, text=True); return p.stdout + p.stderr
def pantalla(s): return [l[1:-1].rstrip() for l in s.splitlines() if l.startswith('|') and l[1:-1].strip()]
def di(ok, que, extra=''):
    global fallos; fallos += not ok; print(('OK    ' if ok else 'FALLO ') + que + (' | ' + extra if extra else ''), flush=True); return ok

def carga(wav, binario, par='', dir_='2000', extra='', ram='emu', en='2000'):
    """Escribe LOAD, pone la cinta y compara la memoria al llegar a la entrada."""
    s = emu(INI + f'type LOAD\\n\nrun 25\ntape {wav} {par}\nuntil {dir_} 26000\ntape pos\ncmpmem {en} {binario}\nregs\n' + extra, '--ram', ram)
    return 'hit' in s and 'IGUAL' in s, s
def graba(wav, dsk, par='', ini='disk blank\n', extra=''):
    s = emu(INI + ini + f'type LOAD\\n\nrun 25\ntape {wav} {par}\nuntil FD0C 11000\ntape pos\ntextscreen\ndisk save {T}/{abs(hash((wav, par, ini)))}.dsk\n' + extra)
    f = f'{T}/{abs(hash((wav, par, ini)))}.dsk'; ok = 'DONE' in s and os.path.exists(f) and open(f, 'rb').read() == open(dsk, 'rb').read()
    if os.path.exists(f): os.remove(f)
    return ok, s
def c2t(prog, *args): p = subprocess.run([os.path.join(C2T, prog), *args], capture_output=True, text=True, cwd=T); return p.stderr

def margen_cabeceras(wav, k):
    """ms que sobran de tono de 770 Hz cuando la ROM acaba de esperar ($C5D9) en cada registro que lee la ROM."""
    w = wave.open(wav); H = cabeceras(w.readframes(w.getnframes()), w.getframerate())
    t = [float(x) for x in re.findall(r'cinta ([\d.]+)', emu(INI + f'type LOAD\\n\nrun 25\ntape {wav}\n' + 'until C5D9 1500\ntape pos\ncyc 9\n' * k))]
    return [round((b / w.getframerate() - x) * 1000) for (a, b), x in zip(H, t)]

SEG, RAP, GRA = (os.path.join(a.web, W[n]) for n in ('seguro', 'rapido', 'grabar'))
def control():  # 20 KB comprimibles: HOME, imprime PRUEBA OK y se para; el resto son datos del juego
    c = bytes([0x20,0x58,0xFC,0xA2,0,0xBD,0x12,0x20,0xF0,6,0x20,0xED,0xFD,0xE8,0xD0,0xF5,0x80,0xFE]) + bytes(ord(x) | 128 for x in 'PRUEBA OK') + b'\0'
    g = open(a.bin, 'rb').read()[:9000]; b = (c + g + bytes(20480))[:20480]; open(f'{T}/prueba', 'wb').write(b)
    for p, n in (('c2t', 'c2t'), ('c2t-96h', '96h')): print('      ' + [l for l in c2t(p, '-2bc8', 'prueba,2000', f'prueba-{n}.wav').splitlines() if 'start: 0x' in l][-1])
    return f'{T}/prueba'

if 'a' in a.pruebas:
    s = emu(INI + 'textscreen\ntype PRINT 355/113: FOR I=1 TO 3: PRINT I*I;" ";: NEXT\\n\nrun 30\ntextscreen\n'); t = pantalla(s)
    di(t[0] == ']' and '3.14159292' in t and '1 4 9' in t, 'a) ROM real: encendido, CTRL-RESET, ] y BASIC', ' / '.join(t[1:]))
if 'b' in a.pruebas:
    for ram in ('emu', '00', 'ff', 'dram', 'rnd1', 'rnd2'):
        ok, s = carga(SEG, a.bin, ram=ram, dir_=a.entrada, en=a.carga, extra='run 500\nregs\n'); di(ok and s.count('dead=0') == 2 and 'BRK' not in s, f'b) LOAD {os.path.basename(SEG)} con RAM inicial {ram}', re.search('(IGUAL|DISTINTO).*', s).group(0) + ', ' + re.search('cinta .*? s', s).group(0))
    m = margen_cabeceras(SEG, 2); di(min(m) > 300, 'b) margen de las cabeceras de 770 Hz', f'{m} ms (peor caso si < 300: alarga el tono con alargar.py)')
if 'c' in a.pruebas:
    ok, s = carga(RAP, a.bin, dir_=a.entrada, en=a.carga, extra='lax 1\nrun 700\ntextscreen\n')
    di(ok, 'c) LOAD ' + W['rapido'], re.search('(IGUAL|DISTINTO).*', s).group(0) + ' | pantalla: ' + ' / '.join(pantalla(s)))
    p = control()
    for n in ('c2t', '96h'): ok, s = carga(f'{T}/prueba-{n}.wav', p, extra='run 20\ntextscreen\n'); di(ok and 'PRUEBA OK' in s, f'c) control de 20 KB comprimido con {n}', re.search('IGUAL.*|DISTINTO.*', s).group(0))
if 'd' in a.pruebas:
    ok, s = graba(GRA, a.dsk, extra='run 100\nkey 0D\nuntil 0801 1000\nrun 900\nregs\nbtn 1 1\nrun 4\nbtn 1 0\nrun 100\nregs\nsw\n')
    di(ok, 'd) graba el disco sin formatear y queda identico', re.search(r'\d+/560.*', s).group(0) + ', ' + re.search('cinta .*? s', s).group(0))
    m = margen_cabeceras(GRA, 2); di(min(m) > 300, 'd) margen de las cabeceras de 770 Hz', f'{m} ms')
    r = re.findall(r'flips=(\d+) dead=(\d)', s); di(len(r) == 2 and r[1][1] == '0' and int(r[1][0]) > int(r[0][0]) + 5 and 'hires=1' in s, 'd) rearranca de ese disco con la PROM real, portada y partida', f'cambios de pagina {r}')
if 'e' in a.pruebas:
    ex = cf.ThreadPoolExecutor(a.j); p = control(); c2t('c2t', '-8', os.path.abspath(a.dsk), 'disco-c2t.wav')
    PR = [('seguro (ROM, 1333 bps)', lambda x: carga(SEG, a.bin, x, a.entrada, en=a.carga)[0]), ('control c2t -8 (8000 bps)', lambda x: carga(f'{T}/prueba-c2t.wav', p, x)[0]), ('control c2t-96h (9600 bps)', lambda x: carga(f'{T}/prueba-96h.wav', p, x)[0]),
          ('grabar disco c2t-96h (9600 bps)', lambda x: graba(GRA, a.dsk, x)[0]), ('grabar disco c2t -8 (8000 bps)', lambda x: graba(f'{T}/disco-c2t.wav', a.dsk, x)[0])]
    if a.solo: PR = [x for x in PR if a.solo in x[0]]
    CASOS = ['', 'inv=1', 'speed=3', 'speed=-3', 'rs=44100', 'rs=44100 inv=1', 'rs=44100 speed=3', 'rs=44100 speed=-3', 'interp=lin', 'interp=hold', 'noise=0.02', 'vol=0.3', 'vol=3', 'vth=-0.5', 'vth=2.4', 'slew=0.3', 'slew=1', 'lp=15000', 'hum=0.05', 'rs=44100 noise=0.02 vol=0.5 lp=18000 hum=0.02 speed=0.5']
    MARG = [('vol', 1, 0.02, 'V pico a fondo de escala'), ('vol', 1, 10, 'V'), ('noise', 0, 1, 'x fondo de escala (rms)'), ('hum', 0, 1, 'x fondo de escala (50 Hz)'), ('lp', 20000, 500, 'Hz paso bajo'), ('hp', 66.3, 3000, 'Hz paso alto')]
    def borde(f, par, bien, mal, base=''):
        if f(f'{base} {par}={mal}'): return mal, True
        for _ in range(7): m = (max(bien, 1e-3) * mal) ** .5; bien, mal = (m, mal) if f(f'{base} {par}={m:.5g}') else (bien, m)
        return bien, False
    for n, f in PR:
        r = list(ex.map(f, CASOS)); print(f'e) {n}: ' + ', '.join(('nominal' if not c else c) + (' OK' if k else ' FALLO') for c, k in zip(CASOS, r)), flush=True)
        V = [i / 2 for i in range(-30, 31)]; r = dict(zip(V, ex.map(lambda v: f(f'speed={v}'), V))); mal = [v for v in V if not r[v]]  # barrido, no biseccion: los fallos no son monotonos
        print(f'      velocidad: sin fallos de {max([v + .5 for v in mal if v < 0], default=V[0]):+} a {min([v - .5 for v in mal if v > 0], default=V[-1]):+} %; fallos en {mal or "ninguno"}', flush=True)
        for base in ('', 'rs=44100'):
            if not f(base): continue
            for (par, _, _, u), (v, tope) in zip(MARG, ex.map(lambda m: borde(f, m[0], m[1], m[2], base), MARG)): print(f'      {base or "nominal":9} aguanta {par} hasta {v:.4g} {u}{" (limite de la prueba)" if tope else ""}', flush=True)
print('Todo correcto' if not fallos else f'{fallos} fallos'); sys.exit(bool(fallos))
