; ===== EL COCHE DEL JUGADOR =====
; Ocupa las columnas 15..24 de las filas 122..159 y solo se mueve una fila (vibracion). Mientras no haya nada
; detras (trafico, arcen, un choque) se queda puesto en la pantalla y unicamente se escriben las celdas que
; cambian al vibrar, con codigo generado en $B800-$BFFF, y las lineas centrales que se ven por los bordes.
; Si hay algo detras se borra el rectangulo y se pinta entero con pcdraw, como siempre.
CF0=122
CTR=$B800         ; posicion 0->1 y 1->0 en la pagina 1; las de la pagina 2, 1 KB mas arriba
.bss
cst: .res 2       ; como cvv, de cada pagina
cfl: .res 2       ; hay llamas pintadas
cpe: .res 2       ; algo ha pisado el coche: la proxima vez, entero
ctv: .res 2       ; segunda rutina generada
.segment "COCHE"
; 39 filas de 20 bytes (10 de dibujo y 10 de mascara), con una vacia arriba y dos abajo
.define CPR 1,3,5,7,9,11,13,15,17,19,21,23,25,27,29,31,33,35,37,0,2,4,6,8,10,12,14,16,18,20,22,24,26,28,30,32,34,36
.macro CPT op,l
 .repeat 19,I
 .byte op(cda+20*(2*I+l))
 .endrepeat
.endmacro
cpl: CPT <,1      ; fila de la tabla para cada pareja 19..37, con el coche en la posicion 0 y en la 1
 CPT <,0
cph: CPT >,1
 CPT >,0
; codigo que pasa de una posicion a la otra: las celdas distintas, agrupadas por valor (listas enlazadas).
; Trabaja en el sitio de los pintores, antes de que se generen.
TLO=TCO
THI=TCO+$100
TNX=TCO+$200
THD=TCO+$300
gentr: stz dp
 stz dp2
 lda #>CTR
 sta dp+1
 lda #>CTR+4
 sta dp2+1
 ldy #0
 lda #<cda        ; nuevo = fila de arriba, viejo = la suya
 ldx #>cda
 jsr @dir
 sty ctv
 lda dp+1
 sta ctv+1
 lda #<(cda+20)
 ldx #>(cda+20)
@dir: phy
 sta sp0
 stx sp0+1
 eor #<cda^<(cda+20) ; el otro puntero
 sta mp
 txa
 eor #>cda^>(cda+20)
 sta mp+1
 ldx #127
: stz THD,x
 dex
 bpl :-
 lda #1
 sta t0           ; celda libre
 ldx #CF0
@f: phx
 jsr gcampo
 MRELOJ #30
 plx
 phx
 lda hlo,x
 clc
 adc #15
 sta t1
 lda hhi,x
 ora #$20
 sta t2
 ldy #9
@c: lda (sp0),y
 cmp (mp),y
 beq @ig
 sta t3
 ldx t0
 tya
 clc
 adc t1
 sta TLO,x
 lda t2
 sta THI,x
 phy
 ldy t3
 lda THD,y
 sta TNX,x
 txa
 sta THD,y
 ply
 inc t0
@ig: dey
 bpl @c
 clc
 lda sp0
 adc #20
 sta sp0
 bcc :+
 inc sp0+1
 clc
: lda mp
 adc #20
 sta mp
 bcc :+
 inc mp+1
: plx
 inx
 cpx #160
 bne @f
 jsr gcampo
 ply
 ldx #0
@v: lda THD,x
 beq @vn
 sta t0
 lda #$9C         ; stz
 sta t3
 txa
 beq @e
 lda #$8D         ; lda #valor / sta ...
 sta t3
 lda #$A9
 jsr gen2
 txa
 jsr gen2
@e: phx
 ldx t0
 lda t3
 jsr gen2
 lda TLO,x
 jsr gen2
 lda THI,x
 sta (dp),y
 eor #$60
 sta (dp2),y
 jsr geni
 MRELOJ #8
 CAMPO             ; (son muchos: que no se pase ningun campo)
 lda TNX,x
 sta t0
 plx
 lda t0
 bne @e
@vn: inx
 bpl @v
 lda #$60
 jmp gen2
; posicion por la vibracion del motor
cvib: lda spd
 beq :+
 lda pos
 lsr
 lsr
 lsr
 and #1
: rts
; tras calcular los bordes: puede quedarse el coche que hay pintado en esta pagina?
cochv: stz aje
 ldy pi
 lda pte          ; cambio de anchura a la altura del coche: por si acaso
 cmp #3
 bcc :+
 lda vix
 cmp #36
 jcs @a
:
 ldx pj0,y
 lda BLC+21,x     ; arcen debajo del coche: basta con mirar estas parejas (tools/motor.py lo comprueba)
 cmp #16
 bcs @a
 lda BLC+24,x
 cmp #16
 bcs @a
 lda BLC+28,x
 cmp #16
 bcs @a
 lda BRC+22,x
 cmp #25
 bcc @a
 lda BRC+24,x
 cmp #25
 bcc @a
 lda BRC+28,x
 cmp #25
 bcs @n
@a: inc aje
 bra @b
@n: lda crash
 ora cpe,y
 bne @b
 lda cst,y
 bpl cvr
@b: lda #$FF
 sta cst,y
 sta cvv
 lda #0
 sta cfl,y
 lda #CF0
 sta t0
 lda #160
 sta t1
 lda #15
 sta ca
 lda #24
 sta cb
 jsr anota
 ldy pi
 lda #0
 sta cpe,y
cvr: rts
; con la carretera ya pintada: coche a su posicion y lineas centrales
ccoche: stz frz
 bit cvv
 jmi rayac
 jsr cvib
 cmp cvv
 beq @ll
 sta cvv
 dec frz
 ldy pi
 sta cst,y
 tax
 beq :+
 lda #0
 ldx cth,y
 bra :++
: lda ctv+1
 clc
 adc ct4,y
 tax
 lda ctv
: sta vpp
 stx vpp+1
 jsr @go
 MRELOJ #57
@ll: ldy pi       ; apaga las llamas del turbo
 lda cfl,y
 beq rayac
 lda #0
 sta cfl,y
 ldx pj37,y
 ldy #18
 lda cvv
 beq :+
 ldy #37
: jsr @pl
 dex
 dey
 jsr @pl
 bra rayac
@go: jmp (vpp)
@pl: lda cpl,y
 sta vec
 lda cph,y
 sta vec+1
 phy
 jsr punt
 ldy #3
 lda (vec),y
 ldy #18
 sta (dp2),y
 ldy #6
 lda (vec),y
 ldy #21
 sta (dp2),y
 ldy #23
 lda (vec),y
 ldy #18
 sta (dp),y
 ldy #26
 lda (vec),y
 ldy #21
 sta (dp),y
 lda SDS,x
 beq :+
 lda #$40
 sta SDS,x
: ply
 rts
cth: .byte >CTR,>CTR+4
ct4: .byte 0,4
UTAP0=121          ; posiciones laterales (colT) de las columnas 18 a 21
UTAP1=134
; lineas centrales de las parejas 19..37, componiendolas con el coche si esta pintado
rayac: MRELOJ #46
 ldy pi
 ldx pj37,y
 lda pj0,y
 clc
 adc #18
 sta t3
 ldy #18
 lda cvv
 beq :+
 bmi :+            ; (no esta, pero se pintara luego encima: player)
 ldy #37
: sty po4           ; estas parejas las tapa el coche entero si la linea cae en las columnas 18..21
 tya               ; (los cuatro coches y las dos posiciones: lo comprueba tools/pruebas_musica_coche.py)
 sec
 sbc #14
 sta sni
@l: cpy sni
 bcc @len
 cpy po4
 bcs @len
 lda UCE,x
 cmp #UTAP0
 bcc @len
 cmp #UTAP1+1
 bcs @len
 tya
 and #3
 bne :+
 MRELOJ #7
: lda ztc,y
 clc
 adc pos
 and #$10
 beq :+
 lda #$80
: sta SDS,x
 bra @nx
@len: lda ztc,y
 clc
 adc pos
 and #$10
 beq @off
 lda SDS,x
 bpl @pin
 bit frz
 bpl @nx
@pin: lda #$80
 sta SDS,x
 sty vnn
 ldy UCE,x
 lda bitT,y
 tay
 lda dmw,y
 ldy vnn
 jsr raya
 dey
 dex
 cpx t3
 bne @l
 rts
@off: lda SDS,x
 beq @nx
 jsr rayoff
@nx: dey
 dex
 cpx t3
 bne @l
 rts
; pinta (A = puntos) o borra la linea central de la pareja X; Y = su fila en cpl
rayoff: lda #0
 stz SDS,x
raya: sta dv
 sty vnn
 lda cpl,y
 sta vec
 lda cph,y
 sta vec+1
 ldy UCE,x
 lda colT,y
 sta tc
 bit cvv
 bmi @raw
 sec
 sbc #15
 cmp #10
 bcs @raw
 sta vss          ; columna del coche: (linea y mascara) o dibujo
 adc #10
 tay
 lda (vec),y
 sta par
 tya
 adc #20
 tay
 lda (vec),y
 sta vbs
 ora par
 ora frz
 beq @fin         ; tapada del todo
 lda vbs
 and dv
 sta vbs
 tya
 sbc #9           ; C=0
 tay
 lda (vec),y
 ora vbs
 sta vbs
 lda par
 and dv
 ldy vss
 ora (vec),y
 sta par
 PUNT
 ldy tc
 lda par
 sta (dp2),y
 lda vbs
 sta (dp),y
@fin: MRELOJ #9
 ldy vnn
 rts
@raw: PUNT
 ldy tc
 lda dv
 sta (dp),y
 sta (dp2),y
 MRELOJ #9
 ldy vnn
 rts
; algo se va a pintar detras del coche: si esta puesto, se quita (y se rehacen las lineas centrales)
; ca..cb y bot: donde; A = margen de columnas por cada lado. Conserva X = obj
toca: sta tc
 CAMPO
 lda bot
 cmp #CF0+1
 jcc tocr
 lda cb
 clc
 adc tc
 cmp #15
 bcc tocr
 lda ca
 sbc tc           ; C=1
 bcc ajeno
 cmp #25
 bcs tocr
ajeno: inc aje
 ldx pi
 lda cst,x
 bmi @r
 lda #$FF
 sta cst,x
 sta cvv
 sta frz
 stz cfl,x
 lda t0
 pha
 lda t3
 pha
 lda pj0,x
 clc
 adc #18
 sta t3
 lda pj37,x
 tax
@p: jsr punt      ; solo la parte negra: el arcen puede asomar por las esquinas del rectangulo
 ldy BRC,x
 cpy #25
 bcc :+
 ldy #25
: lda BLC,x
 cmp #15
 bcs :+
 lda #15
: sta t0
 lda #0
: dey
 sta (dp),y
 sta (dp2),y
 cpy t0
 bne :-
 MRELOJC #18
 dex
 cpx t3
 bne @p
 jsr rayac
 CAMPO
 pla
 sta t3
 pla
 sta t0
@r: ldx obj
tocr: rts
player: lda #CF0
 sta top
 lda crash
 beq @nc
 pha
 dec crash
 jsr ajeno
 pla
 and #1
 clc
 adc top
 sta top
@nc: ldx pi
 lda cst,x
 bpl @lla         ; ya esta puesto
 jsr cvib         ; vibracion con la velocidad
 clc
 adc top
 sta top
 ldx top
 clc
 jsr pcdraw
 MRELOJ #60
 lda aje
 bne @lla
 ldx pi           ; a partir de ahora, solo lo que cambie
 jsr cvib
 sta cst,x
@lla: lda turb    ; llamas del turbo (doble escape, sin borrar asfalto)
 beq @nf
 ldx pi
 sta cfl,x
 ldx #156
: jsr laddr
 lda #$1C
 bit pos
 beq :+
 lda #$3E
: sta t0
 ldy #18
 lda (dp),y
 ora t0
 sta (dp),y
 ldy #21
 lda (dp),y
 ora t0
 sta (dp),y
 inx
 cpx #160
 bne :--
@nf: rts
pcmira: jsr mira
pcline: MRELOJ #13
pclin2: lda hlo,x     ; siguiente linea (X) del sprite compilado. C=0
 adc #15
 sta dp
 lda hhi,x
 ora pg
 sta dp+1
 inx
 ldy #0
 rts
