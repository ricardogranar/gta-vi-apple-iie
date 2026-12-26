; Cargador propio: Disk II (rutina $Cn5C de la tarjeta) o dispositivo de bloques (A2Pico)
.setcpu "65C02"
.segment "CODE"
.org $0800
FIRST=8          ; primera pista*8 = bloque 8
NTRK=10
 .byte $01
entry: jmp first
trk: .byte 1
sct: .byte 0
cnt: .byte 0
half: .byte 0
first: stx $2B
 txa
 lsr
 lsr
 lsr
 lsr
 ora #$C0
 sta jrom+2
 sta $FF
 stz $FE
 ldy #$FF
 lda ($FE),y
 beq floppy
 sta jblk+1       ; dispositivo de bloques
 lda $FF
 sta jblk+2
 lda #1
 sta $42
 stx $43
 stz $44
 lda #$20
 sta $45
 lda #FIRST
 sta $46
 stz $47
@l: jsr jblk
 bcs fail
 inc $45
 inc $45
 inc $46
 lda $46
 cmp #FIRST+NTRK*8
 bne @l
 jmp go
jblk: jmp $C700
fail: brk
floppy: lda #<next
 sta entry+1
 lda #>next
 sta entry+2
 lda #$20
 sta base
 stz $0800        ; un sector por llamada
newtrk: jsr step
 jsr step
 stz sct
 lda trk
 sta $41
rdsec: ldx sct
 lda phys,x
 sta $3D
 stz $26
 txa
 clc
 adc base
 sta $27
 ldx $2B
jrom: jmp $C65C
next: inc sct
 lda sct
 cmp #16
 bne rdsec
 clc
 lda base
 adc #16
 sta base
 inc trk
 lda trk
 cmp #NTRK+1
 bne newtrk
 jsr phase
 lda $C080,x      ; fase y motor apagados
 ldx $2B
 lda $C088,x
go: jmp $6000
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
base: .byte 0
phys: .byte 0,2,4,6,8,10,12,14,1,3,5,7,9,11,13,15
