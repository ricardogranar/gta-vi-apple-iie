; ===== LAS MISIONES AL VOLANTE: capa entre el motor (mision.s) y la carretera =====
; Habla con la carretera por los objetivos de objetivos.s (obj_t, obj_a, obj_b, obj_n, objini, obst) y la ranura NCA.
;   mcentra   al ponerse al volante (cocheentra)
;   mcobj     una vez por fotograma, desde drivelogic (parada.s); mclinea, la linea de texto cuando no hay nada mas urgente
;   encpat    ha caido o se ha quedado atras una patrulla (conserva X)
MCMIN=20           ; SEGUIR: a que distancia (oz) hay que ir
MCMAX=80
MCGRA=12           ; segundos para alcanzarlo la primera vez
.segment "BSSCOCHE"
mcop: .res 2       ; paso que esta puesto en la carretera
mcn: .res 1        ; lo que faltaba del objetivo en el fotograma anterior
mcq: .res 1        ; segundos que lleva casi parado
mcd: .res 1        ; SEGUIR: segundos de gracia
.segment "COCHELC"
mcentra: lda #$FF
 sta mcop
 sta mcop+1
 sta lastseg
 stz mcq
 stz mflc
 stz obj_t
 rts
; donde se baja: la parada en la que esta o, si se ha pasado de la del paso sin salir del distrito, la del paso
paref: ldx parada
 lda msit
 bmi :+
 jsr mllega
 ldx parada
 bcc :+
 ldx msit
 lda mpar,x
 and #31
 tax
: rts
encpat: phx
 jsr mpatr
 plx
 rts
; la linea de la mision (A = MMOTOR) o, casi parado, la parada en la que te dejaria (MPUERTA)
mclinea: lda spd
 cmp #14
 bcs @mot
 lda tick
 beq :+
 inc mcq
: lda mop            ; enseguida si es la parada del paso; si no, a ratos con el objetivo
 cmp #OIR
 bcc @mot
 ldx msit
 bmi :+
 jsr mllega
 bcs @ofr
: lda mcq
 and #3
 cmp #2
 bcc @mot
@ofr: jsr paref
 lda mparl,x
 cmp mlb
 beq :+
 sta mlb
 lda #$FF
 sta curm
: lda #VBBAJAR
 sta mla
 lda #MPUERTA
 rts
@mot: lda #MMOTOR
 rts
; el paso en curso, traducido a un objetivo de la carretera; y lo que pasa en ella, contado al motor
mcobj: lda mpc
 cmp mcop
 bne @nue
 lda mpc+1
 cmp mcop+1
 beq @sig
@nue: lda mpc
 sta mcop
 lda mpc+1
 sta mcop+1
 stz obj_t
 stz mflc
 lda mop
 cmp #OEMBESTIR
 beq @emb
 cmp #OSEGUIR
 beq @seg
 cmp #OMETA
 bne @r
 lda mn
 sta obj_a
 lda #2
 bra @pon
@emb: lda marg
 lsr
 lsr
 lsr
 lsr
 sta obj_b
 lda mn
 bra @e2
@seg: lda #MCGRA
 sta mcd
 lda #1              ; siempre es un taxi
 sta obj_b
 lda #99             ; aqui los golpes no cuentan
@e2: sta obj_a
 lda #1
@pon: sta obj_t
 jsr objini
 lda obj_n
 sta mcn
@r: rts
@sig: lda mop
 cmp #OEMBESTIR
 beq @cta
 cmp #OMETA
 beq @cta
 cmp #OSEGUIR
 beq @dis
 cmp #ODERRIBAR
 bne @r
 lda sig             ; que no falten patrullas
 cmp #2
 bcs @r
 lda #2
 sta sig
 jmp hudline
@cta: lda obj_n
 cmp mcn
 bcs @r
 dec mcn
 lda mop
 cmp #OMETA
 beq :+
 jmp mgolpe
: jmp mpuerta
@dis: lda tick
 beq @r
 lda obst
 beq @r              ; aun no ha salido
 ldx #1              ; y que se sepa si va cerca o lejos
 lda oz+NCA
 cmp #MCMIN
 bcc @fu
 inx
 cmp #MCMAX+1
 bcs @fu
 ldx #0
 jsr @avi
 stz mcd
 sec
 jmp mdist
@fu: jsr @avi
 lda mcd         ; hasta que lo alcanza por primera vez
 beq :+
 dec mcd
 rts
: clc
 jmp mdist
@avi: cpx mflc
 beq :+
 stx mflc
 lda #2
 tsb mdir
: rts
.code
