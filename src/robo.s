; ===== ROBAR OTRO COCHE EN MARCHA =====
; Con un coche al lado o justo delante a velocidad parecida, "robable" vale su ranura + 1 y el boton 1 salta a el en vez de
; disparar. A la patrulla que te acosa se le dispara (tirolado); solo se salta a ella con el coche destrozado: es la salida
; cuando te rodean. El salto dura NSAL fotogramas (el otro coche se acopla a tu velocidad); al caer, el coche nuevo esta entero, con el
; turbo lleno, y si ninguna patrulla te ve hay una barra menos. El viejo se queda atras (y se lo puede comer la patrulla).
NSAL=8
.bss
robable: .res 1
rob: .res 1        ; fotogramas de salto que quedan
robx: .res 1       ; ranura del coche al que se salta
tlad: .res 1       ; fogonazo de un tiro de lado: su columna (0 = hacia delante)
inmune: .res 1     ; fotogramas sin choques
avr: .res NOBJ     ; coche parado o averiado: no recupera su velocidad
.segment "COCHELC"
; una vez por fotograma, despues de mover los objetos
robmira: lda rob
 bne @sal
 stz robable
 lda spd
 cmp #14           ; mas despacio, el boton 1 es para bajarse (parada.s)
 bcc @r
 lda crash
 ora emp
 bne @r
 jsr roto
 lda #11
 bcc :+
 lda #16           ; destrozado: tambien a los que pasan mas deprisa
: sta sni
 ldx #NCA
 jsr @mira
 ldx #NCB
@mira: lda ok,x
 beq @r
 jsr objmio       ; al coche marcado no se salta: se le embiste
 beq @r
 lda otyp,x
 cmp #BARRERA
 bcs @r
 cmp #PATRULLA
 bne :+
 cpx #NCB          ; una patrulla, si no esta estrellada
 bne :+
 lda pst
 cmp #PFUERA
 beq @r
 lda sni
 cmp #16
 bne @r
: lda oz,x
 cmp #34
 bcs @r
 lda pbaj,x
 cmp #16
 bcs @r
 lda spd
 sec
 sbc ov,x
 bpl :+
 eor #$FF
 inc
: cmp sni
 bcs @r
 jsr olado
 cmp #46
 bcs @r
 txa
 inc
 sta robable
@r: rts
@sal: ldx robx     ; en el aire: los dos coches, a la par
 lda spd
 sta ov,x
 stz avr,x
 dec rob
 bne @r
 jmp caer
; boton 1 con la patrulla pegada detras, a tu lado o cerrandote el paso: tiro directo a ella (y no a un civil que pase por
; delante). C=1 si era para esto
tirolado: lda gunt
 bne @no
 lda spd
 cmp #14
 bcc @no
 lda pst
 cmp #PDETRAS
 bne :+
 jsr polatr
 bcs @no
 stz tlad
 lda #7
 sta gunt
 sec
 rts
: cmp #PJUNTO
 bcc @no
 cmp #PFUERA
 bcs @no
 lda pbaj+NCB
 cmp #14
 bcs @no
 lda oz+NCB
 cmp #45
 bcs @no
 lda #7
 sta gunt
 lda #5
 jsr beep
 ldx #NCB
 ldy oz,x
 lda ytab,y
 tay
 sty idx
 jsr colobj
 bne :+
 inc
: sta tlad
 jsr poltiro
 sec
 rts
@no: clc
 rts
; boton 1 con un coche a tiro
robar: jsr mcambia    ; el paso puede no dejar (llevar este coche a su sitio)
 bcc rbno
 ldx robable
 dex
 stx robx
 lda #NSAL
 sta rob
 stz robable
 stz act
 lda #30
 jsr beep
 lda #20
 jmp beep
rbno: rts
; al llegar: cambio de coche
caer: jsr rchapa
 lda #16
 sta inmune       ; que el coche viejo no cuente como choque
 lda px
 pha
 lda ox,x
 jsr aancho
 jsr ponpx
 pla
 jsr apx
 sta ox,x
 sta oxt,x
 lda otyp,x        ; el viejo se queda ahi, sin nadie dentro
 pha
 lda tipoc
 sta otyp,x
 inc avr,x
 stz oz,x
 stz ozf,x
 lda #4
 sta pbaj,x
 lda spd
 sec
 sbc #8
 bcs :+
 lda #0
: sta ov,x
 stz hits
 stz crash
 lda #50
 sta nit
 lda #MNUEVO
 jsr avisa
 cpx #NCB          ; era la patrulla que te acosaba? (te han visto: ninguna barra menos)
 bne :+
 lda pst
 cmp #PJUNTO
 bcc :+
 stz pst
 lda #10
 sta ptm
 bra :++
: jsr teven
 bcs :+
 lda sig           ; nadie te ha visto cambiar: una barra menos, una sola vez por patrulla
 beq :+
 lda disf
 bne :+
 inc disf
 dec sig
 jsr hudline
 lda #MIRREC
 jsr avisa
: pla
 cmp #PATRULLA
 bne :+
 cmp tipoc         ; disfrazado de policia: te dejan en paz (si ya ibas en una patrulla, no cuela)
 beq :+
 lda #20
 sta tregua
 stz pst
 lda #MCAMU
 jsr avisa
 lda #PATRULLA
: jsr mvol         ; deja tipoc, y puede cumplir el paso (robar un coche asi)
 jsr gencar       ; el dibujo nuevo, su codigo y lo que comparte memoria con el
 jsr gentr
 jsr gens6
 jsr genpin
 lda #$FF
 sta cst
 sta cst+1
 lda #1
 sta cpe
 sta cpe+1
 stz cfl
 stz cfl+1
 lda #50
 jsr beep
 lda #90
 jmp beep
; C=1 si te ve la policia
teven: lda pst
 beq @no
 cmp #PFUERA
 beq @no
 cmp #PDETRAS
 bne @si
 lda persec
 cmp #200          ; (sale a 180: hay que haberla dejado atras)
 rol
 eor #1
 lsr
 rts
@si: sec
 rts
@no: clc
 rts
; --- lo que se pinta encima: el salto, el fogonazo y la mira del segundo jugador ---
arco: .byte 0,8,16,22,24,20,14,6
cefec: lda rob
 beq @fog
 stz vfu
 ldx robx          ; Lucia por el aire: de su coche (columna 19, fila 118) al otro
 lda ox,x
 ldy oz,x
 lda ytab,y
 tay
 sty idx
 jsr colobj        ; A = columna del centro del coche X
 sec
 sbc #19
 jsr @parte
 clc
 adc #19
 sta ca
 lda idx           ; fila de llegada
 lsr
 sec
 sbc #110-HOR
 jsr @parte
 clc
 adc #110
 ldy rob
 sec
 sbc arco-1,y
 sta top
 lda #<saltd
 ldx #>saltd
 ldy #SALH
 jsr @pon
@fog: lda gunt     ; fogonazo
 cmp #5
 bcc @mir
 stz vfu
 ldy #111
 lda #19
 ldx tlad
 beq :+
 ldy #124          ; encima de la patrulla
 txa
: sty top
 sta ca
 lda #<estre
 ldx #>estre
 ldy #ESTH
 jsr @pon
@mir: lda obj_t    ; flecha sobre el coche que hay que embestir
 cmp #OEMBES
 bne @dos
 lda obst
 beq @dos
 lda oz+NCA
 cmp #200
 bcs @dos
 tay
 lda fct
 and #4
 beq @dos
 lda ytab,y
 sta idx
 ldx #NCA
 jsr colobj
 dec
 sta ca
 ldy idx           ; por encima del techo: alto del coche a esa distancia
 lda tcsel,y
 tay
 lda idx
 clc
 adc #HOR-FLEH-1
 sec
 sbc sch,y
 clc
 adc pbaj+NCA
 sta top
 lda #<flecha
 ldx #>flecha
 ldy #FLEH
 jsr @pon
@dos: lda np
 beq @r
 lda rob
 bne @r
 lda aim           ; mira
 ldy #30
 sty idx
 jsr collat
 dec
 sta ca
 lda #HOR+30-14
 sta top
 lda #<cruz
 ldx #>cruz
 ldy #CRUH
@pon: sta sp0
 stx sp0+1
 sty t0
 lda #2
 sta sw
 stz em
 jsr blit
 bcs @r
 jmp mark
@r: rts
; A = diferencia (con signo) -> la parte que toca segun rob (NSAL-1..0)
@parte: sta t2
 lda #NSAL
 sec
 sbc rob
 tax
 lda #0
@s: dex
 bmi :+
 clc
 adc t2
 bra @s
: cmp #$80
 ror
 cmp #$80
 ror
 cmp #$80
 ror
 rts
; columna del centro del coche X (en la linea idx) o de la posicion lateral A
colobj: lda ox,x
collat: pha
 bpl :+
 eor #$FF
 inc
: asl
 asl
 sta t0
 ldy idx
 lda hw,y
 jsr mul8
 sta t0
 pla
 bmi :+
 lda cen,y
 clc
 adc t0
 bra @c
: lda cen,y
 sec
 sbc t0
@c: tay
 lda colT,y
 bpl :+
 lda #0
: rts
