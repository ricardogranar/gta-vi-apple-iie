; Estado de un jugador a pie (21 bytes). El activo siempre es p1blk; el del 2o jugador vive en p2blk
; con el mismo orden y se intercambia con swapp.
p1blk:
nx: .res 2
ny: .res 1
vy: .res 1
face: .res 1      ; 0 derecha, 1 izquierda
hero: .res 1      ; 0 Lucia, 2 Jason
ngr: .res 1
nfr: .res 1
act: .res 1
btnp: .res 1
b0: .res 1
b0p: .res 1
dwn: .res 1       ; >0: en el suelo, esperando que lo levanten (cuenta atras)
hp: .res 1        ; vida (0..NVIDA)
arm: .res 1       ; arma: 0 pistola, 1 metralleta, 2 escopeta
bal: .res 1       ; balas de la metralleta o la escopeta
pis: .res 1       ; balas de la pistola (se conservan debajo del arma especial)
cad: .res 1       ; cadencia: fotogramas hasta poder disparar
inv: .res 1       ; recien herido: invulnerable y parpadeando
bfl: .res 1       ; brazo extendido (dibujo): 3-1 con arma, 11-9 punetazo
jbuf: .res 1      ; salto pedido por teclado, pendiente de tocar suelo (cada uno el suyo)
PLEN=21
p2blk: .res PLEN
nx2=p2blk+0
ny2=p2blk+2
face2=p2blk+4
hero2=p2blk+5
nfr2=p2blk+7
dwn2=p2blk+12
hp2=p2blk+13
inv2=p2blk+18
chg: .res 1       ; cambio pendiente: $FF nada, 0-3 escena, $80 coche, $81 salir a la portada
rjx: .res 1       ; palanca en crudo
rjy: .res 1
kc: .res 1        ; tecla mantenida (0 = ninguna)
kev: .res 1       ; tecla recien pulsada en este fotograma (0 = ninguna)
kdir: .res 1      ; direccion del teclado: 0, 1 izquierda, 2 derecha (dura mientras haya algo pulsado)
kgap: .res 1      ; fotogramas desde el ultimo pulso de tecla
kturb: .res 1     ; turbo por teclado (cuenta atras)
np: .res 1        ; 0 = un jugador, 1 = dos jugadores
.segment "ZPPIE": zeropage
mov: .res 1
.zeropage
scn: .res 1
sig: .res 1
curm: .res 1
.segment "ZPPIE": zeropage
; un enemigo: 16 bytes seguidos. El que se esta moviendo siempre es gblk; el otro vive en g2blk (lucha.s) y se intercambian con swapg
gblk:
gx: .res 2
gy: .res 1
gdir: .res 1
gon: .res 1
gmode: .res 1
gfr: .res 1
gst: .res 1        ; cuenta atras del estado (gmode)
ghp: .res 1
gcad: .res 1       ; descanso entre sus disparos
gcl: .res 1        ; clase: 0 guardia, 1 maton, 2 metralleta, 3 blindado, 4 jefe
gli: .res 1        ; hasta donde puede ir, en x/2: borde izquierdo y derecho de su suelo
gld: .res 1
grf: .res 1        ; tiros que le quedan de la rafaga
gve: .res 1        ; cuanto hace que te ve sin estar seguro (sigilo)
gtr: .res 1        ; 1 = es de la cuadrilla de la mision
GLEN=16
gq: .res 1         ; su bala: 2 o 3
grsp: .res 1       ; lo que tarda en llegar otro
tgt: .res 1        ; a por quien va (0 / PLEN), distancia, lado y si esta a otra altura
gda: .res 1
gds: .res 1
galt: .res 1
.zeropage
hits: .res 1
busted: .res 1
tm: .res 1
td: .res 1
k0: .res 1
.segment "ZPPIE": zeropage
wantm: .res 1
prevy: .res 1
.segment "ZPCOCHE": zeropage
turb: .res 1
cap: .res 1
nit: .res 1
pol: .res 1
.zeropage
fmode: .res 1
.segment "ZPCOCHE": zeropage
bsd: .res 1
sn: .res 1
ss: .res 1
sbt: .res 1
thr: .res 1
typ: .res 1
.segment "ZPPIE": zeropage
blf: .res 4        ; proyectiles de los jugadores (0 y 1) y de los enemigos (2 y 3): fotogramas de vida
bxl: .res 4
bxh: .res 4
byy: .res 4
bdr: .res 4
bwp: .res 4        ; arma: ver lucha.s
cest: .res 4       ; cajas de la escena y la que suelta el guardia
cpend: .res 2      ; cajas por repintar en cada pagina
ev: .res 1         ; avisos de lucha.s al codigo principal
evm: .res 1
.zeropage
navi: .res 1       ; veces que falta por explicar que hacer cuando apunta
.segment "ZPPIE": zeropage
sfx: .res 1        ; sonido que pide el combate (0: ninguno): lo pone en marcha efectos (foot.s)
.zeropage
mtrk: .res 1
mlp: .res 4        ; punteros de melodia y bajo
mbp=mlp+2
mst: .res 1        ; paso de la partitura
; reloj de la musica de fondo (src/musica.s, docs/MUSICA.md)
mclk: .res 1       ; reloj del altavoz: una unidad = 16 ciclos
mclf: .res 1       ; su fraccion
mpi: .res 1        ; 256 - semiperiodo de lo que suena (tabla nti: ya descuenta lo que tarda mclic)
mpf: .res 1
mson: .res 1       ; bit 7: suena; bit 6: ruido en vez de nota; 1-4, bajo o motor: vueltas que faltan para el golpe
msd: .res 1        ; y de cuantas en cuantas
efp: .res 2        ; lo que falta del efecto de sonido en curso
.macro MRELOJ n     ; suma n unidades de 16 ciclos. Destruye A; C=0 al salir. 13 ciclos
 lda mclk
 clc
 adc n
 sta mclk
 bcc *+5
 jsr mclic
.endmacro
.macro MRELOJC n    ; igual, para los bucles largos de la carretera: al dar el golpe mira de paso si ha empezado otro campo
 lda mclk
 clc
 adc n
 sta mclk
 bcc *+5
 jsr mclicp
.endmacro
.macro MRELOJD n    ; suma n + A (con C=0 o sin importar 1 mas) y mira el borrado, como MRELOJC
 clc
 adc n
 adc mclk
 sta mclk
 bcc *+5
 jsr mclicp
.endmacro
.macro MRELOJA n    ; suma n + A + C, que tienen que pasar de 255 (n cuenta 256 de menos): lo usa el arcen (pista, en motor.s)
 adc n
 adc mclk
 sta mclk
 bcc *+5
 jsr mclic
.endmacro
.segment "ZPTIT": zeropage       ; solo en la portada (src/portada_musica.s)
mlim: .res 1
mflags: .res 1
mvc: .res 4        ; motor de musica: ciclos hasta el proximo pulso (X=0 melodia, X=2 bajo). mvc, mvp y vb van seguidos
mvp: .res 4        ; periodo; $F0xx = voz callada
mvb: .res 4        ; periodo de la nota (mvp lleva ademas vibrato o bateria)
mvw: .res 4        ; ancho del pulso + MARG
mvk: .res 3        ; posicion en la envolvente (vk+1 libre)
mct: .res 2        ; ciclos hasta el proximo tick
mem: .res 2        ; final del pulso en curso + MARG
mgap: .res 2         ; hueco que queda hasta el proximo pulso
mvm: .res 1        ; voz del proximo pulso (0,2)
mjp: .res 1        ; tarea siguiente
mdv: .res 2        ; rutina de la voz grave: bajo, bombo o ruido
mbat: .res 1        ; ticks de bateria que quedan
mnz: .res 1        ; indice del ruido
mnd: .res 1        ; densidad del ruido (periodo/256)
mspk: .res 2       ; $C030, o $C000 en silencio total
mbt: .res 1       ; ticks seguidos con un boton pulsado
sbk: .res 1       ; tick dentro del paso
.zeropage
tk=t3              ; caja en curso (lucha.s)
