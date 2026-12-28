; ===== CAMBIO DE DISTRITO: un viaducto con el nombre del distrito tapa el cambio de horizonte =====
; Todo ocurre sin parar el juego:
;   pte=1 (tramo 5 de cada ocho): los adornos nuevos son bajos (no pasan del horizonte); los altos se van quedando atras
;   pte=2 (tramo 6): no hay nada pintado sobre el cielo; se dibuja el horizonte nuevo en la copia auxiliar (hpaso), sobre todo
;         en el tiempo que sobra de cada fotograma (paso), y luego el rotulo
;   pte=3: llega el viaducto (dos pilares y un tablero de lado a lado). Por encima se ve el cielo viejo; por debajo, el nuevo.
;         La carretera de detras ya es la del distrito nuevo: su ancho (hw), su arcen (tx, xib y xdb) y sus adornos
;   pte=4: el tablero sale por arriba y se rellenan las filas 0..21
; "dis" es el distrito que se ve y "dsig" el siguiente (igual a dis cuando no hay cambio en marcha).
KT=63              ; altura del tablero por arriba y por abajo (1/32 de la altura de la camara)
KB=54
RETC=14            ; retrovisor: primera columna y cuantas (filas 0..20)
RETW=12
; (ROT, el rotulo del distrito, en la auxiliar: dos dibujos de 5 columnas por 7 filas)
.bss
vz: .res 1         ; distancia al viaducto
vix: .res 1        ; su linea (ytab); hasta ella, la carretera es la nueva
vto: .res 1        ; tablero en este fotograma
vbo: .res 1
vbp: .res 2        ; hasta donde llega lo que hay pintado en cada pagina
vjp: .res 2        ; parejas ya rehechas en cada pagina
vfin: .res 1       ; fotogramas que quedan para rellenar arriba
vnj: .res 1
invv: .res 1       ; cielo del distrito anterior
hpre_: .res 1      ; presupuesto minimo por fotograma (0 = horizonte terminado)
.segment "COCHE"
; una vez por fotograma, despues de mover los objetos
viamov: lda pte
 jeq @p0
 dec
 beq @p1
 dec
 jeq @p2
 dec
 jeq @p3
 lda vfin          ; pte=4
 beq :+
 dec vfin
 bne @r
 stz pte
@r: rts
: lda vbo          ; el tablero sale por arriba
 sec
 sbc #6
 sta vbo
 cmp #HF0+1
 bcs @r
 lda #HF0
 sta vbo
 lda #2
 sta vfin
 rts
@p0: lda seg       ; falta poco para el final del distrito?
 and #7
 cmp #5
 bcc @r
 lda seg
 lsr
 lsr
 lsr
 cmp dis
 bne @r            ; (el viaducto anterior se ha retrasado)
 inc
 cmp #6
 bcc :+
 lda #0
: sta dsig
 inc pte
 rts
@p1: ldx #2*NOBJ-1 ; queda algo pintado por encima del horizonte?
@a: lda obok,x
 beq :+
 lda obtp,x
 cmp #HOR
 bcc @r
: dex
 bpl @a
 lda seg
 and #7
 cmp #6
 bcc @r
 lda sn_           ; ni pendiente de borrar
 ora sn_+1
 bne @r
 inc pte
 lda #30
 sta hpre_
 ldy dsig          ; las filas 13..21 de la copia no las toca el compositor
 lda htapa,y
 ldx #0
 sta $C005
: sta AXS+13*40,x
 sta AXS+13*40+104,x
 inx
 pha
 MRELOJC #2
 pla
 cpx #0
 bne :-
 CAMPO
 sta $C004
 lda dsig
 jmp hini
@p2: lda hpre_     ; lo que falte del horizonte, aunque no sobre tiempo
 beq @lis
 jsr hpaso
 bcc @r2
 stz hpre_
@r2: rts
@lis: jsr rotulo
 inc pte
 lda #255
 sta vz
 lda #8
 sta vix
 ldy dsig
 lda dia
 sta invv
 lda htapa,y
 sta dia
 lda #HOR
 sta vbp
 sta vbp+1
 stz vjp
 stz vjp+1
 jsr txprep        ; tx, xib y xdb del distrito nuevo, en la reserva
 ldx #6            ; los pilares: las ranuras del borde
@pil: lda #4
 sta ok,x
 lda #PPILAR
 sta otyp,x
 lda #255
 sta oz,x
 dex
 cpx #5
 bcs @pil
 ldx #0            ; y la carretera de mas alla
 jmp hwn
@p3: lda vz
 sec
 sbc t2
 bcs :+
 inc pte          ; por debajo: ya es el distrito nuevo
 ldy dsig
 sty dis
 stz mfr           ; otro barrio, otro sitio: suena la frase siguiente de la cancion del coche
 stz mcal
 lda kpx,y
 sta pxl
 lda px
 jsr ponpx
 lda vix
 inc
 tax
 lda #75
 sta vix
 jsr hwn
 jmp txcam         ; las texturas nuevas pasan a ser las buenas
: sta vz
 tay
 ldx vix
 inx
 lda ytab,y
 sta vix
 jmp hwn
; ancho nuevo de las lineas X..vix
hwn: ldy dsig
@l: cpx vix
 beq :+
 bcs @r
: cpx #75
 bcs @r
 lda kan,y
 jsr anchl
 inx
 bra @l
@r: rts
; despues de "bordes": rehace en esta pagina las parejas cuyo ancho ha cambiado
banda: lda pte
 cmp #3
 bcc @r
 lda vix
 lsr
 inc               ; parejas que tienen que estar hechas
 ldy pi
 cmp vjp,y
 beq @r
 bcc @r
 sta vnj
 lda pj0,y
 clc
 adc #19
 bit cvv
 bpl *+4
 lda #$FF
 sta t2s
 lda vjp,y
@l: pha
 clc
 adc pj0,y
 tax
 ldy dosj,x
 lda cen,y
 sta ch
 lda #$80
 sta anf
 jsr bcam
 stz anf
 pla
 inc
 ldy pi
 cmp vnj
 bcc @l
 sta vjp,y
 lda #0
 sta mbj,y
@r: rts
; el tablero, despues de los objetos
viad: lda pte
 cmp #3
 jcc @r
 lda #HF0
 sta vto
 lda pte
 cmp #4
 beq @ya
 ldy vix
 lda #KT
 jsr altura
 sta vto
 ldy vix
 lda #KB
 jsr altura
 sta vbo
 lda vix           ; de cerca, que quepa el rotulo
 cmp #20
 lda #2
 bcc :+
 lda #10
: clc
 adc vto
 cmp vbo
 bcc @ya
 sta vbo
@ya: ldy pi        ; por debajo, el cielo nuevo
 lda vbp,y
 sta t1
 lda vbo
 sta vbp,y         ; (al caber el rotulo, el tablero crece: hay que apuntarlo tambien)
 cmp t1
 bcs @tab
 ldx #39
 lda vbo
 sta t0
 stz ca
 jsr skrec
@tab: ldx vto
@f: cpx vbo
 bcs @txt
 jsr laddr
 lda #0
 cpx vto           ; blanco arriba y abajo
 beq @w
 inx
 cpx vbo
 beq @w1
 dex
 bra @p
@w1: dex
@w: lda #$7F
@p: ldy #39
: sta (dp),y
 dey
 sta (dp),y
 dey
 sta (dp),y
 dey
 sta (dp),y
 dey
 bpl :-
 MRELOJC #31
 inx
 bra @f
@txt: lda vbo
 sec
 sbc vto
 sbc #9
 bcc @fin
 lsr
 adc #1
 adc vto
 sta top
 lda #<ROT
 ldy #>ROT
 ldx #15
 jsr @m
 lda #<(ROT+35)
 ldy #>(ROT+35)
 ldx #20
 jsr @m
@fin: lda vfin     ; las filas de arriba, si cambia el cielo
 beq @r
 lda dia
 cmp invv
 beq @r
 ldx #0
@h: jsr laddr
 ldy #39
 lda dia
: sta (dp),y
 dey
 cpy #RETC+RETW-1
 bne :-
 ldy #RETC-1
: sta (dp),y
 dey
 bpl :-
 MRELOJC #27
 inx
 cpx #HF0
 bne @h
 lda dia           ; la fila 21, tambien debajo del retrovisor
 ldy #RETC+RETW-1
: sta (dp),y
 dey
 cpy #RETC-1
 bne :-
@r: rts
@m: sta sp0
 sty sp0+1
 stx ca
 lda #5
 sta sw
 lda #7
 sta t0
 stz em
 jmp blit
; nombre del distrito dsig en la auxiliar: 10 letras centradas, dos mitades de 5x7 celdas
rotulo: lda dsig
 jsr nomdis
 ldx #0
@l: lda (mp)
 inc mp
 bne :+
 inc mp+1
: jsr glifo       ; sp0 = dibujo de la letra
 txa
 cmp #5
 bcc :+
 adc #35-5-1      ; C=1
: clc              ; (ROT puede caer en cualquier sitio, tambien a caballo de dos paginas)
 adc #<ROT
 sta dp
 lda #>ROT
 adc #0
 sta dp+1
 MRELOJC #16
 ldy #0
 sta $C005
@f: lda (sp0),y
 sta (dp)
 lda dp
 clc
 adc #5
 sta dp
 bcc :+
 inc dp+1
: iny
 cpy #7
 bne @f
 sta $C004
 inx
 cpx #10
 bne @l
 rts
; A = glifo -> sp0 (conserva X)
glifo: stz sp0+1
 asl
 asl
 rol sp0+1
 asl
 rol sp0+1
 clc
 adc #<fontd
 sta sp0
 lda sp0+1
 adc #>fontd
 sta sp0+1
 rts
; A = distrito -> mp = su nombre (10 letras centradas)
nomdis: sta mp
 asl
 asl
 adc mp
 asl
 adc #<dnom
 sta mp
 lda #>dnom
 adc #0
 sta mp+1
 rts
