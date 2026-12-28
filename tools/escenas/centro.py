# CENTRO: CEN1-CEN6 y RADIO
from escenas import *
from esc_comun import *
from esc_piezas_a import *

@escena('CEN1',nombre='EL CENTRO')
def cen1():
    "calle de VICE RADIO"
    cielo(34); cielo(132,166,80,34); astros(206,16); ciudad(168,132,76,46); palmera(208,134)
    fachada(0,64,34,LADRILLO_N,ventana,2,2); persiana(6,98,50,34)
    fachada(244,36,34,LADRILLO_N,ventana,1,2)
    tinta(GRIS1); muro(66,14,100,118); rect(88,6,56,7,BLANCO,CONTORNO)
    with repite(3,2,30,26): ventana(78,22)
    rotulo(70,74,92); texto('VICE RADIO',0,80,ancha=True,en=(70,92))
    escaparate(72,97,28,28); escaparate(132,97,28,28); brillo(76,102); brillo(136,102); puerta_calle(116,132)
    acera(0,132); farola(174,146); coche('deportivo',222); puerta(116,'RADIO')
    puestos(enemigos=[(128,148),(48,148)],cajas=[(24,148),(152,148)])

@pieza
def tendedero():
    "cuerda con ropa entre dos casas"
    linea(0,0,46,3,CON_SOMBRA); rect(6,2,12,3,BLANCO,CONTORNO); rect(8,5,8,9); rect(22,3,8,14,GRIS5,CONTORNO); rect(34,3,3,12,BLANCO,CONTORNO); rect(38,3,3,12,BLANCO,CONTORNO)
@escena('CEN4',nombre='CALLEJÓN')
def cen4():
    "callejon con escalera de incendios: 120, 92 y 64; por arriba se sale a las azoteas"
    cielo(132,168,48); astros(192,16); ciudad(168,132,48,60)
    rect(0,0,168,132,LADRILLO_O,CONTORNO); rect(216,0,64,132,LADRILLO_N,CONTORNO)
    tendedero(168,40)
    with repite(3,1,46): ventana(18,14)
    with repite(2,1,114): ventana(12,68)
    rect(0,132,280,28,MOTAS); rect(0,132,280,1,BLANCO); disco(120,155,30,3,GRIS4)
    escala(154,0,12,64); escala(154,120,12,28)
    baranda(100,103,68); baranda(36,75,76); baranda(100,47,68); tramo(152,120,espejo=True); tramo(58,92)
    rejilla(100,120,68,plataforma=True); rejilla(36,92,76,plataforma=True); rejilla(100,64,68,plataforma=True)
    puerta_calle(240,132); aparato(228,20); texto('VICE',8,108,NEON,2,2)
    cubo(196,146); bolsa(264,148); bolsa(72,147)
    puestos(enemigos=[(56,92),(240,148),(120,64)],cajas=[(48,92),(152,64),(24,148)])

@escena('CEN2',nombre='EL BANCO')
def cen2():
    "banco con fronton, seis columnas y escalinata: a y=120 se sube al portico"
    cielo(132); astros(30,-4); ciudad(248,132,32,90)
    acera(0,132)
    rect(28,57,224,64,NEGRO,FILO)
    with repite(5,1,40): rect(52,66,16,14,LUZ,FILO)
    rect(126,64,28,56,GRIS2,FILO); rect(140,64,2,56,NEGRO)
    with repite(6,1,40): columna_griega(32,57,16,63)
    poligono([(140,4),(260,38),(20,38)],GRIS6,CONTORNO); disco(140,25,13,11,NEGRO); texto('$',136,18,LISO,2,2)
    rect(24,37,232,20,NEGRO,FILO_CONTORNO); texto('BANCO',0,40,ancho=4,alto=2,en=(24,232),ancha=True)
    losa(20,120,240,plataforma=True)
    poligono([(140,123),(224,123),(244,148),(36,148),(56,123)],PELDANOS)
    rect(2,110,22,36,BLANCO,CONTORNO); rect(6,114,14,9,NEGRO); texto('$',8,127,TINTA,2,2)
    coche('furgoneta',222); texto('VALORES',0,121,TINTA,en=(178,50))
    puestos(enemigos=[(96,120),(168,120),(48,148)],cajas=[(24,120),(56,120),(128,148)])

@escena('CEN3',nombre='COMISARÍA',ronda=True)
def cen3():
    "comisaria: torre con la placa, helicoptero en la azotea (64), marquesina (92) y patrulla"
    cielo(64); astros(30,0)
    rect(52,30,88,2,BLANCO,CONTORNO); rect(94,30,2,8); linea(108,46,146,40,DOBLE_CON_SOMBRA); rect(142,29,6,18,BLANCO,CONTORNO)
    disco(92,48,20,10,BLANCO,CONTORNO); poligono([(74,48),(84,39),(90,49)],NEGRO); rect(70,59,44,3,BLANCO,CONTORNO)
    rect(0,64,176,68,GRIS2)
    with repite(3,1,60): reja(14,78,28,16)
    tinta(GRIS6); muro(176,8,104,124); disco(228,40,24,22,NEGRO,FILO)
    poligono([(210,35),(246,35),(228,48)],BLANCO); poligono([(228,22),(239,56),(220,42)]); poligono([(228,22),(217,56),(236,42)])
    rect(178,68,100,19,NEGRO,FILO); texto('POLICIA',0,71,ancho=2,alto=2,en=(178,100))
    puerta_doble(228,132)
    acera(0,132)
    losa(0,64,176,6,plataforma=True); losa(168,92,112,7,plataforma=True); losa(132,120,44,28,plataforma=True)
    farola_globo(196,146); farola_globo(260,146)
    coche('patrulla',70)
    puestos(enemigos=[(228,148),(40,64),(212,92)],cajas=[(144,64),(152,120),(264,92)])

@pieza
def antena_alta():
    "antena de tejado de cuatro varas cada vez mas cortas, 30x43: pie en (0,0)"
    rect(0,-34,2,34,BLANCO,CONTORNO); rect(-14,-34,30,2,BLANCO,CONTORNO); rect(-4,-3,10,3,BLANCO,CONTORNO)
    rect(-12,-43,2,20,BLANCO,CONTORNO); rect(-4,-41,2,16,BLANCO,CONTORNO); rect(5,-39,2,12,BLANCO,CONTORNO); rect(12,-37,2,8,BLANCO,CONTORNO)
@escena('CEN5',nombre='AZOTEAS',izq='CEN4')
def cen5():
    "azoteas: deposito de agua en primer plano, tres antenas (las de la mision), dos huecos entre casas y la ciudad entera detras"
    cielo(148); astros(118,10)
    ciudad(0,160,280,72)
    azotea(0,148,280); entre_azoteas(82,148,34,hueco=True); entre_azoteas(176,148,34,hueco=True)
    rect(6,104,40,44,LADRILLO_O,FILO_CONTORNO); puerta_calle(26,148); rect(2,102,48,4,BLANCO,CONTORNO)
    tinta(CHAPA_O); contenedor(124,120,48,plataforma=True)
    linea(214,92,208,147,DOBLE_CON_SOMBRA); linea(268,92,274,147,DOBLE_CON_SOMBRA); linea(214,94,272,146,CON_SOMBRA); linea(268,94,210,146,CON_SOMBRA)
    rect(222,36,50,56,TABLAS,FILO_CONTORNO); rect(220,48,54,2,NEGRO); rect(220,76,54,2)
    poligono([(247,12),(279,36),(215,36)],GRIS4,FILO_CONTORNO)
    rejilla(204,92,76,plataforma=True)
    antena_alta(64,147); antena_alta(150,119); antena_alta(209,91)
    puestos(enemigos=[(64,148),(144,120),(256,148)],cajas=[(64,148),(152,120),(208,92)])

@escena('CEN6',nombre='LA OBRA')
def cen6():
    "obra: vigas a 120, 92 y 64 con el costado en fuga, grua y hormigonera"
    cielo(132); astros(196,16)
    tinta(MOTAS); muro_liso(0,132,280,28)
    rect(252,18,12,130,MALLA,FILO_CONTORNO); poligono([(150,8),(264,14),(264,20),(28,16),(28,2)],MALLA,FILO_CONTORNO)
    rect(266,14,14,16,GRIS5,FILO_CONTORNO); linea(126,14,126,30,CON_SOMBRA); polilinea([(100,40),(126,30),(152,36)]); poligono([(90,40),(162,34),(162,42),(90,48)],BLANCO,CONTORNO)
    linea(160,54,220,78,DOBLE_CON_SOMBRA); linea(160,66,220,85,DOBLE_CON_SOMBRA); linea(160,94,220,101,DOBLE_CON_SOMBRA); linea(160,122,220,117,DOBLE_CON_SOMBRA)
    rect(184,62,6,82,BLANCO,CONTORNO); rect(204,70,4,68); rect(218,76,3,58)
    with repite(3,1,64): columna(24,52,10,96)
    viga(20,120,146,plataforma=True); viga(84,92,82,plataforma=True); viga(20,64,82,plataforma=True)
    linea(228,122,242,147,DOBLE_CON_SOMBRA); linea(214,122,230,140,DOBLE_CON_SOMBRA); disco(214,137,11,10,NEGRO); RUEDA(204,129)
    disco(226,118,18,16,BLANCO,CONTORNO); poligono([(206,92),(230,92),(242,110),(210,116)],BLANCO,CONTORNO); disco(218,92,12,5,NEGRO,FILO); linea(210,116,244,112,NEGRA2)
    puestos(enemigos=[(56,120),(112,92),(40,64)],cajas=[(152,92),(240,148),(88,64)])

DISCOS=trama('DISCOS',['#.##.#.#','#.##.#.#','#.##.###','#.##.#.#','#.#..#.#','#.##.#.#','#.##.#.#','#.##.#.#'])
@escena('RADIO',nombre='VICE RADIO',contacto=208)
def radio():
    "estudio: ventanal a la ciudad, microfono, mesa de mezclas, platos y pared de discos"
    rect(0,0,280,148,GRIS1)
    rect(76,8,122,68,BLANCO,CONTORNO); cielo(74,78,118,10); ciudad(80,74,116,50); rect(152,10,2,64,NEGRO)
    rotulo(4,12,66); texto('EN EL AIRE',0,18,en=(4,66))
    rect(204,8,72,96,NEGRO,FILO_CONTORNO)
    with repite(1,4,0,24): rect(206,10,68,20,DISCOS)
    puerta_calle(24,148)
    poligono([(142,98),(198,98),(216,116),(68,116),(86,98)],GRIS2,FILO_CONTORNO)
    with repite(6,2,12,8): rect(134,101,2,5,BLANCO)
    rect(56,116,168,32,NEGRO,FILO_CONTORNO); rect(50,114,180,4,BLANCO,CONTORNO); texto('99.1 FM',0,124,NEON,2,2,en=(56,168))
    plato(212,108)
    rect(106,80,4,32,BLANCO,CONTORNO); disco(108,112,16,4,BLANCO,CONTORNO); disco(108,60,20,25,BLANCO,CONTORNO)
    with repite(1,6,0,7): rect(90,42,38,2,NEGRO)
    rect(102,36,12,50,BLANCO,CONTORNO); rect(86,58,44,6,BLANCO,CONTORNO)
    altavoz(246,147); suelo_liso(0,148,280)
    puerta(24,'CEN1'); puestos(cajas=[(48,148)])
