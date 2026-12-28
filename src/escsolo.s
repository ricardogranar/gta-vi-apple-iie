; El compositor suelto, para tools/ver_escenas.py: el mismo codigo del juego (src/escenas.s) con lo justo para llamarlo
.setcpu "65C02"
.macpack longbranch
.segment "BSS"
escd: .res 48
.code
solo: lda $C083
 lda $C083
 ldx #$FF
 txs
 txa              ; pagina cero con algo reconocible: tiene que volver igual
: txa
 sta 0,x
 dex
 bne :-
 sta 0
hesc: lda #0
hhor: ldx #0
 jsr escena
sofin: jmp sofin
fontd: .incbin "fuente.bin"
.include "escenas.s"
