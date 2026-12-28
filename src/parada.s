; ===== AL VOLANTE: el fotograma de lo que no es dibujo (drivelogic): misiones, bajarse, avisos y detenciones =====
; El anillo tiene 24 paradas (dos tramos cada una): parada = seg/2; mparl dice en que pantalla se baja en cada una (mcoche.s, paref).
; Al bajar, footenter recibe:
;   siguen  cuantos policias llegan contigo (0 si los habias perdido)
;   llegan  fotogramas a pie (25 por segundo) hasta que aparece el primero (sigue, en lucha.s)
;   vengo   1 = se acaba de bajar del coche (lo borra escpon)
.bss
parada: .res 1
siguen: .res 1
llegan: .res 1
vengo: .res 1
.segment "BSSCOCHE"
tdet: .res 1       ; segundos que faltan para que te detengan (0 = no hay cuenta)
medad: .res 1      ; fotogramas que lleva puesto el mensaje
ctu: .res 1        ; ultimo numero de la cuenta atras
MMIN=14            ; los que dura un aviso como poco, para que de tiempo a leerlo (salvo la orden de alto y los controles)
.segment "COCHELC"
LLEGMIN=45         ; fotogramas a pie que tarda como poco en aparecer el que te sigue: da tiempo a apartarse del borde
MCERCA=40          ; persec por debajo del cual, si paras, te detienen
drivelogic: jsr sirena
 jsr detener
 jsr objpaso
 lda seg
 cmp lastseg
 beq :+
 sta lastseg
 lsr
 sta parada
 lda #2            ; la distancia de la pista
 tsb mdir
: jsr mcobj        ; la mision (mcoche.s)
 lda campos
 jsr mpaso
 lda mrec
 beq :+
 pla
 pla
 jmp mrecar
: lda mhud
 beq :+
 stz mhud
 stz vfu
 jsr hudline
: lda mjin
 beq :+
 stz mjin
 jsr jingle
; bajarse
: lda spd
 cmp #14
 bcs @anda
 lda act
 bpl @msg
 jsr mbajar         ; si el paso deja
 bcc @msg
 stz mtmr           ; los avisos del volante se quedan en el coche
 jsr cuantos
 lda #1
 sta vengo
 lda #4
 sta entm
 pla
 pla
 jsr paref
 lda mparl,x
 jmp footenter
@anda: stz mcq
; que linea toca, de mas a menos urgente
@msg: lda tdet
 beq :++
 jsr roto
 lda #MRODEA
 bcs :+
 lda #MALTO
: jmp @ya
: lda ctl          ; con la valla delante, por donde se pasa
 cmp #2
 bne :+
 jsr ctdice
 jmp @ya
: lda mtmr
 beq :+
 dec mtmr
 lda mmsg          ; el ultimo golpe, que te siguen y un control mandan mas que lo que hace el boton 1
 cmp #MGOLPE
 beq @ya
 cmp #MSIGUE
 beq @ya
 cmp #MCONI
 bcc :+
 cmp #MCONI+3
 bcc @ya
: lda mavt         ; lo que dice el motor de misiones: cumplida, fallo...
 bne @mot
 lda pst           ; con la patrulla al lado o pegada detras, el boton 1 dispara (robo.s)
 beq :+
 cmp #PFUERA
 bcs :+
 cmp #PJUNTO
 lda #MLADO
 bcs @m
 ldy persec
 cpy #PTIRO
 bcc @m
: lda robable
 beq :+
 ldx msit          ; en la parada del paso, "frena" va antes que saltar al coche de al lado
 bmi @sal
 jsr mllega
 bcs :+
@sal: lda #MSALTA
 bra @m
: lda mtmr
 beq :+
 lda mmsg
 bra @m
: jsr roto         ; sin coche: a por otro
 lda #MROTO
 bcs @m
 jsr mclinea        ; la mision o donde te bajarias (mcoche.s)
 bra @m
@mot: lda #MMOTOR
@m: cmp curm       ; el que hay, hasta que haya dado tiempo a leerlo
 beq @ya
 ldy medad
 cpy #MMIN
 bcs @ya
 ldy curm
 bmi @ya           ; (una linea del motor, o nada puesto todavia)
 tya
@ya: jsr radmsg
 cmp curm
 beq :+
 stz medad
: inc medad
 bne :+
 dec medad
: pha
 jsr mcampo
 pla
 jsr showmsg
 jsr cuenta
 jmp mcampo
; cuantos vienen y cuando
cuantos: stz siguen
 stz llegan
 stz tdet
 lda pst
 beq @r
 cmp #PFUERA
 beq @r
 lda #1
 ldy sig
 cpy #3
 bcc :+
 inc
 cpy #5
 bcc :+
 inc
: sta siguen
 lda #LLEGMIN
 ldy pst
 cpy #PDETRAS
 bne :+
 lda persec
 lsr
 clc
 adc #LLEGMIN
: sta llegan
@r: rts
; parado con la policia encima, o destrozado y con ella al lado: 4 segundos para arrancar, cambiar de coche o bajarte
detener: lda rob   ; en pleno salto no corre el tiempo
 bne @r
 ldx #10           ; la cuenta empieza al pararse de verdad (un choque no basta) y se corta al volver a andar
 lda tdet
 bne :+
 ldx #4
: stx t0
 lda pst
 beq @no
 cmp #PFUERA
 beq @no
 cmp #PDETRAS
 beq @det
 jsr roto
 bcs @si
 lda spd
 cmp t0
 bcs @no
 bra @si
@det: lda spd
 cmp t0
 bcs @no
 lda persec
 cmp #MCERCA
 bcs @no
@si: lda tdet
 bne :+
 lda #5
 sta tdet
 bra @p
: lda tick
 beq @r
 dec tdet
 beq @ya
@p: lda #30
 jmp beep
@ya: lda #1
 sta busted
@r: rts
@no: stz tdet
 rts
; numero de la cuenta atras, al final del mensaje de alto
cuenta: lda tdet
 beq @r
 cmp ctu
 beq @r
 ldx lpp            ; (el mensaje, entero)
 bne @r
 sta ctu
 clc
 adc #14            ; el 0 de la fuente
 sta mbuf+37
 lda #38
 sta lpa
 inc
 sta lpz
 lda #2
 sta lpp
@r: rts
