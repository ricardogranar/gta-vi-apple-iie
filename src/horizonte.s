; ===== HORIZONTES: compositor de los seis fondos de la carretera =====
; Cada horizonte es un guion de unos 200 bytes (tools/horizontes.py, que tiene el mismo algoritmo en Python). Se dibuja sobre
; las filas 22..84 de la copia del cielo (auxiliar AXS, 40 bytes por fila), poco a poco: hpaso gasta el presupuesto que se le
; da (una unidad son unos 85 ciclos) y sigue en el fotograma siguiente. Todo esto vive y corre en la
; auxiliar (AUXCOCHE) con RAMRD y RAMWRT activos: solo puede usar la pagina cero, la pila y la tarjeta de lenguaje.
HF0=22             ; primera fila que cambia: mas arriba solo hay cielo liso y el retrovisor
.segment "COCHE"
hini: ldx #<ahini    ; A = distrito
 ldy #>ahini
 bra :+
hpaso: ldx #<ahpaso  ; A = presupuesto. C=1 si el horizonte esta terminado
 ldy #>ahpaso
: stx vpp
 sty vpp+1
 jmp skgo
.segment "AUXCOCHE"
hsal: .addr hs,hffon,hftra,hftra,hfedi,hfmap,hfpun,hfdis      ; una fila de cada trazo: devuelve en A lo que ha costado
hpre: .addr hs,hpfon,hptra,hprec,hpedi,hpmap,hppun,hpdis   ; preparacion
hdir: .addr hg0,hg1,hg2,hg3,hg4,hg5
hml: .byte $7F,$7E,$7C,$78,$70,$60,$40
hmr: .byte $01,$03,$07,$0F,$1F,$3F,$7F
ahini: asl
 tax
 lda hdir,x
 sta hgp
 lda hdir+1,x
 sta hgp+1
 stz hn
 stz hop
 rts
ahpaso: sta hq
 sta $C005
hs: lda hn
 beq @nue
 ldx hop
 jsr @fila
 sta t0
 asl              ; reloj de la musica: 85 ciclos por unidad
 asl
 adc t0
 adc mclk
 sta mclk
 bcc :+
 jsr mclicp
:
 inc hy
 clc
 lda hb
 adc #40
 sta hb
 bcc :+
 inc hb+1
: dec hn
 lda hq
 sec
 sbc t0
 sta hq
 bcs hs
 bra hsale        ; C=0: seguira en el proximo
@fila: jmp (hsal,x)
@nue: lda hop
 cmp #2           ; el fondo son parejas (hasta que fila, trama)
 bne @t
 lda hy
 cmp #HOR
 bcs @t
 jsr hlee
 sec
 sbc hy
 sta hn
 jsr hltra
 bra hs
@t: jsr hlee
 asl
 sta hop
 beq @fin
 tax
 jmp (hpre,x)
@fin: sec
hsale: sta $C004
 rts
hlee: lda (hgp)
 inc hgp
 bne :+
 inc hgp+1
: rts
hltra: jsr hlee
 asl
 asl
 asl
 sta hpt
 rts
; izquierda y derecha: de parejas a 1/32, en el centro de la pareja
hllr: jsr hlee
 pha
 lsr
 lsr
 lsr
 sta hl_+1
 pla
 asl
 asl
 asl
 asl
 asl
 ora #16
 sta hl_
 jsr hlee
 pha
 lsr
 lsr
 lsr
 sta hr_+1
 pla
 asl
 asl
 asl
 asl
 asl
 ora #16
 sta hr_
 stz hdl
 stz hdr
 rts
hpfon: lda #HF0
 sta hy
 jsr hdirf
 jmp hs
hptra: jsr hlyn
 jsr hllr
 jsr hlee
 sta hdl
 jsr hlee
 sta hdr
 jsr hltra
 jmp hs
hlyn: jsr hlee
 sta hy
 jsr hlee
 sta hn
 jmp hdirf
hprec: jsr hlyn
 jsr hllr
 jsr hltra
 jmp hs
hpedi: jsr hlee    ; primera columna, cuantas, tejado, trama (bit 7: de dia, tejado negro)
 sta hl_
 jsr hlee
 sta hl_+1
 jsr hlee
 dec
 sta hy
 eor #$FF
 sec
 adc #HOR
 sta hn
 stz hdl
 jsr hlee
 asl              ; C = de dia
 pha
 lda #$7F
 bcc :+
 lda #0
: sta hdr         ; color del tejado
 pla
 asl
 asl
 sta hpt
 jsr hdirf
 jmp hs
hpmap: jsr hlee   ; dibujo (bit 7: en negro), columna, fila
 asl
 tax
 ror              ; C del asl: negro
 sta hpt
 lda hmapd,x
 sta hl_
 lda hmapd+1,x
 sta hl_+1
 jsr hlee
 sta hdr
 jsr hlee
 sta hy
 lda (hl_)
 sta hdl          ; columnas
 ldy #1
 lda (hl_),y
 sta hn
 lda #2
 jsr hlav
 jsr hdirf
 jmp hs
hlav: clc
 adc hl_
 sta hl_
 bcc :+
 inc hl_+1
: rts
hppun: jsr hlee   ; cuantos, semilla, hasta que fila
 sta hn
 jsr hlee
 sta hdl
 jsr hlee
 sta hdr
 jmp hs
hpdis: jsr hlee   ; centro, fila, paso, trama
 sta hl_
 jsr hlee
 sta hy
 stz hdl
 jsr hdirf
 jsr hlee
 sta hdr
 tax
 lda #40
 dex
 beq :+
 lsr
: sta hn
 jsr hltra
 jmp hs
; --- una fila de cada trazo ---
hffon: stz ca
 lda #139
 sta cb
 jmp hlin
hftra: ldx #0
 jsr h5
 sta ca
 ldx #hr_-hl_
 jsr h5
 sta cb
 ldx #0
 ldy hdl
 jsr @mas
 ldx #hr_-hl_
 ldy hdr
 jsr @mas
 jmp hlin
@mas: tya         ; suma con signo
 beq @r
 bpl :+
 dec hl_+1,x
: clc
 adc hl_,x
 sta hl_,x
 bcc @r
 inc hl_+1,x
@r: rts
h5: lda hl_+1,x   ; entre 32
 sta t0
 lda hl_,x
 asl
 rol t0
 asl
 rol t0
 asl
 rol t0
 lda t0
 rts
hfedi: lda hl_     ; columnas enteras: sin mascaras ni recortes
 clc
 adc hl_+1
 tay
 dey              ; ultima columna
 ldx hdl
 cpx #2
 bcs @v
 inc hdl
 lda #0           ; fila 0 negra; fila 1, el tejado
 dex
 bne :+
 lda hdr
: ldx hl_+1
: sta (hb),y
 dey
 dex
 bne :-
 bra @fin
@v: lda hy
 and #3
 asl
 ora hpt
 tax
 lda hpat,x
 sta t0           ; columnas pares
 lda hpat+1,x
 sta t1           ; impares
 eor t0
 sta t2
 tya
 lsr
 lda t0
 bcc :+
 lda t1
: ldx hl_+1
 pha
 and #$3F         ; canto derecho
 bra :++
: eor t2
 pha
: sta (hb),y
 pla
 dey
 dex
 cpx #1
 bne :--
 eor t2
 and #$7E         ; canto izquierdo
 sta (hb),y
@fin: lda hl_+1
 lsr
 lsr
 adc #2
 rts
hfmap:
 ldx hdr
 stz t2
@c: ldy t2
 lda (hl_),y
 phx
 ply
 bit hpt
 bmi @n
 ora (hb),y
 bra @p
@n: eor #$7F
 and (hb),y
@p: sta (hb),y
 inx
 inc t2
 lda t2
 cmp hdl
 bne @c
 lda hdl
 jsr hlav
 lda hdl
 rts
hfpun: jsr @rn
 and #31
 adc #HF0         ; C=0 (@rn)
 cmp hdr
 php
 sta hy
 jsr @rn
 and #63
 sta t2
 jsr @rn
 and #7
 tax
 lda #1
: dex
 bmi :+
 asl
 bra :-
: plp
 bcs @no
 tax
 bmi @no
 ldy t2
 cpy #40
 bcs @no
 sta t2
 phy
 jsr hdirf
 ply
 lda t2
 eor (hb),y
 sta (hb),y
@no: lda #2
 rts
@rn: lda hdl
 asl
 bcc :+
 eor #$1D
: sta hdl
 clc
 rts
hfdis: ldx hdl
 cpx #20
 bcc :+
 lda #39
 sbc hdl
 tax
: lda hcirc,x
 ldx hdr
 dex
 beq :+
 lsr
: sta t0
 lda hdl
 clc
 adc hdr
 sta hdl
 lda hl_
 sec
 sbc t0
 sta ca
 lda hl_
 clc
 adc t0
 dec
 sta cb
; fila hy, de la pareja ca a la cb (incluidas; fuera de la pantalla se recorta) con la trama hpt
hlin: lda hy
 cmp #HF0
 bcc @no
 cmp #HOR
 bcs @no
 lda cb
 cmp #200         ; negativo
 bcs @no
 cmp #140
 bcc :+
 lda #139
 sta cb
: lda ca
 cmp #200
 bcc :+
 lda #0
 sta ca
: cmp #140
 bcs @no
 cmp cb
 beq @si
 bcc @si
@no: lda #1
 rts
@si: lda hy
 and #3
 asl
 ora hpt
 tax
 lda hpat,x
 sta t0           ; columnas pares
 lda hpat+1,x
 sta t1           ; impares
 eor t0
 sta t2
 ldx cb
 ldy colT+58,x
 lda bitT+58,x
 inc              ; el segundo punto de la pareja
 cmp #7
 bcc :+
 iny
 lda #0
: sty t3          ; ultima columna
 tax
 lda hmr,x
 sta tc
 ldx ca
 bne @par
 lda cb
 cmp #139
 beq @tod
@par: ldy colT+58,x
 lda bitT+58,x
 tax
 lda hml,x
 sta par
 sty ca2
 tya
 lsr
 lda t0
 bcc :+
 lda t1
: tax
 cpy t3
 bne @va
 lda par
 and tc
 sta tc
 bra @ult
@va: txa
 eor (hb),y
 and par
 eor (hb),y
 sta (hb),y
@m: txa
 eor t2
 tax
 iny
 cpy t3
 beq @ult
 sta (hb),y
 bra @m
@ult: txa
 eor (hb),y
 and tc
 eor (hb),y
 sta (hb),y
 lda t3
 sec
 sbc ca2
 lsr
 lsr
 adc #3
 rts
@tod: lda t1      ; fila entera
: sta (hb),y
 dey
 dey
 bpl :-
 ldy #38
 lda t0
: sta (hb),y
 dey
 dey
 bpl :-
 lda #7
 rts
hdirf: lda hy      ; hb = AXS + 40*hy
 stz hb+1
 asl
 asl              ; (hy < 64 o no: el bit que se pierde se recoge)
 rol hb+1
 asl
 rol hb+1
 sta hb
 ldx hb+1
 asl
 rol hb+1
 asl
 rol hb+1
 adc hb           ; 32*hy + 8*hy
 sta hb
 txa
 adc hb+1
 adc #>AXS
 sta hb+1
 rts
.segment "AUXCOCHE"
.include "horizonte.inc"
.segment "COCHE"
