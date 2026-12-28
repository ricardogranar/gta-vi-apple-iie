# PIEZAS NUEVAS de CENTRO y LA HABANA (las usan centro.py y habana.py). Se cargan antes que los distritos.
from escenas import *
from esc_comun import *

# ===== MUEBLES =====
columna_griega=mueble('columna_griega',[(CHAPA,CONTORNO,2,2,0,H()),(BLANCO,CONTORNO,0,0,0,3),(BLANCO,CONTORNO,0,0,H(-3),3)])   # fuste estriado, capitel y basa: 16 de ancho
reja=mueble('reja',[(LUZ,FILO_CONTORNO,0,0,0,H()),(POSTES,0,1,1,1,H(-2))])

azotea=mueble('azotea',[(GRIS2,CONTORNO,4,4,-10,10),(BLANCO,CONTORNO,0,0,0,2),(LADRILLO_N,0,0,0,3,H(-3))],12)   # tejado plano visto desde arriba, con su fachada: a y=148
entre_azoteas=mueble('entre_azoteas',[(NEGRO,0,-4,-4,-10,10),(NEGRO,0,0,0,0,H())],12)   # el hueco entre dos: se declara con hueco=True

# ===== PIEZAS =====
@pieza
def astros():
    "luna, sol a rayas o nube, segun la hora: astros(x,dy). Con cielo(h) hace de fondo() y ocupa 8 bytes en vez de 20"
    with si(NOCHE): luna(0,24)
    with si(TARDE): sol_bajo(0,48)
    with si(DIA): nube(0,24)
