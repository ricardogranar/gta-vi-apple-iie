; barra de progreso (pagina hi-res 2, filas 180-183: donde luego va el menu, sobre negro en el logotipo y en la lamina); A = bloque recien cargado (1..NBAR)
.macro BARRA
 asl
 clc
 adc #18-NBAR
 tay
 lda #$7F
 ldx #2
: sta $5350,y
 sta $5750,y
 sta $5B50,y
 sta $5F50,y
 iny
 dex
 bne :-
 lda $C050
 lda $C052
 lda $C055
 lda $C057
.endmacro
