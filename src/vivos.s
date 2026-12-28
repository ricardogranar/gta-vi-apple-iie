; ===== HORIZONTES VIVOS: el avion que despega (AEROPUERTO) y el haz del faro (FARO) =====
; Se pintan sobre el cielo cada fotograma y se anotan con mark, que repone la copia limpia. No salen mientras cambia el
; distrito (pte) ni con el helicoptero encima (hel), para no pasar del presupuesto.
.bss
avc: .res 1        ; columna del avion (con signo)
avr_: .res 1       ; su fila
avt: .res 1        ; segundos hasta el siguiente despegue (0 = volando)
.segment "COCHELC"
AVIOF=24           ; fila a la que llega
vivini: lda #2
 sta avt
 rts
cvivos: lda pte
 ora hel
 bne @r
 lda dis
 cmp #4
 beq @avi
 cmp #5
 beq @faro
@r: rts
@avi: lda avt
 beq @vue
 lda tick
 beq @r
 dec avt
 bne @r
 lda #40           ; sale por la derecha, a ras de pista
 sta avc
 lda #63
 sta avr_
 rts
@vue: lda fct
 and #1
 bne :+
 dec avc
: lda avc
 cmp #31
 bpl :+            ; ya ha cogido velocidad: sube
 lda avr_
 cmp #AVIOF+1
 bcc :+
 dec avr_
: lda avc
 cmp #<-6
 bne :+
 lda #7
 sta avt
 rts
: sta ca
 lda avr_
 sta top
 lda #<avion
 sta sp0
 lda #>avion
 sta sp0+1
 lda #AVIW
 sta sw
 lda #AVIH
 sta t0
 stz em
 jsr blit
 bcs @r2
 jmp mark
@r2: rts
; faro: la lampara esta en las columnas 4 y 5, filas 41-43. Ocho fases de ocho fotogramas
@faro: lda fct
 lsr
 lsr
 lsr
 and #7
 tax
 ldy @ini,x
@s: lda #12
 jsr mreloj
 lda @seg,y
 beq @r2
 sta top
 inc
 sta bot
 lda @seg+1,y
 ldx @seg+2,y
 phy
 pha
 txa
 tay
 pla
 jsr helfi
 ply
 iny
 iny
 iny
 bra @s
@ini: .byte @s0-@seg,@s1-@seg,@s2-@seg,@s3-@seg,@s4-@seg,@s5-@seg,@s6-@seg,@s6-@seg
@seg:
@s0: .byte 42,2,2, 41,0,2, 43,0,2, 0       ; fila, columna y ancho
@s1: .byte 42,2,2, 0
@s2: .byte 41,4,2, 42,4,2, 43,4,2, 0
@s3: .byte 42,6,3, 0
@s4: .byte 42,6,4, 41,10,5, 43,10,5, 40,15,5, 44,15,5, 0
@s5: .byte 42,6,3, 0
@s6: .byte 0
