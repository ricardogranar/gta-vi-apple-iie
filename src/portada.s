; ===== PORTADA: la primera vez es la lamina que dejo el cargador en la pagina 2; al volver de una partida, una pantalla de la ciudad =====
; La lamina no esta en el almacen (docs/MEMORIA.md): empezar a jugar la borra. Todo esto se ejecuta en $2000-$3FFF, debajo de la pagina que se ve.
.segment "TITLE"
title: jsr tables
 ldx jugado
 jne @v
 lda puesto         ; Ctrl-Reset antes de jugar: la lamina sigue en la pagina 2 y lo demas ya esta en su sitio
 jne @a
: .repeat 2,I       ; recien cargado: el cargador de disco viene en el sitio de los espejos y se queda en la pila ($0100) y la pagina cero auxiliares
 lda __ESPEJOS__+I*$100,x
 sta $C009
 sta a:$0100-I*$100,x
 sta $C008
 lda __ESPEJOS__+$200+I*$100,x  ; y la ranura menuda
 sta $C005
 sta $0900+I*$100,x
 sta $C004
.endrepeat
 inx
 bne :-
: .repeat 6,I       ; MUNDO1 y MUNDO2 vienen en $F900-$FEFF y viven en $0200-$07FF; ponpie pone ahi las tablas del dibujo
 lda $F900+I*$100,x
 sta $0200+I*$100,x
.endrepeat
 inx
 bne :-
 inc puesto
 lda $04FB
 sta romb
 lda origen         ; si vino de un disco, Ctrl-Reset vuelve a arrancar de el ($03F4 a 0)
 bne @a
 lda #<otravez      ; si vino por cinta, trae a la portada, sin cargar otra vez (tibio, foot.s)
 sta $03F2
 lda #>otravez
 sta $03F3
 eor #$A5
 sta $03F4
 bra @a
@v: lda origen
 beq @a
 jsr relee          ; si el juego vino de un disco, la lamina sigue alli
 bcs :+
 stz jugado
: lda turno          ; sus buferes caen encima de las tablas de desplazamiento, y ponpie no las rehace si se viene de ir a pie
 cmp #TPIE
 bne @a
 jsr mastab
@a: ldx #7          ; la firma de la pagina 2, que la carretera borra: la lleva todo disquete que se grabe
: lda FIRMA0,x
 sta FIRMA,x
 dex
 bpl :-
 jsr ponpie         ; deja listo el turno de a pie
 lda jugado
 beq :+
 jsr palt
:
 stz pi             ; se ve la pagina 2: la primera pantalla a pie se dibuja en la 1
 stz hero
 stz np
 stz dwn
 stz dwn2
 lda $C050
 lda $C052
 lda $C057
 lda $C055
 jsr tmenu
 sta $C010
: lda $C061         ; que nada pulsado durante la carga empiece la partida
 ora $C062
 bmi :-
 jmp playtitle
; una pantalla de la ciudad al azar, con el rotulo del juego encima, en la pagina 2
palt: jsr random
 and #$3F
 cmp #33
 bcs palt
 sta t0
 ldx #5             ; los guiones de su distrito, y el suyo al compositor (como escdib, en mundo.s)
: cmp dlim,x
 bcs :+
 dex
 bra :-
: txa
 clc
 adc #T_GUI0
 tax
 jsr trozo
 lda #$FF
 sta t1             ; el coche, el que traiga
 lda t0
 ldx #XSACA
 jsr xaux
 lda #<(ESC::guiones+1)     ; numero, largo, bytes y un 0: en su sitio van las ordenes del rotulo
 sta mp
 lda #>(ESC::guiones+1)
 sta mp+1
 jsr mlee
 dec
 clc
 adc mp
 sta mp
 bcc :+
 inc mp+1
: sta $C005
 ldy #NPROT-1
: lda prot,y
 sta (mp),y
 dey
 bpl :-
 sta $C004
 jsr random         ; y la hora
 and #3
 tax
 cpx #3
 bcc :+
 ldx #0
: lda t0
 jsr escena
 lda #>afon         ; el compositor ha usado su sitio
 ldx #$20
 jsr hazfon
 stz top
 lda #MAXFIL-1
 sta bot
 stz ca
 lda #39
 sta cb
 ldx #1
 stx pi
 jsr repon
 lda #$40
 sta pg
 jmp hudclr
.include "portada_assets.inc"
.assert ESC::guiones+2+250+NPROT<=$6000,error,"el rotulo de la portada no cabe detras del guion mas largo"
