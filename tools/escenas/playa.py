# PLAYA: PLA1-PLA4, CLUB y DESP
from escenas import *
from esc_comun import *
from esc_piezas_b import *

@escena('PLA1',nombre='OCEAN DRIVE')
def pla1():
    "Ocean Drive: hoteles art deco con neones"
    cielo(48)
    with si(DIA): nube(234,12)
    tinta(GRIS6); hotel(0,34,92,66); hotel(188,50,92,50); hotel(90,14,98,86)
    with repite(2,2,44,24): ventana_deco(12,52)
    with repite(2,2,62,30): ventana_deco(96,38)
    with repite(2,2,44,18): ventana_deco(202,66)
    bajo(0,100,92); bajo(90,100,98); bajo(188,100,92)
    with repite(6,1,32): rect(2,112,20,16,GRIS2,FILO)
    puerta_doble(138,132)
    caja(128,4,20,90); texto('HOTEL',133,10,NEON,2,2,vertical=True)
    texto('CORAL',204,28,NEON,2,2); rect(28,19,36,12,NEGRO); texto('AZUL',0,21,ancha=True,en=(0,92))
    acera(0,132); palmera_alta(82,146); coche('deportivo',226)
    puestos(enemigos=[(40,148),(152,148)],cajas=[(16,148),(168,148)])

@escena('PLA3',nombre='LA PLAYA')
def pla3():
    "playa con torre de socorrista: 120 (tarima), 92 (torre) y 64 (tejado)"
    fondo(84,sol=60,lun=60); mar(84,24); arena(0,108)
    velero(226,88)
    rect(156,66,48,26,GRIS5,CONTORNO); rect(162,72,16,12,NEGRO,FILO); rect(186,70,12,22,NEGRO,FILO)
    linea(142,94,134,146,DOBLE_CON_SOMBRA); linea(214,94,222,146,DOBLE_CON_SOMBRA); linea(142,96,220,140,DOBLE_CON_SOMBRA); linea(214,96,136,140,DOBLE_CON_SOMBRA)
    linea(104,124,104,147,DOBLE_CON_SOMBRA); bandera(208,64)
    losa(138,92,80,plataforma=True); losa(148,64,64,plataforma=True); losa(92,120,48,plataforma=True)
    sombrilla(40,144); tumbona(48,146); balon(250,148); palmera_alta(264,150)
    puestos(enemigos=[(180,92),(250,148)],cajas=[(200,92),(180,64),(112,120)])

BOTELLAS=trama('BOTELLAS',['.#......','.#...##.','###..##.','###.####','###.####','###.####','###.####','........'])
@pieza
def bola():
    "bola de espejos: colgada del techo, centro en (0,0)"
    rect(0,-22,1,9,BLANCO); disco(0,0,13,13,BLANCO)
    for d in (-8,-3,3,8): rect(-12,d,25,1,NEGRO)
    for d in (-7,-2,3,8): rect(d,-12,1,25)
@pieza
def cabina():
    "mesa del pinchadiscos, 44x24: esquina de arriba a la izquierda"
    rect(0,4,44,20,NEGRO,FILO_CONTORNO); plato(11,2); plato(33,2)
    rect(20,0,4,4,BLANCO,CONTORNO)                       # mezclador central, entre los platos
    with repite(2,1,29): rect(3,9,9,1,BLANCO)            # faders bajo cada plato (x=3 y x=32)
    rect(4,15,36,1)                                      # reja del frente, en BLANCO heredado
@pieza
def dj():
    "pinchando de tres cuartos, pies en (0,0): 27x37"
    rect(-6,-2,5,2,BLANCO,CONTORNO); rect(2,-2,5,2,BLANCO,CONTORNO)   # botas
    rect(-5,-14,4,12,GRIS4); rect(2,-14,4,12,GRIS4)                     # pantalón
    rect(-5,-27,10,13,GRIS6,FILO_CONTORNO); rect(-5,-20,10,1,NEGRO); rect(-1,-27,1,13)  # torso, banda y cremallera
    polilinea([(-5,-25),(-9,-22),(-11,-22)],DOBLE); polilinea([(5,-25),(9,-22),(11,-22)],DOBLE)  # brazos al scratch
    rect(-13,-23,4,2,BLANCO,CONTORNO); rect(9,-23,4,2,BLANCO,CONTORNO)  # manos sobre los vinilos
    disco(0,-31,4,4,BLANCO); rect(-5,-34,4,5,NEGRO); rect(2,-32,1,1,NEGRO)  # cabeza, pelo trasero, ojo
    rect(-4,-37,7,3,GRIS3,CONTORNO); rect(2,-36,6,1,GRIS3,CONTORNO)     # flat cap: copa + visera a la derecha
@pieza
def bailarina_pole():
    "pole dance en plataforma: pie de la barra en (0,0), 16x46, pierna apoyada en la barra"
    rect(3,-46,2,46,BLANCO,CONTORNO)                                   # la barra
    rect(0,-2,10,2,BLANCO,CONTORNO)                                     # base de la barra
    rect(-6,-44,6,22,NEGRO)                                             # pelo suelto, espalda
    disco(-1,-42,3,3,BLANCO,CONTORNO)                                   # cabeza
    rect(-5,-46,6,3,NEGRO)                                              # pelo, coronilla
    poligono([(-5,-35),(-2,-37),(2,-37),(5,-34),(5,-28),(-5,-28)],BLANCO,CONTORNO)  # torso desnudo
    disco(-3,-30,2,2,BLANCO,CONTORNO); disco(2,-30,2,2,BLANCO,CONTORNO)  # pecho
    rect(-3,-30,1,1,NEGRO); rect(2,-30,1,1,NEGRO)                       # pezones
    poligono([(-4,-27),(5,-27),(5,-16),(-4,-16)],BLANCO,CONTORNO)       # cadera
    rect(-1,-18,4,2,NEGRO)                                              # tanga
    polilinea([(2,-16),(6,-24),(6,-30)],DOBLE_CON_SOMBRA)               # pierna levantada
    rect(5,-33,3,2,NEGRO)                                               # pie sobre la barra
    rect(-4,-16,3,15,BLANCO,CONTORNO)                                   # pierna larga, de pie
    rect(-5,-2,5,2,NEGRO,FILO)                                          # tacón de aguja
    polilinea([(-4,-34),(2,-33),(4,-32)],DOBLE_CON_SOMBRA)              # brazo a la barra
    rect(3,-33,3,2,BLANCO,CONTORNO)                                     # mano en la barra
    polilinea([(-5,-34),(-7,-28),(-5,-22)],DOBLE_CON_SOMBRA)            # otro brazo a la cintura
    rect(-6,-23,3,2,BLANCO,CONTORNO)                                    # mano en la cintura
    polilinea([(-4,-42),(-6,-34),(-5,-26)],NEGRA)                       # mechón suelto
@pieza
def bailarina_suelo():
    "variante de suelo: 16x40, las dos piernas en el suelo, una mano en la cabeza"
    rect(3,-40,2,40,BLANCO,CONTORNO)                                    # la barra
    rect(0,-2,10,2,BLANCO,CONTORNO)                                     # base de la barra
    rect(-6,-38,6,18,NEGRO)                                             # pelo suelto, espalda
    disco(-1,-36,3,3,BLANCO,CONTORNO)                                   # cabeza
    rect(-5,-40,6,3,NEGRO)                                              # pelo, coronilla
    poligono([(-5,-31),(-2,-33),(2,-33),(5,-30),(5,-24),(-5,-24)],BLANCO,CONTORNO)  # torso
    disco(-3,-26,2,2,BLANCO,CONTORNO); disco(2,-26,2,2,BLANCO,CONTORNO)  # pecho
    rect(-3,-26,1,1,NEGRO); rect(2,-26,1,1,NEGRO)                       # pezones
    poligono([(-4,-23),(5,-23),(5,-12),(-4,-12)],BLANCO,CONTORNO)       # cadera
    rect(-1,-14,4,2,NEGRO)                                              # tanga
    rect(-5,-12,3,11,BLANCO,CONTORNO)                                   # pierna izquierda
    rect(1,-12,3,11,BLANCO,CONTORNO)                                    # pierna derecha
    rect(-6,-2,5,2,NEGRO,FILO); rect(0,-2,5,2,NEGRO,FILO)               # tacones
    polilinea([(-4,-30),(2,-29),(4,-28)],DOBLE_CON_SOMBRA)              # brazo a la barra
    rect(3,-29,3,2,BLANCO,CONTORNO)                                     # mano en la barra
    polilinea([(-5,-30),(-7,-34),(-3,-38)],DOBLE_CON_SOMBRA)            # brazo a la cabeza
    rect(-4,-39,3,2,BLANCO,CONTORNO)                                    # mano en la cabeza
    polilinea([(-4,-38),(-6,-30),(-5,-22)],NEGRA)                       # mechón suelto
@escena('CLUB',nombre='MALIBU CLUB')
def club():
    "por dentro: pista, bola de espejos, cabina en alto y barra"
    rect(0,0,280,66,NEGRO); rect(78,66,202,54); rect(78,120,98,28)
    poligono([(140,30),(182,147),(130,147)],GRIS2); poligono([(140,30),(100,147),(46,147)],GRIS1); poligono([(140,30),(232,97),(198,97)],GRIS1)
    COPA(18,6,NEON); linea(39,18,39,60,DOBLE_CON_SOMBRA); bola(140,22); texto('MALIBU',190,16,NEON,2,2); texto('CLUB',0,34,LISO,2,1,en=(190,72))
    rect(0,66,78,54,GRIS1); rect(4,74,68,8,BOTELLAS); rect(4,94,68,8); rect(0,82,76,2,BLANCO,CONTORNO); rect(0,102,76,2,BLANCO,CONTORNO)
    rect(0,126,78,22,GRIS1); losa(0,120,82,6,plataforma=True)
    with repite(3,1,24): taburete(18,148)
    puerta_doble(106,148); rotulo(82,96,48,15); texto('SALIDA',0,100,en=(82,48))
    texto('G.RICH DJ',0,76,LISO,1,1,en=(204,44))
    rect(176,129,104,19,GRIS1); losa(174,120,106,plataforma=True); altavoz(178,119); cabina(204,96); dj(226,120); puerta_calle(264,120)
    bailarina_pole(28,120); bailarina_suelo(136,148)
    with repite(5,1,20): rect(182,134,12,12,GRIS3,FILO)
    rect(0,148,280,12,BALDOSA); rect(0,148,280,2,BLANCO)
    puerta(106,'PLA2'); puerta(264,'DESP',120); puestos(enemigos=[(240,120),(160,148)],cajas=[(56,120),(152,148)])

@escena('PLA2',nombre='MALIBU CLUB')
def pla2():
    "el MALIBU CLUB por fuera: rotulo de media pantalla, marquesina de bombillas, cordones, portero y focos al cielo"
    cielo(96,0,40); cielo(96,240,40); cielo(16,40,200)
    with si(NOCHE,TARDE): poligono([(28,58),(0,12),(0,0),(10,0)],GRIS2); poligono([(246,66),(266,0),(279,0),(279,12)],GRIS2)
    rect(0,95,280,37,GRIS1,CONTORNO)
    rect(96,0,88,8,BOMBILLAS,CONTORNO); rect(64,8,152,8,BOMBILLAS,CONTORNO)
    rect(38,16,204,70,BOMBILLAS,CONTORNO); rect(46,22,188,58,NEGRO,FILO)
    texto('MALIBU',0,25,LISO,4,4,ancha=True,en=(46,188)); texto('CLUB',0,56,LISO,3,3,ancha=True,en=(46,188))
    with repite(1,3,0,5): rect(48,38,184,1,NEGRO)
    palma_neon(50,54); palma_neon(188,54)
    rect(16,86,248,10,BOMBILLAS,FILO_CONTORNO)
    puerta_doble(140,132)
    acera(0,132); poligono([(140,132),(160,132),(178,147),(102,147),(120,132)],RAYADO)
    with repite(2,1,24): cordon(64,144)
    with repite(2,1,24): cordon(196,144,espejo=True)
    portero(180,143); palmera_alta(12,146)
    puerta(140,'CLUB'); puestos(enemigos=[(200,148),(80,148)],cajas=[(24,148),(256,148)])

@escena('PLA4',nombre='EL PASEO',contacto=172)
def pla4():
    "paseo maritimo: chiringuito con techo de palma, noria al fondo, tablas de surf y bicis"
    fondo(98,sol=172,lun=172,soly=78); mar(98,20,172); rect(0,118,280,31,GRIS5); rect(0,117,280,1,BLANCO)
    rect(188,126,92,23,POSTES); noria(232,72); losa(188,120,92,6,plataforma=True)
    rect(16,78,112,42,NEGRO,CONTORNO); rect(28,88,88,8,BOTELLAS); rect(24,96,96,2,BLANCO)
    poligono([(72,12),(80,12),(144,76),(144,79),(8,79),(8,76)],PAJA); polilinea([(6,76),(72,10),(80,10),(146,76)],GOMA3); rect(42,42,68,1,NEGRO)
    rotulo(34,54,84,17); texto('BAR COCO',0,59,ancha=True,en=(34,84))
    rect(16,80,4,40,BLANCO,CONTORNO); rect(124,80,4,40)
    rect(0,149,280,11,OLA,CONTORNO)
    rect(18,122,108,26,CHAPA_O,CONTORNO); losa(12,120,120,6,plataforma=True)
    with repite(3,1,30): taburete(40,148)
    disco(150,123,6,23,BLANCO,CONTORNO); rect(144,114,14,2,NEGRO); rect(150,103,2,40)
    with repite(2,1,46): bici(204,148)
    puestos(enemigos=[(248,120),(64,120),(136,148)],cajas=[(24,120),(200,120),(264,148)])

@escena('DESP',nombre='EL DESPACHO')
def desp():
    "despacho del club: ventanal sobre la ciudad, mesa del jefe (120) y camara acorazada empotrada en la pared"
    rect(0,0,280,112,GRIS1); rect(0,112,280,36,CHAPA_O); rect(0,110,280,3,BLANCO,CONTORNO)
    cielo(92,76,112,14); ciudad(80,92,104,44)
    with repite(3,1,54): rect(76,18,4,76,BLANCO,CONTORNO)
    rect(70,8,124,12,PERSIANA,CONTORNO); rect(70,92,124,4,BLANCO,CONTORNO)
    boveda(236,106)
    poligono([(130,82),(158,82),(164,90),(164,122),(124,122),(124,90)],NEGRO,FILO_CONTORNO)
    rect(100,128,84,20,NEGRO,FILO_CONTORNO); rect(104,131,24,14,GRIS2,FILO); rect(156,131,24,14,GRIS2,FILO)
    losa(92,120,100,8,plataforma=True); flexo(106,120); rect(164,111,20,9,GRIS5,FILO_CONTORNO)
    puerta_doble(30,148); rotulo(8,88,44,17); texto('CLUB',0,93,en=(8,44))
    camara(4,18); rect(212,16,52,34,NEGRO,FILO_CONTORNO); COPA(217,20,LISO); rect(238,34,2,12,BLANCO)
    rect(0,148,280,12,MADERA,CONTORNO)
    puerta(30,'CLUB'); puestos(enemigos=[(72,148),(200,148),(144,120)],cajas=[(240,148),(176,120),(88,148)])
