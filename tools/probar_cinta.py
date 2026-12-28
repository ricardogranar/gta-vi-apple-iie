#!/usr/bin/env python3
"""Comprueba los audios de tools/cinta.py. Uso: tools/probar_cinta.py [rapido] [seguro] [danos] [azar N] [c2t] [entrega] [--web DIR] [-j N]
Sin nada: rapido, seguro, danos y azar 60.

  descifrar  decodificador independiente (numpy, sin 6502): lee el WAV segun la especificacion de cinta.py y
             reconstruye build/tape.bin y build/bloques.bin. Va siempre, antes que lo demas.
  rapido, seguro   en el emulador fiel (tools/hw, con la ROM real) se teclea LOAD y se reproduce el audio con cada
             deformacion de TABLA; la memoria debe quedar exacta al saltar a $6000 y el juego funcionar.
  danos      avisos sonoros, cortes y saltos que se arreglan repitiendo el audio, ESC, CTRL-RESET, otra maquina,
             audio de otra version, sectores desordenados, repetidos o perdidos, y grabar en disquete el juego cargado de cinta.
  azar N     N sesiones con danos al azar en varias pasadas: nunca arranca con datos malos ni se queda colgado.
  entrega    lo que hay en web/es o web/en, tal cual: los dos audios cargan y se juega; el que graba el disquete deja uno identico al .dsk; el .po y
             el .dsk arrancan (Disk II y bloques) con la memoria sin tocar, y el tono de las cabeceras tiene margen. Lo pasa tools/release.sh.
  c2t        las mismas deformaciones con el cargador de 8000 bps de c2t (build/tools/c2t) y 20 KB al azar.
"""
import os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import almacen, cinta, driver, idioma
from idioma import P
R = cinta.R; HW = f'{R}/build/hw/emuhw'; LIMPIO = lambda t: '\n'.join('    ' + l.strip('|').rstrip() for l in t.split('\n') if l.strip('| -+'))
TMP = tempfile.mkdtemp(prefix='cinta'); fallos = []; os.chdir(R); BLO = almacen.bloques()
# (parametros de "tape" en tools/hw, exigido al rapido, exigido al seguro)
TABLA = [('', 1, 1)] + [(f'speed={v}', 1, 1) for v in (-10, -4, -2, 2, 4, 10)] + [(f'vol={v}', 1, 1) for v in (.16, .2, .3, .5, 2, 4)] \
    + [('gain=3', 1, 1), ('gain=10', 1, 1), ('noise=.03', 1, 1), ('noise=.1', 1, 0), ('noise=.03 vol=.25', 1, 1), ('hum=.2', 1, 1), ('hum=.8', 1, 1), ('dc=.3', 1, 1), ('ofs=-.25', 1, 1), ('ofs=.25', 1, 1),
       ('inv=1', 1, 1), ('inv=1 vol=.2', 1, 1), ('inv=1 ofs=.2', 1, 1), ('rs=44100', 1, 1), ('rs=44100 inv=1 vol=.3', 1, 1), ('rs=44100 interp=lin', 1, 1), ('interp=lin', 1, 1), ('interp=hold', 1, 1),
       ('lp=10000', 1, 1), ('lp=8000', 1, 1), ('lp=6500', 1, 1), ('lp=4000', 0, 1), ('slew=.25', 1, 1), ('hp=300', 1, 1),
       ('speed=4 noise=.02 hum=.1 rs=44100 lp=12000', 1, 1), ('speed=-4 noise=.02 hum=.1 rs=44100 lp=12000 inv=1', 1, 1), ('noise=.2', 0, 0), ('lp=6000', 0, 1), ('vol=.12', 0, 0)]

def lee(f): b = open(f, 'rb').read(); return np.frombuffer(b[44:], np.uint8).astype(float) - 128, int.from_bytes(b[24:28], 'little')
def pon(f, y, sr): cinta.wav(f, np.clip(y, -128, 127) / cinta.AMP, sr); return f
def nota(ok, t): print(('  bien   ' if ok else '  FALLA  ') + t, flush=True); ok or fallos.append(t)
def memoria(mem):
    m = open(f'{R}/build/memoria.bin', 'rb').read(); mal = []
    for n, a, l in (('portada', 0x4000, 0x2000), ('nucleo', 0x6000, os.path.getsize(f'{R}/build/nucleo.bin')), ('tarjeta', 0xD000, 0x3000)):
        d = [i for i in range(l) if mem[a + i] != m[a + i]]
        if n == 'portada': d = [i for i in d if not (i >= 0x1000 and almacen.barra(i) and mem[a + i] == 0x7F)]
        if d: mal.append(f'{n}:{len(d)}')
    return mal + [f'ranura {k + 1}' for k, (a, b) in enumerate(BLO) if mem[a:a + 4096] != b]

class Apple:                                  # una sesion del emulador
    def __init__(s, *arg):
        s.p = subprocess.Popen([HW, *arg], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True); s.o('run 60\nreset\nrun 50\ntype LOAD\\n')
    def o(s, c): s.p.stdin.write(c + '\n'); s.p.stdin.flush()
    def lee(s, c, fin='\n'): s.o(c); return s.p.stdout.readline().strip()
    def cinta(s, f, par='', cola=100):        # reproduce y espera al salto a $6000
        y, sr = (os.path.getsize(f) - 44), int.from_bytes(open(f, 'rb').read(28)[24:], 'little'); v = [float(x[6:]) for x in par.split() if x.startswith('speed=')]
        s.o(f'tape {f} {par}'); return s.lee(f'until 6000 {int(y / sr * 50.08 / (1 + (v or [0])[0] / 100)) + cola}') == 'hit'
    def volcado(s): f = tempfile.mktemp(dir=TMP); s.o(f'dumpmem {f}'); s.lee('regs'); b = open(f, 'rb').read(); os.remove(f); return b
    def juega(s):                             # portada, tecla y unos segundos de juego
        s.o('run 300\nkey 20\nrun 400'); a = s.lee('regs'); s.o('run 50'); b = s.lee('regs'); return 'dead=0' in b and a.split('flips=')[1] != b.split('flips=')[1]
    def pantalla(s): s.o('textscreen'); s.p.stdout.readline(); t = [s.p.stdout.readline() for _ in range(24)]; return ''.join(t)
    def adios(s): e = s.p.communicate()[1]; return e.strip()

def descifrar(f, m):
    y, sr = lee(f); s = y > .5; k = np.nonzero(s[1:] & ~s[:-1])[0]; t = (k + (.5 - y[k]) / (y[k + 1] - y[k])) / sr; p = np.diff(t) * 1e6   # periodos en us, de subida a subida
    def rom(i, n=0):                               # tono de 770 Hz, sincronia y octetos con el formato de la ROM
        while not 1200 < p[i] < 1400: i += 1
        while 1200 < p[i] < 1400: i += 1
        i += 1; o = bytearray(); assert p[i - 1] < 520, 'sincronia'
        while True:
            b = p[i:i + 8]
            if len(b) < 8 or (b > 1150).any() or (len(o) >= 4 and (len(o) == 4 and o[0] ^ o[1] ^ o[2] ^ o[3] == 255 or n and len(o) == n + 2)): return bytes(o), i
            o.append(int(''.join('01'[int(x > 750)] for x in b), 2)); i += 8
    h, i = rom(0); n = h[0] | h[1] << 8; q, i = rom(i, n); tape = open(f'{R}/build/tape.bin', 'rb').read()
    ok = h[2] == 0xD5 and n == len(tape) and q[:-2] == tape and int(np.bitwise_xor.reduce(np.frombuffer(q, np.uint8))) == 255; r = [1e6 / m[x] for x in ('tono', 'f0', 'f1')]; um = (r[1] * r[2]) ** .5; lar = (r[0] * r[2]) ** .5; bl = {}; avisos = 0
    while True:
        while i < len(p) and p[i] < lar: i += 1    # los dos ceros de cierre
        while i < len(p) and p[i] > lar: i += 1    # tono
        if i + 2100 > len(p): break
        j = i
        while p[j] < um: j += 1
        b = (p[j:j + 8 * 263 + 1] > um).astype(np.uint8); ok &= bool((p[j:j + 8 * 263 + 1] < lar).all()) and j - i >= 14
        x = np.packbits(np.delete(b, 56)).tobytes(); ok &= x[0] == 0xA7 and b[56] == 1; x = x[1:]; c = x[1] << 8 | x[2]
        for z in x[3:]: c = ((c & 255) ^ cinta.TH[c >> 8 ^ z]) << 8 | cinta.TL[c >> 8 ^ z]
        ok &= c == cinta.iden() and (sum(x) + 262) & 255 == 0
        if x[3] == x[5]: avisos += 1
        else: bl.setdefault(x[3], {})[x[4] & 15] = x[6:]; ok &= x[4] >> 4 >= x[4] & 15
        i = j + 8 * 263 + 1
    lens = list(map(int, open(f'{R}/build/bloques.txt').read().split())); d = open(f'{R}/build/bloques.bin', 'rb').read()
    ok &= len(bl) == len(lens) and all(b''.join(bl[b][k] for k in sorted(bl[b]))[:l] == d[b * 4096:b * 4096 + l] for b, l in enumerate(lens))
    nota(bool(ok), f'{os.path.basename(f)}: descifrado sin emulador, {len(tape)} bytes de cargador, {sum(map(len, bl.values()))} sectores en {len(bl)} bloques, {avisos} avisos de fin')

def tabla(f, col, j):
    def uno(p):
        a = Apple(); hit = a.cinta(f, p[0]); mal = memoria(a.volcado()) if hit else None; jug = a.juega() if hit and p[0] in ('', 'inv=1') else True; e = a.adios(); return hit, mal, jug, e
    with ThreadPoolExecutor(j) as x:
        for p, (hit, mal, jug, e) in zip(TABLA, x.map(uno, TABLA)):
            ok = hit and not mal and jug and not e; t = f'{os.path.basename(f)} {p[0] or "limpio"}'
            if ok or p[col] or mal: nota(ok, t + ('' if ok else f'  (arranca={hit} memoria={mal} juega={jug} {e[:80]})'))
            else: print(f'  -      {t}: no carga (fuera de lo exigido)', flush=True)

def ding(y, sr, t, a=80): i = int(t * sr); n = int(.6 * sr); z = y.copy(); k = np.arange(n) / sr; z[i:i + n] += a * np.exp(-6 * k) * np.sin(2 * np.pi * 1046 * k); return z
def danos(rap, seg, j):
    y, sr = lee(rap); D = len(y) / sr; cc = lambda *q: [pon(f'{TMP}/{k}.wav', np.concatenate(q), sr) for k in [len(os.listdir(TMP))]][0]; T = lambda t: int(t * sr)
    def en(x):                                # instante cercano a x*D en plena transmision de un sector: en una pausa el dano no hace nada
        t = x * D
        while (lambda z: np.diff(np.nonzero((z[1:] > 0) & (z[:-1] <= 0))[0]).max())(y[T(t - .01):T(t + .06)]) > .0003 * sr: t += .01
        return t
    m = en(.5); a1 = ding(ding(y, sr, en(.45)), sr, en(.75)); a2 = ding(y, sr, en(.6)); a2[T(en(.8)):T(en(.8) + .05)] = 0
    d1 = pon(f'{TMP}/d1.wav', a1, sr); d2 = pon(f'{TMP}/d2.wav', a2, sr); d3 = cc(y[:T(m)], y[T(m + .003):]); d4 = cc(y[:T(m)], np.zeros(T(6)), y[T(m):]); d5 = []
    for t in (11, 13, 14, 16): z = y.copy(); z[T(t):T(t + .02)] = 0; d5.append(pon(f'{TMP}/d5{t}.wav', z, sr))
    def rep(n, *q):
        a = Apple(); h = [a.cinta(f, p) for f, p in q[:-1]]; t = a.pantalla(); fin = a.cinta(*q[-1]); mal = memoria(a.volcado()) if fin else None; e = a.adios()
        nota(not any(h) and P('REPRODUCE OTRA VEZ') in t and fin and not mal and not e, f'{n}: {[l.strip("| ").strip() for l in t.split(chr(10)) if P("FALTAN") in l]} y al repetir arranca={fin} memoria={mal} {e[:80]}')
    def corta(n, t, orden, *arg, f=rap, dice=''):
        a = Apple(*arg); a.o(f'tape {f}\nseg {t}\n{orden}\nrun 40\ntape stop\ntype PRINT 7*6\\n\nrun 20'); s = a.pantalla(); ok = '|42 ' in s and dice in s; a.o('type LOAD\\n'); fin = a.cinta(rap) if not arg else False; mal = memoria(a.volcado()) if fin else None; a.adios()
        nota(ok and (bool(arg) or fin and not mal), f'{n} a los {t:.1f} s: vuelve a ] ({ok})' + ('' if arg else f' y otro LOAD carga ({fin})'))
    rom = bytearray(open(f'{R}/build/hw/apple2e_enh.rom', 'rb').read()); rom[0x3BC0] = 0xEA; os.mkdir(f'{TMP}/rom'); open(f'{TMP}/rom/apple2e_enh.rom', 'wb').write(rom); open(f'{TMP}/rom/disk2_p5a.rom', 'wb').write(open(f'{R}/build/hw/disk2_p5a.rom', 'rb').read())
    J = [lambda: rep('dos avisos sonoros; repite limpio', (d1, ''), (rap, '')), lambda: rep('dos avisos; repite con otros danos', (d1, ''), (d2, '')), lambda: rep('salto de 3 ms; repite a 44,1 kHz', (d3, ''), (rap, 'rs=44100')),
         lambda: rep('pausa de 6 s a mitad de un sector', (d4, ''), (rap, '')), lambda: rep('dos avisos; completa con el seguro', (d1, ''), (seg, '')), lambda: rep('tres pasadas', (d1, ''), (d1, 'vol=.5'), (rap, 'inv=1'))]
    J += [lambda t=t: corta('ESC', t, 'key 1b') for t in (18.6, .5 * D, D - 3)] + [lambda t=t: corta('CTRL-RESET', t, 'reset') for t in (18.6, .5 * D, D - 3)]
    J += [*[lambda f=f: corta('cargador leido mal por la ROM', 20, '', f=f, dice=P('ESCRIBE LOAD OTRA VEZ')) for f in d5], lambda: corta('IIe sin ampliar', 19.5, '', '--roms', f'{TMP}/rom', dice=P('HACE FALTA'))]
    def grabar(f, p):                         # opcion G de la portada: el disquete sale igual que build/golpe.po y arranca
        a = Apple(); h = a.cinta(f, p); d = f'{TMP}/{len(p)}.po'; a.o(f'disk blank\nrun 500\nkey 47\nrun 60\nkey 47\nrun 2900\ndisk save {d}\nkey 1b\nrun 60'); a.p.stdin.close(); a.p.wait()
        ok = h and open(d, 'rb').read() == open(f'{R}/build/golpe.po', 'rb').read(); q = ok and subprocess.run([HW, d, 'floppy'], input='until 6000 2500\n', capture_output=True, text=True).stdout.startswith('hit')
        nota(q, f'cargar de cinta {p}, grabar en disquete ({"identico" if ok else "DISTINTO"}) y arrancar de el ({q})')
    def jugado():                             # cargar de cinta, jugar a pie y al volante, volver a la portada, grabar, arrancar del disquete y jugar
        a = Apple(); h = a.cinta(rap); d = f'{TMP}/jugado.po'; L = {n: int(x, 16) for x, n in re.findall(r'al ([0-9A-F]{6}) \.(\w+)', open(f'{R}/build/main.lbl').read())}; pk = lambda n: int(a.lee(f'peek {L[n]:x} 1').split()[0], 16)
        a.o(f'run 300\nkey 20\nrun 200\n' + 'btn 1 1\nrun 14\nbtn 1 0\nrun 30\n' * 8 + f'poke {L["nx"]:x} d6\npoke {L["nx"] + 1:x} 0\nrun 10\nbtn 1 1\nrun 10\nbtn 1 0\nrun 110\nbtn 1 1\nrun 10\nbtn 1 0\nrun 60'); v = pk('fmode'); a.o('joy 127 0\nrun 200\njoy 127 127\nkey 1b\nrun 30\nkey 51\nrun 400')
        a.o(f'disk blank\nkey 47\nrun 60\nkey 47\nrun 2900\ndisk save {d}\nkey 1b\nrun 60\nregs')
        while 'cyc=' not in a.p.stdout.readline(): pass
        os.chdir(R); dif = driver.disco(d, True); s2 = a.juega(); a.adios()
        o = subprocess.run([HW, d, 'floppy'], input='until 6000 2500\nrun 400\nkey 20\nrun 300\nregs\n', capture_output=True, text=True).stdout
        nota(h and v == 1 and not dif and s2 and o.startswith('hit') and 'dead=0' in o and int(o.split('flips=')[1].split()[0]) > 10, f'cargar de cinta, jugar (al volante={v}), volver a la portada, grabar (diferencias={len(dif)}), seguir jugando ({s2}) y jugar desde ese disquete')
    def version():                            # empieza con esta version, repite con el audio de otra y acaba con la buena
        g = open(f'{R}/build/sectores.bin', 'rb').read(); s = [cinta.sector(x[3], x[4] & 15, x[4] >> 4, x[5], x[6:], cinta.iden() ^ 1) for x in (g[k:k + 262] for k in range(0, len(g), 262))]; n = s[0][5]; v = f'{TMP}/v.wav'
        cinta.wav(v, cinta.audio(cinta.RAPIDO, open(f'{R}/build/tape.bin', 'rb').read(), 3, s, cinta.sector(n, 0, 0, n, b'', cinta.iden() ^ 1), [450000] * len(s)).muestras(48000), 48000)
        rep('audio de otra version en medio: no se mezcla', (d1, ''), (v, ''), (rap, ''))
    def orden(sem):                           # los mismos sectores en otro orden, repetidos o con algunos perdidos (y otra pasada con el audio bueno)
        g = np.random.default_rng(sem); z = open(f'{R}/build/sectores.bin', 'rb').read(); s = [z[k:k + 262] for k in range(0, len(z), 262)]; n = s[0][3 + 2]; f = f'{TMP}/o{sem}.wav'; q = sem % 4; per = 0
        if q == 0: s = s[::-1]; t = 'al reves'
        elif q == 1: s = [s[i] for i in g.permutation(len(s))]; t = 'barajados'
        elif q == 2: b = [x for x in s if x[3] in g.choice(n, 4, replace=False)]; s = s[:60] + b + s[60:] + b; t = 'cuatro bloques repetidos'
        else: v = set(g.choice(n, 3, replace=False).tolist()); s = [x for x in s if x[3] not in v]; per = 1; t = f'sin los bloques {sorted(x + 1 for x in v)}'
        cinta.wav(f, cinta.audio(cinta.RAPIDO, open(f'{R}/build/tape.bin', 'rb').read(), 3, s, cinta.sector(n, 0, 0, n, b''), [800000] * len(s)).muestras(48000), 48000)
        a = Apple(); h = a.cinta(f); t += f': arranca={h}'
        if per: l = [x.strip('| ').strip() for x in a.pantalla().split('\n') if P('FALTAN') in x]; ok = not h and [int(x) for x in l[0].split(':')[1].split()] == sorted(x + 1 for x in v); h = a.cinta(rap); t += f' {l} y otra pasada={h}'; ok &= h
        else: ok = h
        mal = memoria(a.volcado()) if h else None; a.adios(); os.remove(f); nota(ok and not mal, 'sectores ' + t + f' memoria={mal}')
    J += [lambda: grabar(rap, ''), lambda: grabar(seg, 'inv=1'), jugado, version] + [lambda k=k: orden(k) for k in range(8)]
    with ThreadPoolExecutor(j) as x: list(x.map(lambda f: f(), J))

def azar(rap, n, j):
    Y, sr = lee(rap); D = len(Y) / sr
    def dana(g, a):
        y = Y.copy()
        for _ in range(g.integers(1, 14)):
            k = g.integers(8); t = g.uniform(a, D - .7); i = int(t * sr); d = int(g.exponential(.15) * sr) + 20; s = slice(i, min(i + d, len(y))); m = s.stop - s.start
            if m <= 0: continue
            if k == 0: y = ding(y, sr, t, g.uniform(20, 120))
            elif k == 1: y[s] = 0
            elif k == 2: y[s] += g.normal(0, g.uniform(10, 120), m)
            elif k == 3: y = np.delete(y, slice(i, i + int(g.integers(1, 400))))
            elif k == 4: y = np.insert(y, i, np.zeros(g.integers(1, 400)))
            elif k == 5: y[s] *= g.uniform(0, .3)
            elif k == 6: y[s] = g.uniform(-127, 127)
            else: y[s] = np.roll(y, int(g.integers(1000, 900000)))[s]
        return y
    def uno(sem):
        g = np.random.default_rng(sem); a = Apple(); n = int(g.integers(1, 4)); r = None
        for p in range(n + 1):
            f = rap if p == n else pon(f'{TMP}/z{sem}_{p}.wav', dana(g, 18.2 if p == 0 else 0), sr); par = '' if p == n else f'speed={g.uniform(-4, 4):.2f} vol={g.uniform(.2, 2):.2f} noise={g.uniform(0, .04):.3f}' + (' inv=1' if g.integers(2) else '') + (' rs=44100' if g.integers(3) == 0 else '')
            hit = a.cinta(f, par, 100 + int(g.integers(300)))
            if p < n: os.remove(f)
            if hit: r = (p, memoria(a.volcado())); break
        return sem, n, r, a.adios()
    with ThreadPoolExecutor(j) as x: S = list(x.map(uno, range(n)))
    for s, k, r, e in S:
        if not r or r[1] or e: nota(False, f'azar {s}: {r} {e[:80]}')
    nota(all(r and not r[1] for _, _, r, _ in S), f'{n} sesiones al azar con {sum(k for _, k, _, _ in S)} audios danados: todas acaban arrancando con la memoria exacta')

def c2t(j):
    d = bytes([0x4C, 0, 0x20]) + np.random.default_rng(1).integers(0, 256, 20477, np.uint8).tobytes(); open(f'{TMP}/r20k', 'wb').write(d); f = f'{TMP}/c2t.wav'
    subprocess.run([f'{R}/build/tools/c2t', '-2b8', f'{TMP}/r20k,2000', f], capture_output=True, check=True); n = int((os.path.getsize(f) - 44) / 48000 * 56) + 50
    def uno(p): a = Apple(); a.o(f'tape {f} {p[0]}'); h = a.lee(f'until 2000 {n}') == 'hit'; m = a.volcado()[0x2000:0x2000 + len(d)] == d; a.adios(); return h and m
    with ThreadPoolExecutor(j) as x:
        for p, ok in zip(TABLA, x.map(uno, TABLA)): print(f'  c2t 8000 bps, {p[0] or "limpio":60s} {"carga" if ok else "NO CARGA"}', flush=True)

def entrega(web,j):
    W=idioma.WEB[idioma.IDIOMA]; po=open(f'{web}/{W["po"]}','rb').read(); nota(po==open(f'{R}/build/golpe.po','rb').read(),W['po']+' es el juego que se acaba de construir')
    def audio(n): a=Apple(); h=a.cinta(f'{web}/{n}'); mal=memoria(a.volcado()) if h else None; g=h and a.juega(); e=a.adios(); nota(h and not mal and g and not e,f'{n}: carga={h} memoria={mal} se juega={g}')
    def imagen(f,modo):
        o=subprocess.run([HW,f'{web}/{f}',modo,'--ram','rnd7'],input='until 6000 2500\ncmpmem 6000 build/nucleo.bin\ncmpmem d000 build/lcprep.bin\nrun 400\nkey 20\nrun 300\nregs\n',capture_output=True,text=True).stdout
        nota(o.startswith('hit') and o.count('IGUAL')==2 and 'dead=0' in o and int(o.split('flips=')[1].split()[0])>10,f'{f} arranca y se juega ({modo})')
    def disquete(): p=subprocess.run([sys.executable,f'{R}/tools/hw/validar.py','d','--web',web,'-j','1'],capture_output=True,text=True); nota(p.returncode==0,W['grabar']+': '+' / '.join(l[:110] for l in p.stdout.strip().split('\n')))
    J=[lambda: audio(W['rapido']),lambda: audio(W['seguro']),lambda: imagen(W['po'],'floppy'),lambda: imagen(W['po'],'block'),lambda: imagen(W['dsk'],'floppy'),disquete]
    with ThreadPoolExecutor(j) as x: list(x.map(lambda f: f(),J))

def main():
    a = sys.argv[1:]; opt = lambda k, d: (a.pop(a.index(k) + 1), a.remove(k))[0] if k in a else d
    web = opt('--web', f'{R}/{idioma.web()}'); j = int(opt('-j', 5)); n = int(opt('azar', 0)); a = a or ([] if n else ['rapido', 'seguro', 'danos']); n = n or (60 if len(sys.argv) < 2 or len(a) == 3 else 0)
    hw = f'{R}/tools/hw'
    if not os.path.exists(f'{R}/build/hw/apple2e_enh.rom'): subprocess.check_call([sys.executable, f'{hw}/getroms.py'])
    if not os.path.exists(HW) or os.path.getmtime(HW) < max(os.path.getmtime(f'{hw}/{x}') for x in os.listdir(hw)): subprocess.check_call(['clang', '-O2', '-w', '-o', HW, f'{hw}/emuhw.c', '-lm'])
    rap, seg = (f'{web}/{idioma.WEB[idioma.IDIOMA][x]}' for x in ('rapido', 'seguro'))
    descifrar(rap, cinta.RAPIDO); descifrar(seg, cinta.SEGURO)
    if 'rapido' in a: tabla(rap, 1, j)
    if 'seguro' in a: tabla(seg, 2, j)
    if 'danos' in a: danos(rap, seg, j)
    if n: azar(rap, n, j)
    if 'c2t' in a: c2t(j)
    if 'entrega' in a: entrega(web,j)
    subprocess.call(['rm', '-rf', TMP]); print(f'{len(fallos)} fallos' if fallos else 'TODO BIEN'); sys.exit(bool(fallos))
if __name__ == '__main__': main()
