; ===== CONDUCCION: velocidad, direccion y avance =====
; Todo va por campos (1/50 s): cada magnitud se multiplica por "campos", lo que ha durado el fotograma anterior.
; Velocidad en unidades de 4 km/h; posicion lateral px en unidades de 2 pixeles junto al coche; 256 de avance = un tramo.
.bss
spf: .res 1        ; fracciones de spd, px y avance
pxf: .res 1
avf: .res 1
nif: .res 1        ; fraccion del turbo
pxl: .res 1        ; hasta donde se puede salir (depende del ancho de la carretera)
LENTO=20          ; lo que anda un coche destrozado
.segment "COCHE"
; por tipo de coche: punta, punta con turbo, aceleracion (1/256 por campo), agarre, golpes que aguanta
tcap: .byte 48,42,37,50
tcat: .byte 62,54,47,62
tace: .byte 57,44,30,60
tagr: .byte 57,50,38,55
tagu: .byte 6,7,10,8
; A = t0 * A (parte alta); t1 = parte baja
mul8: sta t1
 lda #0
 lsr t1
.repeat 8          ; (desenrollado: se usa unas diez veces por fotograma)
 bcc *+5
 clc
 adc t0
 ror
 ror t1
.endrepeat
 rts
; dv (con signo, en 1/256 por campo) multiplicado por los campos y sumado a la velocidad: A = parte baja, Y = alta
acel: sta t0
 sty t1
 ldx campos
@l: clc
 lda spf
 adc t0
 sta spf
 lda spd
 adc t1
 sta spd
 bmi @c           ; por debajo de 0
 dex
 bne @l
 rts
@c: stz spd
 stz spf
 rts
physics: stz turb
 ldy tipoc
 lda hits         ; destrozado: ni turbo ni velocidad
 cmp tagu,y
 lda #LENTO
 bcs @gc
 lda tcap,y
 sta cap
 lda b0
 bpl @nt
 lda nit
 beq @gas
 inc turb
 lda tcat,y
 sta cap
 lda #<-46        ; el deposito dura unos 5 s
 ldx #$FF
 bra @dep
@nt: lda nit
 cmp #50
 bcs @g
 lda #26          ; y tarda 10 en llenarse
 ldx #0
@dep: sta t0
 stx t1
 ldx campos
: clc
 lda nif
 adc t0
 sta nif
 lda nit
 adc t1
 sta nit
 dex
 bne :-
 cmp #51
 bcc :+
 stz nit
: lda turb
 bne @gas
 bra @g
@gc: sta cap
@g: lda kgas
 bmi @gas
 lda jy
 cmp #60
 bcs @coast
@gas: lda spd
 cmp cap
 beq @st
 bcs @over
 ldy tipoc
 lda tace,y
 ldy turb
 beq :+
 asl              ; con turbo acelera el doble
: ldy #0
 jsr acel
 lda spd
 cmp cap
 bcc @st
 lda cap
 sta spd
 stz spf
 bra @st
@over: lda #<-57   ; se le acaba el turbo
 ldy #$FF
 jsr acel
 bra @st
@coast: lda spd
 beq @st
 lda #<-57
 ldy #$FF
 jsr acel
@st: lda jy
 cmp #200
 bcc @nb
 lda spd
 beq @nb
 lda #<-180
 ldy #>-180
 jsr acel
@nb: MRELOJ #54
 lda spd
 jeq @mv
 lsr
 lsr
 lsr
 inc              ; lateral: (vel/8+1) * agarre * campos
 sta t0
 lda campos
 jsr mul8
 lda t1
 sta t0
 ldy tipoc
 lda tagr,y
 jsr mul8
 tay
 lda jx
 cmp #90
 bcs @nl
 sec
 lda pxf
 sbc t1
 sta pxf
 sty t0
 lda px
 sbc t0
 sta px
@nl: lda jx
 cmp #166
 bcc @nr
 clc
 lda pxf
 adc t1
 sta pxf
 tya
 adc px
 sta px
@nr: lda curve     ; la curva empuja hacia fuera, mas cuanto mas deprisa
 beq @lim
 bpl :+
 eor #$FF
 inc
: sta t0
 lda campos
 jsr mul8
 lda t1
 sta t0
 lda spd
 jsr mul8
 ldy tipoc
 cpy #2           ; la furgoneta se va mas
 beq :+
 lsr
 ror t1
: tay
 bit curve
 bmi @cn
 sec
 lda pxf
 sbc t1
 sta pxf
 sty t0
 lda px
 sbc t0
 sta px
 bra @lim
@cn: clc
 lda pxf
 adc t1
 sta pxf
 tya
 adc px
 sta px
@lim: lda px
 bmi @neg
 cmp pxl
 bcc @mv
 lda pxl
 bra @edge
@neg: eor #$FF
 inc
 cmp pxl
 bcc @mv
 lda pxl
 eor #$FF
 inc
@edge: sta px     ; arcen: frena
 stz pxf
 lda spd
 cmp #14
 bcc @mv
 lda #<-171
 ldy #>-171
 jsr acel
@mv: MRELOJ #19
 lda spd       ; avance: vel/6 cada 3 campos
 sta t0
 ldx campos
 lda kav,x
 jsr mul8
 tay
 lda avf
 clc
 adc t1
 sta avf
 tya
 adc #0
 sta t2           ; avance del fotograma, en unidades enteras
 clc
 adc pos
 sta pos
 bcc :+
 jsr tramo
: lda curve
 cmp ctgt
 beq @r
 lda vfa          ; (cualquier cosa que cambie de un fotograma a otro)
 lda pos
 and #7
 cmp #6
 bcs @r
 lda curve
 sec
 sbc ctgt
 bmi :+
 dec curve
 rts
: inc curve
@r: rts
kav: .byte 14,14,28,43,57,71
; un tramo mas de carretera
tramo: lda seg
 inc
 cmp #NTR
 bcc :+
 lda #0
: sta seg
 tay
 lda kcur,y
 sta ctgt
 rts
.segment "COCHE"
