; ===== DISTRITOS: anillo de 48 tramos (6 distritos de 8), cada uno con su horizonte, ancho de carretera, arcen y adornos =====
.bss
dis: .res 1        ; distrito que se ve: 0 centro, 1 playa, 2 puerto, 3 Habana, 4 aeropuerto, 5 faro
pte: .res 1        ; cambio de distrito: 0 no, 1 despejando el arcen, 2 dibujando el horizonte nuevo, 3 llega el viaducto
dsig: .res 1       ; distrito siguiente
txn: .res 4        ; texturas del siguiente
txo: .res 1        ; 0 o 64: que copia de los bordes esta en uso
.segment "COCHE"
htapa: .byte 0,0,0,$7F,0,0    ; cielo de las filas 0..21
; ancho de la carretera (1/256 por linea) y hasta donde se puede salir. Los valores estan escogidos con tools/motor.py (coche)
kan: .byte 205,205,170,155,230,164
kpx: .byte 46,46,36,31,46,34
kox: .byte 130,130,155,171,117,161   ; 8192/ancho junto al coche: de px a 1/64 (apx)
; texturas del arcen: claro impar, claro par, oscuro impar, oscuro par (el bit 7 no se ve: con el, ninguna vale 0)
karc: .byte $08,$22,$2A,$55
 .byte $55,$2A,$77,$5D
 .byte $80,$08,$41,$80
 .byte $7F,$7F,$6B,$5D
 .byte $22,$14,$2A,$08
 .byte $80,$80,$0F,$78
; todo lo del distrito dis, de golpe (al subir al coche)
distini: ldy dis
 lda htapa,y
 sta dia
 lda kpx,y
 sta pxl
 lda kan,y
 ldx #74
: jsr anchl
 dex
 bpl :-
 jmp texturas      ; (en la copia que se este leyendo: al repetir una mision al volante el turno no se vuelve a traer)
; medio ancho de la linea X y separacion de los edificios, con el factor A (lo conserva)
anchl: pha
 stx t0
 jsr mul8
 clc
 adc #4
 sta hw,x
 sta t0
 lsr
 lsr
 sta t1
 lsr
 lsr
 lsr
 pha
 clc               ; reloj del arcen de esa pareja (pista, en motor.s): cuanto mas ancha la carretera, menos columnas
 adc t1
 eor #$FF
 adc #KXCU
 pha
 txa
 lsr
 bcs :+
 tax
 pla
 pha
 sta $C005
 sta xcu,x         ; turno:ok (RAMWRT activo)
 sta xcu+NJP,x     ; turno:ok (RAMWRT activo)
 sta $C004
 txa
 asl
 tax
: pla
 pla
 sec
 adc t0
 clc
 adc t1
 cmp #120
 bcc :+
 lda #120
: sta bo,x
 pla
 rts
KXCU=39            ; 30 de la pareja y 7 de su mitad de la vuelta
; texturas del arcen y sus bordes (tablas xi/xd de pista.inc, en la auxiliar)
texturas: lda dis
texdis: asl
 asl
 tax
 ldy #0
@t: lda karc,x
 sta tx0,y
 sta t0
 phx
 MRELOJC #77
 ldx #6
@b: lda dmw,x      ; la linea blanca del borde
 sta t1
 lda DM,x
 dec
 and t0
 ora t1
 sta $C005
 phx
 pha
 txa
 clc
 adc t7y,y
 ora txo
 tax
 pla
 sta xib,x         ; turno:ok (RAMWRT activo)
 plx
 lda DM,x         ; a la derecha, lo que queda despues de los tres puntos
 dec
 ora t1
 eor #$7F
 and t0
 ora t1
 phx
 pha
 txa
 clc
 adc t7y,y
 ora txo
 tax
 pla
 sta xdb,x         ; turno:ok (RAMWRT activo)
 plx
 sta $C004
 dex
 bpl @b
 plx
 inx
 iny
 cpy #4
 bne @t
 rts
t7y: .byte 0,7,14,21
; texturas del distrito dsig en la reserva: se cambian, se calculan y se vuelven a cambiar
txprep: jsr txcam
 lda dsig
 jsr texdis
; cambia las texturas en uso por las de la reserva
txcam: lda txo
 eor #$40
 sta txo
 ldx #3
: lda tx0,x
 ldy txn,x
 sta txn,x
 sty tx0,x
 dex
 bpl :-
 lda #<atxcam
 sta vpp
 lda #>atxcam
 sta vpp+1
 jmp skgo
.segment "AUXCOCHE"
; los bordes estan dos veces en la misma pagina (xib y, 64 bytes mas alla, xin): se cambia la direccion en las ocho instrucciones
; que los leen (pista, en motor.s)
atxcam: sta $C005
.repeat 8,K
 lda .ident(.sprintf("pmod%d",K))+1
 eor #$40
 sta .ident(.sprintf("pmod%d",K))+1
.endrepeat
 lda #34
 jsr mreloj
 sta $C004
 rts
.segment "COCHE"
; horizonte entero, al subir al coche
hentero: lda #<AXS
 sta dp
 lda #>AXS
 sta dp+1
 lda dia
 ldx #>(HF0*40)+1
 ldy #0
 sta $C005
: sta (dp),y
 iny
 bne :-
 inc dp+1
 dex
 bne :-
 sta $C004
 lda dis
 jsr hini
: lda #255
 jsr hpaso
 bcc :-
 rts
.segment "COCHE"
