; ===== COMPOSITOR DE ESCENAS =====
; Dibuja las pantallas a pie a partir de un guion corto (docs/ESCENAS.md es el manual; tools/escenas.py, el compilador).
; Codigo, guiones y piezas viven en la memoria auxiliar y se ejecutan alli con RAMRD y RAMWRT activos: solo se ven la
; pagina cero, la pila y la tarjeta de lenguaje principales. El dibujo sale en el fondo limpio (aux $2000-$38FF, 160
; filas de 40 bytes). Al acabar deja la ficha de la pantalla en "escd" (memoria principal).
; Uso: A = pantalla (0-32), X = hora (0 noche, 1 atardecer, 2 dia):  jsr escena   (gasta A, X, Y; conserva la pagina cero)
; Memoria de trabajo: aux $0200-$07FF, la misma que usa la carretera, que la rehace entera al subir al coche.
.scope ESC         ; nombres propios: no chocan con los del juego
FLO=$0200         ; direccion de cada fila del fondo
FHI=$0300
Q7=$02A0          ; 4*i entre 7: cociente y resto, para i = 0..69
R7=$03A0
LX=$0400          ; figuras: primer y ultimo punto de cada fila, con el origen en 128 (vacia: 255, 0), y una fila vacia mas por cada lado
RX=$0500
FIC=$04A1         ; ficha en construccion (48 bytes)
ZSV=$05A1         ; pagina cero del juego mientras se dibuja (95 bytes como mucho)
PB=$0600          ; 4 tramas abiertas de 64 bytes: columna (0-7)*8 + fila (0-7). Negro, blanco y dos de trabajo
TRM=$07F1          ; una trama de 8x8 antes de abrirla
LCOD=$0700        ; 40 veces "lda PB+k*8,x / sta (zfp),y / dey", de la columna 39 a la 0, y un RTS
SN=$02E8          ; sellos: fila nueva (celdas -1..10), las tres ultimas ensanchadas y, detras, la anterior sin ensanchar
SR=$04D1
SC=SR+31
TL=$03F0          ; letras: mascaras y celda de cada una de las 5 columnas
TH=$03F5
TC=$03FA
GLB=$03E6         ; letra que se esta dibujando (8 bytes)
; --- pagina cero: se guarda al entrar y se devuelve al salir ---
ZC=$02
ZCUR .set ZC
.macro ZV nom,n
nom = ZCUR
ZCUR .set ZCUR+n
.endmacro
 ZV zpc,2         ; guion. De zpc a zpt: lo que se guarda al llamar a una pieza
 ZV zox,2         ; origen, en puntos
 ZV zoy,1
 ZV zes,1         ; bit 7: las X van de 2 en 2 puntos; bit 6: en espejo
 ZV zpt,1         ; trama actual
ZGU=ZCUR-ZC
 ZV zhor,1
 ZV zth,1
 ZV zxl,2         ; rectangulo o figura en curso
 ZV zxr,2
 ZV zyt,1
 ZV zyb,1
 ZV zl,2          ; tramo que se va a pintar
 ZV zr,2
 ZV zy,1
 ZV zn,1
 ZV zfp,2
 ZV zsl,1         ; hueco de la trama en PB
 ZV zg,1          ; engorde de la figura: 1, 0, -1
 ZV zbd,1
 ZV zcl,1         ; extremos de la ultima fila de una figura
 ZV zcr,1
 ZV zb1,1         ; bit del primer punto del tramo y del ultimo
 ZV zb2,1
 ZV zpu,1
 ZV zrt,1         ; donde esta puesto el RTS en LCOD
 ZV zcc,2         ; trama que hay en los huecos 2 y 3
 ZV zcn,1
 ZV zr1,1
 ZV zr2,1
 ZV zlv,2         ; cielo: gris y su fraccion
 ZV zlc,1         ; puntos encendidos en TRM
 ZV zd,2
 ZV z0,1
 ZV z1,1
 ZV z2,1
 ZV z3,1
 ZV z4,1
 ZV z5,1
 ZV zq,2
 ZV zpl,1         ; el proximo mueble es: 1 plataforma, 2 hueco
 ZV zpp,1         ; plataformas, huecos y puertas apuntados
 ZV zph,1
 ZV zpd,1
 ZV zbs,2
 ZV zy0,1
 ZV zy1,1
 ZV zbx,6         ; mueble: izquierda, derecha, arriba y alto
 ZV zrp,9         ; repeticion en curso
zmu=zbs           ; mueble: sus franjas
zw=zbx            ; sellos: celdas, filas, repeticion vertical y su cuenta, columna, bit, estilo, ultima celda, anillo
zh=zbx+1
zsy=zbx+2
zrc=zbx+3
zco=zbx+4
zsh=zbx+5
zst=zbd
zce=zpu
zan=zg
zrg=zl
ZN=ZCUR-ZC
.assert ZN<=95,error,"la pagina cero del compositor no cabe en ZSV"
.segment "LC"
; pasarela: la tarjeta de lenguaje se ve siempre
escena: sta $C003
 sta $C005
 jsr compon
 sta $C002
 sta $C004
 rts
glifo: sta $C002     ; letra: zq (en la memoria principal) -> GLB
 ldy #7
: lda (zq),y
 sta GLB,y
 dey
 bpl :-
 sta $C003
 rts
.segment "AUXD"
compon: pha
 phx
 ldx #ZN-1
: lda ZC,x
 sta ZSV,x
 stz ZC,x
 dex
 bpl :-
 plx
 stx zhor
 lda #$20
 sta zfp+1
 ldx #0           ; tabla de filas y figuras vacias
: lda zfp
 sta FLO,x
 clc
 adc #40
 sta zfp
 lda zfp+1
 sta FHI,x
 adc #0
 sta zfp+1
 lda #$FF
 sta LX,x
 stz RX,x
 inx
 cpx #160
 bne :-
 stz RX+160       ; una fila vacia por arriba y otra por abajo, para los contornos
 stz RX-1
 lda #$FF
 sta LX+160
 sta LX-1
 ldx #0           ; dividir entre 7
 txa
 tay
@q: sta R7,x
 pha
 tya
 sta Q7,x
 pla
 clc
 adc #4
 cmp #7
 bcc :+
 sbc #7
 iny
: inx
 cpx #70
 bne @q
 ldy #0           ; codigo que llena una fila
 ldx #39
@l: lda #$BD
 sta LCOD,y
 txa
 and #7
 asl
 asl
 asl
 sta LCOD+1,y
 lda #>PB
 sta LCOD+2,y
 lda #$91
 sta LCOD+3,y
 lda #zfp
 sta LCOD+4,y
 lda #$88
 sta LCOD+5,y
 tya
 clc
 adc #6
 tay
 dex
 bpl @l
 ldx #63          ; tramas negra y blanca
: stz PB,x
 lda #$7F
 sta PB+64,x
 dex
 bpl :-
 ldx #47
: stz FIC,x
 dex
 bpl :-
 stx FIC+6
 stx FIC+9
 stx zcc
 stx zcc+1
 lda #$80
 sta zcn
 sta zes
 lda #$A5
 sta zr1
 pla
 sta zr2
@o: sta z0          ; busca el guion: numero, largo, bytes... y $FF al final
 lda #<guiones
 sta zpc
 lda #>guiones
 sta zpc+1
@b: jsr byt
 cmp z0
 beq @h
 inc
 bne :+
 lda guiones       ; no esta: la primera que haya
 bra @o
: jsr byt
 clc
 adc zpc
 sta zpc
 bcc @b
 inc zpc+1
 bra @b
@h: jsr byt
 ldx #0           ; cabecera: banderas, izquierda, derecha, arriba, nombre, contacto
: jsr byt
 sta FIC,x
 inx
 cpx #4
 bne :-
 jsr byt
 sta FIC+47
 jsr byt
 sta FIC+46
 jsr corre
 sta $C004        ; la ficha, a la memoria principal
 ldx #47
: lda FIC,x
 sta escd,x
 dex
 bpl :-
 sta $C005
 ldx #ZN-1
: lda ZSV,x
 sta ZC,x
 dex
 bpl :-
 rts
corre: jsr byt
 cmp #0
 beq byr
 jsr ejec
 bra corre
byt: lda (zpc)
 inc zpc
 bne byr
 inc zpc+1
byr: rts
bytx: jsr byt     ; lee una X -> A y zth
 bra trx
byty: jsr byt     ; lee una Y
 clc
 adc zoy
 rts
azar: lda zr1
 asl
 bcc :+
 eor #$1D
: sta zr1
 clc
 adc zr2
 sta zr2
 rts
; X de un punto del guion -> A y zth, en puntos de pantalla (con signo). Conserva X e Y
trx: stz zth
 cmp #200
 bcc :+
 dec zth
: bit zes
 bpl :+
 asl
 rol zth
: bvc :+
 eor #$FF         ; espejo
 pha
 lda zth
 eor #$FF
 sta zth
 pla
: clc
 adc zox
 pha
 lda zth
 adc zox+1
 sta zth
 pla
 rts
; lee x, y, ancho, alto
rxy: jsr bytx
 sta zxl
 sta zxr
 lda zth
 sta zxl+1
 sta zxr+1
 jsr byty
 sta zyt
 jsr byt
 stz zth
 bit zes
 bpl :+
 asl
 rol zth
: sec
 sbc #1
 bcs :+
 dec zth
: bit zes
 bvs @e
 clc
 adc zxl
 sta zxr
 lda zth
 adc zxl+1
 sta zxr+1
 bra @h
@e: sta z0
 sec
 lda zxr
 sbc z0
 sta zxl
 lda zxr+1
 sbc zth
 sta zxl+1
@h: jsr byt
 clc
 adc zyt
 dec
 sta zyb
 rts
; --- una orden (en A) ---
ejec: cmp #$80
 bcs ejep
 pha              ; pieza: numero, x, y
 jsr bytx
 tay
 jsr byty
 sta z1
 pla
 cmp #$40
 and #$3F
pieza: tax         ; pieza A con el origen en (zth:Y, z1); C=1 en espejo
 lda #0
 ror
 lsr
 eor zes
 and #$40
 sta z3
 stx z2
 ldx #ZGU-1
: lda ZC,x
 pha
 dex
 bpl :-
 lda z2
 asl
 tax
 lda pie_t-2,x
 sta zpc
 lda pie_t-1,x
 sta zpc+1
 sty zox
 lda zth
 sta zox+1
 lda z1
 sta zoy
 lda z3
 sta zes
 beq :+
 jsr incox
: jsr corre
 ldx #0
: pla
 sta ZC,x
 inx
 cpx #ZGU
 bne :-
 rts
incox: inc zox
 bne :+
 inc zox+1
: rts
ejep: cmp #$A0
 jcc mueble
 cmp #$C0
 bcs :+
 and #$1F         ; trama
 sta zpt
 rts
: cmp #$E8
 bcs :+
 pha
 lsr
 and #$1E
 tax
 pla
 jmp (o_t1,x)
: sbc #$E8
 asl
 tax
 jmp (o_t2,x)
o_t1: .addr o_rect,o_disco,o_poli,o_mapa,o_linea,o_linea,o_polil,o_polil,o_si,o_si
o_t2: .addr o_rep,o_texto,o_cielo,o_ciudad,o_mar,o_semil,o_grueso,o_plat,o_hueco,o_puerta,o_puest,o_trama,o_coche,o_coche,o_coche,o_coche
o_semil: jsr byt
 sta zr2
 lda #$A5
 sta zr1
o_nada: rts
o_trama: jsr byt
 sta zpt
 rts
o_grueso: lda #$80
 tsb zes
 rts
o_plat: lda #1
 bra :+
o_hueco: lda #2
: sta zpl
 rts
o_si: and #7       ; sigue si la hora esta en la mascara; si no, salta n bytes
 ldy zhor
 and bitt,y
 php
 jsr byt
 plp
 bne :+
 clc
 adc zpc
 sta zpc
 bcc :+
 inc zpc+1
: rts
o_puerta: ldx zpd  ; x, y, destino
 ldy #3
: jsr byt
 sta FIC+4,x
 inx
 dey
 bne :-
 stx zpd
 rts
o_puest: ldx #0    ; 3 enemigos y 3 cajas: (x/8)*4 + altura; 0 = no hay
@l: jsr byt
 cmp #0
 beq :+
 pha
 and #3
 tay
 lda alt,y
 sta FIC+35,x
 pla
 and #$FC
 sta FIC+34,x
: inx
 inx
 cpx #12
 bne @l
 rts
alt: .byte 148,120,92,64
o_coche: txa       ; coche aparcado (4 tipos): x del centro. La pieza va apoyada en y=148
 lsr
 sbc #11           ; C=0
 sta FIC+11
 pha
 jsr byt
 sta FIC+10
 jsr trx
 tay
 lda #148
 sta z1
 pla
 clc
 adc #P_COCHE
 clc
 jmp pieza
o_rep: ldx #8      ; nx-1 + 16*(ny-1), dx, dy: repite la orden siguiente
: lda zrp,x
 pha
 dex
 bpl :-
 lda zoy
 pha
 jsr byt
 pha
 and #15
 sta zrp
 pla
 lsr
 lsr
 lsr
 lsr
 bne :+
 dec              ; con una sola fila, dy cuenta en cada paso: sale en diagonal
: sta zrp+1
 jsr byt
 sta zrp+2
 jsr byt
 sta zrp+3
 lda zpc
 sta zrp+7
 lda zpc+1
 sta zrp+8
@y: lda zox
 sta zrp+5
 lda zox+1
 sta zrp+6
 lda zrp
 sta zrp+4
@x: lda zrp+7
 sta zpc
 lda zrp+8
 sta zpc+1
 jsr byt
 jsr ejec
 dec zrp+4
 bmi @f
 lda zrp+2
 jsr trx
 sta zox
 lda zth
 sta zox+1
 bit zes
 bvc :+
 jsr incox
: bit zrp+1
 bpl @x
 jsr @dy
 bra @x
@dy: clc
 lda zoy
 adc zrp+3
 sta zoy
 rts
@f: lda zrp+5
 sta zox
 lda zrp+6
 sta zox+1
 jsr @dy
 dec zrp+1
 bpl @y
 pla
 sta zoy
 ldx #0
: pla
 sta zrp,x
 inx
 cpx #9
 bne :-
 rts
; --- tramas ---
; A = trama -> zsl. 0-8 grises, 9-29 dibujos de 8x8, 30 la actual, 31 ventana al azar segun la hora
ponpat: cmp #30
 bne :+
 lda zpt
: cmp #31
 bne :+
 jsr azar
 ldy zhor
 cmp luzt,y
 lda #0
 bcs :+
 lda #8
: ldy #0
 cmp #0
 beq @s
 ldy #$40
 cmp #8
 beq @s
 ldy #$80
 cmp zcc
 beq @s
 ldy #$C0
 cmp zcc+1
 beq @s
 tax
 lda zcn          ; no esta abierta: al hueco mas antiguo
 sta zsl
 eor #$40
 sta zcn
 ldy #0
 cmp #$C0
 bcs :+
 iny
: txa
 sta zcc,y
 cmp #9
 bcs @d
 asl              ; gris: los primeros 8*A puntos de la lista
 asl
 asl
 jsr grises
 bra abre8
@d: cmp #32         ; de 32 en adelante: las que no caben en 5 bits
 bcc :+
 sbc #3
: sbc #8
 stz zq+1
 asl
 asl
 asl
 rol zq+1
 adc #<tra_d
 sta zq
 lda zq+1
 adc #>tra_d
 sta zq+1
 ldy #7
: lda (zq),y
 sta TRM,y
 dey
 bpl :-
 bra abre8
@s: sty zsl
 rts
abre8: ldy #7
: jsr abre
 dey
 bpl :-
 rts
luzt: .byte 110,70,0
abre: tya           ; fila Y de TRM -> 8 columnas de PB, en el hueco zsl. Conserva Y
 ora zsl
 tax
 lda TRM,y
 phy
.repeat 8,K
 tay
 and #$7F
 sta PB+K*8,x
.if K<7
 tya
 asl
 adc #0
.endif
.endrepeat
 ply
 rts
grises: sta z0       ; TRM = gris de A puntos encendidos entre 64
 ldx #7
: stz TRM,x
 dex
 bpl :-
 stz zlc
: lda zlc
 cmp z0
 bcs :+
 jsr mas
 bra :-
: rts
mas: ldx zlc        ; un punto mas en la trama gris; Y = su fila
 inc zlc
 lda puntos,x
 pha
 lsr
 lsr
 lsr
 tay
 pla
 and #7
 tax
 lda bitt,x
 ora TRM,y
 sta TRM,y
 rts
puntos:            ; matriz de Bayer de 8x8 en orden: x + 8*y
 .byte 0,36,4,32,18,54,22,50,2,38,6,34,16,52,20,48
 .byte 9,45,13,41,27,63,31,59,11,47,15,43,25,61,29,57
 .byte 1,37,5,33,19,55,23,51,3,39,7,35,17,53,21,49
 .byte 8,44,12,40,26,62,30,58,10,46,14,42,24,60,28,56
; --- tramos horizontales ---
; X = donde esta el punto (2 bytes, 0..279) -> A = columna, X = bit
colm: lda 1,x
 lsr
 lda 0,x
 ror
 lsr
 tay
 lda 0,x
 and #3
 clc
 adc R7,y
 cmp #7
 bcc :+
 sbc #7
: tax
 lda Q7,y
 adc #0
 rts
colms: lda 1,x      ; lo mismo, pero vale cualquier X: por la izquierda da columnas negativas; por la derecha, de 40 en adelante
 beq colm
 bmi :+
 lda 0,x
 cmp #<280
 bcc colm
 lda #40
 ldx #0
 rts
: lda 0,x
 ldy #<-17
 clc
 adc #112
 sec
: iny
 sbc #7
 bcs :-
 adc #7
 tax
 tya
 rts
dirx: lda FLO,x     ; fila X -> zfp
 sta zfp
 lda FHI,x
 sta zfp+1
 rts
; prepara el tramo zl..zr. C=1 si no se ve nada
prep: lda zl+1
 ora zr+1
 beq @c
 lda zr+1
 bmi @no
 lda zl+1
 bpl :+
 stz zl
 stz zl+1
: lda zr
 cmp #<280
 lda zr+1
 sbc #>280
 bcc @c
 lda #<279
 sta zr
 lda #>279
 sta zr+1
@c: lda zr
 cmp zl
 lda zr+1
 sbc zl+1
 bcs :+
@no: sec
 rts
: ldx #zl
 jsr colm
 sta p_a+1
 tay
 and #7
 asl
 asl
 asl
 sta p_e1+1
 stx zb1
 lda mizq,x
 sta p_m1+1
 sta p_i1+1
 ldx zrt           ; quita el RTS anterior y pone el nuevo en la columna izquierda
 lda #$BD
 sta LCOD,x
 ldx ranu,y
 stx zrt
 lda #$60
 sta LCOD,x
 ldx #zr
 jsr colm
 stz p_r1+1
 stz p_r2+1
 cmp p_a+1
 beq @u
 sta p_b+1
 tay
 and #7
 asl
 asl
 asl
 sta p_e2+1
 stx zb2
 lda mder,x
 sta p_m2+1
 sta p_i2+1
 lda #$A0
 sta p_b
 lda ranu-1,y
 sta p_j+1
 clc
 rts
@u: stx zb2
 lda mder,x       ; cabe en una sola columna
 and p_m1+1
 sta p_m1+1
 sta p_i1+1
 lda #$80
 sta p_b
 lda #p_f-p_b-2
 sta p_b+1
 clc
 rts
ranu: .repeat 40,I   ; sitio de cada columna en LCOD
 .byte (39-I)*6
.endrepeat
fily: ldx zy       ; fila zy con la trama zsl
 jsr dirx
 txa
 and #7
 ora zsl
 tax
fila:              ; fila zfp; X = hueco de la trama + fila. Conserva X
p_a: ldy #0            ; en cada extremo: la trama donde deja p_i, el filo blanco (p_r) y lo que habia fuera de p_m
p_e1: lda PB,x
p_i1: and #$7F
p_r1: ora #0
 eor (zfp),y
p_m1: and #$7F
 eor (zfp),y
 sta (zfp),y
p_b: ldy #0
p_e2: lda PB,x
p_i2: and #$7F
p_r2: ora #0
 eor (zfp),y
p_m2: and #$7F
 eor (zfp),y
 sta (zfp),y
 dey
p_j: jmp LCOD
p_f: rts
.assert LCOD&255=0 && PB&255=0,error,"LCOD y PB tienen que empezar pagina"
; --- rectangulos: zxl..zxr, zyt..zyb. zbd: 1 filo blanco, 2 contorno negro por fuera, 3 los dos. zpu = trama del relleno ---
r_r2: rts
rectp: lda zbd
 and #2
 beq @c
 lda #1
 sta zg
 stz zsl
 jsr tramo
 bcs r_r2
 ldx zyt
 dex
 jsr una
 ldx zyb
 inx
 jsr una
 lda zb1          ; los lados del contorno van con el relleno, menos si caen en la columna de al lado
 cmp #6
 beq :+
 lda zb2
 bne @c
: lda zrt
 sta p_j+1
 jsr todas
@c: stz zg
 jsr tramo
 bcs r_r2
 lda zbd
 beq @f
 ldy #0
 bit zxl+1
 bmi :+
 ldx zb1
 jsr lado
 dex
 jsr lado2
: lda p_b
 cmp #$A0          ; con todo en una columna (bra), el otro extremo es el mismo
 bne :+
 ldy #p_b-p_a
: lda zxr
 cmp #<280
 lda zxr+1
 sbc #>280
 bcs :+
 ldx zb2
 jsr lado
 inx
 jsr lado2
: lda zbd
 lsr
 bcc @f
 lda #$40
 sta zsl
 ldx zyt
 jsr una
 ldx zyb
 jsr una
 inc zyt
 dec zyb
@f: lda zpu
 jsr ponpat
todas: ldx zyt
 lda zyb
 inc
 sec
 sbc zyt
 .byte $2C
una: lda #1        ; una fila: la X
 sta zn
franja: txa          ; zn filas desde la X, con el tramo de "prep". De 200 en adelante es por encima de la pantalla
 cmp #200
 bcc :+
 clc
 adc zn
 bcc r_r
 beq r_r
 sta zn
 lda #0
: tax
 eor #$FF
 sec
 adc #160
 bcc r_r
 beq r_r
 cmp zn
 bcs :+
 sta zn
: lda zn
 beq r_r
 jsr dirx
 txa
 and #7
 ora zsl
 tax
filas: jsr fila      ; zn filas seguidas
 clc
 lda zfp
 adc #40
 sta zfp
 bcc :+
 inc zfp+1
: inx
 txa
 and #7
 bne :+
 txa
 sec
 sbc #8
 tax
: dec zn
 bne filas
r_r: rts
lado: lda zbd       ; filo blanco en el bit X del extremo Y
 lsr
 bcc :+
 lda bitt,x
 ora p_r1+1,y
 sta p_r1+1,y
 lda bitt,x
 eor p_i1+1,y
 sta p_i1+1,y
: rts
lado2: cpx #7       ; contorno negro en el bit X
 bcs :+
 lda zbd
 and #2
 beq :+
 lda bitt,x
 ora p_m1+1,y
 sta p_m1+1,y
: rts
tramo: ldx #3       ; zxl..zxr -> zl..zr, engordado
: lda zxl,x
 sta zl,x
 dex
 bpl :-
engor: lda zg      ; mueve los extremos zl, zr segun zg y prepara el tramo
 beq @p
 bmi @m
 lda zl
 bne :+
 dec zl+1
: dec zl
 inc zr
 bne @p
 inc zr+1
@p: jmp prep
@m: inc zl
 bne :+
 inc zl+1
: lda zr
 bne :+
 dec zr+1
: dec zr
 jmp prep
o_rect: and #3     ; x, y, ancho, alto
 sta zbd
 jsr rxy
 lda zpt
 sta zpu
 jmp rectp
; --- figuras: tabla LX/RX, filas zy0..zy1, origen zbs, con los mismos bordes ---
tabla: lda zbd
 and #2
 beq :+
 lda #1
 sta zg
 lda #0
 jsr @t
: stz zg
 lsr zbd
 bcc :+
 lda #8
 jsr @t
 dec zg
: lda zpu
@t: jsr ponpat
 lda zy0
 sec
 sbc zg
 cmp #200
 bcc :+
 lda #0
: sta zy
 lda zy1
 clc
 adc zg
 cmp #160
 bcc :+
 lda #159
: sta zn
 stz zcr
 dec zcl
@l: ldx zy
 lda LX,x
 sta zl
 lda RX,x
 sta zr
 lda zg
 beq @p
 bmi @i
 lda LX-1,x        ; engorda: lo que abarcan las tres filas
 jsr @mi
 lda LX+1,x
 jsr @mi
 lda RX-1,x
 jsr @ma
 lda RX+1,x
 jsr @ma
 bra @p
@i: lda LX-1,x      ; adelgaza: lo que tienen las tres en comun
 cmp zl
 bcc :+
 sta zl
: lda LX+1,x
 cmp zl
 bcc :+
 sta zl
: lda RX-1,x
 cmp zr
 bcs :+
 sta zr
: lda RX+1,x
 cmp zr
 bcs :+
 sta zr
: lda zl
 cmp zr
 bcs @n
@p: lda zr
 cmp zl
 bcc @n
 cmp zcr          ; igual que la fila anterior: el tramo ya esta preparado
 bne :+
 ldx zl
 cpx zcl
 beq @y
: sta zcr
 ldx zl
 stx zcl
 clc
 adc zbs
 sta zr
 lda zbs+1
 adc #0
 sta zr+1
 clc
 lda zl
 adc zbs
 sta zl
 lda zbs+1
 adc #0
 sta zl+1
 jsr engor
 bcc @y
 stz zcr
 bra @n
@y: jsr fily
@n: lda zy
 inc zy
 cmp zn
 jcc @l
 rts
@mi: cmp zl
 bcs :+
 sta zl
: rts
@ma: cmp zr
 bcc :+
 sta zr
: rts
figura: lda zpt     ; pinta la tabla con la trama actual y la deja vacia
 sta zpu
 lda zy1
 cmp #160
 bcc :+
 lda #159
 sta zy1
: lda zy0
 cmp #160
 bcc :+
 cmp #200          ; de 200 en adelante es por encima de la pantalla
 bcc mr
 stz zy0
: jsr tabla
 ldx zy0
: lda #$FF
 sta LX,x
 stz RX,x
 inx
 cpx zy1
 bcc :-
 beq :-
 rts
marca2: cpy #160
 bcs mr
 cmp LX,y   ; el punto A entra en la fila Y
 bcs :+
 sta LX,y
: cmp RX,y
 bcc mr
 sta RX,y
mr: rts
origen: jsr byt     ; X del primer punto: queda en 128
 jsr trx
 sec
 sbc #128
 sta zbs
 lda zth
 sbc #0
 sta zbs+1
 jsr byty
 rts
o_disco: and #3    ; x, y del centro, radio horizontal y vertical, en puntos
 sta zbd
 jsr origen
 sta zy
 jsr byt
 sta z2
 jsr byt
 sta z3
 stz zn           ; distancia al centro, de 0 a z3
 stz z4           ; 32*distancia/radio
 stz z5
@f: ldx z4
 lda circ,x
 ldx z2
 jsr mul
 sta z1
 lda zy
 sec
 sbc zn
 sta zy0
 jsr @m
 lda zy
 clc
 adc zn
 sta zy1
 jsr @m
 lda zn
 cmp z3
 jeq figura
 inc zn
 lda z5
 adc #32          ; C=0
: cmp z3
 bcc :+
 sbc z3
 inc z4
 bra :-
: sta z5
 bra @f
@m: tay
 lda #128
 sec
 sbc z1
 jsr marca2
 lda #128
 clc
 adc z1
 jmp marca2
circ: .byte 255,255,255,254,253,252,251,249,247,245,243,240,237,234,230,226,222,217,212,207,201,195,188,180,172,163,153,142,129,115,98,76,44
mul: stx z0         ; A * X / 256, redondeado. Conserva Y
 sta z1
 lda #0
 ldx #8
: lsr z1
 bcc :+
 clc
 adc z0
: ror
 dex
 bne :--
 adc #0
 rts
o_poli: and #3     ; n vertices de una figura convexa
 sta zbd
 jsr byt
 dec
 sta zn
 jsr origen
 sta zy0
 sta zy1
 sta z3
 sta zyt
 lda #128
 sta z2
@v: jsr bytx
 sec
 sbc zbs
 sta zyb
 jsr byty
 tay
 cmp zy0
 bcs :+
 sta zy0
: cmp zy1
 bcc :+
 sta zy1
: lda zyb
 phy
 jsr arista
 pla
 sta z3
 lda zyb
 sta z2
 dec zn
 bne @v
 lda #128         ; cierra
 ldy zyt
 jsr arista
 jmp figura
; arista de (z2,z3) a (A,Y)
arista: cpy z3
 bne :+
 jsr marca2
 lda z2
 jmp marca2
: bcs :+          ; siempre hacia abajo
 ldx z2
 sta z2
 txa
 ldx z3
 sty z3
 phx
 ply
: sty z5
 sec
 sbc z2
 php              ; C=0: hacia la izquierda
 bcs :+
 eor #$FF
 inc
: sta z1           ; pendiente = distancia*256/alto en (zl, z1)
 lda z5
 sec
 sbc z3
 sta z0
 stz zl
 lda #0
 ldx #16
@d: asl zl
 rol z1
 rol
 bcs :+
 cmp z0
 bcc :++
: sbc z0
 inc zl
: dex
 bne @d
 lda #128
 sta zr
 plp
 bcs :+
 lda #0           ; cambio de signo
 sbc zl            ; C=0: resta uno de mas, que da igual
 sta zl
 lda #0
 sbc z1
 sta z1
: ldy z3
@f: lda z2
 jsr marca2
 cpy z5
 beq @r
 iny
 clc
 lda zr
 adc zl
 sta zr
 lda z2
 adc z1
 sta z2
 bra @f
@r: rts
; --- lineas ---
o_linea: and #7    ; dos puntos
 pha
 lda #1
 bra :+
o_polil: and #7    ; n, puntos
 pha
 jsr byt
 dec
: sta zn
 plx
 lda plum,x
 sta zpu
 jsr lep
@s: lda zxl         ; el final de una es el principio de la siguiente
 sta zxr
 lda zxl+1
 sta zxr+1
 lda zyt
 sta zyb
 jsr lep
 jsr raya
 dec zn
 bne @s
 rts
lep: jsr bytx
 sta zxl
 lda zth
 sta zxl+1
 jsr byty
 sta zyt
 rts
; plumas: 2 bits por raya paralela (1 negra, 2 blanca): separacion -1, +2, +1 y 0, del bit alto al bajo; las negras antes
plum: .byte %00000010,%00000001,%01000110,%01011010,%00001010,%01000101,%01010101,%00000101
rayo: .byte 0,1,2,<-1
raya: sec           ; de (zxr,zyb) a (zxl,zyt), siempre de izquierda a derecha
 lda zxl
 sbc zxr
 sta z1
 lda zxl+1
 sbc zxr+1
 bmi @i
 lda zxr
 sta zl
 lda zxr+1
 sta zl+1
 lda zyb
 sta z5
 lda zyt
 bra @j
@i: lda #0
 sec
 sbc z1
 sta z1
 lda zxl
 sta zl
 lda zxl+1
 sta zl+1
 lda zyt
 sta z5
 lda zyb
@j: ldx #40
 ldy #0
 sec
 sbc z5
 bcs :+
 eor #$FF
 inc
 ldx #<-40
 dey
: sta z2
 stx zd
 sty zd+1
 lda zpu
 ldx #3
@p: pha
 asl
 rol
 rol
 and #3
 beq @n
 ldy #$05         ; ora = blanca, eor = negra
 lsr
 bcc :+
 ldy #$45
: sty r_o1
 sty r_o2
 phx
 lda rayo,x
 jsr pasada
 plx
@n: pla
 asl
 asl
 dex
 bpl @p
 rts
pasada: tay         ; una raya, separada A puntos en el sentido corto. z1 ancho, z2 alto
 ldx zl
 stx zr
 ldx zl+1
 stx zr+1
 ldx z5
 lda z1
 cmp z2
 php
 bcs @h
 lda z2            ; mas alta que ancha: se separa en X
 sta z4
 tya
 bpl :+
 dec zr+1
: clc
 adc zr
 sta zr
 bcc @c
 inc zr+1
 bra @c
@h: sta z4
 tya
 clc
 adc z5
 tax
@c: jsr dirx
 ldx #zr
 jsr colms
 tay              ; Y = columna, z3 = punto
 lda bitt,x
 sta z3
 lda z4
 lsr
 sta z0
 ldx z4
 inx
 plp
 bcc rv
rh: cpy #40        ; mas ancha que alta
 bcs :+
 lda (zfp),y
 ora z3
r_o1: ora z3
 sta (zfp),y
: asl z3
 bpl :+
 lda #1
 sta z3
 iny
: sec
 lda z0
 sbc z2
 bcs :+
 adc z1
 sta z0
 clc
 lda zfp
 adc zd
 sta zfp
 lda zfp+1
 adc zd+1
 sta zfp+1
 dex
 bne rh
 rts
: sta z0
 dex
 bne rh
 rts
rv: cpy #40
 bcs :+
 lda (zfp),y
 ora z3
r_o2: ora z3
 sta (zfp),y
: clc
 lda zfp
 adc zd
 sta zfp
 lda zfp+1
 adc zd+1
 sta zfp+1
 sec
 lda z0
 sbc z1
 bcs :+
 adc z2
 asl z3
 bpl :+
 pha
 lda #1
 sta z3
 pla
 iny
: sta z0
 dex
 bne rv
 rts
; --- muebles: pilas de franjas que se estiran al ancho y al alto pedidos ---
mueble: and #$1F
 pha
 jsr rxy
 pla
muebl2: pha         ; mueble A en zxl..zxr, zyt..zyb
 ldx #4
: lda zxl,x
 sta zbx,x
 dex
 bpl :-
 lda zyb
 sec
 sbc zyt
 inc
 sta zbx+5
 lda zpl
 beq @m
 stz zpl
 lsr
 beq @h
 ldx zph          ; hueco
 inc zph
 inc zph
 jsr mitad
 sta FIC+12,x
 tya
 sta FIC+13,x
 bra @m
@h: ldx zpp        ; plataforma
 inc zpp
 inc zpp
 inc zpp
 lda zyt
 sta FIC+16,x
 jsr mitad
 sta FIC+17,x
 tya
 sta FIC+18,x
@m: pla
 asl
 tax
 lda mue_t,x
 sta zmu
 lda mue_t+1,x
 sta zmu+1
 ldy #0
@b: lda (zmu),y     ; franja: trama + 32*borde + 128 si es la ultima
 pha
 iny
 pha
 and #$1F
 sta zpu
 pla
 lsr
 lsr
 lsr
 lsr
 lsr
 and #3
 sta zbd
 lda (zmu),y       ; metida por la izquierda y por la derecha: -8..7 puntos
 iny
 pha
 lsr
 lsr
 lsr
 lsr
 jsr nib
 ldx #0
 jsr @s
 pla
 and #15
 jsr nib
 eor #$FF
 inc
 ldx #2
 jsr @s
 lda (zmu),y
 iny
 jsr cota
 clc
 adc zbx+4
 sta zyt
 lda (zmu),y
 iny
 jsr cota
 clc
 adc zyt
 dec
 sta zyb
 phy
 jsr rectp
 ply
 pla
 bpl @b
 rts
@s: sta z0          ; zxl+X = zbx+X + A, con signo
 clc
 adc zbx,x
 sta zxl,x
 lda #0
 bit z0
 bpl :+
 dec
: adc zbx+1,x
 sta zxl+1,x
 rts
nib: cmp #8
 bcc :+
 ora #$F0
: rts
cota: cmp #128     ; 0-127: A-32; de 128 en adelante: alto + A-192
 bcs :+
 sec
 sbc #32
 rts
: sbc #192
 clc
 adc zbx+5
 rts
mitad: lda zxr+1    ; zxl/2 en A, (zxr+1)/2 en Y
 lsr
 lda zxr
 ror
 inc
 tay
 lda zxl+1
 bmi :+
 lsr
 lda zxl
 ror
 rts
: lda #0
 rts
; --- sellos: dibujos de 7 puntos por celda y letras ---
; estilo: 0 blanco, 1 negro, 2 blanco con contorno negro, 3 tubo de neon (contorno blanco, hueco negro)
desl: stz z0        ; 7 puntos en A, corridos Y -> A = los que quedan, z0 = los que pasan a la celda siguiente
 cpy #4
 bcs @r
 asl
 cpy #0
 beq :++
: asl
 rol z0
 dey
 bne :-
: lsr
 rts
@r: lsr             ; de 4 a 6: menos vueltas hacia el otro lado
 ror z0
 iny
 cpy #7
 bne @r
 lsr z0
 ldy z0
 sta z0
 tya
 rts
posic: lda zyt      ; (zxl, zyt) -> fila, columna y bit
 sta zy
 ldx #zxl
 jsr colms
 sta zco
 stx zsh
 rts
o_mapa: and #3     ; numero, x, y
 sta zst
 jsr byt
 asl
 tax
 lda map_t,x
 sta zq
 lda map_t+1,x
 sta zq+1
 jsr lep
 ldx #0            ; celdas y filas
: lda (zq)
 inc zq
 bne :+
 inc zq+1
: sta zw,x
 inx
 cpx #2
 bne :--
 bit zes
 bvc :+
 ldx zw           ; en espejo, el punto dado es el de la derecha
 sec
 lda zxl
 sbc anc7-1,x
 sta zxl
 bcs :+
 dec zxl+1
: jsr posic
 lda #1
 sta zsy
 ldx zw
 inx
 stx zce
 lda #<nmapa
 ldx #>nmapa
 jmp sello
anc7: .byte 6,13,20,27,34,41,48
nmapa: stz z1      ; siguiente fila de un dibujo. z1 = lo que rebosa de la celda anterior
 ldx #1
@c: txa
 dec
 bit zes
 bvc @d
 eor #$FF         ; en espejo: celdas y puntos al reves
 clc
 adc zw
 tay
 lda (zq),y
 asl
 ldy #7
: asl
 ror z0
 dey
 bne :-
 lda z0
 lsr
 bra @e
@d: tay
 lda (zq),y
@e: ldy zsh
 beq :+
 jsr desl
 ora z1
 ldy z0
 sty z1
: sta SN,x
 inx
 cpx zce
 bcc @c
 lda z1
 sta SN,x
 lda zq
 clc
 adc zw
 sta zq
 bcc :+
 inc zq+1
: rts
o_texto: jsr byt    ; estilo + 4*(ancho-1) + 16*(alto-1) + 64 vertical + 128 mas separadas, x, y, letras (la ultima con bit 7)
 sta z5
 jsr lep
@l: lda z5
 and #3
 sta zst
 lda z5
 lsr
 lsr
 pha
 and #3
 inc
 sta z4           ; ancho de cada punto de la letra
 pla
 lsr
 lsr
 and #3
 inc
 sta zsy
 lda (zpc)
 asl
 stz zq+1
 asl
 rol zq+1
 asl
 rol zq+1
 adc #<fontd
 sta zq
 lda zq+1
 adc #>fontd
 sta zq+1
 jsr glifo
 jsr posic
 lda #2
 sta z3
 ldy z4
 dey
 beq @s
 stx z2           ; ancha: mascaras de cada columna de la letra
 ldx #1
 stx z3
 dex
@c: ldy z4
 lda anl-1,y
 ldy z2
 jsr desl
 sta TL,x
 lda z0
 sta TH,x
 lda z3
 sta TC,x
 lda z2
 clc
 adc z4
 cmp #7
 bcc :+
 sbc #7
 inc z3
: sta z2
 inx
 cpx #5
 bne @c
@s: lda z3
 sta zce
 stz zrg
 lda #7
 sta zh
 lda #<nletr
 ldx #>nletr
 jsr sello
 bit z5           ; siguiente letra: 6 puntos (7 si van separadas) o 8 hacia abajo
 bvs @v
 lda z4
 asl
 sta z0
 asl
 adc z0
 bit z5
 bpl :+
 adc z4
: clc
 adc zxl
 sta zxl
 bcc @n
 inc zxl+1
 bra @n
@v: lda zsy
 asl
 asl
 asl
 adc zyt
 sta zyt
@n: jsr byt
 cmp #$80
 jcc @l
 rts
anl: .byte 1,3,7,15
nletr: ldy zrg      ; siguiente fila de una letra
 inc zrg
 lda GLB,y
 lsr
 ldy z4
 dey
 bne @w
 ldy zsh
 jsr desl
 sta SN+1
 lda z0
 sta SN+2
 rts
@w: ldx #4
: stz SN+1,x
 dex
 bpl :-
 ldy #0
@b: lsr
 bcc :+
 pha
 ldx TC,y
 lda SN,x
 ora TL,y
 sta SN,x
 lda SN+1,x
 ora TH,y
 sta SN+1,x
 pla
: iny
 cpy #5
 bne @b
 rts
; A/X = quien da la fila siguiente. zy = fila de arriba, zh filas, zsy veces cada una, celdas 1..zce (la 0 es la columna zco-1)
sello0: ldx #11
: stz SN-1,x
 dex
 bpl :-
 rts
sello: sta @nu+1
 stx @nu+2
 jsr sello0
 lda zh
 ldy zsy
: dey
 beq :+
 clc
 adc zh
 bra :-
: sta zn
 ldx #1
 stx zrc
 ldy #$5D          ; estilo 1: en negro
 lda zst
 lsr
 bcs :+
 ldy #$3C
: sty @pe
 lsr
 jcc @f
 inc zn            ; con contorno, una fila mas por arriba y otra por abajo
 inc zn
 dec zy
 ldx #29+12
: stz SR,x
 dex
 bpl :-
 stz zan
 lda #$45         ; neon: la mascara se queda; con contorno negro, se borra
 cpy #$5D
 bne :+
 lda #$24
: sta @ei
 lda #$10         ; la celda 0 solo hace falta si el dibujo empieza justo en la 1: bpl o bne
 ldx zsh
 beq :+
 lda #$D0
: sta @b1
 sta @b2
 sta @b3
@f: dec zrc
 bne @g
 lda zsy
 sta zrc
 lda zh
 bne :+
 jsr sello0
 bra @g
: dec zh
@nu: jsr $FFFF
@g: lda zst
 and #2
 bne @h
 jsr saca
 bcs @n
@p: lda SN,x
 beq :+
 cpy #40
 bcs :+
 ora (zfp),y
@pe: eor SN,x
 sta (zfp),y
: dey
 dex
 bpl @p
 bra @n
@h: ldx zce         ; ensancha un punto a cada lado, y al anillo de tres filas
 txa
 clc
 adc zan
 tay
@e: lda SN-1,x
 asl
 asl
 lda SN,x
 rol
 ora SN,x
 sta z0
 lda SN+1,x
 lsr
 lda SN,x
 bcc :+
 ora #$80
: lsr
 ora z0
 and #$7F
 sta SR,y
 dey
 dex
@b1: bpl @e
 jsr saca
 bcs @m
@o: cpy #40
 bcs :+
 lda SR,x
 ora SR+10,x
 ora SR+20,x
 sta z0
 ora (zfp),y
@ei: eor z0
 eor SC,x
 sta (zfp),y
: dey
 dex
@b2: bpl @o
@m: ldx zce
: lda SN,x
 sta SC,x
 dex
@b3: bpl :-
 lda zan
 clc
 adc #10
 cmp #30
 bcc :+
 lda #0
: sta zan
@n: inc zy
 dec zn
 jne @f
 rts
saca: ldx zy        ; fila zy: X = ultima celda, Y = su columna; C=1 si cae fuera
 cpx #160
 bcs :+
 jsr dirx
 ldx zce
 txa
 dec
 adc zco           ; C=0
 tay
 clc
: rts
; --- cielo: x, y, ancho, alto. Degradado segun la hora, y estrellas ---
o_cielo: jsr rxy   ; (de la fila 0 a la y solo avanza el degradado)
 lda zyb
 inc
 sta zn
 ldy zhor
 lda ci_d,y
 sta z4
 stz zlv+1
 stz zd
 stz zd+1
 stz zg
 lda #$FF
 sta zcc
 lda #$80
 sta zsl
 lda ci_l,y
 sta zlv
 lsr
 lsr
 jsr grises
 jsr abre8
 jsr tramo
 stz zy
@f: lda zy
 cmp zyt
 bcc :+
 jsr fily
: clc
 lda zd
 adc z4
 sta zd
 bcc :+
 inc zd+1
 clc
: lda zlv+1
 adc zd
 sta zlv+1
 lda zlv
 adc zd+1
 bcc :+
 lda #255
: sta zlv
@m: lda zlv         ; de una fila a otra solo cambia algun punto de la trama
 lsr
 lsr
 cmp zlc
 bcc @n
 beq @n
 jsr mas
 jsr abre
 bra @m
@n: inc zy
 dec zn
 bne @f
 lda zyt
 bne @r
 ldy zhor
 ldx ci_e,y
 beq @r
@e: phx
 jsr azar
 sta zl            ; (zl+1 = 0)
 jsr azar
 and #63
 tax
 jsr dirx
 stz zl+1
 ldx #zl
 jsr colm
 tay
 lda bitt,x
 ora (zfp),y
 sta (zfp),y
 plx
 dex
 bne @e
@r: rts
ci_l: .byte 0,0,150      ; gris de arriba, curva y estrellas de cada hora
ci_d: .byte 3,7,4
ci_e: .byte 50,20,0
; --- ciudad al fondo: x, y de la base, ancho (de 2 en 2 puntos), alto maximo. Los muebles 0-3 son las torres ---
o_ciudad: jsr lep
 lda zyt
 sta zd+1
 jsr byt
 sta z4           ; ancho que queda
 jsr byt
 sta zd
@e: jsr azar
 and #3
 tax
 lda anch,x
 cmp z4
 bcc :+
 lda z4
: sta z5
 asl
 dec
 clc
 adc zxl
 sta zxr
 lda zxl+1
 adc #0
 sta zxr+1
 jsr azar
 ldx zd
 jsr mul
 adc #5
 eor #$FF
 sec
 adc zd+1
 and #$FC          ; el tejado, a dos filas de las luces de la trama
 ora #2
 sta zyt
 lda zd+1
 sta zyb
 jsr azar          ; dos torres de noche y dos de dia
 and #1
 ldx zhor
 cpx #2
 bcc :+
 ora #2
: jsr muebl2
 ldx #1            ; la siguiente, pegada
: lda zbx+2,x
 sta zxl,x
 dex
 bpl :-
 inc zxl
 bne :+
 inc zxl+1
: sec
 lda z4
 sbc z5
 sta z4
 cmp #4
 bcs @e
 rts
anch: .byte 4,8,8,12
; --- mar: y, alto, columna del reflejo (0-39; 99 = no hay) ---
o_mar: stz zxl     ; de lado a lado
 stz zxl+1
 lda #<279
 sta zxr
 lda #>279
 sta zxr+1
 jsr byty
 sta zy
 jsr byt
 sta zn
 jsr byt
 sta z1
 ldx zhor
 lda marf,x        ; agua negra; de dia, gris
 jsr ponpat
 stz zg
 jsr tramo
 stz z4
 lda #1
 sta z3           ; crestas cada 3 filas
@f: jsr fily
 dec z3
 bne @g
 lda #3
 sta z3
 ldy #39
@c: jsr azar
 and #7
 jsr @p
 dey
 bpl @c
@g: lda z4          ; el reflejo, cada vez mas ancho: filas alternas, rayas largas
 lsr
 bcc @n
 lsr
 inc
 sta z2
 clc
 adc z1
 tay
@r: jsr azar
 and #7
 ora #8
 jsr @p
 dey
 tya
 clc
 adc z2
 cmp z1
 bcs @r
@n: inc zy
 inc z4
 dec zn
 bne @f
 rts
@p: cpy #40
 bcs :+
 tax
 lda olas,x
 ora (zfp),y
 sta (zfp),y
: rts
marf: .byte 0,0,4
olas: .byte $00,$1C,$00,$70,$03,$00,$3E,$00, $7F,$3E,$7E,$7F,$1F,$7C,$3F,$7F
mizq: .byte $FF,$FE,$FC,$F8,$F0,$E0,$C0   ; con el bit 7, para que lo que hubiera antes no lo deje puesto
mder: .byte $81,$83,$87,$8F,$9F,$BF,$FF
bitt: .byte 1,2,4,8,16,32,64,128
escfin:
.include "escenas_datos.inc"
.assert *<=$6000,error,"las escenas no caben"
.endscope
escena=ESC::escena
