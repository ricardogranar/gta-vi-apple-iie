; Arranque desde Disk II (rutina $Cn5C de la tarjeta) o dispositivo de bloques (A2Pico).
; $0800-$09FF = bloque 0 (lo unico que trae el firmware de bloques). $0A00-$0AFF = solo Disk II.
; Las dos ultimas paginas llevan cada una lo suyo en un sitio distinto, y tools/pack.py las funde en una: en el disquete son iguales y
; mientras se juega el cargador ocupa 512 octetos en vez de 768 (pila y pagina cero auxiliares, para la tecla G).
; Las pistas 1..NNUC+3 son el nucleo ($6000...) y la tarjeta de lenguaje ($D000-$FFFF) tal cual; las NALM siguientes, los
; bloques del almacen, que van a sus ranuras sin descomprimir (ver tools/pack.py y docs/MEMORIA.md); y las dos ultimas, la
; pantalla de la portada, que va directa a la pagina 2 y sustituye al logotipo.
; Ojo con la A2Pico: su firmware reciente solo arranca si $0800 vale 1, y el anterior devuelve $45 cambiado.
.setcpu "65C02"
.include "nblk.inc"
.include "idioma.inc"
.include "ranuras.inc"
NBLK=NNUC+3+NALM+2
NBAR=NALM
.include "barra.inc"
.segment "CODE"
.org $0800
 .byte $01
entry: jmp first
trk: .byte 1
sct: .byte 0      ; Disk II: sector; bloques: pagina de destino
half: .byte 0
first: sei
 cld
 stx $2B
 txa
 lsr
 lsr
 lsr
 lsr
 ora #$C0
 sta $FF
 stz $03F4         ; Ctrl-Reset a media carga vuelve a arrancar del disco (la ROM acaba de dejarlo apuntando al BASIC)
 sta $C000         ; un arranque en caliente puede venir de 80 columnas: con 80STORE la pantalla iria a la auxiliar
 sta $C00C
 stz $FE
 ldy #$FF
 ldx #$FF         ; la ROM no fija la pila al encender
 txs
 lda ($FE),y
 beq floppy
 sta jblk+1       ; dispositivo de bloques
 lda $FF
 sta jblk+2
@t: lda #$10
 sta sct
@l: lda sct
 sta $45
 and #$0F
 lsr
 sta $46
 lda trk
 asl
 asl
 asl
 ora $46
 sta $46
 stz $47
 stz $44
 lda #1
 sta $42
 lda $2B
 sta $43
 jsr jblk
 bcs fail
 inc sct
 inc sct
 lda sct
 cmp #$20
 bne @l
 jsr dotrk
 bra @t
jblk: jmp $C700
fail: lda $C051   ; error de lectura: texto visible, aviso en la ultima fila y zumbido continuo
 lda $C054
 ldx #flee-tlee
: lda tlee-1,x
 ora #$80
 sta $07D0+3,x
 dex
 bne :-
: lda $C030
: dex
 bne :-
 bra :--
floppy: lda #<fl2  ; pide a la ROM los sectores fisicos 1 y 2 a $0900 y $0A00
 sta entry+1
 lda #3
 sta $0800
 lda #1
 sta $3D
 lda #9
 sta $27
 lda $FF
 pha
 lda #$5B
 pha
 ldx $2B
 rts              ; salta a $Cn5C
fl2: jmp floppy2   ; los sectores 1 y 2 son iguales: da lo mismo cual haya caido en cada pagina
.assert >(*-1)=8,error,"esto se ejecuta antes de tener la segunda pagina"
; una pista leida en $1000-$1FFF: a su sitio, y seguir o arrancar
dotrk: ldx trk
 lda pags-1,x
 ldy #$83
 lsr               ; bit 0: banco 1 de la tarjeta
 bcc :+
 ldy #$8B
: ldx #$0E         ; bit 1: memoria principal ($C00F/E no hacen nada en modo grafico)
 lsr
 bcs :+
 ldx #4            ; $C004/5: escribir en auxiliar
 cmp #$C0/4
 bcc :+
 ldx #8            ; $C008/9: tarjeta de lenguaje auxiliar
: asl
 asl
 sta @d+2
 lda $C000,y       ; banco de la tarjeta de lenguaje, con escritura
 lda $C000,y
 lda #$10
 sta @s+2
 ldy #0
@p: sta $C001,x
@s: lda $1000,y
@d: sta $6000,y
 iny
 bne @s
 sta $C000,x
 inc @s+2
 inc @d+2
 lda @s+2
 cmp #$20
 bne @p
 lda $C082         ; ROM visible (la necesita el firmware de la tarjeta)
 lda trk
 sbc #NNUC+3       ; C=1
 bcc @no
 beq @no
 cmp #NALM+1       ; las dos de la portada no cuentan en la barra
 bcs @no
 pha
 dec
 bne :+
 jsr $6003         ; con el primer bloque del almacen llega el logotipo (muestra, en turnos.s)
: pla
 BARRA
@no: inc trk
 lda trk
 cmp #NBLK+1
 bcs go
 rts
go: ldx $2B
 lda $C088,x      ; motor apagado (inofensivo en otras tarjetas)
 lda $FF          ; de que tarjeta ha venido (origen, en turnos.s)
 jmp $6000
pags: .repeat NNUC,I
 .byte $60+I*$10+2
 .endrepeat
 .byte $D2,$E2,$F2
.repeat NALM,I
 .byte .mid(I*2,1,{RANURAS})
.endrepeat
 .byte $42,$52
tlee:
.if INGLES
 .byte "READ ERROR. PRESS CTRL-RESET"
.else
 .byte "ERROR AL LEER. PULSA CTRL-RESET"
.endif
flee:
.out .sprintf("arranque: %d de 512 bytes",*-$0800)
.assert *<=$0A00,error,"el arranque no cabe en 512 bytes"
.assert >(*-1)=9,error,"x"
.res $100
; ---- solo Disk II: en $0A00, a continuacion de donde acaba lo de $0900 ----
floppy2: lda $FF          ; ya con la pagina $0A00 en su sitio
 sta jrom+2
 lda #<next
 sta entry+1
 lda #>next
 sta entry+2
 stz $0800        ; a partir de aqui, un sector por llamada
newtrk: jsr step
 jsr step
 stz sct
 lda trk
 sta $41
rdsec: lda sct    ; orden fisico 0,2,4...14,1,3...15
 asl
 cmp #16
 bcc :+
 sbc #15
: sta $3D
 stz $26
 lda sct
 ora #$10
 sta $27
 ldx $2B
jrom: jmp $C65C
next: inc sct
 lda sct
 cmp #16
 bne rdsec
 lda trk
 cmp #NBLK
 bne :+
 jsr phase        ; ultima pista: apagar la fase del cabezal
 lda $C080,x
: jsr dotrk
 bra newtrk
step: jsr phase      ; apaga la fase actual (la ROM la deja encendida)
 lda $C080,x
 inc half
 jsr phase
 lda $C081,x       ; enciende la siguiente y espera al cabezal
 ldy #20
@a: ldx #200
@b: dex
 bne @b
 dey
 bne @a
 rts
phase: lda half
 and #3
 asl
 ora $2B
 tax
 rts
.assert *<=$0A00+PPLC,error,"la parte de Disk II y el final del bloque 0 no caben en la misma pagina"
.out .sprintf("  Disk II, hasta $%04X de $%04X",*,$0A00+PPLC)
.res $0B00-*
