# AEROPUERTO y PANTANO: AER1, AER2, PAN1, PAN2
from escenas import *
from esc_comun import *
try: from esc_piezas_c import *         # si aun no esta cargado, el mismo piezas_c.py nos presta sus nombres
except ImportError: pass

@escena('AER1',nombre='EL AEROPUERTO')
def aer1():
    "terminal: un reactor de lado a lado, la torre de control, la marquesina de salidas y el carro de las maletas"
    fondo(100,sol=112,lun=130,soly=66); rect(0,100,280,32,NEGRO); rect(0,107,280,2,POSTES)
    # torre de control
    rect(20,34,20,58,GRIS4,CONTORNO); poligono([(8,18),(52,18),(44,34),(16,34)],NEGRO,FILO); rect(4,14,52,4,BLANCO,CONTORNO)
    with repite(3,1,10): rect(19,19,2,14)
    # reactor
    poligono([(222,76),(250,14),(276,14),(268,76)],NEGRO,FILO); disco(256,36,8,8,BLANCO)
    poligono([(168,74),(238,74),(276,77),(276,81),(214,101),(78,101),(58,92),(62,83),(72,77),(86,74)],BLANCO,CONTORNO)
    rect(134,102,24,11,BLANCO,CONTORNO); rect(86,102,4,24,BLANCO,CONTORNO)
    poligono([(62,84),(72,78),(82,78),(80,84)],NEGRO); rect(64,94,152,2); disco(134,107,4,6,NEGRO,FILO)
    rect(100,87,108,4,TOLDO); texto('VICE AIR',116,77,TINTA,ancha=True); rect(86,82,8,14,NEGRO,FILO)
    poligono([(150,95),(184,95),(226,112),(212,113)],GRIS5,CONTORNO); rect(240,79,40,5,GRIS5,CONTORNO); acera(0,132)
    # marquesina y maletas
    rect(0,100,46,32,NEGRO,FILO_CONTORNO); texto('SALIDAS',2,105); rect(4,116,38,16,GRIS2,FILO); losa(0,92,56,plataforma=True)
    tinta(GRIS4); contenedor(80,120,42,21,plataforma=True)
    with repite(2,1,20): rect(88,120,6,21,BLANCO,CONTORNO)
    with repite(2,1,26): disco(88,144,4,4,BLANCO,CONTORNO)
    coche('taxi',212); puestos(enemigos=[(144,148),(32,92)],cajas=[(32,92),(104,120),(144,148)])

@escena('AER2',nombre='EL HANGAR')
def aer2():
    "dentro del hangar: el bimotor de frente, con las helices y el ala por la que se anda; la pista, detras"
    fondo(112,sol=140,lun=None,soly=62,ve=[(40,240,18,112)]); rect(40,112,200,36,NEGRO)
    # la nave, en fuga
    rect(0,0,280,18,GRIS1); rect(0,18,40,130); rect(240,18,40,130); poligono([(40,18),(88,18),(40,58)]); poligono([(240,18),(192,18),(240,58)])
    polilinea([(40,147),(40,58),(88,18),(192,18),(240,58),(240,147)])
    linea(88,18,64,0,DOBLE); linea(192,18,216,0,DOBLE); linea(40,58,0,32,DOBLE); linea(240,58,279,32,DOBLE)
    # el bimotor
    poligono([(136,28),(144,28),(148,62),(132,62)],NEGRO,FILO); rect(104,48,72,5,BLANCO,CONTORNO)
    contenedor(44,92,192,8,plataforma=True)
    with repite(3,1,52): rect(84,106,8,22,BLANCO,CONTORNO)
    with repite(3,1,52): disco(88,136,8,12,CHAPA_O,FILO)
    disco(140,86,23,25,GRIS5,FILO); poligono([(124,72),(156,72),(161,84),(119,84)],NEGRO,FILO); rect(139,73,3,11,BLANCO); disco(140,98,7,7,BLANCO,CONTORNO)
    with repite(2,1,104): disco(88,98,13,13,BLANCO,CONTORNO)
    with repite(2,1,104): linea(74,76,102,120,DOBLE_CON_SOMBRA)
    with repite(2,1,104): disco(88,98,5,5,NEGRO,FILO)
    suelo_liso(0,148,280)
    with repite(2,1,20): rect(0,126,18,22,CHAPA_O,FILO_CONTORNO)
    with repite(2,1,20): rect(242,126,18,22,CHAPA_O,FILO_CONTORNO)
    with repite(2,2,242,8): rect(0,133,38,2,BLANCO)
    rejilla(0,120,40,plataforma=True); rejilla(240,120,40,plataforma=True)
    puestos(enemigos=[(208,148),(216,92),(64,92)],cajas=[(56,148),(264,120),(56,92)])

@escena('PAN1',nombre='EL PANTANO',agua=True)
def pan1():
    "pantano: troncos colosales en primer plano, musgo, un caiman y pasarela rota sobre el agua"
    cielo(92)
    with si(NOCHE): disco(160,46,24,24,GRIS6)
    with si(TARDE): sol_bajo(160,60)
    with si(DIA): nube(160,26)
    rect(38,84,208,8,CESPED); arbol_seco(214,90,espejo=True)
    mar(92,24,160); rect(0,116,280,32,OLEAJE); rect(0,158,280,2,NEGRO)
    # aerodeslizador
    rect(112,90,6,30,GRIS4,FILO_CONTORNO); disco(138,102,18,18,MALLA,FILO); linea(131,87,145,115,DOBLE_CON_SOMBRA); disco(138,101,4,4,BLANCO,CONTORNO)
    rect(162,110,12,8,NEGRO,FILO_CONTORNO); rect(158,92,4,26,BLANCO,CONTORNO); rect(158,107,20,4)
    poligono([(112,118),(196,118),(214,112),(206,129),(118,129)],BLANCO,CONTORNO); rect(116,122,90,2,NEGRO)
    CAIMAN(134,132)
    # boveda: ramas con musgo y dos troncos con sus raices
    tinta(CORTEZA); poligono([(34,54),(34,40),(62,16),(112,4),(66,24)]); poligono([(250,54),(250,40),(222,16),(172,4),(218,24)]); musgo(62,18); musgo(192,18)
    poligono([(14,0),(36,0),(38,80),(50,120),(70,148),(0,148),(0,136),(10,100)]); polilinea([(36,0),(38,80),(50,120),(70,147)],DOBLE)
    poligono([(268,0),(248,0),(246,80),(236,122),(222,148),(280,148),(280,128),(272,96)]); polilinea([(248,0),(246,80),(236,122),(222,147)],DOBLE)
    pasarela(0,148,280,12); foso_olas(88,148,36,hueco=True); foso_olas(192,148,32,hueco=True)
    with repite(2,1,104): rect(80,151,4,9,BLANCO,CONTORNO)
    with repite(2,1,100): rect(126,151,4,9)
    puestos(enemigos=[(168,148),(256,148)],cajas=[(24,148),(144,148),(248,148)])

@escena('PAN2',nombre='LA CABAÑA')
def pan2():
    "cabana de cazadores sobre pilotes, en la orilla, con bidones debajo"
    fondo(96,sol=76,lun=76,soly=68); arbol_seco(24,98); arbol_seco(108,98,espejo=True); mar(96,34,76); rect(0,130,124,18,CESPED)
    rect(124,126,156,22,NEGRO)
    with repite(5,1,34): rect(130,124,6,24,GRIS6,CONTORNO)
    with repite(3,1,18): rect(174,130,14,18,CHAPA,FILO_CONTORNO)      # bidones bajo el porche
    with repite(3,2,18,9): rect(174,133,14,2,BLANCO)
    rect(236,22,8,26,GRIS4,CONTORNO); poligono([(206,26),(276,64),(136,64)],CHAPA_O); polilinea([(134,63),(206,25),(278,63)],DOBLE_CON_SOMBRA); disco(206,48,6,6,LUZ,FILO)
    rect(146,66,122,54,CHAPA_O,FILO_CONTORNO); rect(190,82,24,38,NEGRO,FILO_CONTORNO); ventana(156,84); ventana(236,84)
    losa(134,64,146,7,plataforma=True); losa(122,120,158,6,plataforma=True); tinta(GRIS5); contenedor(122,92,24,28,plataforma=True); rect(140,100,2,9,NEGRO)
    rect(0,146,280,14,NEGRO); rect(0,148,280,2,BLANCO); rect(0,150,280,10,CESPED)
    coche('furgoneta',60); puestos(enemigos=[(224,120),(152,148)],cajas=[(256,120),(128,148),(184,64)])
