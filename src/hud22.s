; ===== FILA 22: distrito y danos del coche =====
.bss
h2d: .res 1        ; lo que hay escrito
h2g: .res 1
.segment "COCHELC"
hud22: lda dis
 cmp h2d
 bne @nom
 lda hits
 asl
 asl
 ora tipoc
 cmp h2g
 bne @dan
 rts
@nom: sta h2d
 jsr nomdis
 lda #1
 sta hcol
 lda #10
@tx: sta td
 jsr h2pg
: lda (mp)
 jsr putc
 inc mp
 bne *+4
 inc mp+1
 dec td
 bne :-
 bra h2fin
@dan: sta h2g
 lda #22
 sta hcol
 jsr h2pg
 ldy tipoc
 lda tagu,y
 sta td            ; una casilla por golpe que aguanta
 lda #10
 sta t3
 ldx #0
: lda #GBOX
 cpx hits
 bcc :+
 lda #GSTAR+1       ; como las estrellas: con rayas bajas parecian el techo de KM/H
 cpx td
 bcc :+
 lda #0
: phx
 jsr putc
 plx
 inx
 cpx #10
 bne :--
h2fin: stz pgx
 pla
 sta pg
 rts
h2pg: ply           ; pinta en las dos paginas; guarda pg debajo de la direccion de vuelta
 plx
 lda pg
 pha
 phx
 phy
 lda #$20
 sta pg
 lda #$60
 sta pgx
 lda #22
 sta hrow
 rts
hud22i: lda #$FF    ; al subir: todo de nuevo, con el rotulo fijo
 sta h2d
 sta h2g
 lda #16
 sta hcol
 lda #<s_dano
 ldy #>s_dano
 sta mp
 sty mp+1
 lda #5
 sta td
 jsr h2pg
: lda (mp)
 jsr putc
 inc mp
 bne *+4
 inc mp+1
 dec td
 bne :-
 bra h2fin
.segment "COCHELC"
