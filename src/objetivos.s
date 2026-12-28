; ===== OBJETIVOS DE MISION EN LA CARRETERA =====
; Los pone mcoche.s: obj_t, obj_a y obj_b, y llama a objini. obj_n es lo que falta; obj_t vuelve a 0 al lograrlo. El reloj y los avisos los
; lleva el motor de misiones.
;   obj_t              obj_a                       obj_b                 se logra cuando
;   1 OEMBES embestir  golpes que aguanta          tipo de coche (0-3)   se queda sin vida (a golpes o a tiros)
;   2 OPUERT pancartas cuantas                     -                     pasas por debajo de todas
OEMBES=1
OPUERT=2
.segment "BSSCOCHE"
obj_a: .res 1
obj_b: .res 1
obj_n: .res 1
obst: .res 1       ; 1 = el coche marcado ya ha salido
.bss
obj_t: .res 1
bont: .res 1       ; segundos de carretera tranquila hasta la siguiente pancarta de premio
BONO=6
.segment "COCHELC"
bonini: lda #BONO    ; al ponerse al volante
 sta bont
 rts
objini: stz obst
 lda obj_a
 sta obj_n
 rts
objpaso: lda obj_t
 beq @tra
 dec
 bne @pue
 lda obst     ; el coche marcado va en la ranura NCA
 bne @r
 lda ctl
 cmp #2
 beq @r
 lda ok+NCA
 beq :++
 lda otyp+NCA      ; si ya hay uno asi delante, es ese (el que venias siguiendo)
 cmp obj_b
 bne :+
 lda pbaj+NCA
 beq @ya
: lda oz+NCA
 cmp #60
 bcc @r
: ldx #NCA
 jsr nacoche
 lda obj_b
 sta otyp,x
 stz pbaj,x
 lda #150
 sta oz,x
@ya: inc obst
@r: rts
@tra: lda tick       ; nadie te sigue y la mision no pide nada: cada BONO segundos, una pancarta de premio (objpuerta)
 beq @r
 lda pst
 ora ctl
 ora pte
 bne @r
 dec bont
 bne @r
 inc bont           ; (si la ranura esta ocupada, al segundo siguiente)
 lda ok+NCB
 bne @r
 lda #BONO
 sta bont
@pue: lda ok+NCB   ; una pancarta detras de otra, en la NCB
 bne @r
 lda pst
 cmp #PJUNTO
 bcs @r
 ldx #NCB
 jsr nacoche
 lda #PUERTA
 sta otyp,x
 stz ov,x
 stz pbaj,x
 lda #230
 sta oz,x
 lda #1
 sta avr,x
 rts
objbien: stz obj_t
 jmp jingle
; Z=1 si X es el coche marcado
objmio: cpx #NCA
 bne :+
 lda obj_t
 cmp #OEMBES
 bne :+
 lda obst
 eor #1
: rts
; golpe o tiro al coche marcado (X = ranura). C=1 si lo era
objdado: lda obj_t
 cmp #OEMBES
 bne @no
 cpx #NCA
 bne @no
 lda obst
 beq @no
 lda obj_n
 beq @no
 dec obj_n
 bne @si
 inc avr,x         ; destrozado: se para
 stz ov,x
 phx
 jsr objbien
 plx
@si: sec
 rts
@no: clc
 rts
; velocidad ideal del coche marcado -> A. Depende de lo que corre el tuyo, para que se pueda con cualquiera; de lejos te espera (y no se
; pierde nunca: ocoche). El de SEGUIR cambia de marcha a cada tramo, y hay que ir pendiente
kseg: .byte 12,9,14,11
objvel: ldy tipoc
 lda tcap,y
 sec
 ldy mop
 cpy #OSEGUIR
 beq @seg
 ldy oz,x
 cpy #130
 bcs @len
 sbc #7
 rts
@seg: ldy oz,x
 cpy #100
 bcs @len
 pha
 lda seg
 and #3
 tay
 pla
 sbc kseg,y          ; C=0: uno menos
 rts
@len: sbc #18
 rts
; ha pasado la pancarta X a la altura del coche: A = distancia lateral
objpuerta: cmp #27
 bcs @no
 lda #15
 jsr beep
 lda #25
 jsr beep
 stz ok,x
 lda obj_t
 beq @bon
 cmp #OPUERT
 bne @no
 dec obj_n
 bne @no
 phx                ; X = la ranura: con ella siguen las demas (objmov)
 jsr objbien
 plx
@no: rts
@bon: lda #50        ; premio: el turbo lleno y un golpe menos
 sta nit
 lda hits
 beq :+
 dec hits
: lda #MPREMIO
 jmp avisa
