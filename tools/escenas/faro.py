# FARO: FAR1-FAR4, YATE y SALON
from escenas import *
from esc_comun import *
try: from esc_piezas_c import *         # si aun no esta cargado, el mismo piezas_c.py nos presta sus nombres
except ImportError: pass

@escena('FAR1',nombre='EL FARO')
def far1():
    "el faro enorme, a rayas en espiral, en mitad de su malecon, con mar a los dos lados; de noche barre el cielo entero"
    fondo(92,sol=226,lun=None,soly=70)
    with si(NOCHE): poligono([(112,20),(0,2),(0,48)],GRIS2); poligono([(200,8),(122,20),(200,34),(279,48),(279,0)])
    with si(NOCHE,TARDE): mar(92,40,226)
    with si(DIA): rect(0,92,280,40,OLEAJE); rect(0,92,280,2,BLANCO,CONTORNO); velero(202,104)
    # torre
    poligono([(96,32),(136,32),(150,92),(82,92)],BLANCO,CONTORNO)
    poligono([(95,36),(137,44),(140,56),(92,48)],NEGRO); poligono([(90,58),(141,68),(144,78),(87,70)],NEGRO); rect(108,74,16,18,NEGRO,FILO_CONTORNO)
    rect(86,27,60,5,BLANCO,CONTORNO); rect(98,10,36,17,NEGRO,FILO_CONTORNO); rect(110,12,12,14,BLANCO); poligono([(116,0),(138,11),(94,11)],BLANCO,CONTORNO)
    acera(0,132)
    # malecon con su escalon y el almacen de las barcas
    tinta(LADRILLO_N); rect(64,92,104,56); rect(26,120,38,28); losa(64,92,104,plataforma=True); losa(24,120,40,plataforma=True)
    disco(116,128,16,14,CHAPA_O,FILO); rect(100,128,33,20,CHAPA_O,FILO); rect(102,126,29,4)
    palmera_alta(12,146); coche('deportivo',222); puestos(enemigos=[(144,148),(80,92)],cajas=[(88,148),(40,120),(152,92)])

@escena('FAR2',nombre='LA MARINA',agua=True)
def far2():
    "marina: bosque de mastiles contra el cielo y un yate enorme; el pantalan tiene dos huecos"
    fondo(100,sol=60,lun=132,soly=76); rect(0,97,140,3,NEGRO); mar(100,28,60)
    balandro(16,122); balandro(100,122); balandro(58,130); rect(0,128,280,32,OLEAJE)
    # el yate
    poligono([(200,34),(279,34),(279,54),(186,54)],BLANCO,CONTORNO); poligono([(196,40),(279,40),(279,48),(190,48)],NEGRO)
    poligono([(170,58),(279,58),(279,84),(146,84)],BLANCO,CONTORNO); poligono([(172,64),(279,64),(279,76),(158,76)],NEGRO)
    poligono([(200,88),(112,84),(144,140),(279,140),(279,88)],NEGRO,FILO); rect(130,94,150,3,BLANCO)
    texto('REGINA',150,102,ancha=True)
    with repite(3,1,24): rect(146,116,18,7,LUZ,FILO)
    rect(240,20,4,14,BLANCO,CONTORNO); rect(230,20,24,3,BLANCO,CONTORNO)
    pasarela(0,148,280,12); foso_olas(72,148,36,hueco=True); foso_olas(164,148,36,hueco=True)
    puerta_calle(238,148); puerta(238,'YATE')
    puestos(enemigos=[(136,148),(216,148)],cajas=[(24,148),(136,148),(264,148)])

@escena('FAR3',nombre='BAJO EL PUENTE')
def far3():
    "bajo el puente colgante: la torre de aqui se sale por arriba; el tablero, sus tirantes y la otra torre se alejan hacia la ciudad"
    fondo(108,sol=236,lun=236,soly=84); ciudad(208,108,72,26)
    with si(NOCHE,TARDE): mar(108,24,236)
    with si(DIA): rect(0,108,280,24,OLEAJE); rect(0,108,280,2,BLANCO,CONTORNO)
    # la otra torre, el cable y los tirantes
    for x in (188,204): rect(x,32,4,78,BLANCO,CONTORNO)
    rect(186,30,24,4,BLANCO,CONTORNO); rect(192,52,12,3,BLANCO,CONTORNO)
    for x,y,h in ((92,22,28),(104,32,22),(116,40,18),(128,46,15),(140,50,15),(152,51,16),(164,49,22),(176,44,30),(218,60,26),(230,74,14)): rect(x,y,2,h,BLANCO,CONTORNO)
    polilinea([(72,0),(92,22),(112,38),(132,48),(150,51),(166,49),(182,42),(198,32),(214,56),(230,74),(248,90)],CON_SOMBRA)
    # el tablero, por debajo
    poligono([(124,58),(248,92),(248,96),(0,62),(0,24)],NEGRO); poligono([(124,58),(248,92),(248,94),(0,40),(0,24)],MALLA); linea(0,24,248,92,DOBLE)
    # la torre de aqui
    with repite(2,1,42): rect(22,0,16,120,GRIS5,FILO_CONTORNO)     # en estas x el contorno no pisa la columna de al lado: 16000 ciclos menos
    rect(38,8,26,10,GRIS5,FILO_CONTORNO)
    acera(0,132); losa(0,120,88,28,plataforma=True); rejilla(48,92,64,plataforma=True)
    coche('taxi',156); puestos(enemigos=[(240,148),(24,120)],cajas=[(256,148),(96,92),(72,120)])

@escena('FAR4',nombre='LA MANSIÓN')
def far4():
    "villa blanca y simetrica de tejado de teja: portico de columnas con balcon, setos recortados y flamencos"
    fondo(56,sol=232,lun=30,soly=34)
    # alas, setos altos a los lados y cuerpo central
    rect(0,56,280,76,SETO); rect(20,46,240,48,BLANCO,CONTORNO); poligono([(140,46),(266,46),(252,28),(28,28),(14,46)],TEJA)
    with repite(6,1,40): rect(34,62,12,28,NEGRO)
    with repite(6,1,40): rect(36,59,8,3)
    with repite(6,1,40): rect(40,60,2,30,BLANCO)
    rect(90,24,100,108,NEGRO,FILO_CONTORNO); poligono([(80,24),(200,24),(178,6),(102,6)],TEJA)
    puerta_doble(140,132)
    with repite(4,1,28): rect(94,26,8,106,BLANCO,CONTORNO)
    baranda(104,75,72); losa(104,92,72,plataforma=True); acera(0,132)
    with repite(2,1,112): poligono([(84,82),(94,118),(74,118)],CESPED,FILO)
    flamenco(228,131); flamenco(260,131)
    tinta(GRIS4); contenedor(72,120,24,28,plataforma=True); contenedor(184,120,24,28,plataforma=True)
    coche('deportivo',58); puerta(140,'SALON'); puestos(enemigos=[(152,92),(240,148),(200,120)],cajas=[(264,148),(120,92),(200,120)])

@escena('YATE',nombre='EL YATE')
def yate():
    "cubierta: puente de mando a dos alturas y helicoptero en su helipuerto, con el mar detras"
    fondo(98,sol=132,lun=132,soly=72)
    with si(NOCHE,TARDE): mar(98,38,132)
    with si(DIA): rect(0,98,280,38,OLEAJE); rect(0,98,280,2,BLANCO,CONTORNO)
    rect(92,116,188,2,BLANCO,CONTORNO); rect(92,126,188,1)
    with repite(5,1,44): rect(104,118,2,20,BLANCO,CONTORNO)
    # puente
    rect(26,12,4,54,BLANCO,CONTORNO); rect(12,30,32,3,BLANCO,CONTORNO); disco(28,18,13,4,BLANCO,CONTORNO)
    poligono([(0,66),(54,66),(70,92),(0,92)],BLANCO,CONTORNO); poligono([(0,71),(50,71),(58,84),(0,84)],NEGRO)
    rect(0,98,92,50,GRIS5,CONTORNO)
    with repite(2,1,24): disco(14,116,7,7,LUZ,FILO_CONTORNO)
    # cubierta y helipuerto
    rect(0,136,280,24,GRIS1); rect(0,136,280,2,BLANCO,CONTORNO); disco(204,150,70,9,BLANCO,CONTORNO); disco(204,150,65,7,NEGRO)
    # helicoptero
    poligono([(214,104),(279,96),(279,102),(218,118)],NEGRO,FILO_CONTORNO); poligono([(258,106),(270,82),(279,82),(272,104)],NEGRO,FILO_CONTORNO)
    rect(196,87,8,12,NEGRO,FILO); rect(134,85,130,2,BLANCO,CONTORNO)
    disco(200,116,30,19,NEGRO,FILO_CONTORNO); poligono([(190,101),(194,120),(174,122),(176,108)],GRIS5,CONTORNO); rect(200,103,16,16,GRIS5,CONTORNO); rect(174,124,52,3,BLANCO)
    linea(186,134,182,144,DOBLE); linea(214,134,218,144,DOBLE); rect(168,144,64,3,BLANCO,CONTORNO)
    losa(0,64,60,6,plataforma=True); losa(0,92,96,6,plataforma=True); cajon(96,120,36,plataforma=True)
    puerta_calle(68,148); puerta(68,'FAR2')
    puestos(enemigos=[(72,92),(240,148),(16,64)],cajas=[(152,148),(24,92),(40,64)])

@escena('SALON',nombre='EL SALÓN',contacto=176)
def salon():
    "salon de la mansion: doble escalera, lampara de arana y ventanal con tormenta"
    rect(0,0,280,148,GRIS1)
    # ventanal con tormenta
    rect(76,4,128,88,NEGRO,FILO_CONTORNO); rect(78,50,124,2,GRIS4)
    with repite(3,1,32): rect(108,8,2,84)
    polilinea([(96,6),(86,34),(98,36),(88,74)],DOBLE); linea(98,36,108,62)
    with repite(5,1,18): linea(116,56,108,72)
    rect(0,4,280,4,BLANCO,CONTORNO); columna(58,8,14,140); columna(208,8,14,140)
    # arana
    rect(138,0,4,22,BLANCO,CONTORNO); poligono([(106,28),(174,28),(158,40),(140,48),(122,40)],CHAPA,FILO); rect(102,26,76,3,BLANCO)
    with repite(6,1,14): rect(103,17,4,9)
    poligono([(140,12),(150,26),(130,26)])
    escalinata(8,148); escalinata(272,148,espejo=True); rect(92,92,96,56,GRIS3); baranda(92,75,96)
    puerta_doble(140,148); puerta(140,'FAR4'); rect(0,148,280,12,BALDOSA); rect(0,148,280,2,BLANCO)
    with repite(2,1,224): puerta_doble(28,64)
    losa(92,92,96,plataforma=True); losa(44,120,36,6,plataforma=True); losa(200,120,36,6,plataforma=True)
    losa(0,64,54,plataforma=True); losa(226,64,54,plataforma=True); baranda(0,47,54); baranda(226,47,54)
    puestos(enemigos=[(168,92),(24,64),(256,64)],cajas=[(24,148),(256,148),(112,92)])
