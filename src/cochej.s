; ===== EL COCHE QUE SE CONDUCE: cuatro tipos (tipoc) =====
; El dibujo (tools/coches.py: 36 filas de 10 celdas y la silueta, sin comprimir) viene con este turno. Con el se rellena cda, la
; tabla de src/coche.s, y se genera el codigo que lo pinta (hasta 1647 octetos, la furgoneta). Ese codigo se reparte en dos trozos:
; $D000-$D5BF, donde a pie estan las parejas y las primeras imagenes de los personajes, y pct. Lo que hay alli no esta en el almacen: al traer
; este turno se guarda en la auxiliar (guardlc) y antes de traer el de a pie se devuelve (devuelc). Los llama turnos.s.
pcdraw=$D000
PCFIN=pcdraw+$5C0
SOMB=$5B00         ; auxiliar: cinco paginas detras de AUXCOCHE; el resto, en SOMC (a pie, lo que tapan las cajas)
SOMC=cguarda
.segment "COCHELC"
guardlc: sta $C005
 ldx #0
:
.repeat 5,I
 lda pcdraw+I*$100,x
 sta SOMB+I*$100,x
.endrepeat
 inx
 bne :-
: lda pcdraw+$500,x
 sta SOMC,x
 inx
 cpx #<PCFIN
 bne :-
 sta $C004
 rts
devuelc: sta $C003
 ldx #0
:
.repeat 5,I
 lda SOMB+I*$100,x
 sta pcdraw+I*$100,x
.endrepeat
 inx
 bne :-
: lda SOMC,x
 sta pcdraw+$500,x
 inx
 cpx #<PCFIN
 bne :-
 sta $C002
 rts
.segment "COCHE"
pct=TLC+$4E4        ; detras de las tablas de motor.s, hasta $FEFF (284 bytes)
gencar: lda #<cda        ; todo transparente: 10 celdas a 0 y 10 mascaras a $7F por fila
 sta dp
 lda #>cda
 sta dp+1
 ldx #39
@v: ldy #19
: lda #0
 cpy #10
 bcc :+
 lda #$7F
: sta (dp),y
 dey
 bpl :--
 jsr cda20
 phx
 jsr gcampo
 plx
 dex
 bne @v
 lda #<(cda+20)   ; la primera fila se queda vacia
 sta dp
 lda #>(cda+20)
 sta dp+1
 ldx tipoc
 lda cjl,x
 sta sp0
 clc
 adc #<360
 sta mp
 lda cjh,x
 sta sp0+1
 adc #>360
 sta mp+1
 ldx #0
@f: phx
 jsr gcampo
 plx
 ldy #9         ; celdas
: lda (sp0),y
 sta (dp),y
 dey
 bpl :-
 txa
 tay
 lda (mp),y       ; silueta: primer y ultimo punto (columna*8+bit)
 sta t0
 iny
 lda (mp),y
 sta t1
 cmp t0
 bcc @n           ; fila vacia
 lsr
 lsr
 lsr
 clc
 adc #10
 sta t2           ; ultima columna
 lda t0
 lsr
 lsr
 lsr
 clc
 adc #10
 tay
 phy
 lda #0
: sta (dp),y
 iny
 cpy t2
 bcc :-
 beq :-
 lda t1
 and #7
 tay
 lda pmr,y        ; a la derecha del ultimo
 eor #$7F
 ldy t2
 sta (dp),y
 lda t0
 and #7
 tay
 lda pml,y        ; a la izquierda del primero
 eor #$7F
 ply
 ora (dp),y
 sta (dp),y
@n: clc
 lda sp0
 adc #10
 sta sp0
 bcc :+
 inc sp0+1
: jsr cda20
 inx
 inx
 cpx #72
 bne @f
; codigo: por fila, jsr pcline y solo las celdas que se ven
 lda #<(cda+20)
 sta sp0
 lda #>(cda+20)
 sta sp0+1
 stz dp
 lda #>pcdraw
 sta dp+1
 lda #36
 sta t3
@g: jsr gcampo
 lda dp+1       ; se acaba el trozo? (la fila mas larga ocupa 60 octetos)
 cmp #>PCFIN
 bne @h
 lda dp
 cmp #<(PCFIN-63)
 bcc @h
 lda #$4C
 jsr @e
 lda #<pct
 jsr @e
 lda #>pct
 jsr @e
 lda #<pct
 sta dp
 lda #>pct
 sta dp+1
@h: lda #$20
 jsr @e
 lda t3           ; el reloj de la musica, cada dos filas; en la 15 por abajo, ademas, mira (ritmo.s)
 cmp #15
 bne :+
 lda #<pcmira
 ldx #>pcmira
 bra :++
: lsr
 lda #<pcline
 ldx #>pcline
 bcs :+
 lda #<pclin2
 ldx #>pclin2
: jsr @e
 txa
 jsr @e
 stz t0           ; columnas pendientes de avanzar
 lda #$FF
 sta t1           ; valor que hay en A
 ldy #0
@c: phy
 lda (sp0),y
 sta t2
 tya
 clc
 adc #10
 tay
 lda (sp0),y
 cmp #$7F
 beq @sig         ; no se ve
 pha
 ldx t0
 beq :++
: lda #$C8        ; iny
 jsr @e
 dex
 bne :-
: stx t0
 pla
 bne @mas
 lda t2           ; celda opaca
 cmp t1
 beq @sta
 sta t1
 lda #$A9
 jsr @e2
 bra @sta
@mas: ora #$80
 pha
 lda #$B1         ; lda (dp),y / and #mascara / [ora #dibujo]
 jsr @e
 lda #dp
 jsr @e
 lda #$29
 jsr @e
 pla
 jsr @e
 lda #$FF
 sta t1
 lda t2
 beq @sta
 lda #$09
 jsr @e2
@sta: lda #$91
 jsr @e
 lda #dp
 jsr @e
@sig: MRELOJ #12
 inc t0
 ply
 iny
 cpy #10
 bne @c
 clc
 lda sp0
 adc #20
 sta sp0
 bcc :+
 inc sp0+1
: dec t3
 jne @g
 lda #$60
@e: sta (dp)
 inc dp
 bne :+
 inc dp+1
: rts
@e2: jsr @e
 lda t2
 bra @e
pml: .byte $7F,$7E,$7C,$78,$70,$60,$40   ; (las de horizonte.s estan en la auxiliar)
pmr: .byte $01,$03,$07,$0F,$1F,$3F,$7F
gcampo: lda fmode   ; al cambiar de coche en marcha la musica sigue (al subir, todavia no ha empezado)
 beq :+
 jmp mcampo
: rts
cda20: MRELOJ #20
 clc
 lda dp
 adc #20
 sta dp
 bcc :+
 inc dp+1
: rts
.segment "COCHE"
