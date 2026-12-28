#!/usr/bin/env python3
"""Prueba de capacidad: construye en build/lleno una copia del juego con los dos turnos, sus datos auxiliares, la tarjeta de
lenguaje y el almacen llenos hasta arriba, para comprobar que los cargadores, la cinta y la tecla G aguantan el tamano maximo.

Uso: tools/lleno.py [cinta]      (despues de tools/build.sh; unos 15 s con la maquina libre)
     "cinta" alarga ademas el nucleo comprimido hasta los 4 bloques que admite el cargador de cassette (16 en total) y solo sirve
     para probar la cinta: cinta.py y probar_cinta.py
     cd build/lleno && J=3 /tmp/a2venv/bin/python tools/pruebas.py          y lo mismo con tools/checkmem.py, tools/transicion.py,
                       /tmp/a2venv/bin/python tools/cinta.py && /tmp/a2venv/bin/python tools/probar_cinta.py rapido -j 3
"""
import os, random, re, subprocess, sys
import idioma      # deja puesto en IDIOMA el de lo que haya compilado: la copia sale en el mismo
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); D = f'{R}/build/lleno'
SEG = {'pie': 'PIE', 'coche': 'COCHE', 'cochelc': 'COCHELC', 'auxpie': 'AUXPIE', 'auxcoche': 'AUXCOCHE', 'lc': 'LC'}
def construye():
    r = subprocess.run(['sh', f'{D}/tools/build.sh'], capture_output=True, text=True); return r.returncode, r.stdout + r.stderr
def main():
    for x in ('build/t', 'build/hw', 'build/tools', 'web/es', 'web/en'): os.makedirs(f'{D}/{x}', exist_ok=True)
    for x in ('src', 'tools', 'build/hw', 'build/tools'): subprocess.check_call(['rsync', '-a', '--delete', f'{R}/{x}/', f'{D}/{x}/'])
    if 'cinta' in sys.argv:
        s = open(f'{D}/tools/pack.py').read(); a = '    nres=-(-len(res)//BL)'; assert s.count(a) == 1
        open(f'{D}/tools/pack.py', 'w').write(s.replace(a, "    res+=(b'\\x5a\\xc3\\x17'*6000)[:4*BL-100-len(res)]\n" + a))
    c, t = construye(); assert c == 0, t[-500:]
    libre = {n: int(re.search(rf'^  {n} .*libres (\d+)', t, re.M).group(1)) for n in SEG}
    open(f'{D}/src/main.s', 'a').write('\n.include "relleno.s"\n')
    open(f'{D}/src/relleno.s', 'w').write(''.join(f'.segment "{s}"\n.incbin "build/r_{n}.bin"\n' for n, s in SEG.items()))
    for k in (100, 80, 60, 40, 30, 22, 16, 12, 8, 4):      # lo que quepa en el almacen
        g = random.Random(5)
        for n, l in libre.items(): a = [g.randrange(256) for _ in range(256 if n == 'lc' else 11)]; open(f'{D}/build/r_{n}.bin', 'wb').write(bytes(g.choice(a) for _ in range(l if n == 'lc' else l * k // 100)))
        c, t = construye()
        if c == 0: print(f'relleno al {k} %\n' + t[t.index('  LOGO'):]); return
        assert 'no cabe' in t, t[-500:]
    raise SystemExit('ni con el 4 % de relleno: el almacen ya esta lleno')
if __name__ == '__main__': main()
