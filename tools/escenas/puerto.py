# PUERTO: PUE1-PUE3, NAVE y BARCO
from escenas import *
from esc_comun import *
from esc_piezas_b import *

@pieza
def grua():
    "grua portico: 0,0 = arranque del brazo; el gancho cuelga en x=50"
    rect(-30,0,150,3,BLANCO,CONTORNO); rect(-30,8,150,2,BLANCO,CONTORNO); rect(-30,3,150,5,MALLA)
    rect(96,10,24,16,NEGRO,FILO_CONTORNO); rect(100,14,9,7,BLANCO); linea(60,-18,-28,0,CON_SOMBRA); linea(60,-18,118,0,CON_SOMBRA); rect(59,-18,4,18,BLANCO,CONTORNO)
    rect(40,10,1,30,BLANCO,CONTORNO); rect(60,10,1,30,BLANCO,CONTORNO); rect(34,40,32,3,BLANCO,CONTORNO)
@pieza
def cierres():
    "barras de la puerta de un contenedor"
    rect(0,0,1,22,BLANCO); rect(6,0,1,22); rect(-2,14,4,2); rect(5,14,4,2)
@escena('PUE1',nombre='EL PUERTO')
def pue1():
    "contenedores y grua: se trepa de 120 a 64"
    fondo(102,sol=60,lun=24); ciudad(0,102,144,34); mar(102,30)
    acera(0,132); grua(150,22)
    tinta(CHAPA); contenedor(202,64,64,plataforma=True); contenedor(202,120,64)
    contenedor(140,92,62,plataforma=True); tinta(CHAPA_O); contenedor(202,92,64); contenedor(84,120,56,plataforma=True); contenedor(140,120,62)
    caja(148,99,46,14); texto('MALIBU',0,103,en=(148,46))
    cierres(256,67); cierres(256,123); cierres(130,123); cierres(192,123)
    cajon(42,120,30,plataforma=True); coche('taxi',212)
    puestos(enemigos=[(152,148),(240,64),(168,92)],cajas=[(56,120),(112,120),(216,64)])

@pieza
def magnetofono():
    "grabadora de cinta de 58x44, con las dos bobinas: esquina de arriba a la izquierda"
    rect(0,0,58,44,NEGRO,FILO_CONTORNO); rect(2,2,54,25,GRIS2,FILO)
    disco(16,14,10,10,BLANCO,CONTORNO); disco(42,14,10,10,BLANCO,CONTORNO); disco(16,14,4,4,NEGRO); disco(42,14,4,4)
    texto('REC',5,32); rect(30,31,22,8,CHAPA,FILO)
@pieza
def nave_mesa(): rect(0,-32,40,24,NEGRO,FILO_CONTORNO); rect(4,-28,32,16,GRIS2,FILO); rect(-4,-6,48,3,BLANCO,CONTORNO); rect(0,-3,2,3); rect(38,-3,2,3)
@escena('NAVE',nombre='NAVE 04')
def nave():
    "la nave MALIBU 04 por dentro: cerchas, claraboya, dos altillos a 92 y cajones a 120 para subir; carretilla elevadora"
    rect(0,0,280,148,GRIS1); rect(0,0,280,24,NEGRO); rect(0,2,280,3,BLANCO); rect(0,22,280,3)
    with repite(7,1,40): linea(0,22,20,4,DOBLE)
    with repite(7,1,40): linea(20,4,40,22,DOBLE)
    poligono([(140,80),(214,147),(94,147),(108,40),(168,40)],GRIS2)
    rect(106,32,64,52,GRIS5,FILO_CONTORNO); rect(126,33,2,50,NEGRO); rect(148,33,2,50); rect(107,49,62,2); rect(107,66,62,2)
    columna(8,25,12,123); columna(260,25,12,123)
    lampara(60,38); lampara(222,28)
    losa(0,92,104,plataforma=True); losa(168,92,112,plataforma=True)
    nave_mesa(40,91); magnetofono(184,47)
    rect(24,110,48,38,NEGRO,FILO_CONTORNO); persiana(22,106,52,12)
    polilinea([(212,132),(216,108),(236,108),(242,132)],DOBLE_CON_SOMBRA); rect(206,102,4,44,BLANCO,CONTORNO); rect(180,143,28,3,BLANCO,CONTORNO)
    rect(210,128,40,15,GRIS5,FILO_CONTORNO); rect(226,120,6,8,BLANCO,CONTORNO)
    with repite(2,1,26): disco(218,142,6,6,NEGRO,FILO_CONTORNO)
    cajon(104,120,30,plataforma=True); cajon(140,120,28,plataforma=True)
    suelo_liso(0,148,280)
    puerta(48,'PUE3'); puestos(enemigos=[(232,148),(88,92),(240,92)],cajas=[(16,92),(152,120),(216,92)])

@escena('PUE2',nombre='EL MUELLE',agua=True)
def pue2():
    "muelle con la proa de un carguero que se sale de la pantalla; pasarela a 120 y 92 hasta el porton del casco"
    fondo(100,sol=40,lun=36,ve=[(0,124,0,100),(124,280,0,20)],soly=70)
    ciudad(0,100,96,30); mar(100,20,40); rect(0,120,280,28,AGUA)
    poligono([(180,10),(282,16),(282,141),(120,141),(100,84),(80,4)],NEGRO)
    polilinea([(282,16),(80,4),(100,84),(120,141)],DOBLE); rect(116,122,164,17,GRIS4); rect(120,140,160,2,BLANCO)
    texto('LEONIDA',116,26,LISO,3,3); texto('8642',114,84,vertical=True)
    with repite(3,1,26): disco(172,72,5,5,LUZ,FILO)
    rect(138,60,4,32,BLANCO); rect(132,66,16,4); polilinea([(130,82),(126,76),(130,86),(140,91),(150,86),(154,76),(150,82)],DOBLE)
    linea(98,62,40,134,DOBLE_CON_SOMBRA); linea(100,70,16,134,CON_SOMBRA)
    rect(236,58,26,34,GRIS2,FILO_CONTORNO)
    tramo(140,148); tramo(192,120); rejilla(174,120,36,plataforma=True); rejilla(226,92,48,plataforma=True)
    rect(0,148,280,12,GRIS3,CONTORNO); rect(0,148,280,3,BLANCO); foso_agua(72,148,36,hueco=True)
    with repite(2,1,38): rect(69,148,4,12,BLANCO,CONTORNO)
    noray(16,148); noray(40,148); noray(122,148)
    puerta(248,'BARCO',92); puestos(enemigos=[(48,148),(216,148),(192,120)],cajas=[(24,148),(232,92),(264,148)])

@escena('PUE3',nombre='LA ADUANA')
def pue3():
    "aduana y nave 04, con su tejado en dientes de sierra; al porton se sube por el muelle de carga (120)"
    fondo(52,sol=162,lun=162,soly=36)
    with repite(3,1,94): poligono([(0,52),(0,12),(94,52)],GRIS2)
    polilinea([(0,12),(94,51),(94,12),(188,51),(188,12),(282,51)],DOBLE)
    rect(0,52,280,80,CHAPA_O,CONTORNO)
    with repite(3,1,94): rect(10,30,18,14,LUZ,FILO_CONTORNO)
    with si(NOCHE,TARDE):
        with repite(2,1,104): poligono([(74,66),(82,66),(102,120),(54,120)],CHAPA)
    with repite(2,1,104): rect(70,60,16,6,BLANCO,CONTORNO)
    rect(104,58,52,36,NEGRO,FILO_CONTORNO); texto('04',108,62,LISO,4,4)
    rect(204,78,58,42,NEGRO,FILO_CONTORNO); persiana(206,76,54,14)
    acera(0,132)
    rect(184,126,96,22,NEGRO,FILO_CONTORNO); losa(180,120,100,8,plataforma=True)
    with repite(2,1,48): RUEDA(202,130,LISO)
    rect(4,88,48,60,GRIS1,FILO_CONTORNO); rect(12,106,32,24,NEGRO); PORTERO(18,110); rect(8,130,40,18,GRIS1); rect(8,130,40,2,BLANCO)
    rotulo(0,86,56,17); texto('ADUANA',0,91,en=(0,56))
    rect(58,112,14,36,NEGRO,FILO_CONTORNO)
    rect(64,56,4,58,BALDOSA,CONTORNO)
    coche('furgoneta',126)
    puerta(232,'NAVE',120); puestos(enemigos=[(200,148),(264,120),(88,148)],cajas=[(192,120),(16,148),(264,148)])

@escena('BARCO',nombre='EL CARGUERO')
def barco():
    "cubierta del carguero: escotilla a 120, contenedor y toldilla a 92 y puente a 64, con la chimenea humeando"
    fondo(104,sol=24,lun=24,soly=86); mar(104,26,24)
    tinta(GRIS3); disco(188,12,22,9); disco(156,10,20,7); disco(124,14,18,5)
    poligono([(236,2),(268,2),(276,66),(204,66),(212,2)],NEGRO,FILO); rect(210,2,60,4,BLANCO,CONTORNO); COPA(220,11,LISO); rect(240,24,2,18); rect(206,42,66,4)
    rect(0,130,280,18,MOTAS); rect(0,130,280,2,BLANCO,CONTORNO)
    rect(180,98,100,50,GRIS4,CONTORNO); rect(196,70,84,22,GRIS4,CONTORNO); rect(200,73,80,11,POSTES,FILO)
    rejilla(188,64,92,plataforma=True); rejilla(168,92,112,plataforma=True)
    puerta_calle(206,148)
    with repite(3,1,20): disco(232,114,6,6,LUZ,FILO_CONTORNO)
    rect(56,8,4,112,BLANCO,CONTORNO); rect(44,30,28,3,BLANCO,CONTORNO); polilinea([(2,130),(58,10),(114,54),(90,92)],CON_SOMBRA); linea(114,54,138,92,CON_SOMBRA); linea(58,112,114,54,DOBLE_CON_SOMBRA)
    rect(36,126,100,22,POSTES,FILO_CONTORNO)
    losa(32,120,108,8,plataforma=True); tinta(CHAPA); contenedor(88,92,52,plataforma=True)
    rect(0,151,280,9,BOMBILLAS); rect(0,148,280,3,BLANCO)
    rect(154,118,8,30,BLANCO,CONTORNO); disco(156,112,9,9,BLANCO,CONTORNO); disco(152,112,3,6,NEGRO)
    puerta(206,'PUE2'); puestos(enemigos=[(248,64),(248,148),(112,92)],cajas=[(16,148),(48,120),(264,64)])
