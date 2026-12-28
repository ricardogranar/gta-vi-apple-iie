; ===== tablas del motor: se calculan al subir al coche, para no llevarlas en el disco ni ocupar memoria a pie =====
m7l=TCO+$230      ; 7*fila/2: pintores
m7h=TCO+$290
hw=TCO+$530       ; medio ancho de la carretera
bw=TCO+$580       ; ancho y separacion de los edificios
bo=TCO+$830
s6l=TCO+$B30      ; SKC+6*fila: copia del cielo
s6h=TCO+$B90
cda=TCO+$C00      ; dibujo y mascara del coche (780 bytes)
zv0=TCO+$F0C      ; borrado en negro por columnas: stz fila,x para las filas 85..159
zv1=TCO+$FEE
ytab=TCO+$10D0    ; distancia -> linea (desde el horizonte): 2400/(z+32), como mucho 74
gentab: ldx #0
: lda #$FF        ; fuera por la izquierda
 sta colT,x
 stz bitT,x
 inx
 cpx #58
 bne :-
 stz t0
 stz t1
@c: lda t0
 sta colT,x
 lda t1
 sta bitT,x
 lda t0
 cmp #40
 bcs :++
 lda t1
 adc #2
 cmp #7
 bcc :+
 sbc #7
 inc t0
: sta t1
: inx
 bne @c
 jsr gens6
 jmp gentb2
gens6: ldx #0
 lda #<SKC        ; SKC+6x y 7x (gentr pisa las de 7x)
 sta t0
 lda #>SKC
 sta t1
 stz t2
 stz t3
@m: MRELOJ #5
 CAMPO
 lda t0
 sta s6l,x
 clc
 adc #6
 sta t0
 lda t1
 sta s6h,x
 adc #0
 sta t1
 lda t2
 sta m7l,x
 adc #7           ; C=0
 sta t2
 lda t3
 sta m7h,x
 adc #0
 sta t3
 inx
 cpx #86
 bne @m
 rts
; ytab sin dividir: baja k mientras (2k-1)*(z+32) > 4800
YP=(2*74-1)*32
gentb2: lda #<YP
 sta sl
 lda #>YP
 sta sh
 lda #2*74-1
 sta t1           ; 2k-1
 ldx #0
@y: lda t1
 inc
 lsr
 sta ytab,x
 inx
 beq @yf
 clc
 lda t1
 adc sl
 sta sl
 bcc @yc
 inc sh
@yc: lda #<4800
 cmp sl
 lda #>4800
 sbc sh
 bcs @y
 dec t1
 dec t1
 txa              ; producto - 2(z+32)
 adc #32          ; C=0
 ldy #0
 bcc :+
 iny
: asl
 sta t2
 tya
 rol
 tay
 sec
 lda sl
 sbc t2
 sta sl
 sty t2
 lda sh
 sbc t2
 sta sh
 bra @yc
@yf: dec ytab+160 ; (12,5 se redondea a 12)
; tablas casi lineales: destino, valor inicial, paso y 80 bits (1 = un paso mas)
 lda #<dlt
 sta sp0
 lda #>dlt
 sta sp0+1
@t: ldy #1
 lda (sp0),y
 beq @z
 sta dp+1
 lda (sp0)
 sta dp
 iny
 lda (sp0),y
 sta t0
 iny
 lda (sp0),y
 sta t1
 lda #4
 jsr @av
 ldy #0
@b: tya
 and #7
 bne :+
 lda (sp0)
 sta t2
 lda #1
 jsr @av
: lda t0
 sta (dp),y
 lsr t2
 adc t1
 sta t0
 iny
 cpy #80
 bcc @b
 bra @t
@av: clc
 adc sp0
 sta sp0
 bcc :+
 inc sp0+1
: rts
@z: lda #<zv0      ; borrado en negro por columnas
 sta dp
 lda #>zv0
 sta dp+1
 lda #<zv1
 sta dp2
 lda #>zv1
 sta dp2+1
 ldx #HOR
 ldy #0
: lda #$9E
 jsr genfa
 cpx #160
 bne :-
 lda #$60
 jmp gen2
