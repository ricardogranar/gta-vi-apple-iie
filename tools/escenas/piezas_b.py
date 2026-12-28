# Piezas y tramas del dibujante B (playa y puerto). Solo ocupa sitio lo que usa alguna pantalla.
from escenas import *
from esc_comun import *

BOMBILLAS=trama('BOMBILLAS',['........','...##...','..####..','..####..','...##...','........','........','........'])   # marquesinas y rotulos de feria
OLA=trama('OLA',['##....##','###..###','.######.','..####..','##....##','###..###','.######.','..####..'])   # mosaico de olas del paseo
PAJA=trama('PAJA',['#.##.###','#.##.#.#','#.#..#.#','..#.##.#','#.#.#..#','#.##.#.#','#..#.#.#','#.##.#.#'])   # techo de hojas de palma

@pieza
def cordon():
    "poste dorado y su tramo de cordon hacia la derecha (24 puntos): pie en y=0"
    polilinea([(1,-19),(8,-13),(16,-13),(23,-19)],DOBLE)
    rect(-1,-20,3,20,BLANCO,CONTORNO); rect(-2,-23,5,4,BLANCO,CONTORNO); rect(-4,-2,9,3,BLANCO,CONTORNO)
PORTERO=mapa('PORTERO','''
.......#####.........
......#######........
.....#########.......
.....#########.......
....#.........#......
.....#...#...#.......
.....#########.......
.....###...###.......
......#######........
.......#####.........
....####.#.####......
..##...##.##...##....
.#.....#.#.#.....#...
#......##.##......#..
#.......#.#.......#..
#.......#.#.......#..
#..#.....#.....#..#..
#..#############..#..
#.#.............#.#..
#.#..###...###..#.#..
.#...####.####...#...
.#...###...###...#...
..#.............#....
...#############.....
...#.....#.....#.....
...#.....#.....#.....
...#############.....
''')
@pieza
def portero():
    "hombre grande de traje oscuro, de frente y de brazos cruzados: 19x44, pie en y=0"
    rect(-7,-19,7,19,NEGRO,FILO_CONTORNO); rect(-1,-19,7,19,NEGRO,FILO_CONTORNO); rect(-9,-33,17,16,NEGRO); PORTERO(-10,-44)
@pieza
def palma_neon():
    "palmera de neon para rotulos: copa de 42x25 y tronco; esquina de arriba a la izquierda en (0,0)"
    COPA(0,0,NEON); linea(20,14,20,40,DOBLE)
AROB=mapa('AROB','''
.....#######.....
....#########....
..###...#...###..
..##.........##..
.##.....#.....##.
##.............##
##......#......##
##.....###.....##
###.#.#####.#.###
##.....###.....##
##......#......##
##.............##
.##.....#.....##.
..##.........##..
..###...#...###..
....#########....
.....#######.....
''')
@pieza
def bici():
    "bicicleta de paseo de 46 puntos: suelo en y=0, centro en x=0"
    AROB(-23,-17); AROB(6,-17)
    polilinea([(-14,-8),(-7,-19),(9,-19),(0,-7),(-14,-8)],DOBLE); polilinea([(14,-8),(8,-25),(3,-26)],DOBLE_CON_SOMBRA); linea(0,-7,-8,-22,DOBLE); rect(-12,-24,9,3,BLANCO,CONTORNO)
@pieza
def cabinas():
    with repite(2,1,44): rect(-25,-4,7,8,BLANCO,CONTORNO)
@pieza
def noria():
    "noria de feria de 70 puntos: eje en (0,0), pie en y=48"
    polilinea([(31,0),(27,16),(16,27),(0,31),(-16,27),(-27,16),(-31,0),(-27,-16),(-16,-27),(0,-31),(16,-27),(27,-16),(31,0)],CON_SOMBRA)
    linea(-30,0,30,0); linea(0,-30,0,30); linea(-21,-21,21,21); linea(-21,21,21,-21)
    linea(0,0,-18,48,DOBLE_CON_SOMBRA); linea(0,0,18,48,DOBLE_CON_SOMBRA); rect(-3,-3,8,7,BLANCO,CONTORNO)
    cabinas(0,-22); cabinas(0,22)
    for x,y in ((-34,0),(28,0),(-3,-31),(-3,31)): rect(x,y-3,7,8,BLANCO,CONTORNO)
@pieza
def boveda():
    "puerta redonda de camara acorazada, 76 de diametro: centro en (0,0)"
    disco(0,0,38,38,BLANCO); disco(0,0,34,34,NEGRO); disco(0,0,30,30,GRIS3)
    linea(-20,0,20,0,DOBLE_CON_SOMBRA); linea(0,-20,0,20,DOBLE_CON_SOMBRA); linea(-14,-14,14,14,DOBLE_CON_SOMBRA); linea(-14,14,14,-14,DOBLE_CON_SOMBRA)
    disco(0,0,8,8,BLANCO,CONTORNO); disco(0,0,4,4,NEGRO); rect(-43,-22,12,10,BLANCO,CONTORNO); rect(-43,13,12,10)
@pieza
def flexo():
    "lampara de mesa encendida, 24x20: pie en y=0"
    rect(-1,-16,3,14,BLANCO,CONTORNO); rect(-6,-2,13,2,BLANCO,CONTORNO); poligono([(-7,-22),(8,-22),(12,-14),(-11,-14)],BLANCO,CONTORNO)
@pieza
def camara():
    "camara de vigilancia con su luz, mirando a la derecha: soporte en (0,0)"
    poligono([(20,6),(54,38),(18,46)],GRIS3); rect(0,-4,3,12,BLANCO,CONTORNO); rect(3,0,6,3); poligono([(8,-4),(24,2),(22,8),(6,3)],BLANCO,CONTORNO)
@pieza
def noray():
    "noray de amarre, 17x16: pie en y=0"
    rect(-4,-12,9,12,BLANCO,CONTORNO); rect(-8,-16,17,6,BLANCO,CONTORNO); rect(-1,-9,2,8,NEGRO)
