; ===== LO QUE SE VE EN LA CARRETERA: edificios, postes, arboles, vallas y coches =====
; Dos familias en el arcen: "moles" (ok=1 izquierda, 2 derecha: fachada con ventanas, tipo en otyp) y "postes" (ok=4:
; un palo con un dibujo encima, tipo en otyp; las ranuras impares van a la izquierda). ok=3 son los coches.
; Los dibujos (coches, copas, senales, helicoptero) son celdas opacas de 7 puntos en la memoria auxiliar (tools/coches.py).
VALLA=9            ; tipos de mole a partir de aqui: tablero sobre dos postes, con un rotulo
.segment "COCHE"
; por tipo de mole: altura (1/32 de la altura de la camara), columnas de pared, trama, rotulo ($FF = ninguno)
;           0 rascacielos, 1 torre clara, 2 bloque, 3 hotel, 4 contenedor, 5 dos contenedores, 6 casa, 7 casa alta, 8 nave, 9.. vallas
mkh: .byte 61,50,36,41, 22,43, 30,42, 27, 50,52,48
msn: .byte 4,4,4,4, 2,2, 3,4, 2, 0,0,0
mpa: .byte 0,3,6,6, 9,9, 12,12, 3, 15,15,15
mro: .byte $FF,$FF,$FF,0, $FF,$FF, $FF,$FF, $FF, 1,2,3
; por tipo de poste: 0 farola, 1 palmera, 2 cipres, 3 senal, 4 pilar del viaducto, 5 torre del puente
PPILAR=4
pkh: .byte 43,46,36,26,63,58
; tramas de las fachadas: 3 tamanos de cada (lejos, medio, cerca)
NPAT=18
;           oscura con luces   clara             bandas          contenedor        casa de dia      valla
wper: .byte 2,4,7,             3,5,8,            3,5,8,          6,10,10,          3,5,8,           2,4,7
.define WRUL rul0,rul1,rul2, rul3,rul4,rul5, rul3,rul4,rul6, rul7,rul8,rul8, rul3,rul4,rul5, rul0,rul1,rul2
wrul: .lobytes WRUL
wruh: .hibytes WRUL
; ventana y muro de las columnas izquierda, central y derecha
pvn: .byte $23,$1D,$3F, $5D,$63,$41, $7F,$7F,$7F, $00,$00,$00, $5D,$63,$41, $7F,$7F,$7F
 .byte $22,$1C,$3E, $5D,$63,$41, $7F,$7F,$7F, $00,$00,$00, $5D,$63,$41, $7F,$7F,$7F
 .byte $51,$4E,$5F, $6E,$71,$60, $7F,$7F,$7F, $00,$00,$00, $1D,$23,$21, $7F,$7F,$7F
pmu: .byte $01,$01,$01, $7F,$7F,$7F, $01,$01,$01, $5B,$5B,$5B, $7E,$7E,$7E, $7F,$7F,$7F
 .byte $00,$00,$00, $7F,$7F,$7F, $00,$00,$00, $36,$36,$36, $7F,$7F,$7F, $7F,$7F,$7F
 .byte $40,$40,$40, $7F,$7F,$7F, $40,$40,$40, $6D,$6D,$6D, $3F,$3F,$3F, $7F,$7F,$7F
; rotulos de 5 letras
rtx: .byte GL_H,GL_O,GL_T,GL_E,GL_L, GL_R,GL_A,GL_D,GL_I,GL_O, GL_C,GL_L,GL_U,GL_B,0, GL_V,GL_I,GL_C,GL_E,0
; lo que llevan encima las moles: rotulo (negro sobre blanco) y, las vallas, sus postes. ca..cb = fachada, top..bot
madorno: ldy typ
 cpy #VALLA
 bcc @r
 ldx #HOR          ; dos postes del horizonte al suelo
@p: MRELOJC #5
 jsr laddr
 ldy ca
 lda #$1C
 eor dia
 sta (dp),y
 ldy cb
 sta (dp),y
 inx
 txa
 sec
 sbc #HOR-1
 cmp idx
 bcc @p
 lda idx
 clc
 adc #HOR
 sta bot
 ldy typ
@r: ldx mro,y
 bmi @no
 lda cb            ; caben 5 letras?
 sec
 sbc ca
 cmp #5
 bcs :+
@no: rts
: sbc #4           ; centradas
 lsr
 clc
 adc ca
 sta hcol
 lda top
 cpy #VALLA
 bcc @h
 adc #HOR-8         ; (C=1) en las vallas, a media altura del tablero
 ror
 bra @w
@h: adc #2          ; (C=0) en el hotel, arriba
@w: sta hrow
 txa
 sta t0
 asl
 asl
 adc t0
 tax
 lda #5
 sta t3
@l: MRELOJC #36
 lda rtx,x
 inx
 phx
 stz sp0+1
 asl
 asl
 rol sp0+1
 asl
 rol sp0+1
 adc #<fontd       ; C=0
 sta sp0
 lda sp0+1
 adc #>fontd
 sta sp0+1
 ldx hrow
 ldy #0
: phy
 jsr laddr
 ply
 lda (sp0),y
 eor #$7F
 phy
 ldy hcol
 sta (dp),y
 ply
 inx
 iny
 cpy #7
 bne :-
 inc hcol
 plx
 dec t3
 bne @l
 rts
; --- postes ---
; dibujo de cada tipo y tamano (0 = nada), donde empieza el palo respecto al dibujo, columnas a la izquierda del palo
poste: lda nk,x
 beq @o
 lda otyp,x
 sta typ
 lda na,x
 sta ca
 inc
 sta cb
 lda ntx,x
 sta tex
 lda ntp,x
 sta top
 sta sn           ; fila donde empieza el palo
 lda idx
 clc
 adc #HOR
 sta bot
 lda typ
 beq @far
 cmp #PPILAR
 bcs @pil
 dec              ; palmera, cipres o senal: el dibujo de su tamano
 asl
 asl
 tay
 lda idx
 cmp #15
 bcc :+
 iny
 cmp #34
 bcc :+
 iny
: phy
 lda #3
 jsr toca
 ply
 jsr adorno
 bra @palo
@o: rts
@pil: lda #$7F     ; pilar: dos columnas macizas (de lejos, una)
 sta tex
 lda #0
 jsr toca
 ldx obj
 lda nsn,x
 beq @palo
 jsr pilar
 bra @anot
@far: lda #0
 jsr toca
 ldx top
 jsr laddr
 lda obj
 lsr
 ldy ca
 lda #$7F
 eor dia
 sta (dp),y
 bcc :+
 iny
 sta (dp),y
 bra :++
: lda tex
 eor dia
 sta (dp),y
: inc sn
@palo: jsr palo
@anot:
 MRELOJ #36
 lda obj
 lsr
 ldx obj
 lda nsn,x
 bne :+
 dec cb           ; en la carretera solo esta el mastil
: lda obj
 lsr
 jcs tapai
 jmp tapad
; palo de la columna ca, de la fila sn a la bot-1. De dos en dos filas: una par y la siguiente solo se diferencian en 4 de la parte alta
.macro PALO op
 .local l,s
l: lda hlo,x
 sta dp
 sta dp2
 lda hhi,x
 ora pg
 sta dp+1
 ora #4
 sta dp2+1
 lda (dp),y
 op t0
 sta (dp),y
 lda (dp2),y
 op t0
 sta (dp2),y
 inx
 inx
 txa
 and #6
 bne s
 MRELOJC #17       ; cada 8 filas (una farola cercana tarda mas que un borrado: de paso, mira el campo)
s: cpx tc
 bcc l
.endmacro
palo: ldx sn
 cpx bot
 jcs palr
 ldy ca
 lda dia
 eor tex
 sta t0           ; de noche se suma; de dia es la mascara
 txa
 lsr
 bcc :+
 jsr palf         ; la primera, si es impar
: lda bot
 and #$FE
 sta tc
 cpx tc
 bcs palu
 lda dia
 bne pald
 PALO ora
 bra palu
pald: PALO and
palu: cpx bot      ; y la ultima
 bcs palr
palf: jsr laddr    ; una fila
 lda dia
 bne @d
 lda (dp),y
 ora t0
 bra @s
@d: lda (dp),y
 and t0
@s: sta (dp),y
 inx
palr: rts
; pilar del viaducto de cerca: columnas ca y ca+1 macizas, filas sn..bot-1
pilar: lda dia
 eor #$7F
 sta t0
 ldx sn
 ldy ca
: lda hlo,x
 sta dp
 lda hhi,x
 ora pg
 sta dp+1
 lda t0
 sta (dp),y
 iny
 sta (dp),y
 dey
 inx
 txa
 and #7
 bne :+
 MRELOJC #25
: cpx bot
 bcc :--
 rts
; dibujo Y encima del palo: lo pinta, lo anota y deja en sn la fila donde empieza el palo
adorno: lda adl,y
 sta sp0
 lda adh,y
 sta sp0+1
 lda adw,y
 beq @r
 sta sw
 lda adhh,y
 sta t1
 clc
 adc top
 sta sn
 lda adsn,y       ; la palmera deja ver el tronco entre las hojas
 beq :+
 lda t1
 lsr
 adc top
 sta sn
: lda ca
 pha
 sec
 sbc adx,y
 sta ca
 lda bot
 pha
 lda t1
 sta t0
 lda dia
 sta em
 jsr blit
 bcs :+
 lda sn           ; rectangulo pintado (blit lo deja recortado en ca, cb y bot)
 pha
 jsr mark
 pla
 sta sn
: pla
 sta bot
 pla
 sta ca
 inc
 sta cb
@r: rts
; --- dibujo opaco desde la auxiliar: sp0 datos, sw columnas, t0 filas, top, ca (con signo), em = $7F en negativo ---
; Se recorta a los lados y por abajo. Devuelve lo pintado en ca..cb, top..bot; C=1 si no se ve nada.
blit: stz tc       ; columnas que se saltan por la izquierda
 lda sw
 ldx ca
 bpl @d
 clc
 adc ca
 jeq @no
 jmi @no
 sta t3
 txa
 eor #$FF
 inc
 sta tc
 stz ca
 bra @f
@d: sta t3
 txa
 clc
 adc sw
 sec
 sbc #40
 bcc @f
 eor #$FF         ; sobran A columnas
 sec
 adc sw
 beq @no
 bmi @no
 sta t3
@f: lda t3
 clc
 adc ca
 dec
 sta cb
 lda top
 clc
 adc t0
 bcs :+
 cmp #161
 bcc :++
: lda #160
: sta bot
 sec
 sbc top
 beq @no
 bcc @no
 sta t0
 lda tc
 clc
 adc sp0
 sta sp0
 bcc :+
 inc sp0+1
: ldx top
 lda hlo,x
 clc
 adc ca
 sta dp
 lda hhi,x
 ora pg
 sta dp+1
 lda t3           ; lo que tarda una fila, en unidades de 16 ciclos
 clc
 adc #3
 sta tcu
 lda t3           ; entrada en la tira de copias
 dec
 asl
 tax
 lda em
 beq :+
 txa
 ora #16
 tax
 bra :++
: asl tcu          ; (cada dos filas)
: MRELOJ #11
 jsr blaux
 clc
 rts
@no: sec
 rts
blaux: lda #<blaz
 sta vpp
 lda #>blaz
 sta vpp+1
 jmp skgo
.segment "AUXCOCHE"
; al terminar una fila: a la siguiente; "cam" es a donde va si cambia de linea de caracteres
.macro BLPASO cam
 lda sp0
 adc sw
 sta sp0
 bcc :+
 inc sp0+1
 clc
: lda dp+1
 adc #4
 sta dp+1
 and #$1C
 beq cam
.endmacro
.macro BLLIN sal
 lda dp           ; C=0
 adc #$80
 sta dp
 lda dp+1
 sbc #$1F         ; -$20, y +1 si ha habido acarreo
 sta dp+1
 and #$1C
 beq sal
 lda dp+1         ; y de tercio
 sbc #4           ; C=1
 sta dp+1
 lda dp
 adc #$27
 sta dp
.endmacro
; El reloj, cada dos filas (tcu = lo que tardan): las impares pasan por blax y las pares por blay
blax: MRELOJ tcu
blaz: ldy #0            ; una fila por vuelta; X = entrada en la tira de copias
 jmp (bltab,x)
.repeat 8,I
.ident(.sprintf("bln%d",8-I)): lda (sp0),y  ; (una celda a 0 es transparente; el negro de verdad es $80)
 beq *+4
 sta (dp),y
 iny
.endrepeat
bls: BLPASO bllx
blfx: dec t0
 beq blr
blay: ldy #0
 jmp (bltay,x)
.repeat 8,I
.ident(.sprintf("blm%d",8-I)): lda (sp0),y
 beq *+4
 sta (dp),y
 iny
.endrepeat
 clc
 BLPASO blly
blfy: dec t0
 beq blr
 jmp blax
blr: MRELOJ tcu
 rts
bllx: BLLIN blfx
 jmp blfx
blly: BLLIN blfy
 bra blfy
.repeat 8,I
.ident(.sprintf("ble%d",8-I)): lda (sp0),y
 beq *+6
 eor em
 sta (dp),y
 iny
.endrepeat
 MRELOJ tcu        ; (en negativo, en todas)
 jmp bls
bltab: .addr bln1,bln2,bln3,bln4,bln5,bln6,bln7,bln8
 .addr ble1,ble2,ble3,ble4,ble5,ble6,ble7,ble8
bltay: .addr blm1,blm2,blm3,blm4,blm5,blm6,blm7,blm8
 .addr ble1,ble2,ble3,ble4,ble5,ble6,ble7,ble8
.segment "AUXCOCHE"      ; (da igual en que parte de la auxiliar)
.include "sprites.inc"
.segment "COCHE"
