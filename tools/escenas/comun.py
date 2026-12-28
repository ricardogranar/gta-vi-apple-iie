# Biblioteca comun: tramas, muebles, dibujos y piezas para todas las pantallas (manual: docs/ESCENAS.md).
# Solo ocupa sitio lo que usa alguna pantalla. Ver el catalogo: tools/ver_escenas.py --catalogo
from escenas import *

# ===== TRAMAS (8x8, 8 bytes; '#' = blanco) =====
LADRILLO=trama('LADRILLO',['.#######','.#######','.#######','........','###.####','###.####','###.####','........'])      # claro, junta negra
LADRILLO_N=trama('LADRILLO_N',['........','.#.#.#.#','#...#...','.#.#.#.#','........','.#.#.#.#','..#...#.','.#.#.#.#'])  # oscuro, para que resalten las ventanas
LADRILLO_L=trama('LADRILLO_L',['########','...#....','...#....','...#....','########','.......#','.......#','.......#'])  # solo las juntas
LADRILLO_O=trama('LADRILLO_O',['#.#.#.#.','........','..#.....','........','#.#.#.#.','........','......#.','........'])      # casi negro: callejones, donde lo blanco tiene que resaltar
TEJA=trama('TEJA',['#.......','#.......','.#.....#','..#####.','....#...','....#...','...#.#..','###...##'])
MADERA=trama('MADERA',['########','########','#.######','........','########','########','#####.##','........'])          # tablas tumbadas
TABLAS=trama('TABLAS',['.###','.###','.###','.###','.#.#','.###','.###','.###'])                                          # tablas de pie
AGUA=trama('AGUA',['.###....','#...#...','.....#.#','......#.','....###.','...#...#','#.#.....','.#......'])
ARENA=trama('ARENA',['########','##.#####','########','########','######.#','########','.#######','########'])
BALDOSA=trama('BALDOSA',['####....','####....','####....','####....','....####','....####','....####','....####'])
CESPED=trama('CESPED',['#.......','#...#...','.#..#..#','.#.#...#','........','..#...#.','#.#...#.','#..#.#..'])
RAYADO=trama('RAYADO',['##..','.##.','..##','#..#'])                                                                      # diagonal
PERSIANA=trama('PERSIANA',['#','#','.','#'])
CHAPA=trama('CHAPA',['.##..##.'])                                                                                          # chapa ondulada
CHAPA_O=trama('CHAPA_O',['.#...#..'])
MALLA=trama('MALLA',['#...','.#.#','..#.','.#.#'])                                                                         # valla metalica
MOTAS=trama('MOTAS',['........','..#.....','........','........','......#.','........','#.......','........'])             # asfalto, acera de noche
MOTAS_N=trama('MOTAS_N',['########','##.#####','########','########','######.#','########','.#######','########'])
TOLDO=trama('TOLDO',['####....'])
POSTES=trama('POSTES',['#.......'])
PELDANOS=trama('PELDANOS',['........','........','........','########'])
LUCES1=trama('LUCES1',['.##.....','.##.....','........','........','.....##.','.....##.','........','........'])
LUCES2=trama('LUCES2',['.....##.','.....##.','........','........','.##..##.','.##..##.','........','........'])
VENTANITAS1=trama('VENTANITAS1',['#..##..#','#..##..#','########','########'])
VENTANITAS2=trama('VENTANITAS2',['#..##..#','########'])

# ===== MUEBLES: franjas que se estiran al ancho y al alto que se pidan (4 bytes por franja; 5 por uso) =====
# (trama, borde, metida izquierda, metida derecha, y, alto); H(-3) = tres menos que el alto pedido
mueble('torre0',[(LUCES1,0,0,0,0,H()),(BLANCO,0,0,0,0,1)])          # los cuatro de "ciudad": dos de noche y dos de dia
mueble('torre1',[(LUCES2,0,0,0,0,H()),(BLANCO,0,0,0,0,1)])
mueble('torre2',[(VENTANITAS1,CONTORNO,0,0,0,H())])
mueble('torre3',[(VENTANITAS2,CONTORNO,0,0,0,H())])
muro=mueble('muro',[(ACTUAL,CONTORNO,0,0,0,H()),(BLANCO,CONTORNO,-2,-2,-4,2),(BLANCO,CONTORNO,-1,-1,-1,1)])   # pared con cornisa
muro_liso=mueble('muro_liso',[(ACTUAL,CONTORNO,0,0,0,H()),(BLANCO,0,0,0,0,1)])
hotel=mueble('hotel',[(ACTUAL,CONTORNO,0,0,0,H()),(BLANCO,CONTORNO,-1,-1,-3,3),(NEGRO,0,0,0,4,1),(NEGRO,0,0,0,7,1)])   # pared art deco, con sus rayas
bajo=mueble('bajo',[(NEGRO,0,0,0,0,H()),(TOLDO,CONTORNO,1,1,0,9),(BLANCO,0,1,1,0,2)],32)     # planta baja en sombra, con toldo
rotulo=mueble('rotulo',[(NEGRO,FILO_CONTORNO,0,0,0,H()),(NEGRO,FILO,2,2,2,H(-4))],19)       # caja de letrero con doble filo
caja=mueble('caja',[(NEGRO,FILO_CONTORNO,0,0,0,H())])
persiana=mueble('persiana',[(PERSIANA,FILO_CONTORNO,0,0,0,H()),(BLANCO,CONTORNO,-1,-1,0,3)])
escaparate=mueble('escaparate',[(NEGRO,FILO_CONTORNO,0,0,0,H()),(BLANCO,0,-1,-1,H(-3),3),(GRIS2,0,2,2,H(-7),4)])
toldo=mueble('toldo',[(TOLDO,CONTORNO,0,0,0,H()),(BLANCO,0,-1,-1,0,2),(NEGRO,0,0,0,H(),1)],10)
losa=mueble('losa',[(BLANCO,CONTORNO,0,0,0,3),(RAYADO,FILO,0,0,3,H(-3))],9)                  # forjado, plataforma maciza
viga=mueble('viga',[(BLANCO,CONTORNO,0,0,0,2),(MALLA,0,0,0,2,H(-4)),(BLANCO,0,0,0,H(-2),2)],9)
escala=mueble('escala',[(PELDANOS,FILO_CONTORNO,0,0,0,H())])      # escalera de mano: 10 de ancho
columna=mueble('columna',[(BLANCO,CONTORNO,0,0,0,H()),(NEGRO,0,3,3,0,H())])   # pilar de acero
rejilla=mueble('rejilla',[(BLANCO,CONTORNO,0,0,0,2),(CHAPA,0,1,1,2,2),(BLANCO,0,0,0,4,1)],5)    # suelo de escalera de incendios
contenedor=mueble('contenedor',[(ACTUAL,CONTORNO,1,1,0,H()),(BLANCO,0,0,0,0,2),(NEGRO,0,2,2,2,1),(NEGRO,0,2,2,H(-3),1),(BLANCO,0,0,0,H(-2),2)],28)
cajon=mueble('cajon',[(BLANCO,CONTORNO,0,0,0,H()),(NEGRO,0,3,3,3,H(-6)),(TABLAS,0,4,4,4,H(-8))],28)   # cajon de madera con marco
valla=mueble('valla',[(MALLA,CONTORNO,0,0,0,H()),(BLANCO,0,0,0,0,2),(BLANCO,0,0,0,H(-1),1)],36)       # tela metalica: los postes, con repite y rect
barandilla=mueble('barandilla',[(NEGRO,0,0,0,-1,4),(BLANCO,0,0,0,0,2),(NEGRO,0,0,0,H(-3),4),(BLANCO,0,0,0,H(-2),1)],20)
baranda=mueble('baranda',[(POSTES,0,0,0,0,H()),(BLANCO,0,0,0,0,2)],17)     # de hierro, para altillos y escaleras: a 17 por encima de la plataforma
foso=mueble('foso',[(NEGRO,CONTORNO,0,0,0,H())],12)                    # hueco en el suelo: foso(x,148,w,hueco=True)
foso_agua=mueble('foso_agua',[(AGUA,CONTORNO,0,0,0,H())],12)    # lo mismo, con agua a la vista
pasarela=mueble('pasarela',[(BLANCO,CONTORNO,0,0,0,3),(MADERA,CONTORNO,0,0,4,4),(NEGRO,0,0,0,9,1)],10)    # de tablas: a y=148
suelo_acera=mueble('suelo_acera',[(MOTAS,0,0,0,0,H()),(BLANCO,0,0,0,0,2),(NEGRO,0,0,0,18,5),(BLANCO,0,0,0,19,1),(BLANCO,0,0,0,21,1)],28)
suelo_dia=mueble('suelo_dia',[(MOTAS_N,CONTORNO,0,0,0,20),(BLANCO,CONTORNO,0,0,19,3),(GRIS2,0,0,0,23,5)],28)
suelo_liso=mueble('suelo_liso',[(NEGRO,0,0,0,0,H()),(BLANCO,0,0,0,0,3),(RAYADO,0,0,0,4,5)],12)    # interiores: a y=148

# ===== DIBUJOS (bits) =====
COPA=mapa('COPA','''
.........######..............####.........
........######.##.........##.#####........
...........#######.......#######.#........
................###.....###...............
........#######...##...##...#######.......
......#####.#.####..#.#..####.#.#####.....
....####.#####........#......#####.####...
...###.###...#######...#######...###.###..
..#######.#######################.#######.
.##.###..#####.###..###..###.#####..###.##
.#####.##.#####.#.#######.#.#####.##.#####
...#..###.###.#..###....###..#.###.###.#..
......###.##...####.....####...##.###.....
.....#####....####.......####....#####....
....######...####.........####...######...
....#.####...#.##.........##.#...####.#...
...######...####...........####...######..
...#####....###.#.........#.###....#####..
...##.#.....##.#...........#.##.....#.##..
..##.#.....##.#.............#.##.....#.##.
..###......####.............####......###.
...........###...............###..........
..........###.................###.........
..........##...................##.........
..........##...................##.........
''')
RUEDA=mapa('RUEDA','''
......#########......
.....###########.....
...#####.....#####...
...###.........###...
..###...#####...###..
.###..###.#.###..###.
.###..##..#..##..###.
.##..##.#####.##..##.
.##..#..#####..#..##.
.##..#####.#####..##.
.##..#..#####..#..##.
.##..##.#####.##..##.
.###..##..#..##..###.
.###..###.#.###..###.
..###...#####...###..
...###.........###...
...#####.....#####...
.....###########.....
......#########......
''')

# ===== COCHES: centro en x=0, suelo de la acera en y=0; unos 104x34 =====
@pieza
def rueda(): rect(-8,-15,17,21,NEGRO); rect(-10,-13,21,17); RUEDA(-10,-14,LISO)
@pieza
def ruedas(): rueda(-31,0); rueda(31,0)
@pieza
def deportivo():
    poligono([(-15,-28),(11,-28),(33,-17),(-34,-17)],BLANCO,CONTORNO)
    poligono([(-51,-9),(-48,-17),(-34,-19),(33,-18),(48,-14),(52,-9),(51,-4),(-51,-4)],BLANCO,CONTORNO)
    rect(-50,-8,101,1,NEGRO); rect(-49,-6,99,3,GRIS4)
    poligono([(-26,-19),(-14,-26),(-2,-26),(-2,-19)],NEGRO); poligono([(1,-19),(1,-26),(10,-26),(25,-19)],NEGRO)
    linea(-20,-20,-11,-25); linea(6,-20,12,-24)
    rect(-1,-18,1,14,NEGRO); rect(4,-14,6,2); rect(-16,-14,13,1); rect(-16,-12,13,1)
    rect(44,-13,6,2); rect(-50,-14,4,3)
    ruedas(0,0)
@pieza
def berlina():
    poligono([(-22,-29),(16,-29),(28,-18),(-31,-18)],ACTUAL,CONTORNO)
    poligono([(-51,-16),(-48,-19),(47,-19),(51,-15),(51,-4),(-51,-4)],ACTUAL,CONTORNO)
    poligono([(-24,-19),(-18,-27),(-3,-27),(-3,-19)],NEGRO,FILO); poligono([(1,-19),(1,-27),(14,-27),(21,-19)],NEGRO,FILO)
    linea(-17,-21,-13,-26); linea(7,-21,11,-26)
    rect(-1,-18,1,14,NEGRO); rect(4,-15,5,2)
    rect(46,-15,5,4,BLANCO,FILO_CONTORNO); rect(-51,-15,4,4,BLANCO,FILO_CONTORNO)
    ruedas(0,0)
@pieza
def taxi():
    tinta(GRIS4); berlina(0,0); rect(-20,-13,41,6,BALDOSA,FILO); rect(-13,-37,27,9,BLANCO,CONTORNO); texto('TAXI',-11,-36,TINTA)
@pieza
def patrulla():
    tinta(BLANCO); berlina(0,0); rect(-21,-15,43,9,NEGRO); texto('POLICIA',-20,-14)
    rect(-11,-33,20,3,NEGRO,FILO_CONTORNO); rect(-8,-35,5,4,BLANCO,CONTORNO); rect(2,-35,5,4)
@pieza
def furgoneta():
    poligono([(-51,-35),(18,-35),(36,-20),(50,-16),(51,-4),(-51,-4)],GRIS6,CONTORNO)
    poligono([(14,-31),(18,-31),(30,-20),(14,-20)],NEGRO,FILO); rect(10,-34,1,30,NEGRO); rect(-49,-8,99,1,NEGRO)
    rect(-45,-31,50,17,BLANCO,CONTORNO); rect(44,-15,6,4,BLANCO,CONTORNO); ruedas(0,0)

# ===== CALLE =====
@pieza
def acera():
    "acera, bordillo y asfalto de lado a lado, claros de dia y oscuros de noche: acera(0,132)"
    grueso()
    with si(NOCHE,TARDE):
        suelo_acera(0,0,280)
        with repite(4,1,70): linea(44,3,32,17)
    with si(DIA):
        suelo_dia(0,0,280)
        with repite(4,1,70): linea(44,1,32,17,NEGRA)
@pieza
def farola():
    "farola de brazo: pie en y=0 (ponla en y=146)"
    rect(-1,-92,3,92,BLANCO,CONTORNO); rect(-4,-4,9,4,BLANCO,CONTORNO); linea(1,-93,14,-97,DOBLE_CON_SOMBRA); rect(12,-99,14,4,BLANCO,CONTORNO)
@pieza
def farola_globo():
    "farola clasica con globo: pie en y=0"
    rect(-1,-40,3,40,BLANCO,CONTORNO); rect(-4,-4,9,4,BLANCO,CONTORNO); disco(0,-46,6,6,BLANCO,CONTORNO); rect(-3,-54,7,2,BLANCO,CONTORNO)
@pieza
def palmera():
    "palmera de 60 puntos: pie en y=0. Sale 7000 ciclos mas barata en x = 12, 26, 40... (12 mas multiplos de 14)"
    polilinea([(0,0),(3,-18),(3,-34),(0,-46)],DOBLE_CON_SOMBRA); linea(5,-1,8,-18,NEGRA); COPA(-19,-59)
@pieza
def palmera_alta():
    "palmera de 86 puntos: pie en y=0"
    polilinea([(0,0),(4,-26),(4,-52),(-1,-72)],DOBLE_CON_SOMBRA); COPA(-19,-85)
@pieza
def boca():
    "boca de incendios"
    rect(-3,-11,7,11,BLANCO,CONTORNO); rect(-5,-8,11,2,BLANCO,CONTORNO); rect(-2,-13,5,2,BLANCO,CONTORNO); rect(-1,-6,3,1,NEGRO)
@pieza
def papelera(): rect(-5,-14,11,14,CHAPA,FILO_CONTORNO); rect(-6,-15,13,2,BLANCO,CONTORNO)
@pieza
def cubo():
    "contenedor de basura con ruedas: 40x24"
    poligono([(-20,-22),(20,-22),(17,0),(-17,0)],CHAPA_O,FILO_CONTORNO); rect(-22,-25,45,4,BLANCO,CONTORNO); rect(-14,0,5,3,BLANCO,CONTORNO); rect(10,0,5,3)

# ===== FACHADAS =====
@pieza
def ventana():
    "ventana de guillotina de 16x18, encendida o no segun la hora"
    rect(0,0,16,18,LUZ,FILO_CONTORNO); rect(7,1,2,16,NEGRO); rect(1,8,14,1); rect(-2,19,20,2,BLANCO)
@pieza
def ventana_deco():
    "ventana apaisada con visera: 24x12"
    rect(0,0,24,13,LUZ,FILO_CONTORNO); rect(11,1,2,11,NEGRO); rect(-3,-5,30,2,BLANCO,CONTORNO)
@pieza
def ojo(): disco(0,0,7,7,LUZ,FILO_CONTORNO); rect(-6,0,13,1,NEGRO); rect(0,-6,1,13)
@pieza
def puerta_calle():
    "puerta de 24x37 con cristal: centro del umbral en (0,0)"
    rect(-12,-37,24,37,NEGRO,FILO_CONTORNO); rect(-8,-33,16,15,GRIS2,FILO); rect(6,-14,3,3,BLANCO); rect(-8,-6,16,1)
@pieza
def puerta_doble():
    "puerta doble acristalada de 40x36"
    rect(-20,-36,40,36,NEGRO,FILO_CONTORNO); rect(-1,-35,2,35,BLANCO)
    for x in (-16,3): rect(x,-32,13,28,GRIS2,FILO)
    rect(-5,-18,2,6,BLANCO); rect(3,-18,2,6)
@pieza
def brillo(): linea(0,14,10,0); linea(4,14,14,0,DOBLE)
@pieza
def antena(): rect(0,-18,1,18,BLANCO); rect(-7,-14,15,1); rect(-4,-18,9,1)
def fachada(x,w,top,t,ven=None,nx=0,ny=0,y=None,dx=None,dy=26,pie=132,aw=16,estilo=muro):
    "edificio de w puntos desde top hasta pie, con nx por ny ventanas repartidas (13-18 bytes)"
    if t is not None: tinta(t)
    estilo(x,top,w,pie-top)
    if ven:
        dx=dx or int(round(w/nx/2))*2
        with repite(nx,ny,dx,dy): ven(x+(w-dx*(nx-1)-aw)//2,y or top+12)

# ===== CIELO =====
@pieza
def luna(): disco(0,0,9,9,BLANCO); disco(5,-3,8,8,NEGRO)
@pieza
def sol_bajo():
    "sol grande a rayas: centro en (0,0)"
    disco(0,0,30,30,BLANCO); rect(-30,-9,61,1,NEGRO); rect(-30,-4,61,1); rect(-30,2,61,2); rect(-30,9,61,2)
@pieza
def nube():
    disco(-4,1,15,10,BLANCO); rect(8,-2,12,6); rect(-28,5,55,5); rect(-25,2,49,10)
@pieza
def nubes(): grueso(); nube(36,16); nube(190,26)
def fondo(h=132,sol=140,lun=236,ve=None,soly=None):
    """cielo completo segun la hora: luna y estrellas, sol a rayas o nubes. sol, lun: su x (None = sin el).
    ve: trozos que no tapan los edificios, [(x0,x1,y0,y1)...]: ahorra unos 600 ciclos por fila tapada"""
    for x0,x1,y0,y1 in sorted(ve or [(0,280,0,h)],key=lambda v:-v[2]): cielo(y1,x0,x1-x0,y0)
    if lun is not None:
        with si(NOCHE): luna(lun,24)
    if sol is not None:
        with si(TARDE): sol_bajo(sol,soly or h-34)
    with si(DIA): nubes(0,0)

# ===== PLAYA =====
@pieza
def arena():
    "arena de lado a lado, clara de dia y gris de noche, con la espuma encima: arena(0,108)"
    grueso()
    with si(NOCHE,TARDE): rect(0,2,280,50,GRIS5)
    with si(DIA): rect(0,2,280,50,ARENA)
    rect(0,0,280,2,BLANCO)
@pieza
def sombrilla():
    "sombrilla a gajos con su palo: pie en y=0"
    rect(0,-20,2,20,BLANCO,CONTORNO); poligono([(1,-37),(12,-34),(21,-27),(25,-19),(-23,-19),(-19,-27),(-10,-34)],BLANCO,CONTORNO)
    poligono([(-3,-36),(-14,-19),(-7,-19),(0,-36)],NEGRO); poligono([(3,-36),(9,-19),(16,-19),(6,-36)],NEGRO)
@pieza
def bandera(): rect(0,-24,1,24,BLANCO,CONTORNO); poligono([(2,-24),(16,-20),(2,-14)],BLANCO,CONTORNO)
@pieza
def tumbona(): linea(0,-8,30,-8,DOBLE_CON_SOMBRA); linea(30,-8,40,-18,DOBLE_CON_SOMBRA); linea(6,-7,2,0,NEGRA2); linea(28,-7,32,0,NEGRA2)
@pieza
def velero(): poligono([(0,-30),(0,-6),(16,-6)],BLANCO,CONTORNO); poligono([(-2,-26),(-2,-6),(-13,-6)],BLANCO,CONTORNO); poligono([(-16,-4),(18,-4),(12,1),(-11,1)],NEGRO)
@pieza
def balon(): disco(0,-6,6,6,BLANCO,CONTORNO); linea(-5,-7,5,-5,NEGRA); linea(1,-12,-1,0,NEGRA)

# ===== INTERIORES =====
@pieza
def lampara():
    "lampara de nave colgada del techo: pantalla en y=0"
    rect(0,-40,1,40,BLANCO); poligono([(-3,0),(4,0),(11,8),(-10,8)],BLANCO,CONTORNO)
@pieza
def altavoz():
    "torre de sonido de 22x40: esquina de abajo a la izquierda en (0,0)"
    rect(0,-40,22,40,NEGRO,FILO_CONTORNO); disco(11,-12,8,8,BLANCO); disco(11,-12,6,6,NEGRO); disco(11,-30,5,5,BLANCO); disco(11,-30,3,3,NEGRO); rect(9,-14,5,5,BLANCO)
@pieza
def taburete(): rect(-5,-16,11,3,BLANCO,CONTORNO); rect(0,-13,1,13,BLANCO); rect(-4,-1,9,1)
@pieza
def plato(): disco(0,0,11,4,BLANCO); disco(0,0,9,2,NEGRO); rect(-3,0,7,1,BLANCO)

# ===== PUERTO Y CALLEJONES =====
@pieza
def peldano(): rect(0,0,8,2,BLANCO,CONTORNO)
@pieza
def tramo():
    "tramo de escalera de hierro: sube 28 puntos hacia la derecha en 42, desde (0,0)"
    with repite(7,1,6,-4): peldano(0,-4)
    linea(2,-18,42,-44,CON_SOMBRA)
@pieza
def bolsa():
    "bolsa de basura"
    poligono([(-8,0),(-9,-6),(-3,-12),(3,-12),(9,-6),(8,0)],NEGRO,FILO_CONTORNO); rect(-2,-15,5,3,BLANCO,CONTORNO); linea(-4,-8,-5,-4)
@pieza
def aparato():
    "aire acondicionado de ventana, 22x14"
    rect(0,0,22,14,GRIS5,FILO_CONTORNO); disco(8,7,5,5,NEGRO); rect(16,3,3,8,NEGRO)
