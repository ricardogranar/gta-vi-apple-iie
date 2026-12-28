; ===== SERVICIOS A PIE: armeria, taller, baile, contactos y creditos =====
; actions (mundo.s) solo apunta en sper lo que ha pedido un jugador; lo atiende motor al empezar el fotograma siguiente, con el jugador 1
; en p1blk. Mientras dura el mundo esta parado y los relojes tambien. Se manejan con la palanca o con las flechas, y con dos jugadores
; vale cualquiera de los dos. ESC sale siempre.
NPAS=16            ; flechas de un baile
FPAS=12            ; fotogramas entre dos (25 por segundo: 125 por minuto)
BCOL=5             ; columna de la marca
BERR=3             ; fotogramas de margen por cada lado
.bss
vbt: .res 1        ; bit 7: boton 1 recien pulsado (cualquiera de los dos)
vdi: .res 1        ; direccion recien pulsada: 0 ninguna, 1 izquierda, 2 derecha, 3 arriba, 4 abajo
vdn: .res 1        ; la que hay puesta ahora, y la de antes
vda: .res 1
vop: .res 1        ; armeria: linea elegida
bfr: .res 1        ; baile: fotogramas que lleva
bpa: .res 1        ; flecha a la que toca
bac: .res 1        ; aciertos
bsa: .res 1        ; fotogramas que queda dando un salto
bmt: .res 1        ; octavos de fotograma que faltan para el medio golpe siguiente: el bombo y las posturas, al paso de las flechas
bmp: .res 1        ; medios golpes que lleva
bpe: .res 1        ; 1 = suena EOO: los golpes van mas separados
bdi: .res NPAS     ; las flechas (0-3)
.segment "PIE"
.include "servicios_textos.inc"
atiende: lda sper   ; 1 armeria, 2 taller, 3 baile, 4 contacto
 stz sper
 asl
 tax
 jmp (@t-2,x)
@t: .addr armeria,taller,baile,habla
; mandos de los dos jugadores: vbt y vdi, solo lo recien pulsado; kev, la tecla
mandos: stz vbt
 stz vdi
 stz vdn
 jsr input
 jsr ctl1
 jsr @u
 lda np
 beq :+
 jsr swapp
 jsr ctl2
 jsr @u
 jsr swapp
: lda vdn
 cmp vda
 beq @t
 sta vda
 sta vdi
@t: ldx #3           ; con el teclado, cada pulsacion cuenta aunque se repita la misma
 lda kev
: cmp @k,x
 beq :+
 dex
 bpl :-
 rts
: inx
 stx vdi
 rts
@k: .byte $08,$15,$0B,$0A
@u: lda act
 tsb vbt
 ldx #0
 lda jx
 cmp #60
 bcs :+
 ldx #1
: cmp #196
 bcc :+
 ldx #2
: lda jy
 cmp #60
 bcs :+
 ldx #3
: cmp #196
 bcc :+
 ldx #4
: lda jbuf
 beq :+
 stz jbuf
 ldx #3
: txa
 beq :+
 sta vdn
: rts
; borra en las dos paginas las filas t2 a t3-1, columnas t0 a t1
negro: jsr hudon
@p: ldx t2
@f: phx
 jsr vpoll
 plx
 MRELOJ #28
 jsr laddr
 ldy t1
 lda #0
: sta (dp),y
 dey
 bmi :+
 cpy t0
 bcs :-
: inx
 cpx t3
 bne @f
 lda pg
 eor #$60
 sta pg
 cmp #$20
 bne @p
 jmp hudoff
; blanca blanca en la fila X, columnas t0 a t1
blanca: jsr hudon
@p: jsr laddr
 ldy t1
 lda #$7F
: sta (dp),y
 dey
 bmi :+
 cpy t0
 bcs :-
: lda pg
 eor #$60
 sta pg
 cmp #$20
 bne @p
 jmp hudoff
; textos A (bajo), Y: fila, columna, letras, 255; otro 255 al final
rotulos: sta mp
 sty mp+1
 jsr hudon
@l: lda (mp)
 cmp #$FF
 bne :+
 jmp hudoff
: sta hrow
 ldy #1
 lda (mp),y
 sta hcol
 clc
 lda mp
 adc #2
 ldy mp+1
 bcc :+
 iny
: jsr print
 inc mp             ; print lo deja en el 255
 bne @l
 inc mp+1
 bra @l
; un campo de espera, con la linea de abajo y el marcador al dia
sespera: lda mhud
 beq :+
 stz mhud
 jsr hudpie
: lda mavt
 beq :+
 dec mavt
: lda #MMOTOR
 jsr showmsg
campo: jsr @m       ; (la musica sigue)
 bpl campo
: jsr @m
 bmi :-
 rts
@m: jsr vpoll
 lda #6
 jsr mreloj
 bit $C019
 rts
; vuelve a la pantalla: lo pulsado ya no cuenta
cierra: jsr fscene
 lda #$FF
 sta curm
 stz lpp
 lda #$80
 sta b0p
 sta b0p+PLEN
 stz kev
 stz jbuf
 stz jbuf+PLEN
 rts
; --- armeria ---
armeria: lda #6
 sta t0
 lda #33
 sta t1
 lda #26
 sta t2
 lda #110
 sta t3
 jsr negro
 ldx #28
 jsr blanca
 ldx #107
 jsr blanca
 lda #<strot
 ldy #>strot
 jsr rotulos
 stz vop
@p: jsr hudon        ; la marca
 lda #0
 sta k0
@c: lda #7
 sta hcol
 lda k0
 clc
 adc #6
 sta hrow
 lda k0
 cmp vop
 beq :+
 lda #0
 bra :++
: lda #MTDER
: jsr putc
 inc k0
 lda k0
 cmp #NART+1
 bne @c
 jsr hudoff
@l: jsr sespera
 jsr campo           ; se mira cada dos campos, como en la calle: asi kbd distingue la autorrepeticion
 jsr mandos
 jsr mtecla          ; M y R, tambien aqui
 lda kev
 cmp #$1B
 beq @fin
 lda vdi
 cmp #3
 beq @su
 cmp #4
 beq @ba
 bit vbt
 bpl @l
 lda vop
 cmp #NART
 beq @fin
 cmp #NART-1        ; el botiquin, con la vida entera, no se cobra
 bne :+
 lda hp
 ldx np
 beq @un
 and hp+PLEN        ; (NVIDA=6: 6 y 6 da 6; con menos, no)
@un: cmp #NVIDA
 bne :+
 lda #AVLLENO
 ldx #100
 jsr maviso
 bra @caro
: lda vop
 jsr mcompra
 bcs @caro
 lda #60
 jsr beep
 lda #45
 jsr beep
 lda #30
 jsr beep
 bra @l
@caro: lda #200
 jsr beep
 bra @l
@su: dec vop
 bpl @m
 lda #NART
 sta vop
 bra @m
@ba: inc vop
 lda vop
 cmp #NART+1
 bcc @m
 stz vop
@m: lda #35
 jsr beep
 jmp @p
@fin: jsr cierra
 lda #SARMAS
 jmp musa
; --- taller: pintura nueva y la policia deja de buscarte. Si no hace falta, no cobra ---
taller: lda sig
 bne @si
 lda mop
 cmp #OSERVICIO
 bne @no
 lda marg
 cmp #STALLER
 beq @si
@no: lda #MLIMP
 bra avpie
@si: lda #<efpin      ; tres pasadas de pistola de pintar
 ldy #>efpin
 jsr efecto
: jsr campo
 lda efn
 bne :-
 jsr mpinta
 lda #MPINT
avpie: sta mmsg      ; aviso corto
 lda #90
 sta mtmr
 rts
efpin: MEF RUI,9,30,0
 MEF 0,4,30,0
 MEF RUI,9,30,0
 MEF 0,4,30,0
 MEF RUI,14,30,1
 .byte 0
; --- contacto: lo que dice cuando no toca nada con el ---
habla: ldx #4
 lda scn
: cmp mcon,x
 beq :+
 dex
 bpl :-
 inx
: txa
 clc
 adc #MCON
 bra avpie
; --- baile: 16 flechas que cruzan hacia la marca, al compas de lo que suena. Cada tres aciertos te buscan una barra menos ---
; Cada golpe dura 12 fotogramas con Flower y Amanece (479 ms) y 14,75 con EOO (589 ms); la musica empieza de nuevo tres golpes antes.
baile: jsr mcalla
 lda mbuc             ; se baila con la cancion entera, en bucle; al acabar, como estuviera
 pha
 lda #1
 sta mbuc
 stz bpe
 lda mtrk
 jsr muscam
 stz rmt
 lda moff
 bne :+
 lda mtrk
 cmp #2
 bne :+
 inc bpe
: ldx #3
: stz blf,x
 dex
 bpl :-
 stz bfl
 stz bfl+PLEN
 stz t0
 lda #39
 sta t1
 stz t2
 lda #42
 sta t3
 jsr negro
 ldx #40
 jsr blanca
 lda #BCOL            ; la marca, por arriba y por abajo
 sta t0
 inc
 sta t1
 ldx #6
: jsr @r2
 cpx #10
 bne :-
 ldx #26
: jsr @r2
 cpx #30
 bne :-
 ldx #NPAS-1
@g: jsr random
 lsr
 lsr
 and #3
 sta bdi,x
 dex
 bpl @g
 stz bmt
 lda #$FF
 sta bmp
 stz bfr
 stz bpa
 stz bac
 stz bsa
 lda #MBAI
 jsr msgya
@l: jsr bpinta
 jsr mandos
 lda kev
 cmp #$1B
 jeq @fin
 cmp #'M'             ; se baila igual, con el bombo solo. Aqui solo la quita: al volver a ponerla no iria al paso de las flechas. R no hace falta
 bne :+
 lda #1
 sta moff
: ldx bpa
 cpx #NPAS
 bcs @bai             ; ya no quedan: solo el ultimo salto
 txa
 jsr bcolu            ; a cuantas columnas de la marca esta la que toca
 sec
 sbc #BCOL
 cmp #<-BERR-1
 beq @pas             ; se ha pasado
 ldy vdi
 beq @bai
 clc
 adc #BERR
 cmp #2*BERR+1
 bcs @bai             ; aun no toca: no cuenta
 dey
 tya
 ldx bpa
 cmp bdi,x
 bne @mal
 lda #9
 sta bsa
 lda #SCOGE
 sta sfx
 jsr @borra
 jsr hudon            ; una estrella
 lda #4
 sta hrow
 lda bac
 clc
 adc #12
 sta hcol
 lda #GSTAR
 jsr putc
 jsr hudoff
 inc bac
 lda bac
 cmp #3
 beq :+
 cmp #6
 beq :+
 cmp #9
 beq :+
 cmp #12
 beq :+
 cmp #15
 bne @sig
: lda sig
 beq @sig
 dec sig
 jsr hudline
 bra @sig
@mal: lda #SDANO
 sta sfx
@pas: jsr @borra
@sig: inc bpa
@bai: jsr bpose
 jsr frestore
 jsr fdraw
 jsr swap
 lda bmt             ; medio golpe: 6 fotogramas, o 7,375 con EOO
 sec
 sbc #8
 sta bmt
 bcs :+
 ldx bpe
 adc @bt,x
 sta bmt
 inc bmp
 lda bmp
 lsr
 bcs :+
 lda moff             ; sin musica, el bombo, en los enteros
 beq :+
 lda sfx
 bne :+
 lda #SPUNO
 sta sfx
: lda sfx
 beq :+
 stz sfx
 jsr suena
:
 inc bfr
 lda bpa
 cmp #NPAS
 jcc @l
 lda bsa
 jne @l
@fin: pla
 ldx moff             ; quitada mientras se bailaba: tambien se acabo el bucle, como en mtecla
 beq :+
 lda #0
: sta mbuc
 lda #148
 sta ny
 stz sfx
 lda np
 beq :+
 lda dwn2
 bne :+
 lda #IDLE
 sta nfr2
: lda #IDLE
 sta nfr
 jsr cierra
 lda bac
 cmp #3
 bcc :+
 lda #SBAILE
 jmp musa
: rts
@borra: lda bpa       ; quita la flecha que toca
 jsr bcolu
 bmi :+
 cmp #38
 bcs :+
 sta t0
 lda #<bnada
 ldy #>bnada
 jmp bflecha
: rts
@r2: phx
 jsr blanca
 plx
 inx
 rts
@bt: .byte 4*FPAS,59 ; octavos de fotograma por medio golpe: 6 fotogramas, y 7,375 con EOO (bpe)
; columna de la flecha A: una por fotograma, y llega a la marca en el golpe A+3
bcolu: sta t0
 asl
 adc t0
 asl
 asl                 ; 12 columnas entre una y otra
 ldx bpe
 beq :+
 pha
 lda t0              ; o 14,75
 asl
 adc t0
 lsr
 lsr
 clc
 adc t0
 adc t0
 adc #8              ; 3*14,75 = 36+8
 sta t0
 pla
 clc
 adc t0
: clc
 adc #BCOL+3*FPAS
 sec
 sbc bfr
 rts
; las tres que puede haber a la vista, un paso mas a la izquierda, en las dos paginas
bpinta: lda bpa
@l: cmp #NPAS
 bcs @r
 pha
 jsr bcolu
 cmp #38
 bcs @f              ; aun no asoma (ni las de detras)
 sta t0
 plx
 phx
 lda bdi,x
 asl
 adc bdi,x
 asl
 asl
 asl                 ; 24 bytes cada una
 adc #<bflec
 ldy #>bflec
 bcc :+
 iny
: jsr bflecha
 pla
 inc
 bra @l
@f: pla
@r: rts
; dibujo A, Y en la columna t0, borrando la columna de su derecha
bflecha: sta mp
 sty mp+1
 ldx #12
 ldy #0
@f: lda hlo,x
 clc
 adc t0
 sta dp
 sta pq
 lda hhi,x
 ora #$20
 sta dp+1
 eor #$60
 sta pq+1
 lda (mp),y
 iny
 sta (dp)
 sta (pq)
 lda (mp),y
 iny
 phy
 ldy #1
 sta (dp),y
 sta (pq),y
 iny
 lda t0
 cmp #38
 bcs :+
 lda #0
 sta (dp),y
 sta (pq),y
: ply
 inx
 cpx #24
 bne @f
 rts
bnada: .res 24,0
; la postura de los que bailan: cambia de pie en cada golpe, y salta cuando acierta
bpose: ldy #0
 jsr @u
 lda np
 beq :+
 lda dwn2
 bne :+
 ldy #PLEN
 jsr @u
: lda bsa
 beq :+
 dec bsa
: rts
@u: lda moff          ; una postura por paso de la partitura
 bne :+
 lda mst
 bra @m
: lda bmp             ; o, sin musica, dos por golpe
@m: and #3
 tax
 lda @p,x
 sta nfr,y
 txa
 lsr
 cpy #0
 beq :+
 eor #1
: sta face,y
 cpy #0
 bne @r               ; (el segundo puede estar en una plataforma)
 lda #148
 ldx bsa
 beq :+
 sbc @s-1,x
 ldx #JUMP
 stx nfr
: sta ny
@r: rts
@p: .byte 2,IDLE,6,IDLE
@s: .byte 2,5,8,10,11,10,8,5,2
; --- creditos: despues de la ultima mision ---
creditos: stz mfr      ; otro sitio: su frase de musica (no pasa por muslug)
 stz mcal
 stz t0
 lda #39
 sta t1
 stz t2
 lda #160
 sta t3
 jsr negro
 lda #<scrot
 ldy #>scrot
 jsr rotulos
 jsr jingle
 ldx #4               ; hasta 20 s, o un boton
@m: phx
 lda #125
@l: pha                ; (cada dos campos: por la autorrepeticion, como en la armeria)
 jsr campo
 jsr campo
 jsr mandos
 pla
 bit vbt
 bmi @f
 ldx kev
 beq @n
 cpx #'M'             ; M y R son de la musica; cualquier otra, seguir
 beq @mr
 cpx #'R'
 bne @f
@mr: pha
 jsr mtecla
 pla
@n: dec
 bne @l
 plx
 dex
 bne @m
 bra :+
@f: plx
: jsr cierra
 clc
 rts
.code
