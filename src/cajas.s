; ===== CAJAS: tres sitios por pantalla (los de la ficha escd) y lo que suelta un enemigo (la 3) =====
; La logica va en la principal (turno de a pie); acajad, que pinta en el fondo limpio, en la auxiliar.
; Van pintadas en el fondo: solo cuestan algo cuando aparecen o se cogen (cpend: a repintar en cada pagina).
; Tipos: 0 balas, 1 metralleta, 2 escopeta, 3 botiquin, 4 dinero, 5 paquete de la mision, 6 senal de "aqui" (USAR), 7 nada.
; cest: bit 7 = esta; bits 0-6 = cuenta (de 8 fotogramas) hasta que vuelve o, la 3, hasta que desaparece. tk = caja en curso
CPAQ=5
CSEN=6
CNADA=7
cguarda=$0A00+MINI-$100      ; AUXILIAR: lo que tapan las cajas (4 de 48 bytes), detras de la ranura menuda
.assert cguarda+192<=UBUF && >cguarda=>(cguarda+191),error,"la copia de las cajas no cabe"
.bss
ccol: .res 4       ; columna, fila de abajo y tipo de cada una
cfil: .res 4
ctip: .res 4
.segment "PIE"
; lo que tiene que haber ahora en el sitio tk
cquiere: jsr ensit   ; la mision manda en su pantalla
 bne @f
 lda marg
 asl
 rol
 rol
 and #3             ; COGER: ultima caja; USAR: puesto
 ldx mop
 cpx #OCOGER
 bne @u
 cmp tk
 bcc @f
 ldx tk
 lda mbit,x
 and mcaj
 beq @na
 lda #CPAQ
 rts
@u: cpx #OUSAR
 bne @f
 cmp tk
 bne @f
 lda #CSEN
 rts
@f: ldx scn
 ldy tk
 beq @0
 dey
 beq @1
 lda ctt2,x
 rts
@1: lda ctt1,x
 rts
@0: lda ctt0,x
 rts
@na: lda #CNADA
 rts
; al entrar en una pantalla: todas a la vez, en el fondo y sin nada que repintar
cajini: stz cpend
 stz cpend+1
 ldx #MOV
: stz cest,x
 dex
 bpl :-
 ldy #MOV-1
@c: sty tk
 tya
 asl
 tax
 lda escd+40,x
 beq @n
 jsr cacol
 ldy tk
 sta ccol,y
 lda escd+41,x
 sta cfil,y
 jsr cquiere
 cmp #CNADA
 beq @n
 ldy tk
 sta ctip,y
 jsr cpon
@n: ldy tk
 dey
 bpl @c
 stz cpend
 stz cpend+1
 rts
cacol: sec           ; A = x/2 de su centro -> columna de 7 puntos (el dibujo mide 3 y su centro esta a 10 puntos)
 sbc #5
 bcs :+
 lda #0
: ldy #0
: cmp #7
 bcc :+
 sbc #7
 iny
 iny
 bra :-
: cmp #2             ; 7 puntos = 3,5 mitades: a la columna mas cercana
 bcc :+
 iny
 cmp #6
 bcc :+
 iny
: tya
 rts
cajas: ldy #MOV
@c: sty tk
 lda cest,y
 beq @cu
 bpl @cu            ; no esta
 MRELOJ #9
 ldx #0
 jsr cogec
 bcc @n
 lda np
 beq @cu
 ldx #PLEN
 jsr cogec
 bcc @n
@cu: ldy tk
 cpy #MOV
 bne @fi
 lda fcnt
 and #7
 bne @n
 lda cest,y
 and #$7F
 beq @n             ; fija y en su sitio: sin cuenta
 dec
 beq @cero
 ldx cest,y
 dex
 stx cest,y
 bra @n
@cero: jsr cfuera
 bra @n
@fi: lda fcnt        ; las fijas: una por fotograma, cada 8
 and #7
 cmp tk
 bne @n
 lda escd+40        ; (sin sitio en la ficha)
 ldx tk
 beq :+
 lda escd+42
 dex
 beq :+
 lda escd+44
: cmp #0
 beq @n
 jsr cquiere
 ldy tk
 ldx cest,y
 bpl @noesta
 cmp ctip,y
 beq @n
 jsr cfuera          ; ya no toca: fuera, y la otra a la proxima vuelta
 bra @n
@noesta: cmp #CNADA
 beq @n
 cmp #CPAQ
 bcs @ya2
 cpx #2
 bcc @ya2
 dex                 ; cuenta hasta que vuelve
 txa
 sta cest,y
 bra @n
@ya2: sta ctip,y
 jsr cpon
@n: MRELOJ #2
 ldy tk
 dey
 jpl @c
nocoge: sec
 rts
cogec: lda dwn,x     ; C=0: el jugador X ha cogido la caja tk
 bne nocoge
 ldy tk
 lda ny,x
 clc
 adc #12
 sec
 sbc cfil,y
 cmp #25
 bcs nocoge
 lda ccol,y        ; de 17 puntos antes a 17 despues de su centro (7*columna+10)
 beq :+            ; (pegada al borde izquierdo)
 asl
 asl
 asl
 sec
 sbc ccol,y
 sbc #7
: sta t1
 sec
 lda nx,x
 sbc t1
 sta t1
 lda nx+1,x
 sbc #0
 bne nocoge
 lda t1
 cmp #35
 bcs nocoge
 stz t1              ; t1<>0: mas balas para el arma que ya lleva: se ven en el marcador y no se tapa el objetivo
 lda ctip,y
 cmp #CPAQ
 bcs @mis
 tay
 beq @bal
 dey
 dey
 dey
 beq @bot
 bpl @din
 tya               ; 1 metralleta, 2 escopeta: arma nueva, o mas balas para la que lleva
 clc
 adc #3
 pha               ; no se cambia de arma si la que lleva tiene mas balas que una caja
 ldy arm,x
 beq :+
 cmp arm,x
 beq :+
 lda cbal,y
 cmp bal,x
 bcs :+
 pla
 jmp nocoge
: pla
 tay
 cmp arm,x
 sta arm,x
 beq :+
 stz bal,x
 lda #EVARM        ; (solo se repinta el nombre si cambia: es lo que mas tarda)
 tsb ev
: lda bal,x
 sta t1
 clc
 adc cbal,y
 cmp #91
 bcc :+
 lda #90
: sta bal,x
 bra @yb
@bal: lda pis,x
 bne :+
 lda #EVARM        ; iba a punetazos
 tsb ev
 lda #0
: clc
 adc #12
 cmp #61
 bcc :+
 lda #60
: sta pis,x
@yb: jsr hudb
 bra @ya
@bot: lda hp,x      ; con la vida entera se queda para luego
 cmp #NVIDA
 jcs nocoge
 lda #NVIDA
 sta hp,x
 jsr hudv
 stz t1
 bra @ya
@mis: jne nocoge     ; la senal no se coge
 phx
 phy
 tya
 jsr mcaja          ; mision.s
 pla
 sta tk
 plx
 lda #SCOGE
 sta sfx
 jmp cfuera
@din: lda #EVDIN
 tsb ev
@ya: lda #SCOGE
 sta sfx
 ldy tk
 ldx ctip,y
 lda t1
 bne :+
 txa
 clc
 adc #MCAJ
 sta evm
: lda cvuel,x
 cpy #MOV
 bne cfu2
cfuera: ldy tk
 lda #1             ; las fijas, a la proxima vuelta pueden volver
 cpy #MOV
 bne cfu2
 lda #0
cfu2: sta cest,y
 jsr cdir           ; repone lo que tapaba
 lda #0
 bra cpin
cbal=*-1
 .byte 20,5          ; (solo las sueltan los que las llevan)
cvuel: .byte 62,94,94,110,94
calt: .byte 16,16,16,16,12,16,16  ; filas de cada dibujo
cbit: .byte 1,2,4,8
cpon: ldy tk
 lda #$80
 sta cest,y
 jsr cdir
 lda #1
cpin: ldx #XCAJD
 jsr xaux
 ldy tk
 lda cbit,y
 tsb cpend
 tsb cpend+1
 clc
 rts
cdir: jsr acrect    ; dp = fondo, sp0 = copia de lo que tapa, mp = dibujo, t1 = filas
 lda cicl,x
 sta mp
 lda cich,x
 sta mp+1
 lda calt,x
 sta t1
 lda tk             ; 48 bytes cada una
 asl
 adc tk
 asl
 asl
 asl
 asl
 adc #<cguarda      ; C=0
 sta sp0
 lda #>cguarda
 sta sp0+1
 stz dp+1
 lda top           ; 40*fila
 asl
 rol dp+1
 asl
 rol dp+1
 adc top           ; C=0
 bcc :+
 inc dp+1
: asl
 rol dp+1
 asl
 rol dp+1
 asl
 rol dp+1
 adc ca
 sta dp
 lda dp+1
 adc #$20
 sta dp+1
 rts
acrect: ldy tk      ; rectangulo de la caja tk; X = tipo
 ldx ctip,y
 lda ccol,y
 sta ca
 clc
 adc #2
 sta cb
 lda cfil,y
 sta bot
 sec
 sbc calt,x
 inc
 sta top
 rts
; el guardia suelta algo: botiquin si vas mal, balas si te quedan pocas, y si no, balas o dinero
suelta: lda #MOV
 sta tk
 ldx gcl
 ldy csue,x         ; la metralleta o la escopeta que llevaba
 bne @t
 ldx tgt
 ldy #3
 lda hp,x
 cmp #3
 bcc @t
 ldy #0
 lda pis,x
 cmp #7
 bcc @t
 lda rnd
 and #3
 bne @t
 ldy #4
@t: phy
 lda gx+1          ; columna = (x-10)/7, entre 1 y 36
 lsr
 lda gx
 bcc :+
 lda #255
: ldx #0
 sec
 sbc #10
 bcs @d
 lda #0
@d: cmp #7
 bcc :+
 sbc #7
 inx
 bra @d
: txa
 bne :+
 inc
: ldy #MOV-1       ; que no pise a las fijas
@k: ldx cfil,y
 cpx gy
 bne @o
 sec
 sbc ccol,y
 clc
 adc #2
 cmp #5
 bcs :+
 lda #5            ; tres columnas a su derecha
: sec
 sbc #2
 clc
 adc ccol,y
 cmp #38           ; y si ahi no cabe (la 40 ya es otra fila de la pantalla), a su izquierda
 bcc @o
 lda ccol,y
 sbc #3
@o: dey
 bpl @k
 ply
 sta ccol+MOV
 sty ctip+MOV
 lda gy
 sta cfil+MOV
 jsr cpon
 lda #$80+90
 sta cest+MOV
 rts
.segment "AUXPIE"
; A = 1: guarda lo que tapa y pinta la caja; 0: lo repone
acajad: sta $C005
 lsr
 bcs @p
@q: ldy #2
: lda (sp0),y
 sta (dp),y
 dey
 bpl :-
 jsr csig
 bne @q
 sta $C004
 rts
@p: ldy #2
: lda (dp),y
 sta (sp0),y
 lda (mp),y
 sta (dp),y
 dey
 bpl :-
 jsr csig
 bne @p
 sta $C004
 rts
csig: MRELOJ #9    ; fila siguiente; Z=1 si no quedan
 clc
 lda dp
 adc #40
 sta dp
 bcc :+
 inc dp+1
 clc
: lda mp
 adc #3
 sta mp
 bcc :+
 inc mp+1
 clc
: lda sp0
 adc #3
 sta sp0
 dec t1
 rts
.include "caja_assets.inc"
.code
.segment "AUXPIE"
; --- textos: copia el mensaje Y, completado con blancos ---
amsg: lda msl,y
 sta mp
 lda msh,y
 sta mp+1
 ldy #0
: lda (mp),y
 bmi :+
 sta mbuf,y
 iny
 cpy #38           ; nunca mas de una linea
 bcc :-
: lda #0
: cpy #38
 bcs :+
 sta mbuf,y
 iny
 bra :-
: rts
.include "aux2_assets.inc"
.code
