; ===== VOLVER A LEER LA LAMINA DE LA PORTADA DEL DISQUETE (portada.s) =====
; Si el juego vino de un disco, la lamina sigue en sus dos ultimas pistas y se vuelve a traer a la pagina 2 al salir de una partida.
; origen = pagina de la ROM de su tarjeta ($Cn; 0 = se cargo por cinta). Vale con el Disk II (lector propio, que no se cuelga si no hay disco)
; y con una tarjeta de bloques (A2Pico, SmartPort).
; Firma: 8 octetos distintos en cada version del juego (tools/pack.py). Van en los 8 ultimos de la lamina, que no se ven, y en $03F8 con las
; tablas de las misiones: si lo que llega del disco trae otros, no es el nuestro.
; Trabaja en $0900-$13FF, encima de las tablas de desplazamiento de a pie: title las rehace despues (mastab, o ponpie si se viene del coche).
RCR=$0900          ; los 86 nibbles de 2 bits del sector, tal como llegan
RCS=$0A00          ; los 256 de 6 bits
RDEC=$0B00         ; nibble -> valor
RTEN=$0C00         ; sectores leidos de esta pista
RMAL=RTEN+16      ; bit 7: algo ha ido mal
RPG=RTEN+17
RVEC=RTEN+18
RSAL=$0D00         ; copia de la pagina cero y de $0200-$07FF (la tarjeta de bloques escribe en unas pocas de esas)
FIRMA=$5FF8
FIRMA0=$03F8
.assert RSAL+$700<=hlo,error,"la copia pisa hlo"
rcu=gblk           ; pista en la que esta el cabezal
rdst=gblk+1        ; pagina de destino
.segment "GRABV"
; siguiente cabecera de sector de la pista gtk (o de cualquiera, si gtk es negativo): gh4 = suma, sector, pista, volumen. C=1: no aparece
.align $100
rcab: ldx gsl
@s: ldy #0
@n: iny
 bne :+
 dec gto
 beq rmal
: lda $C08C,x
 bpl :-
@c: cmp #$D5
 bne @n
: lda $C08C,x
 bpl :-
 cmp #$AA
 bne @c
: lda $C08C,x
 bpl :-
 cmp #$96
 bne @c
 ldy #3
@4: lda $C08C,x
 bpl @4
 rol
 sta g44
: lda $C08C,x
 bpl :-
 and g44
 sta gh4,y
 dey
 bpl @4
 lda gh4+2
 eor gh4
 eor gh4+1
 eor gh4+3
 bne @s
 bit gtk
 bmi :+
 lda gh4+2
 cmp gtk
 bne @s
: clc
 rts
rmal: sec
 rts
; los datos de ese sector, tal como llegan
rdat: ldy #20
@m: dey
 beq rmal
: lda $C08C,x
 bpl :-
@d: cmp #$D5
 bne @m
: lda $C08C,x
 bpl :-
 cmp #$AA
 bne @d
: lda $C08C,x
 bpl :-
 cmp #$AD
 bne @d
 ldy #0
@a: lda $C08C,x
 bpl @a
 sta RCR,y
 iny
 cpy #86
 bne @a
 ldy #0
@b: lda $C08C,x
 bpl @b
 sta RCS,y
 iny
 bne @b
@k: lda $C08C,x
 bpl @k
 sta gck
 clc
 rts
.assert (>rcab)=(>(*-1)),error,"un bucle de espera cruza pagina"
.segment "TITLE"
; C=0: la lamina esta otra vez en la pagina 2. C=1: no (sin disco, otro disco, error); la pagina 2 puede haber quedado a medias
relee: stz RMAL
 ldx #7
: stz FIRMA,x
 dex
 bpl :-
 inx
: lda $00,x
 sta RSAL,x
.repeat 6,I
 lda $0200+I*$100,x
 sta RSAL+$100+I*$100,x
.endrepeat
 inx
 bne :-
 lda origen
 sta gp+1
 stz gp
 asl
 asl
 asl
 asl
 sta gsl
 ldy #$FF
 lda (gp),y         ; $CnFF: 0 = Disk II; si no, por donde se entra a la tarjeta de bloques
 bne @bl
 jsr rdisk
 ldx gsl
 lda $C088,x        ; motor parado
 bra @fin
@bl: jsr rbloq
@fin: ror RMAL
 lda $C083
 lda $C083
 ldx #0
: lda RSAL,x
 sta $00,x
.repeat 6,I
 lda RSAL+$100+I*$100,x
 sta $0200+I*$100,x
.endrepeat
 inx
 bne :-
 ldx #7             ; es la nuestra?
: lda FIRMA0,x
 cmp FIRMA,x
 beq :+
 sta FIRMA,x
 sec
 ror RMAL
: dex
 bpl :--
 asl RMAL
 rts
; tarjeta de bloques: 16 bloques seguidos, como los pide boot.s. Su firmware puede no conservar la pagina cero
rbloq: sta RVEC
 lda origen
 sta RVEC+1
 lda $C082          ; ROM visible
 lda #$40
 sta RPG
@l: lda nucn        ; penultima pista: ocho bloques cada una
 clc
 adc #3+1
 adc nalm
 asl
 asl
 asl
 sta $46
 lda RPG
 and #$1F
 lsr
 adc $46            ; C=0: las paginas van de dos en dos
 sta $46
 stz $47
 stz $44
 lda RPG
 sta $45
 lda origen
 asl
 asl
 asl
 asl
 sta $43
 lda #1
 sta $42
 jsr @j
 bcs @r
 inc RPG
 inc RPG
 lda RPG
 cmp #$60
 bne @l
 clc
@r: rts
@j: jmp (RVEC)
; Disk II: la ultima pista ($5000), que es donde se quedo el cabezal si no se ha tocado, y la de antes ($4000)
rdisk: ldx #0        ; nibble -> valor
: ldy nibt,x
 txa
 sta RDEC,y
 inx
 cpx #64
 bne :-
 ldx gsl
 lda $C08E,x
 lda $C08C,x
 lda $C08A,x        ; unidad 1
 lda $C089,x        ; motor
 jsr ghay
 bcs @r
 lda #$80           ; de que pista viene lo que pasa por delante? Mientras coge velocidad no se entiende: hasta 1,3 s
 sta gtk
 lda #160
 sta gto
 jsr rcab
 bcs @r
 lda gh4+2
 sta rcu
 asl
 sta gph
 lda nucn
 clc
 adc #3+2
 adc nalm
 sta gtk
 lda #$50
 jsr rpis
 bcs @r
 dec gtk
 lda #$40
 jmp rpis
@r: rts
; la pista gtk a la pagina A
rpis: sta rdst
@g: lda rcu
 cmp gtk
 beq @ya
 bcs @b
 inc rcu
 jsr gpaso
 jsr gpaso
 bra @g
@b: dec rcu
 jsr @at
 jsr @at
 bra @g
@at: dec gph
 lda gph
 jmp gfase
@ya: ldx #15
: stz RTEN,x
 dex
 bpl :-
 lda #16
 sta gcnt
 lda #120           ; paciencia: unas 7 vueltas
 sta gto
@s: jsr rcab
 bcs @r
 lda gh4+1
 and #15
 tay
 lda RTEN,y
 bne @s
 jsr rdat
 bcs @mal
 lda #0             ; cada nibble va mezclado con el anterior
 tax
: ldy RCR,x
 eor RDEC,y
 sta RCR,x
 inx
 cpx #86
 bne :-
 ldx #0
: ldy RCS,x
 eor RDEC,y
 sta RCS,x
 inx
 bne :-
 ldy gck
 eor RDEC,y
 bne @mal
 lda gh4+1          ; sector fisico -> pagina, como gsrc
 and #15
 tay
 ora #$80
 sta RTEN,y
 and #15
 lsr
 bcc :+
 ora #8
: ora rdst
 sta gp+1
 stz gp
 ldy #0             ; al octeto Y le tocan los dos bits de abajo del nibble Y mod 86
@x: ldx #0
@o: lda RCS,y
 lsr RCR,x
 rol
 lsr RCR,x
 rol
 sta (gp),y
 iny
 beq @ot
 inx
 cpx #86
 bne @o
 bra @x
@ot:
 dec gcnt
 bne @s
 clc
@r: rts
@mal: dec gto
 bne @s
 sec
 rts
