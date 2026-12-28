# Los trozos del almacen, en el orden en que se guardan. Cada uno se descomprime por separado con "ldx #T_NOMBRE / jsr trozo".
#   (nombre, banco 0 principal / 1 auxiliar, direccion, fichero build/<fichero>.bin)
# Direccion None: el turno de ese nombre, que va detras del nucleo; 1: en __ESPEJOS__, el final de la tarjeta de lenguaje. Para anadir un trozo basta con una linea mas aqui y crear su
# fichero en tools/assets.py. LOGO tiene que ser el primero (sale en cuanto llega el primer bloque). Los cuatro primeros
# bloques van a las ranuras lentas (15 ciclos mas por octeto comprimido): deja aqui delante lo de la portada y lo que menos abulte.
import os
TROZOS = [
    ('LOGO', 0, 0x4000, 't_logo'),              # pantalla de creditos (pagina 2)
    ('TITULO', 0, 0x2000, 'title'),             # codigo de la portada (segmentos GRABA, GRABV y TITLE)
    *[(f'GUI{i}', 1, 0x2000, f't_gui{i}') for i in range(6)],    # guiones de las pantallas de cada distrito (tools/ciudad.py): pasan por el fondo antes de dibujar
    *[(f'MIS{i}', 1, 0x0800, f't_mis{i}') for i in range(16)],   # guion de cada mision y de los encargos (tools/mundo.py)
    ('COMBATE', 0, 0xB800, 't_combate'),        # dibujos del combate; detras crea prepb sus espejos (render.s)
    ('AUXCOCHE', 1, 0x3900, 'auxcoche'),        # lo que no quepa de el en las ranuras rapidas: bajarse del coche es el cambio mas largo
    ('COCHE', 0, None, 'coche'),
    ('COCHELC', 0, 1, 'cochelc'),               # el resto del coche, en el sitio de los espejos de a pie
    ('PIE', 0, None, 'pie'),
    ('AUXPIE', 1, 0x3900, 'auxpie'),
]
if __name__ == '__main__':
    assert TROZOS[0][0] == 'LOGO'
    t = ''.join(f'T_{x[0]}={i}\n' for i, x in enumerate(TROZOS)) + f'NTRO={len(TROZOS)}\n'
    if not os.path.exists('build/trozos.inc') or open('build/trozos.inc').read() != t: open('build/trozos.inc', 'w').write(t)
