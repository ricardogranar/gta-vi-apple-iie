; ===== GRABAR EL JUEGO EN UN DISQUETE (portada, tecla G) =====
; Formatea y escribe las 35 pistas en la unidad 1 del Disk II y comprueba cada una nibble a nibble.
; El disco sale identico a build/golpe.po: el nucleo, la tarjeta de lenguaje y la pantalla de la portada se copian de donde estan,
; sin comprimir, y el almacen de sus ranuras. Tras jugar, los operandos automodificables de render.s van como hayan quedado (da
; igual) y la portada es la que haya en pantalla: la lamina de la cinta solo dura hasta que se empieza a jugar.
; Cada pista se escribe de una pasada: todo el tramo gwt..w esta contado a 32 ciclos por byte (40 los de sincronismo).
.import __ESPEJOS__
GSC=$B400          ; sector en claro. Las cuatro primeras pisan el final del turno de a pie, que despues se vuelve a traer
GHD=$B500          ; 16 cabeceras: D5 AA 96 vol pista sector suma DE AA EB, $00
GAX=$B600          ; por sector: dir. de los nibbles de 2 bits (2) y suma de control
GTMP=$B700         ; los 86 valores de 2 bits
GNB=$0800          ; 16 paginas con los 256 nibbles de 6 bits (al reves). Pisa sht/d7q/d7r: se rehacen con ftables
GN2=$B800          ; 16 x 128: los 86 nibbles de 2 bits (al reves)
.assert hlo>=GNB+$1000,error,"el bufer de grabacion pisa hlo"
gsl=t0             ; ranura x 16
gtk=t1             ; pista
gph=t2             ; fase actual del cabezal
ghx=t3             ; sector x 16
gp=sp0
g2=dp2
gck=ca
gD5=cb
ggap=ca2           ; sincronismos entre sectores
gz=top             ; byte de relleno para los retardos de 3 ciclos
gprev=bot
gsec=lc
gmask=cva
gto=cvs
gpg=lb
gtry=rc
gnb=rb             ; pistas con datos: nucleo, tarjeta, almacen y portada
gcnt=tex
gh4=col            ; suma, sector, pista y volumen leidos (4 bytes: col,cm,cd,tm)
g44=td
.segment "GRABA"
gwt: ldx gsl
 stz ghx
 lda #>GNB
 sta gp+1
 stz gp
 lda GAX
 sta gA+1
 lda GAX+1
 sta gA+2
 lda GAX+2
 sta gck
 lda #$D5
 sta gD5
 lda $C08D,x        ; protegido contra escritura?
 lda $C08E,x
 asl
 bcc :+
 rts                ; C=1: protegido
: ldy #0             ; 256 sincronismos de entrada
 lda #$FF
 sta $C08F,x        ; empieza a escribir
 cmp $C08C,x
 pha
 pla
 pha
 pla
 pha
 pla
 nop
gw1: lda #$FF
 jsr gw
 pha
 pla
 bit gz
 nop
 dey
 bne gw1
 bit gz
 jsr gw
 ldy ggap
 pha
 pla
 pha
 pla
gw3: lda #$FF
 jsr gw
 pha
 pla
 bit gz
 nop
 dey
 bne gw3
 bit gz
 jsr gw             ; ultimo sincronismo antes de la cabecera
 ldy ghx
 pha
 pla
 bit gz
gwh: lda GHD,y
 beq gwg
 jsr gw
 iny
 bra gwh
gwg: bit gz
 ldy #6
gwl: lda #$FF
 jsr gw
 pha
 pla
 bit gz
 nop
 dey
 bne gwl
 lda gD5            ; cabecera de datos
 jsr gw
 lda #$AA
 pha
 pla
 nop
 jsr gw
 lda #$AD
 pha
 pla
 nop
 jsr gw
 ldy #85
 pha
 pla
 nop
 nop
gA: lda $FF00,y       ; 86 nibbles de 2 bits (direccion automodificada)
 sta $C08D,x
 ora $C08C,x
 pha
 pla
 pha
 pla
 dey
 bpl gA
gB: lda (gp),y        ; 256 de 6 bits
 sta $C08D,x
 ora $C08C,x
 pha
 pla
 nop
 nop
 dey
 cpy #$FF
 bne gB
gwx:
 lda gck
 bit gz
 sta $C08D,x
 ora $C08C,x
 pha
 pla
 bit gz
 bit gz
 nop
 lda #$DE
 jsr gw
 lda #$AA
 pha
 pla
 nop
 jsr gw
 lda #$EB
 pha
 pla
 nop
 jsr gw
 lda #$FF
 pha
 pla
 nop
 jsr gw             ; 4 sincronismos preparando el sector siguiente
 inc gp+1
 lda ghx
 clc
 adc #16
 sta ghx
 beq gwf
 lda #$FF
 jsr gw
 ldy ghx
 lda GAX,y
 sta gA+1
 bit gz
 bit gz
 lda #$FF
 jsr gw
 ldy ghx
 lda GAX+1,y
 sta gA+2
 bit gz
 bit gz
 lda #$FF
 jsr gw
 ldy ghx
 lda GAX+2,y
 sta a:gck          ; 4 ciclos
 ldy ggap
 jmp gw3
gwf: lda $C08E,x      ; vuelve a lectura
 lda $C08C,x
 clc
 rts
gw: sta $C08D,x
 ora $C08C,x
 rts
.assert >gwt=>gwx,error,"un bucle de escritura cruza pagina"
; ---- a partir de aqui, sin tiempos de escritura ----
.segment "TITLE"
grabar: ldx #9          ; si la lamina ya se ha perdido, se avisa en la fila de encima
 jsr gmsg3
 lda #0
 ldx #1
@m: jsr gmsg
@k: jsr gkey          ; G: si, ESC: no
 cmp #$1B
 beq @r
 cmp #'G'
 bne @k
 jsr gdisco
 pha
 ldx gsl
 lda $C08C,x
 lda $C08E,x
 lda $C088,x        ; motor parado
 lda $C083          ; sin controladora no hay ranura (gsl) y lo de arriba ha tocado la tarjeta de lenguaje: otra vez RAM
 lda $C083
 stz turno          ; los buferes han pisado las tablas de desplazamiento: que se vuelva a preparar el turno de a pie
 pla
 ldx #8
 bra @m             ; resultado y, si se quiere, otra copia
@r: ldx #10
gmsg3: lda jugado
 beq :+
 lda #21
 bra gmsg2
: rts
gkey: sta $C010
: lda $C000
 bpl :-
 sta $C010
 and #$7F
 cmp #$60
 bcc :+
 and #$5F
: rts
; textos: A = fila 22, X = fila 23
gmsg: phx
 tax
 lda #22
 jsr gmsg2
 plx
 lda #23
gmsg2: sta hrow       ; el texto X, en la fila A
 lda #$40
 sta pg
 stz hcol
 lda gml,x
 ldy gmh,x
 jmp print
; todo el disquete. Devuelve A = mensaje final
gdisco: sta $C006
 jsr gfind
 bcc :+
@no: lda #4
 rts
: lda #2
 ldx #6
 jsr gmsg
 ldx gsl
 lda $C08E,x
 lda $C08C,x
 lda $C08A,x        ; unidad 1
 lda $C089,x        ; motor
 ldy #80            ; al tope: pista 0
: tya
 jsr gfase
 dey
 bpl :-
 stz gph
 jsr ghay
 bcs @no
 lda nucn      ; pistas con algo escrito, sin contar la del cargador
 clc
 adc #3+2
 adc nalm
 sta gnb
 stz gtk
 lda #10
 sta ggap
@t: jsr gbuild
 jsr gcab
 lda #4
 sta gtry
@w: jsr gwt
 bcc :+
 lda #5             ; protegido
 rts
: jsr gver
 bcc @ok
 dec gtry
 beq @mal
 lda ggap           ; quiza la unidad gira deprisa: menos relleno
 cmp #4
 bcc @w
 sbc #3
 sta ggap
 bra @w
@mal: lda #7
 rts
@ok: lda gtk
 clc
 adc #2
 sta hcol
 lda #23
 sta hrow
 lda #GBOX
 jsr putc
 inc gtk
 lda gtk
 cmp #35
 bcs @fin
 jsr gpaso
 jsr gpaso
 jsr gwait
 bra @t
@fin: lda jugado      ; grabado con su lamina: desde ahora se puede volver a leer de ahi (relee.s)
 bne :+
 lda gsl
 lsr
 lsr
 lsr
 lsr
 ora #$C0
 sta origen
: lda #3
 rts
; hay unidad? Sin ella nunca llega un byte. C=1: no
ghay: ldx gsl
 ldy #0
 stz gto
: lda $C08C,x
 bmi @si
 iny
 bne :-
 dec gto
 bne :-
 sec
 rts
@si: clc
 rts
; busca la controladora Disk II, de la ranura 7 a la 1
gfind: stz gp
 lda #$C7
 sta gp+1
@l: ldx #3
: ldy gfo,x
 lda (gp),y
 cmp gfv,x
 bne @n
 dex
 bpl :-
 lda gp+1
 asl
 asl
 asl
 asl
 sta gsl
 clc
 rts
@n: dec gp+1
 lda gp+1
 cmp #$C0
 bne @l
 sec
 rts
gfo: .byte 1,3,5,$FF
gfv: .byte $20,0,3,0
gpaso: inc gph
 lda gph
gfase: and #3           ; enciende la fase, espera al cabezal y la apaga
 asl
 ora gsl
 tax
 lda $C081,x
 phx
 jsr gwait
 plx
 lda $C080,x
 rts
gwait: phy              ; 20 ms
 ldy #20
@a: ldx #200
: dex
 bne :-
 dey
 bne @a
 ply
 rts
; prepara en memoria los 16 sectores de la pista gtk. Las vacias son todas iguales
gbuild: stz gsec
 lda gtk
 beq @s
 dec
 dec
 cmp gnb
 bmi @s
 rts
@s: jsr gsrc
 jsr genc
 inc gsec
 lda gsec
 cmp #16
 bne @s
 rts
; sector fisico gsec de la pista gtk -> GSC
gsrc: lda gsec
 lsr
 bcc :+
 ora #8
: sta gpg
 ldx gtk
 jeq @boot
 dex
 txa
 sec
 sbc nucn
 bcs @tar
 txa                ; nucleo, tal como esta en la memoria
 asl
 asl
 asl
 asl
 ora gpg
 adc #$60
 cmp nucp           ; de ahi en adelante estan los turnos: ceros
 jcs @cero
 bra @pri
@tar: cmp #3
 jcs @alm
 asl                ; tarjeta de lenguaje, con los espejos ya hechos
 asl
 asl
 asl
 ora gpg
 adc #$D0
 tax                ; en las dos primeras paginas de los espejos, el cargador de disco
 sbc #>__ESPEJOS__-1    ; C=0
 cmp #2
 bcc @b
 cmp #4             ; y en las dos siguientes, la ranura menuda
 bcs :+
 adc #PMINI+1-2
 bra @aux
: txa
 cmp #$F9           ; en el sitio de las tablas de trabajo, $0200-$07FF (MUNDO1 y MUNDO2)
 bcc @pri
 cmp #$FF
 beq @pri
 adc #<($02-$F9)       ; C=0
@pri: sta sp0+1
 stz sp0
 ldy #0
: lda (sp0),y
 sta GSC,y
 iny
 bne :-
 lda sp0+1          ; el disquete, sin el vector de Ctrl-Reset que pone title cuando se ha cargado por cinta
 cmp #3
 bne :+
 stz GSC+$F2
 stz GSC+$F3
 stz GSC+$F4
: rts
@por: sbc nalm       ; pantalla de la portada, con las filas del menu en negro
 cmp #2
 bcs @cero
 asl
 asl
 asl
 asl
 ora gpg
 adc #$40
 jsr @pri
 lda gpg
 and #3
 cmp #3
 bne @r
 ldy #39
 lda #0
: sta GSC+$50,y
 sta GSC+$D0,y
 dey
 bpl :-
@r: rts
@boot: cmp #2
 bcc @b
 cmp #8
 bne @cero
 lda #1
@b: cmp #1             ; el cargador: su primera pagina esta en la pila auxiliar y la otra (de dos sectores iguales), en la pagina cero
 lda #0
 bcs :+
 inc
: ldx #$83
 bra @lca
@aux: jmp gauxrd
@alm: sbc #3         ; bloque del almacen
 cmp nalm
 bcs @por
 tax
 lda ranp,x
 ldx #$83
 lsr
 bcc :+
 ldx #$8B
: lsr
 php                ; C=1: en la tarjeta principal
 asl
 asl
 ora gpg
 plp
 bcs :+
 cmp #$D0
 bcc @aux
@lca: sta $C009
 stz PPLC           ; (los dos octetos que usa upon)
 stz PPLC+1
: sta @s+2
 lda $C000,x
 lda $C000,x
 ldy #0
@s: lda $D000,y
 sta GSC,y
 iny
 bne @s
 sta $C008
 lda $C083
 lda $C083
 rts
@cero: ldy #0
 tya
: sta GSC,y
 iny
 bne :-
 rts
; codifica GSC en 6 y 2: GN2 + 128*gsec, GNB + 256*gsec y la suma en GAX
genc: ldx #0
@a: stz g44
 cpx #84
 bcs :+
 lda GSC+172,x
: jsr @dos
 lda GSC+86,x
 jsr @dos
 lda GSC,x
 jsr @dos
 lda g44
 sta GTMP,x
 inx
 cpx #86
 bne @a
 lda gsec
 clc
 adc #>GNB
 sta gp+1
 stz gp
 lda gsec
 lsr
 tay
 lda #0
 ror
 sta g2
 tya
 clc
 adc #>GN2
 sta g2+1
 stz gprev
 ldx #0
 ldy #85
@c: lda GTMP,x
 jsr gnib
 sta (g2),y
 inx
 dey
 bpl @c
 ldy #0
@d: lda GSC,y
 lsr
 lsr
 jsr gnib
 pha
 tya
 eor #$FF
 tay
 pla
 sta (gp),y
 tya
 eor #$FF
 tay
 iny
 bne @d
 lda #0
 jsr gnib
 pha
 lda gsec
 asl
 asl
 asl
 asl
 tay
 pla
 sta GAX+2,y
 lda g2
 sta GAX,y
 lda g2+1
 sta GAX+1,y
 rts
@dos: lsr
 rol g44
 lsr
 rol g44
 rts
gnib: phx
 tax
 eor gprev
 stx gprev
 tax
 lda nibt,x
 plx
 rts
; cabeceras de la pista gtk (volumen 254)
gcab: stz gsec
 ldx #0
@l: ldy #0
: lda gct,y
 sta GHD,x
 inx
 iny
 cpy #16
 bne :-
 txa               ; X vuelve al principio de esta cabecera
 sec
 sbc #16
 tax
 lda gtk
 lsr
 ora #$AA
 sta GHD+5,x
 lda gtk
 ora #$AA
 sta GHD+6,x
 lda gsec
 lsr
 ora #$AA
 sta GHD+7,x
 lda gsec
 ora #$AA
 sta GHD+8,x
 lda gtk
 eor gsec
 eor #254
 pha
 lsr
 ora #$AA
 sta GHD+9,x
 pla
 ora #$AA
 sta GHD+10,x
 txa
 clc
 adc #16
 tax
 inc gsec
 lda gsec
 cmp #16
 bne @l
 rts
gct: .byte $D5,$AA,$96,$FF,$FE,0,0,0,0,0,0,$DE,$AA,$EB,0,0
; relee la pista y la compara nibble a nibble. C=1: mal
.segment "GRABV"     ; en una sola pagina: si un bucle de espera la cruza tarda 8 ciclos y se le escapa algun nibble
gver: ldy #0
: lda #0
 sta GAX+3,y
 tya
 clc
 adc #16
 tay
 bne :-
 lda #16
 sta gcnt
 lda #120           ; paciencia: unas 4 vueltas
 sta gto
 ldx gsl
@s: ldy #0
@n: iny
 bne :+
 dec gto
 jeq @mal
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
 cmp gtk
 bne @s
 eor gh4
 eor gh4+1
 eor gh4+3
 bne @s
 lda gh4+1
 clc
 adc #>GNB
 sta gp+1
 lda gh4+1
 asl
 asl
 asl
 asl
 tay
 lda GAX,y
 sta g2
 lda GAX+1,y
 sta g2+1
 lda GAX+2,y
 sta gck
 lda #0
 sta gp
 ldy #20
@m: dey
 beq @mal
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
 ldy #85
@v: lda $C08C,x
 bpl @v
 cmp (g2),y
 bne @mal
 dey
 bpl @v
@w: lda $C08C,x
 bpl @w
 cmp (gp),y
 bne @mal
 dey
 cpy #$FF
 bne @w
: lda $C08C,x
 bpl :-
 cmp gck
 bne @mal
: lda $C08C,x
 bpl :-
 cmp #$DE
 bne @mal
 lda gh4+1
 asl
 asl
 asl
 asl
 tay
 lda GAX+3,y
 jne @s
 lda #1
 sta GAX+3,y
 dec gcnt
 jne @s
 clc
 rts
@mal: sec
 rts
.assert >gver=>(*-1),error,"la comprobacion cruza pagina"
.segment "TITLE"
nibt: .byte $96,$97,$9A,$9B,$9D,$9E,$9F,$A6,$A7,$AB,$AC,$AD,$AE,$AF,$B2,$B3,$B4,$B5,$B6,$B7,$B9,$BA,$BB,$BC,$BD,$BE,$BF,$CB,$CD,$CE,$CF,$D3
 .byte $D6,$D7,$D9,$DA,$DB,$DC,$DD,$DE,$DF,$E5,$E6,$E7,$E9,$EA,$EB,$EC,$ED,$EE,$EF,$F2,$F3,$F4,$F5,$F6,$F7,$F9,$FA,$FB,$FC,$FD,$FE,$FF
.segment "LC"
gauxrd: sta sp0+1        ; pagina A de la RAM auxiliar -> GSC
 stz sp0
 ldy #0
 sta $C003
: lda (sp0),y
 sta GSC,y
 iny
 bne :-
 sta $C002
 rts
.segment "TITLE"
