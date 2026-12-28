# Piezas del aeropuerto, el pantano y el faro (dibujante C). Solo ocupa sitio lo que usa alguna pantalla.
import sys
from escenas import *
from esc_comun import *

# ===== TRAMAS =====
CORTEZA=trama('CORTEZA',['.#...#..','.#...#..','.#....#.','..#...#.','..#..#..','.#...#..','.#..#...','.#...#..'])      # corteza oscura, de pie

OLEAJE=trama('OLEAJE',['..##....','##..####','........','........','......##','######..','........','........'])      # olas tumbadas, para agua cercana
SETO=trama('SETO',['.#....#.','........','...#....','......#.','#.......','...#....','.....#..','#.......'])      # seto en sombra, para que resalte lo de delante

# ===== PIEZAS =====
foso_olas=mueble('foso_olas',[(OLEAJE,CONTORNO,0,0,0,H())],12)    # como foso_agua, con este oleaje
@pieza
def arbol_seco():
    "cipres muerto a contraluz, 62 de alto, de pie ancho: pie en y=0"
    rect(-1,-62,3,18,NEGRO); rect(-2,-44,5,20); rect(-3,-24,7,12); poligono([(-3,-13),(4,-13),(10,0),(-9,0)])
    polilinea([(0,-24),(-12,-36),(-24,-39)],GOMA3); polilinea([(0,-34),(12,-47),(24,-50)],GOMA3); linea(0,-46,-14,-56,GOMA3); linea(-14,-37,-18,-47,NEGRA); linea(13,-47,15,-57,NEGRA)
CAIMAN=mapa('CAIMAN','''
..##..................##..................
.######..............####...#...#...#.....
..#.######..........##.########.###.###...
.....#.#######..#########################.
.........#################################
............##############################
...........#.#############################
.....#.#.#################################
.#.###################.########.#########.
###################....####......####.....
.###############.......#####.....#####....
''')     # caiman de 42x11 mirando a la izquierda, con la boca abierta
@pieza
def musgo():
    "barbas de musgo que cuelgan, 24x32: arriba en y=0"
    rect(0,0,8,20,CORTEZA); rect(8,0,10,32); rect(18,0,6,14)
@pieza
def balandro():
    "velero amarrado, con el palo de 104, la jarcia y la vela plegada en la botavara: linea de flotacion en y=0"
    linea(0,-104,-22,-13); linea(0,-104,22,-13); rect(-1,-106,2,94,BLANCO,CONTORNO); rect(-7,-74,15,2,BLANCO,CONTORNO); rect(1,-27,20,5,GRIS6,CONTORNO)
    rect(-13,-17,18,4,BLANCO,CONTORNO); poligono([(-25,-13),(23,-13),(17,1),(-15,1)],NEGRO,FILO); rect(-20,-10,41,2,BLANCO)
@pieza
def farolillo(): rect(0,0,1,14,ACTUAL); rect(-6,0,6,2)     # farola lejana, del color que haya
@pieza
def flamenco():
    "flamenco de jardin a la pata coja, 38 de alto, mirando a la izquierda (sin contorno: va sobre oscuro): pie en y=0"
    poligono([(-6,-19),(-2,-23),(6,-22),(14,-15),(4,-13),(-3,-14)],BLANCO); linea(2,-13,2,0); polilinea([(2,-8),(7,-6),(3,-2)])
    polilinea([(-5,-18),(-9,-23),(-3,-31),(-6,-36),(-10,-34),(-11,-31)],DOBLE)
@pieza
def escalinata():
    "tramo de escalera senorial, sube 56 en 84 hacia la derecha: el arranque en (0,0)"
    poligono([(-4,0),(84,-56),(84,0)],GRIS3)
    with repite(7,1,12,-8): rect(0,-8,14,3,BLANCO,CONTORNO)
    linea(-4,-25,84,-73,DOBLE_CON_SOMBRA); rect(-7,-28,5,28,BLANCO,CONTORNO)

# ===== se carga despues de aeropuerto.py y faro.py (van por orden alfabetico): les presta aqui sus nombres =====
for _m in ('esc_aeropuerto','esc_faro'):
    if _m in sys.modules: vars(sys.modules[_m]).update({k:v for k,v in list(globals().items()) if isinstance(v,(Trama,Pieza,Mueble,Mapa))})
