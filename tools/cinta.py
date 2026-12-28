#!/usr/bin/env python3
"""Genera los audios de cassette que cargan y arrancan el juego, el rapido y el seguro, en la carpeta de su idioma (web/es o web/en; nombres: tools/idioma.py).

Uso: tools/cinta.py [carpeta]        (despues de tools/build.sh; necesita ca65, clang y numpy)

SENAL. Mono, 8 bits sin signo. Todo son ciclos enteros que empiezan en cero y suben, con pico 0,75 (el de c2t).
Forma: seno por K recortado a +-1; K = 6 en la parte de la ROM (casi cuadrada: aguanta poco volumen), 3 en los
demas ciclos de menos de 3 kHz y 1 (seno puro) en los de 12 y 6 kHz. A 48 kHz cada medio ciclo ocupa un numero
entero de muestras, para que todos los bits iguales tengan las mismas (770 Hz queda en 774 y 2500 en 2400).
 1. 770 Hz 4,6 s; medio ciclo de 2500 Hz y medio de 2000 Hz (sincronia de la ROM); 4 octetos: longitud (2),
    $D5 (autoarranque) y comprobacion; un ciclo de 1 kHz. Bits de la ROM: 0 = 2 kHz, 1 = 1 kHz, el alto primero.
    La ROM ampliada no mira hasta que pasan 3,55-3,78 s de tono: con los 4,0 s de c2t falla a +4 % de velocidad.
 2. 770 Hz 4,6 s; sincronia; build/tape.bin, un octeto $FF y comprobacion (XOR desde $FF); un ciclo de 1 kHz.
 3. Tono de espera mientras arranca el cargador y los sectores. Lo unico que cambia entre los dos audios:
                       tono de espera   bit 0     bit 1     velocidad     WAV
        rapido         2 kHz            12 kHz    6 kHz     ~8000 bps     48 kHz, 8 bits
        seguro         770 Hz           2 kHz     1 kHz     ~1333 bps     11,025 kHz, 8 bits
    Sector: 16 bits a 0, octeto $A7, cabecera de 6 octetos, un bit a 1 de relleno (tiempo para el cargador),
    256 octetos de datos, dos bits a 0 de cierre (el ultimo flanco util no toca el tono), y tono de espera
    hasta el siguiente. Cabecera: suma, CRC alto, CRC bajo, numero de bloque, (ultimo sector del
    bloque)*16 + sector, total de bloques.
      suma: la suma de los 262 octetos mas 262 da 0 modulo 256.
      CRC:  CRC-16 (polinomio $1021, el bit alto primero) desde el bloque hasta el final con ese valor inicial da IDEN,
            que sale de build/bloques.bin y nunca es 0: asi no se mezclan audios de dos versiones del juego.
    El ultimo sector de un bloque se rellena con ceros. Tras el ultimo bloque van dos sectores de aviso con
    numero de bloque = total: si aun falta algo, el Apple pide que se repita el audio.
 4. 10 ciclos de tono y 0,3 s de silencio.

PAUSAS. Entre sectores, 1,6 veces lo que tarda src/tape.s en procesar cada uno (medido ciclo a ciclo con
tools/cinta_ciclos.c, incluida la descompresion al cerrar un bloque) mas 7 periodos de tono para volver a
engancharse.
"""
import os, re, subprocess, sys, zlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import idioma
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
CPS = 1015625.0            # Apple IIe PAL: 65 ciclos cada 64 us
MARGEN = 1.6
ROM = 600                  # ciclos de las llamadas a la ROM (COUT) que el medidor no cuenta
AMP = 0.75 * 124
LIDER = 4.6                # segundos de 770 Hz: la ROM se salta los primeros 3,5 s tras el pitido
KR = 6; KT = 3              # recorte del seno: parte de la ROM y demas ciclos de menos de 3 kHz
RAPIDO = dict(sr=48000, tono=2000, f0=12000, f1=6000)
SEGURO = dict(sr=11025, tono=770, f0=2000, f1=1000)
TH = []; TL = []
for x in range(256):
    c = x << 8
    for _ in range(8): c = (c << 1 ^ (0x1021 if c & 0x8000 else 0)) & 0xFFFF
    TH.append(c >> 8); TL.append(c & 255)
INV = {l: i for i, l in enumerate(TL)}

def iden(): return zlib.crc32(open(f'{R}/build/bloques.bin', 'rb').read()) & 0xFFFF or 1
def sector(blq, sec, ult, tot, dat, ide=None):
    b = bytes([blq, ult << 4 | sec, tot]) + dat.ljust(256, b'\0'); h, l = divmod(iden() if ide is None else ide, 256)
    for x in reversed(b): i = INV[l]; h, l = i ^ x, h ^ TH[i]      # CRC hacia atras desde IDEN
    b = bytes([h, l]) + b
    return bytes([-(sum(b) + 262) & 255]) + b

def cargador():
    e = lambda *a: subprocess.run(a, cwd=R, check=True, stdout=subprocess.PIPE)
    open(f'{R}/build/cinta.inc', 'w').write(f'IDEN={iden()}\n')
    e('ca65', '-g', '-I', 'src', '-I', 'build', '-l', 'build/tape.lst', '-o', 'build/tape.o', 'src/tape.s')
    e('ld65', '-C', 'src/tape.cfg', '-Ln', 'build/tape.lbl', '-o', 'build/tape.bin', 'build/tape.o')
    lab = {l.split()[2][1:]: int(l.split()[1], 16) for l in open(f'{R}/build/tape.lbl')}
    lab.update((k, int(v, 16)) for k, v in re.findall(r'^(\w+)=\$(\w+)', open(f'{R}/src/tape.s').read(), re.M))
    b = bytearray(open(f'{R}/build/tape.bin', 'rb').read()); s = c = 0
    def paso(s, c, x): t = x + s; return t & 255, c + (t & 255) + (t >> 8) & 255     # la misma suma que hace ini
    for x in b[lab['ini'] - 0x801:lab['suma'] - 0x801]: s, c = paso(s, c, x)
    b[-3:] = next(bytes([x, y, z]) for x in range(256) for y in range(256) for z in [-paso(*paso(s, c, x), y)[0] & 255] if paso(*paso(*paso(s, c, x), y), z) == (0, 0))
    open(f'{R}/build/tape.bin', 'wb').write(b)
    return bytes(b), lab

def sectores():
    lens = list(map(int, open(f'{R}/build/bloques.txt').read().split())); d = open(f'{R}/build/bloques.bin', 'rb').read(); n = len(lens); o = []
    for b, l in enumerate(lens):
        x = d[b * 4096:b * 4096 + l]; u = (l - 1) >> 8
        o += [sector(b, s, u, n, x[s * 256:s * 256 + 256]) for s in range(u + 1)]
    return o, sector(n, 0, 0, n, b'')

def medir(lab, sec, orden=()):
    os.makedirs(f'{R}/build/tools', exist_ok=True); open(f'{R}/build/sectores.bin', 'wb').write(b''.join(sec))
    exe = f'{R}/build/tools/cinta_ciclos'; src = f'{R}/tools/cinta_ciclos.c'
    if not os.path.exists(exe) or os.path.getmtime(exe) < max(os.path.getmtime(src), os.path.getmtime(f'{R}/tools/emu.c')):
        subprocess.check_call(['clang', '-O2', '-w', '-o', exe, src])
    r = subprocess.run([exe] + [f'{R}/build/{x}.bin' for x in ('tape', 'sectores', 'memoria')] + ['%x' % lab[k] for k in ('ok', 'caza', 'proc', 'sum')] + list(map(str, orden)), capture_output=True, text=True)
    l = r.stdout.split('\n')
    if r.returncode: sys.exit(f'el cargador de cassette falla en el emulador: {l[-3:]} {r.stderr}')
    return int(l[0]), [int(x.split()[2]) for x in l[1:len(sec) + 1]]

class Senal:                                  # lista de medios ciclos; se muestrea al final con los tiempos exactos
    def __init__(s): s.d = []; s.t = 0.0
    def ciclos(s, f, n=1): s.d += [0.5 / f] * int(2 * n + 0.5)
    def tono(s, f, seg): s.ciclos(f, int(np.ceil(seg * f)))
    def octetos(s, b, f0, f1):
        a = np.unpackbits(np.frombuffer(b, np.uint8)); s.d += np.repeat(np.where(a, 0.5 / f1, 0.5 / f0), 2).tolist()
    def rom(s, b, seg):                       # registro con el formato de la ROM
        c = 255
        for x in b: c ^= x
        s.tono(770, seg); s.d += [0.5 / 2500, 0.5 / 2000]; s.octetos(b + bytes([c]), 2000, 1000); s.ciclos(1000)
    def muestras(s, sr):
        d = np.array(s.d)
        if sr >= 40000: d = np.round(d * sr) / sr         # rapido: cada medio ciclo, un numero entero de muestras (como c2t)
        t0 = np.concatenate([[0], np.cumsum(d)]); n = int(np.ceil(t0[-1] * sr)); t = np.arange(n) / sr
        k = np.minimum(np.searchsorted(t0, t + 1e-9, 'right') - 1, len(d) - 1); fase = (t - t0[k]) / d[k]
        f = 0.5 / d[k]; g = np.where(t < s.ini, KR, np.where(f < 3000, KT, 1))
        return np.minimum(np.sin(np.pi * np.clip(fase, 0, 1)) * g, 1) * np.where(k & 1, -1, 1)

def periodos(ciclos, m):                      # tono tras un sector: margen y reenganche
    return int(np.ceil(ciclos * MARGEN / CPS * m['tono'])) + 7

def audio(m, tape, prep, sec, fin, cic):
    s = Senal(); n = len(tape); f0, f1, ft = m['f0'], m['f1'], m['tono']
    s.rom(bytes([n & 255, n >> 8, 0xD5]), LIDER); s.rom(tape + b'\xff', LIDER)
    s.ini = sum(s.d); s.tono(ft, prep)
    ult = [i + 1 == len(sec) or sec[i + 1][3] != x[3] for i, x in enumerate(sec)]
    normal = max(c for c, u in zip(cic, ult) if not u) + ROM
    for i, x in enumerate(sec + [fin, fin]):
        s.octetos(b'\0\0\xa7' + x[:6], f0, f1); s.ciclos(f1); s.octetos(x[6:], f0, f1); s.ciclos(f0, 2)
        s.ciclos(ft, periodos(cic[i] + ROM if i < len(sec) and ult[i] else normal, m))
    s.ciclos(ft, 10)
    return s

def wav(fn, y, sr):
    b = np.round(y * AMP + 128).clip(0, 255).astype(np.uint8).tobytes() + b'\x80' * int(sr * 0.3)
    u = lambda v, k=4: int(v).to_bytes(k, 'little')
    open(fn, 'wb').write(b'RIFF' + u(36 + len(b)) + b'WAVEfmt ' + u(16) + u(1, 2) + u(1, 2) + u(sr) + u(sr) + u(1, 2) + u(8, 2) + b'data' + u(len(b)) + b)
    return len(b) / sr

def main(sal):
    tape, lab = cargador(); sec, fin = sectores(); prep, cic = medir(lab, sec)
    # preparacion: ademas de lo medido, pitido de la ROM (0,1 s), RUN, comprobacion del programa y textos
    espera = (prep + len(tape) * 40 + 120 * 600) * MARGEN / CPS + 0.35
    print(f'  cargador {len(tape)} bytes; {len(sec)} sectores; por sector {max(cic[:15]) / CPS * 1000:.1f} ms, por bloque hasta {max(cic) / CPS * 1000:.0f} ms')
    for fn, m in ((idioma.WEB[idioma.IDIOMA]['rapido'], RAPIDO), (idioma.WEB[idioma.IDIOMA]['seguro'], SEGURO)):
        s = audio(m, tape, espera, sec, fin, cic); d = wav(os.path.join(sal, fn), s.muestras(m['sr']), m['sr'])
        print(f'  {fn}: {d:.1f} s, {os.path.getsize(os.path.join(sal, fn)) / 1e6:.2f} MB')
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else f'{R}/{idioma.web()}')
