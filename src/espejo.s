; ===== RETROVISOR: filas 0..20, columnas RETC..RETC+RETW-1 =====
; Solo se redibuja cuando cambia lo que se ve (tamano, sitio o luces de la patrulla): una clave por pagina.
.bss
eck: .res 2        ; lo que hay pintado en cada pagina
ecn: .res 1
ecc: .res 1
ecc2: .res 2       ; columna del dibujo en cada pagina
.segment "COCHELC"
MSC=5              ; tamanos
etop: .byte 5,4,4,3,3
eesc: .byte 255,135,80,36     ; persec a partir del cual se ve de cada tamano
espini: lda #$FE
 sta eck
 sta eck+1
 rts
espejo: lda #$FF    ; nada
 ldx pst
 beq @k
 cpx #PDETRAS
 beq @d
 cpx #PFUERA
 bne @k
 lda ok+NCB        ; estrellada detras?
 bne @k0
@d: ldy #0
 lda persec
: cmp eesc,y
 bcs :+
 iny
 cpy #4
 bne :-
: sty ecn
 lda pcx           ; columna: de -4 a 4
 sec
 sbc px
 cmp #$80
 ror
 cmp #$80
 ror
 cmp #$80
 ror
 clc
 adc #4
 bpl :+
 lda #0
: cmp #9
 bcc :+
 lda #8
: sta ecc
 asl
 asl
 asl
 ora ecn
 sta t0
 lda fct           ; luces
 and #4
 asl
 asl
 asl
 asl
 asl
 ora t0
 bra @k
@k0: lda #$FF
@k: ldx pi
 cmp eck,x
 bne :+
 rts
: tay
 eor eck,x
 sta t2
 tya
 sta eck,x
 sta typ
 lda t2            ; solo han cambiado las luces?
 cmp #$80
 bne :+
 lda typ
 cmp #$FF
 beq :+
 lda ecc2,x
 sta ca
 ldx ecn
 lda pst
 cmp #PDETRAS
 jeq @luces
: stz vfu           ; (tarda: que se vuelva a mirar; ritmo.s)
 ldx #0            ; marco y carretera vacia
@f: jsr laddr
 ldy #RETC
 lda #$7F
 cpx #1
 beq @bl
 cpx #20
 beq @bl
 cpx #0
 beq @ne
 lda #$06          ; lados
 sta (dp),y
 ldy #RETC+RETW-1
 lda #$30
 sta (dp),y
 ldy #RETC+1
 lda #0
: sta (dp),y
 iny
 cpy #RETC+RETW-1
 bne :-
 cpx #8            ; la carretera que se aleja
 bcc @nx
 ldy ecl-8,x
 lda ebl-8,x
 sta (dp),y
 tya
 eor #$FF
 sec
 adc #2*RETC+RETW-1
 tay
 lda ebr-8,x
 sta (dp),y
 bra @nx
@ne: lda #0
@bl: sta (dp),y
 iny
 cpy #RETC+RETW
 bne @bl
@nx: MRELOJC #16
 inx
 cpx #21
 bne @f
 lda typ
 cmp #$FF
 jeq @r
 ldx ecn           ; la patrulla
 lda scw,x
 sta sw
 lsr
 eor #$FF
 sec
 adc #RETC+2
 clc
 adc ecc
 cmp #RETC+1
 bcs :+
 lda #RETC+1
: sta ca
 clc
 adc sw
 cmp #RETC+RETW
 bcc :+
 lda #RETC+RETW-1
 sec
 sbc sw
 sta ca
: lda etop,x
 sta top
 lda sch,x
 sta t0
 clc
 adc top
 cmp #20
 bcc :+
 lda #20
 sec
 sbc top
 sta t0
: lda spcl+PATRULLA*MSC,x
 sta sp0
 lda spch+PATRULLA*MSC,x
 sta sp0+1
 stz em
 lda pst
 cmp #PFUERA
 bne :+
 bit typ
 bpl :+
 lda #$7F
 sta em
: jsr blit
 lda ca
 ldx pi
 sta ecc2,x
 ldx ecn           ; luces alternas: medio techo encendido cada vez
@luces: cpx #2
 bcc @r
 lda elz-2,x       ; una celda a cada lado del techo
 clc
 adc ca
 sta t1
 lda elz+1,x
 clc
 adc ca
 sta t2
 lda etop,x
 inc
 tax
 jsr @luz
 inx
@luz: jsr laddr
 lda #$7F
 bit typ
 bmi :+
 ldy t1
 sta (dp),y
 ldy t2
 bra :++
: ldy t2
 sta (dp),y
 ldy t1
: lda #0
 sta (dp),y
@r: rts
elz: .byte 1,1,2, 2,3,4
ecl: .byte 19,19,18,18,18,17,17,17,16,16,15,15
ebl: .byte $08,$02,$20,$08,$01,$20,$04,$01,$10,$04,$40,$10
ebr: .byte $08,$20,$02,$08,$40,$02,$10,$40,$04,$10,$01,$04
