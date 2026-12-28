; ===== TEXTOS DEL GUION (build/mundo.inc, que hace tools/mundo.py) =====
; mtexto descomprime a mbuf (codigos de tools/font.py, acabado en 255) el texto que empieza en (mp) y deja mp detras.
; msalta se lo salta. Gastan A, X e Y; msalta y msaltd, solo A. Se ejecutan donde se vean mpl, mpr, mnom, mtip y el guion.
; Antes de llamar: mtn = sitio del paso (0-32); mtc = cuantos faltan (0-99); mtk = tipo de coche (0-3; 4, cualquiera).
; Hacen falta en pagina cero: mp y mpg (2 bytes cada uno); en cualquier sitio: mtn, mtc, mtk, mtq (1) y mbuf (39 o mas).
mtexto: ldy #0
mtx: jsr mlee
 pha
 jsr msim
 pla
 cmp #MFIN0        ; los simbolos desde MFIN0 acaban el texto
 bcc mtx
 rts
msalta: jsr mlee
 cmp #MFIN0
 bcc msalta
 rts
msaltd: phy           ; lo mismo con un texto que esta en la memoria principal, mas deprisa (los nombres se buscan uno a uno)
 ldy #0
: lda (mp),y
 iny
 cmp #MFIN0
 bcc :-
 tya
 clc
 adc mp
 sta mp
 bcc :+
 inc mp+1
: ply
.ifdef MSEPARA
 lda #14               ; reloj de la musica: unos 130 ciclos
 jmp mreloj
.else
 rts
.endif
.ifndef MSEPARA
mlee: lda (mp)       ; con MSEPARA esta en foot.s, que sabe leer tambien la ventana de la auxiliar
 inc mp
 bne :+
 inc mp+1
: rts
.endif
; el simbolo A, a mbuf+Y. Cada pareja gasta 3 bytes de pila; anidan 11 veces como mucho
msim: cmp #MPAR0
 bcc @letra
 cmp #255
 beq @fin
 tax
 lda mpr-MPAR0,x
 pha
 lda mpl-MPAR0,x
 jsr msim
 pla
 bra msim
@letra: cmp #MTSITIO
 beq @sitio
 cmp #MTFALTAN
 beq @faltan
 cmp #MTTIPO
 beq @tipo
@pon: sta mbuf,y
 iny
.ifdef MSEPARA
 tya
 and #3
 bne @fi
 lda #19              ; cada cuatro letras
 jmp mreloj
@fi:
.endif
 rts
@fin: sta mbuf,y   ; sin avanzar: si era un texto dentro de otro, se escribe encima
 rts
@faltan: lda mtc    ; una o dos cifras
 ldx #MTCERO
: cmp #10
 bcc :+
 sbc #10
 inx
 bra :-
: adc #MTCERO
 cpx #MTCERO
 beq @pon
 pha
 txa
 jsr @pon
 pla
 bra @pon
@tipo: lda mtk
 sta mtq
 lda #<mtip
 ldx #>mtip
 bra @dentro
@sitio: lda mtn
 sta mtq
 lda #<mnom
 ldx #>mnom
@dentro: pha       ; el texto mtq de ese grupo, dentro del que se esta escribiendo
 lda mp
 sta mpg
 lda mp+1
 sta mpg+1
 pla
 sta mp
 stx mp+1
: dec mtq
 bmi :+
 jsr msaltd
 bra :-
: jsr mtx
 lda mpg
 sta mp
 lda mpg+1
 sta mp+1
 rts
