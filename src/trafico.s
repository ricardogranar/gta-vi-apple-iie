; ===== OBJETOS DE LA CARRETERA: aparicion, movimiento, choques y dibujo de los coches =====
; Ranuras: 0-3 moles o postes de fuera, 5 y 6 postes del borde (impares a la izquierda), 4 y 7 coches.
; Coches (ok=3): otyp 0 deportivo, 1 taxi, 2 furgoneta, 3 patrulla, 4 barrera de control, 5 puerta de paso. ox: posicion
; lateral en 1/64 del medio ancho de la carretera (32 = centro de un carril); ov: velocidad, como spd.
; Todo va por "campos": oz cambia con la diferencia de velocidades. Un coche que se queda atras no desaparece de golpe: sale
; por abajo (pbaj filas); y si se va mas despacio que el, llega por detras y asoma por abajo.
; El segmento COCHE2 es codigo que solo se usa al volante; en esta copia esta en la memoria principal por falta de sitio.
NCA=4              ; ranura del primer coche (trafico, objetivo de mision o barrera)
NCB=7              ; y del segundo (patrulla cuando adelanta, puerta de paso o mas trafico)
PATRULLA=3
BARRERA=4
PUERTA=5
NTR=48             ; tramos del anillo
BAJO=29            ; filas para esconderse del todo por abajo
.bss
ov: .res NOBJ
ozf: .res NOBJ     ; fraccion de oz
pbaj: .res NOBJ    ; filas que asoman por debajo de la pantalla
oxt: .res NOBJ     ; carril al que va
fct: .res 1        ; contador de fotogramas
csg: .res 1        ; campos del segundo en curso
tick: .res 1       ; 1 en el fotograma en que se cumple un segundo
.segment "COCHE"
; velocidad de cada tipo y sorteo por distrito
ovt: .byte 33,27,22,40,0,0
kcoc: .byte 0,1,1,2,1,0,1,2
 .byte 0,0,1,0,0,1,0,2
 .byte 2,2,0,2,1,2,2,0
 .byte 1,0,1,2,1,0,2,1
 .byte 0,2,1,0,2,0,1,0
 .byte 0,1,0,2,0,0,1,2
kden: .byte 3,7,7,7,15,15  ; segundo coche: 1 de cada tantos sorteos
; adornos de cada distrito: 8 para las ranuras 0-3 y 4 para las del borde. Bit 7: poste; $FF: nada
P_=$80
NADA=$FF
kador: .byte 0,1,0,2, 10,1,0,2,         P_,P_,P_+3,P_
 .byte 3,P_+1,2,P_+1, 11,P_+1,3,NADA,   P_+1,P_+1,P_,P_+1
 .byte 4,5,4,8, 5,4,NADA,5,             P_,P_,P_+3,NADA
 .byte 6,7,6,P_+1, 7,NADA,9,6,             P_+1,P_,P_+1,P_+3
 .byte P_+2,8,P_+2,NADA, 10,P_+2,8,P_+2, P_+2,P_+2,P_+3,P_+2
 .byte P_+5,NADA,P_+5,NADA, P_+5,9,P_+5,NADA, P_,P_,P_,P_
kbaj: .byte 4,8,P_+3,NADA, 4,P_+3,8,NADA, P_+3,NADA,P_+3,NADA ; los que no pasan del horizonte (cambio de distrito)
kcur: .byte 0,0,2,0,<-3,0,2,0           ; curva de cada tramo: el caracter de cada distrito
 .byte 1,2,2,1,<-1,<-2,<-1,0
 .byte 3,<-3,0,4,0,<-4,2,0
 .byte <-3,3,<-4,2,4,<-2,3,0
 .byte 0,0,0,0,1,1,0,0
 .byte 4,3,<-3,<-4,<-2,3,1,0
carril: .byte 32,<-32,0,<-32
; adorno nuevo en la ranura X, al fondo (conserva X)
nacer: jsr random
 ldy pte
 cpy #1
 beq @bj
 cpy #2
 beq @bj
 sta t1
 ldy dis
 lda pte          ; detras del viaducto ya es el distrito siguiente
 beq :+
 ldy dsig
: tya
 asl
 asl
 sta t0
 asl
 adc t0            ; *12
 sta t0
 lda t1
 jsr @cual
 clc
 adc t0
 tay
 lda kador,y
 bra @p
@bj: jsr @cual
 tay
 lda kbaj,y
@p: cmp #NADA
 bne :+
 stz ok,x
 bra @k
: tay
 and #$7F
 sta otyp,x
 lda #4
 cpy #$80
 bcs @t
 txa
 and #1
 eor #1
 inc               ; impar: izquierda (1); par: derecha (2)
@t: sta ok,x
@k: lda rnd
 and #15
 eor #$FF
 sta oz,x
 rts
@cual: cpx #4      ; ranuras 0-3: uno de 8; las del borde, uno de los otros 4
 bcc :+
 and #3
 ora #8
 rts
: and #7
 rts
; coche nuevo del trafico en la ranura X (conserva X)
nacoche: lda #3
 sta ok,x
 stz avr,x
 stz ozf,x
 stz pbaj,x
 jsr random
 and #7
 sta t0
 lda dis
 asl
 asl
 asl
 ora t0
 tay
 lda kcoc,y
 sta otyp,x
 tay
 lda ovt,y
 sta ov,x
 jsr random
 and #3
 tay
 lda carril,y
 sta ox,x
 sta oxt,x
 lda rnd
 lsr
 lsr
 ora #$C0
 sta oz,x
 lda spd          ; despacio, el trafico te alcanza: llega por detras
 cmp ov,x
 bcs :+
 stz oz,x
 lda #BAJO-1
 sta pbaj,x
 lda px            ; por el lado contrario
 asl
 lda #<-32
 bcc @l
 lda #32
@l: sta ox,x
 sta oxt,x
: rts
; mover todo (lo llama restore al empezar el fotograma)
objmov: inc fct
 stz tick
 lda csg
 clc
 adc campos
 cmp #50
 bcc :+
 sbc #50
 inc tick
: sta csg
 ldx #NOBJ-1
@m: cpx #NCA
 beq @co
 cpx #NCB
 beq @co
 lda oz,x         ; quietos: se acercan lo que se avanza
 sec
 sbc t2
 sta oz,x
 bcs @nx
 jsr nacer
@nx: dex
 bpl @m
 rts
@co: lda ok,x
 bne @c1
 cpx #NCB
 bne :+
 lda pst          ; la quiere la patrulla
 cmp #PJUNTO
 bcs @nx
 lda ctl          ; o hay un control: por ahi se pasa
 bne @nx
:
 lda fct          ; ranura libre: a veces, otro coche
 and #15
 bne @nx
 jsr random
 ldy dis
 and kden,y
 bne @nx
 jsr nacoche
 bra @nx
@c1: jsr ocoche
 MRELOJ #25
 bra @nx
; el coche X se mueve segun la diferencia de velocidades. C=1: se ha quedado atras del todo
rel: lda spd
 sec
 sbc ov,x
 php
 bcs :+
 eor #$FF
 inc
: sta t0
 ldy campos
 lda kav,y
 jsr mul8
 sta t0
 plp
 bcc @al
 lda ozf,x         ; se acerca
 sec
 sbc t1
 sta ozf,x
 lda oz,x
 sbc t0
 sta oz,x
 bcs @no
 eor #$FF          ; y se mete por debajo: 3 filas por unidad
 inc
 sta t0
 asl
 adc t0
 clc
 adc pbaj,x
 sta pbaj,x
 stz oz,x
 cmp #BAJO
 rts
@al: lda ozf,x
 clc
 adc t1
 sta ozf,x
 bcc :+
 inc t0
: lda pbaj,x
 beq @up
 sta t1
 lda t0
 asl
 adc t0
 sta t0
 lda t1
 sec
 sbc t0
 bcs :+
 lda #0
: sta pbaj,x
@no: clc
 rts
@up: lda oz,x
 clc
 adc t0
 bcc :+
 lda #255
: sta oz,x
 clc
 rts
; un coche del trafico
ocoche: cpx #NCB
 bne :+
 lda pst          ; la patrulla que adelanta va por su cuenta (policia.s)
 cmp #PJUNTO
 jcs patrullero
: jsr rel
 jcs odetras
 lda oz,x
 cmp #255
 bne :+
 jsr objmio        ; (el coche marcado no: espera alli)
 beq :+
 lda otyp,x
 cmp #BARRERA
 bcs :+
 jmp nacoche       ; se ha ido por delante
: lda otyp,x
 cmp #BARRERA
 bne :+
 lda ctl           ; valla rota: desaparece a lo lejos
 cmp #3
 bcc :+
 lda oz,x
 cmp #60
 bcc :+
 jsr ctfin
 jmp nacoche
: jsr objmio        ; el coche marcado de un objetivo huye
 bne :+
 jsr objvel
 bra @vo
: ldy otyp,x
 lda avr,x         ; tras un golpe vuelve a su velocidad; averiado, se para
 bne :+
 lda ovt,y
 bra :++
: lda #0
:
@vo: cmp ov,x
 beq @v
 bcs :+
 dec ov,x
 bra @v
: inc ov,x
@v: cpy #1         ; los taxis cambian de carril
 bne @l
 lda fct
 and #31
 bne @l
 jsr random
 and #3
 tay
 lda carril,y
 sta oxt,x
@l: lda oxt,x
 sec
 sbc ox,x
 beq ochoca
 bmi :+
 inc ox,x
 bra ochoca
: dec ox,x
; choque con el jugador: a la altura del coche y a menos de 22 de lado. C=1 si ha chocado
ochoca: lda inmune
 beq :+
 dec inmune
 clc
 rts
: lda oz,x
 cmp #9
 bcs @r
 lda pbaj,x
 cmp #14
 bcs @r
 jsr olado
 ldy otyp,x
 cpy #PUERTA
 beq @pu
 cpy #BARRERA
 bne :+
 ldy ctl
 cpy #3            ; ya esta rota
 beq @r
 sec
 sbc #11           ; las vallas son mas anchas
 bcc choque
: cmp #23
 bcc choque
@r: clc
 rts
@pu: jsr objpuerta
 clc
 rts
; A = distancia lateral entre el jugador y el coche X (sin signo); t3 = la misma con signo (positivo: el coche va a la derecha)
olado: lda ox,x
 jsr aancho
 sec
 sbc px
 sta t3
 bpl :+
 eor #$FF
 inc
: rts
; A = posicion en 1/64 del medio ancho -> unidades de px. Conserva X
aancho: pha
 bpl :+
 eor #$FF
 inc
: asl
 asl
 sta t0
 lda hw+74
 jsr mul8
 sta t0
 pla
 bmi :+
 lda t0
 rts
: lda #0
 sec
 sbc t0
 rts
; y al reves: A = unidades de px -> 1/64 del medio ancho (tope 63)
apx: pha
 bpl :+
 eor #$FF
 inc
: asl
 sta t0
 ldy dis
 lda kox,y
 jsr mul8
 cmp #64
 bcc :+
 lda #63
: sta t0
 pla
 bmi :+
 lda t0
 rts
: lda #0
 sec
 sbc t0
 rts
; choca con el coche X: sale despedido hacia delante, y tu, hacia el otro lado
choque: lda spd
 clc
 adc #8
 sta ov,x
 lda #10
 sta oz,x
 stz pbaj,x
 lda otyp,x
 cmp #BARRERA      ; la valla sale volando y ya no cuenta (antes se paraba delante y se volvia a chocar con ella)
 bne :+
 lda #60
 sta ov,x
 lda #3
 sta ctl
: lda spd
 cmp #12           ; un roce a poca velocidad no hace dano
 bcc @r
 lsr
 sta spd
 lda #8
 sta crash
 jsr rchapa
 jsr objdado    ; a un objetivo se le embiste sin hacerse dano
 bcs :+
 jsr golpe
: lda otyp,x
 cmp #BARRERA
 bne :+
 jsr golpe         ; la barrera, el doble
: lda t3
 bmi @de
 lda px
 sbc #4
 bra @s
@de: lda px
 clc
 adc #4
@s: jsr ponpx
@r: sec
 rts
; px = A, sin salirse
ponpx: sta px
 bmi @n
 cmp pxl
 bcc @r
 lda pxl
 bra @s
@n: eor #$FF
 inc
 cmp pxl
 bcc @r
 lda pxl
 eor #$FF
 inc
@s: sta px
@r: rts
; un golpe mas; al pasar del limite el coche queda para el desguace (fisica.s: casi no anda)
golpe: ldy tipoc
 lda hits
 cmp tagu,y
 bcs @r
 inc hits
 lda hits
 inc
 cmp tagu,y
 lda #MGOLPE
 bcc @r
 beq :+
 lda #MROTO
: sta mmsg
 lda #40
 sta mtmr
@r: rts
; --- dibujo de un coche: X = obj ---
traffic: lda otyp,x
 sta typ
 lda idx
 cmp #2
 bcc @f
 lda typ
 asl
 asl
 adc typ
 ldy idx
 adc tcsel,y      ; tipo*5 + tamano
 pha
 lda tcsel,y
 tay
 lda scw,y
 sta sw
 lda sch,y
 sta t1
 lda pte          ; mientras cambia el horizonte, nada por encima de el
 beq :+
 lda idx
 cmp t1
 bcc @f1
: ply
 lda spcl,y
 sta sp0
 lda spch,y
 sta sp0+1
 lda ox,x          ; posicion lateral: ox * medio ancho / 64
 bpl :+
 eor #$FF
 inc
: asl
 asl
 sta t0
 lda t1
 pha
 ldy idx
 lda hw,y
 jsr mul8
 sta t0
 pla
 sta t1
 lda ox,x
 bmi @iz
 lda cen,y
 clc
 adc t0
 bcs @f
 bra @x
@iz: lda cen,y
 sec
 sbc t0
 bcs @x
@f: rts
@f1: pla
 rts
@x: tay
 lda sw
 lsr
 sta tc
 lda colT,y
 bpl :+
 lda #<-3          ; se sale por la izquierda (la tabla no baja de 0)
: sec
 sbc tc
 sta ca
 lda idx
 clc
 adc #HOR
 sec
 sbc t1
 clc
 adc pbaj,x
 cmp #158
 bcs @f
 sta top
 clc
 adc t1
 cmp #161
 bcc :+
 lda #160
: sta bot
 lda ca
 clc
 adc sw
 sta cb
 lda typ
 cmp #BARRERA
 bne @una
 lda sw            ; la barrera son dos, una al lado de la otra
 lsr
 eor #$FF
 sec
 adc ca
 sta ca
 lda sp0
 pha
 lda sp0+1
 pha
 lda ca
 pha
 lda t1
 pha
 jsr @una
 pla
 sta t1
 clc
 adc top
 cmp #160
 bcc :+
 lda #160
: sta bot
 pla
 clc
 adc sw
 sta ca
 clc
 adc sw
 sta cb
 pla
 sta sp0+1
 pla
 sta sp0
 ldx obj
 bra @una
@una: lda ca
 pha
 bpl :+
 stz ca
: lda #0
 jsr toca
 pla
 sta ca
 lda t1
 sta t0
 stz em
 cpx #NCB          ; patrulla fuera de juego: parpadea
 bne :+
 lda pst
 cmp #PFUERA
 bne :+
 lda fct
 and #4
 beq :+
 lda #$7F
 sta em
: MRELOJ #21
 jsr blit
 bcs @r
 CAMPO
 lda typ          ; luces de la policia
 cmp #PATRULLA
 bne @an
 lda idx
 cmp #20
 bcc @an
 jsr luces
@an: lda top
 pha
 sta t0
 lda bot
 sta t1
 cmp #HOR+1
 bcc @ci          ; asoma por encima del horizonte
 lda top
 cmp #HOR
 bcc @ci
 jsr anota
 bra :+
@ci: jsr mark
: pla
 sta top
@r: rts
; luces: dos celdas del techo, una encendida y otra no
luces: lda idx
 lsr
 lsr
 lsr
 lsr
 inc
 sta t0           ; alto
 lda ca
 bne :+
 lda cb           ; blit deja ca a 0 si la patrulla asoma por la izquierda: su columna de verdad
 inc
 sec
 sbc sw
: sta t1
 lda sw
 lsr
 clc
 adc t1
 tay
 beq @r
 bmi @r
 cpy #40
 bcs @r
 dey
 ldx top
@l: cpx bot
 bcs @r
 jsr laddr
 lda fct
 and #4
 beq :+
 lda #$7F
: sta (dp),y
 eor #$7F
 iny
 sta (dp),y
 dey
 inx
 dec t0
 bne @l
@r: rts
