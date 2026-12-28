# LA HABANA: HAB1-HAB4 y ARMAS
from escenas import *
from esc_comun import *
from esc_piezas_a import *

@escena('HAB1',nombre='CALLE 8',contacto=40)
def hab1():
    "cafeteria de la Calle 8: taza gigante en el tejado, toldo (92), mesa de domino"
    cielo(64); cielo(132,196,84,64); astros(230,-2); ciudad(200,132,32,28)
    rect(0,79,195,53,GRIS4,CONTORNO); rect(0,66,204,13,TEJA,FILO_CONTORNO)
    disco(82,40,12,9,BLANCO); disco(82,40,6,4,NEGRO)
    poligono([(26,24),(78,24),(70,54),(60,59),(44,59),(34,54)],BLANCO,CONTORNO); disco(52,24,22,3,NEGRO); disco(52,60,34,3,BLANCO,CONTORNO); rect(30,36,46,3,NEGRO)
    with repite(2,1,16): polilinea([(42,18),(46,13),(40,8),(44,2)],CON_SOMBRA)
    texto('CAFE',108,34,NEON,3,3); poligono([(168,30),(172,30),(178,23),(174,23)],BLANCO,CONTORNO)
    losa(0,64,204,5,plataforma=True)
    rect(16,101,124,31,NEGRO); rect(16,122,124,3,BLANCO); texto('CUBANO',80,107)
    toldo(12,92,132,12,plataforma=True); puerta_calle(172,132)
    acera(0,132); palmera_alta(264,146)
    taburete(64,148); rect(70,128,50,4,BLANCO,CONTORNO); rect(94,132,3,16)
    with repite(4,1,10): rect(76,118,8,9,BLANCO,CONTORNO)
    rect(76,122,40,1,NEGRO)
    cajon(144,120,28,plataforma=True)
    coche('taxi',226)
    puestos(enemigos=[(128,148),(104,92)],cajas=[(24,64),(152,120),(176,64)])

@escena('HAB2',nombre='ARMERÍA')
def hab2():
    "armeria: pistola gigante en el tejado, escaparates con reja y solar vallado"
    cielo(64); cielo(98,0,104,64); astros(40,0); ciudad(0,98,104,40)
    valla(0,98,104,34)
    with repite(3,1,38): rect(12,94,4,38,BLANCO,CONTORNO)
    tinta(LADRILLO_N); muro(104,64,176,68)
    poligono([(206,22),(230,22),(238,60),(214,60)],NEGRO,FILO_CONTORNO); disco(200,32,10,8,NEGRO,FILO_CONTORNO)
    rect(146,8,88,17,BLANCO,CONTORNO); rect(150,21,50,1,NEGRO); rect(144,13,6,5)
    with repite(1,3,0,3): rect(212,11,14,1,NEGRO)
    rect(108,68,168,24,NEGRO,FILO); texto('ARMAS',0,70,ancho=3,alto=3,en=(108,168))
    losa(100,92,180,7,plataforma=True)
    reja(116,104,52,24); reja(220,104,52,24); puerta_calle(194,132)
    acera(0,132); coche('furgoneta',56)
    cajon(132,120,28,plataforma=True)
    puerta(194,'ARMAS'); puestos(enemigos=[(232,148),(160,92)],cajas=[(256,92),(144,120)])

@escena('HAB3',nombre='TALLER')
def hab3():
    "taller de pintura: bote gigante derramado en el tejado, nave abierta y neumaticos"
    cielo(56); astros(200,-8)
    tinta(LADRILLO_N); muro(0,56,280,76)
    rect(112,66,128,66,NEGRO,FILO_CONTORNO); poligono([(132,132),(148,80),(204,80),(220,132)],GRIS1); rect(160,77,32,3,BLANCO); persiana(110,62,132,10)
    rect(28,16,48,40,GRIS4,FILO_CONTORNO); disco(52,16,24,7,BLANCO,CONTORNO); linea(42,14,18,2,DOBLE_CON_SOMBRA); rect(36,18,10,22,BLANCO); rect(50,18,8,14)
    rect(4,54,96,28,BLANCO,CONTORNO); texto('PINTURA',0,60,TINTA,2,2,en=(4,96))
    with repite(4,1,24): rect(8,82,8,12,BLANCO)
    with repite(4,1,24): rect(18,82,8,6)
    acera(0,132)
    RUEDA(21,112)
    with repite(2,1,22): RUEDA(10,130)
    puerta_calle(260,132); coche('deportivo',176); puerta(260,'TALLER')
    puestos(enemigos=[(80,148)],cajas=[(104,148),(16,148)])

@escena('HAB4',nombre='MOTEL')
def hab4():
    "motel de dos pisos: pasarela a 92, puertas numeradas y neon vertical"
    cielo(44); cielo(132,0,60,44); astros(156,-10)
    rect(60,44,220,88,GRIS2,CONTORNO); rect(52,38,228,6,BLANCO,CONTORNO)
    with repite(3,2,60,40): rect(94,56,24,36,NEGRO,FILO)
    with repite(3,2,60,40): ventana(126,60)
    for i in range(3): texto(f'2{i+1}',100+60*i,62)
    acera(0,132)
    with repite(16,1,12): rect(92,76,2,16,BLANCO,CONTORNO)
    rect(92,74,188,2,BLANCO,CONTORNO); losa(92,92,188,6,plataforma=True); rejilla(60,120,44,plataforma=True); tramo(76,120)
    caja(8,2,30,132); texto('MOTEL',15,8,NEON,3,3,vertical=True); rect(12,134,4,14,BLANCO,CONTORNO); rect(30,134,4,14)
    coche('deportivo',220)
    puestos(enemigos=[(152,92),(256,92),(120,148)],cajas=[(200,92),(72,120),(272,92)])

def varias(reja,*ordenes):             # el mismo dibujo repetido, orden a orden: gasta mas guion pero no pide una pieza residente
    for f in ordenes:
        with repite(*reja): f()
def pistolas(reja,x,y): varias(reja,lambda: rect(x,y,20,4,BLANCO),lambda: rect(x+12,y+4,6,7),lambda: rect(x+8,y+4,2,4))
@escena('ARMAS',nombre='ARMERÍA')
def armas():
    "tienda de armas: panoplia, mostrador y galeria de tiro en fuga"
    rect(0,0,280,148,GRIS1)
    rect(8,8,160,82,NEGRO,FILO_CONTORNO)
    varias((1,4,0,19),lambda: poligono([(20,20),(48,18),(50,24),(40,26),(22,31)],BLANCO),lambda: rect(48,17,26,7),lambda: rect(74,19,38,2),lambda: rect(74,22,18,2),   # cuatro fusiles
        lambda: poligono([(58,24),(66,24),(62,31),(54,30)]),lambda: rect(50,14,20,2))
    pistolas((1,5,0,15),130,16)
    rect(184,14,92,92,NEGRO,FILO_CONTORNO); rect(210,40,40,40,GRIS2,FILO)
    linea(184,14,210,40); linea(275,14,249,40); linea(184,105,210,79); linea(275,105,249,79)
    disco(230,60,15,14,BLANCO); disco(230,60,10,9,NEGRO); disco(230,60,5,4,BLANCO)
    rect(16,124,148,24,NEGRO,FILO); losa(12,120,156,6,plataforma=True)
    pistolas((5,1,28),24,132)
    suelo_liso(0,148,280); puerta_calle(252,148)
    puerta(252,'HAB2'); puerta(88,'ARMERIA'); puestos(cajas=[(196,148)])
