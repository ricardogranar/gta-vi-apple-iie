; --- MOTOR DE MUSICA POR SUCESOS: 2 voces + bateria, flancos exactos al ciclo ---
; Cada voz es un tren de pulsos (periodo mvp, ancho mvw, en ciclos). mvc = ciclos que faltan para el proximo pulso de
; cada voz, contados desde el ultimo encendido. Encender -> restar -> buscar el siguiente; si cae dentro del pulso se
; funden (OR), y si no, se apaga a su hora. El hueco que queda se gasta en tareas de 256 ciclos exactos (mhue): compas,
; notas, envolventes, bateria, teclado. Nada para las voces y el tempo sale de una cuenta exacta (mct).
; Voces: X=0 melodia, X=2 bajo (o el golpe de bateria, que ocupa su sitio mientras suena).
; Todos los caminos duran lo mismo o llevan su propio relleno (MREL): comprobar con tools/tempo.py tras tocar algo.
.macro MREL n                    ; fin de tarea: gasta n ciclos y vuelve a mhue
 .if ((n)-7) .mod 5 = 1
 nop
 nop
 nop
 ldy #((n)-13)/5
 .else
 .if ((n)-7) .mod 5 = 2
 nop
 .elseif ((n)-7) .mod 5 = 3
 bit mvm
 .elseif ((n)-7) .mod 5 = 4
 nop
 nop
 .endif
 ldy #((n)-7)/5
 .endif
 jmp mje
.endmacro
.macro MEN t                     ; la rama anterior no puede cruzar pagina (costaria 1 ciclo mas)
 .assert >(*)=>(t),error,"motor: una rama cruza pagina"
.endmacro
.macro MONV kk,aa                ; la cuenta de la otra voz, desde el pulso de la voz kk
 sec
 lda mvc+aa
 sbc mvc+kk
 sta mvc+aa
 lda mvc+aa+1
 sbc mvc+kk+1
 sta mvc+aa+1
.endmacro
.segment "TONO"          ; con el resto de la portada (game.cfg): solo suena alli y empieza pagina
mpag0: .byte $4C,$00,$66   ; (tres bytes cualquiera: con los de esta pagina se hace el ruido)
mon0: lda (mspk)    ; empieza el pulso de la melodia
 MONV 0,2
 jmp (mpont)
mon2: lda (mspk)    ; empieza el del bajo, bombo o ruido
 MONV 2,0
 jmp (mdv)
mbombo: inc mvp+3     ; bombo: cada pulso, 256 ciclos mas de periodo
 jsr mnada
 bit mvm
 bit mvm
 bit mvm
 bra mnoi
 MEN mnoi
mruido: ldy mnz       ; ruido: periodo al azar (los propios bytes de esta pagina), alrededor de mnd*256
 lda mpag0,y
 ora #$40
 sta mvp+2
 inc mnz
 lsr
 lda mnd
 adc #0
 sta mvp+3
 nop
mnoi: sec
 ldy #MNF
 bra monu
 MEN monu
mont: ldy #0
monu: lda mct       ; C=1
 sbc mvc,x
 sta mct
 lda mct+1
 sbc mvc+1,x
 sta mct+1
 lda mvp,x
 sta mvc,x
 lda mvp+1,x
 sta mvc+1,x
 lda mvw,x
 sta mem
 lda mvw+1,x
 sta mem+1
mbusca: lda mvc+2     ; X = voz con el pulso mas cercano
 cmp mvc
 lda mvc+3
 sbc mvc+1
 bcs @a
 MEN @a
 ldx #2
 bra @d
 MEN @d
@a: ldx #0
 nop
@d: lda mvc,x
 cmp mem
 lda mvc+1,x
 sbc mem+1
 bcs mapaga
 MEN mapaga
 jmp mmez
mapaga: stx mvm       ; C=1: esperar al final del pulso
 lda mem
 sbc melo,y
 tax
 lda mem+1
 sbc mehi,y
 tay
 txa
 lsr
 bcs @a
 MEN @a
@a: lsr
 bcc @b
 MEN @b
 bit mvm
@b: lsr
 bcc @c
 MEN @c
 bit mvm
 nop
@c: ora mh5,y
 tax
 inx
@d: bit mvm
 dex
 bne @d
 MEN @d
 lda (mspk)        ; fin del pulso
 ldx mvm
 sec
 lda mvc,x
 sbc mem
 sta mgap
 lda mvc+1,x
 sbc mem+1
 sta mgap+1
mhue: lda mgap+1       ; hueco largo: tareas de 256 ciclos
 beq mresto
 MEN mresto
 dec mgap+1
 ldx mjp
 inc mjp
 inc mjp
 jmp (mjt,x)
mje: dey
 bne mje
 MEN mje
 jmp mhue
mresto: lda mgap        ; lo que queda, exacto
 lsr
 bcs @a
 MEN @a
@a: lsr
 bcc @b
 MEN @b
 bit mvm
@b: lsr
 bcc @c
 MEN @c
 bit mvm
 nop
@c: tax
 inx
@d: bit mvm
 dex
 bne @d
 MEN @d
 ldx mvm
 jmp (mhpt,x)
mmez: iny              ; cae dentro del pulso: se funden (C=0)
 lda mvc,x
 adc mvw,x
 sta mem
 lda mvc+1,x
 adc mvw+1,x
 sta mem+1
 lda mem
 cmp melo,y        ; no puede acabar antes de lo que tarda la cuenta
 lda mem+1
 sbc mehi,y
 bcs @e
 MEN @e
 lda melo,y
 sta mem
 lda mehi,y
 sta mem+1
 bra @f
 MEN @f
@e: jsr mnada
 nop
 nop
@f: clc
 lda mvc,x
 adc mvp,x
 sta mvc,x
 lda mvc+1,x
 adc mvp+1,x
 sta mvc+1,x
 jmp mbusca
mpont: .word mont
mhpt: .word mon0,mon2
mnada: rts
; --- tareas: cada una acaba en MREL (256 ciclos de mhue a mhue) ---
MJAV=2
MJL2=4
MJDR=6
MJL0=8
MJE0=10
MJE2=12
MJD8=16
mjt: .word mjid,mstep,mjl2,mjdr,mjl0,mje0,mje2,mjid,mjd8
mstep: lda mlim   ; paso siguiente
 beq @z
 MEN @z
 dec
 beq mfin
 sta mlim
 bra @j
 MEN @j
@z: bit mvm
 bit mvm
 bit mvm
@j: lda mst
 inc
 ldx mtrk
 cmp trlen,x
 beq @w
 MEN @w
 sta mst
 MREL 256-61
@w: stz mst
 jsr mrew
 MREL 256-105
mfin: sta $C010
 rts
mrtr: ldy mvm       ; la voz X da su pulso en cuanto acabe esta tarea
 lda mvc,y
 sta mvc,x
 lda mvc+1,y
 sec
 sbc mgap+1
 sta mvc+1,x
 stz mgap+1
 stx mvm
 rts
mrew: ldy mtrk    ; al principio de la pista (el bajo va detras de la melodia)
 lda trllo,y
 sta mlp
 clc
 adc trlen,y
 sta mlp+2
 lda trlhi,y
 sta mlp+1
 adc #0
 sta mlp+3
 rts
mjid: ldx mvm       ; ha vencido el tick?
 lda mct+1
 clc
 adc mgap+1
 sec
 sbc mvc+1,x
 bpl @nd
 MEN @nd
 inc mbt
 ldy mtrk
 clc
 lda mct
 adc mtkl,y
 sta mct
 lda mct+1
 adc mtkh,y
 sta mct+1
 lda sbk
 inc
 and trsub,y
 sta sbk
 beq @p
 MEN @p
 ldx #MJE0
 cmp #8
 beq @m
 MEN @m
 stx mjp
 MREL 256-101
@m: ldx #MJD8
 stx mjp
 MREL 256-104
@p: ldx #MJAV
 stx mjp
 MREL 256-98
@nd: stz mjp
 lda mvp+1         ; con las dos voces calladas no se toca el altavoz: $C000 en vez de $C030
 and mvp+3
 cmp #$F0
 lda #0
 sbc #0
 and #$30
 sta mspk
; botones y teclado: en todos los huecos libres
 lda $C061
 ora $C062
 bmi @btn
 MEN @btn
 lda mflags       ; botones sueltos: limpiar bit 5 de espera
 and #$DF
 sta mflags
 stz mbt
 nop
 nop
 bra @kbd
 MEN @kbd
@btn: lda mflags  ; si bit 5 activo, ignorar boton mantenido de la accion previa
 and #$20
 beq @b2
 MEN @b2
 bit mvm
 nop
 nop
 bra @kbd
 MEN @kbd
@b2: lda mbt      ; un parasito en el cable no es una pulsacion: tiene que seguir ahi dos ticks despues (30-40 ms)...
 cmp #2
 bcs @fin
 MEN @fin
 nop
@kbd: lda mflags
 and #$10
 beq @k1
 MEN @k1
 lda $C010        ; la R con la que se entro sigue pulsada: no cuenta hasta soltarla
 bmi @mm
 MEN @mm
 lda mflags
 and #$EF
 sta mflags
 MREL 256-118
@mm: MREL 256-111
@fin: ldy #3      ; ...y sin un solo corte durante 11 ms, mas que medio ciclo de la red electrica
 ldx #0
@fij: lda $C061
 ora $C062
 bpl @sue
 dex
 bne @fij
 dey
 bne @fij
 rts              ; boton nuevo: salir de playtrack
@sue: stz mbt
@swj: jmp mhue
@k1: lda $C000    ; $C010 solo se toca si hay tecla: asi no se pierde la que llegue entre las dos lecturas
 bmi @k2
 MEN @k2
 MREL 256-111
@k2: sta $C010
 and #$7F
 bit mflags       ; portada (bit 7): menu
 bpl @k3
 jsr tkey
 bcs @out
 lda #2           ; el menu ha parado la musica: si hay un boton pulsado, que no espere otros dos ticks
 sta mbt
 lda t0           ; cambio de emisora
 bne @swj
 MREL 70          ; 256 justos si la tecla no hace nada
@k3: bvs @num      ; bit 6: teclas 1/2/3 cambian emisora en vivo
 cmp #$20         ; las flechas mantenidas no cortan la sintonia
 bcs @out
 MREL 256-130
@num: cmp #'1'
 bcc @out
 cmp #'4'
 bcs @out
 sec
 sbc #'1'
 sta mtrk
 clc
 adc #17
 jsr showmsg
 jsr mload
 bra @swj
@out: jmp mfin
mload: jsr mrew
 lda #$F0
 ldx #11          ; mvc, mvp y vb: las dos voces calladas
: sta mvc,x
 dex
 bpl :-
 stz mst
 stz sbk
 stz mbat
 stz mvm
 stz mgap
 stz mvc
 lda #12          ; las primeras notas se cargan en los 12 primeros huecos
 sta mvc+1
 sta mgap+1
 lda mtkl,y
 sta mct
 lda mtkh,y
 sta mct+1
 lda #<mont
 sta mdv
 lda #>mont
 sta mdv+1
 lda #$30
 sta mspk
 lda #$C0
 sta mspk+1
 lda #MJL2
 sta mjp
 rts
playtrack: stz mbt
 lda rnd          ; nunca cero
 ora #1
 sta rnd
 sta $C010
 jsr mload
 jmp mhue
mje0: ldx #0
 bit mvm
 jmp mjev
mje2: ldx #2       ; bajo o bateria
 lda mbat
 beq mjev
 MEN mjev
 dec mbat
 beq @f
 MEN @f
 inc mnd           ; el ruido se va aclarando: la caja decae
 MREL 256-48
@f: lda #<mont     ; se acabo el golpe: vuelve el bajo
 sta mdv
 lda mvb+2
 sta mvp+2
 lda mvb+3
 sta mvp+3
 MREL 256-61
mjev: lda mvp+1,x   ; envolvente: ancho del pulso
 cmp #$F0
 bne @viva
 MEN @viva
 cpx mvm       ; voz callada: su cuenta no vence nunca
 beq @cm
 MEN @cm
 sta mvc,x
 sta mvc+1,x
 MREL 256-58
@cm: MREL 256-51
@viva: lda mvk,x   ; al llegar al final, vuelve a mbu: la melodia repite un vaiven y el bajo se queda en el ultimo valor
 cmp mifi,x
 bcc @s
 MEN @s
 lda mbu,x
 bra @t
 MEN @t
@s: bit mvm
 bit mvm
@t: inc
 sta mvk,x
 tay
 stz mvw+1,x
 lda menvt,y
 asl
 rol mvw+1,x
 asl
 rol mvw+1,x
 sta mvw,x
 cpx #0
 bne @e
 MEN @e
 lda sbk
 ldy mtrk
 cmp trsub,y
 beq @g
 MEN @g
 ldy mvk
 lda mvtab,y       ; vibrato, solo en las notas largas: periodo + (0..2*MVC) - MVC
 clc
 adc mvb
 sta mvp
 lda mvb+1
 adc #0
 sta mvp+1
 sec
 lda mvp
 sbc #MVC
 sta mvp
 lda mvp+1
 sbc #0
 sta mvp+1
 MREL 256-156
@g: lda (mlp)     ; ultimo tick del paso: si viene otra nota, un respiro para que se oiga el ataque (al bajo ya lo separa la bateria)
 beq @h
 MEN @h
 lda #$F0
 sta mvp+1
 MREL 256-128
@h: MREL 256-124
@e: MREL 256-104
mjl0: ldx #0       ; nota nueva
 bra mjl
 MEN mjl
mjl2: ldx #2
 bit mvm
mjl: lda (mlp,x)
 tay
 sec
 lda mlp,x
 adc #0
 sta mlp,x
 lda mlp+1,x
 adc #0
 sta mlp+1,x
 cpy #1
 bcc @h
 MEN @h
 beq @r
 MEN @r
 lda nlo,y
 sta mvb,x
 sta mvp,x
 lda nhi,y
 sta mvb+1,x
 sta mvp+1,x
 lda mini,x
 sta mvk,x
 jsr mrtr
 MREL 256-144
@h: MREL 256-69
@r: lda #$F0
 sta mvb+1,x
 sta mvp+1,x
 MREL 256-81
mjd8: lda #MJE0     ; bateria a mitad del paso
 ldy #8
 bra mjdc
 MEN mjdc
mjdr: lda #MJL0
 ldy #0
 bit mvm
mjdc: sta mjp
 sty t0
 lda mst
 and #7
 ora t0
 ldx mtrk
 ora trdrm,x
 tay
 lda dpat,y
 beq @n
 MEN @n
 tay
 lda mdpar-1,y
 sta mdv
 lda mdpar,y
 sta mvp+3
 sta mnd
 lda mdpar+1,y
 sta mvw+2
 lda mdpar+2,y
 sta mvw+3
 lda mdpar+3,y
 sta mbat
 ldx #2
 jsr mrtr
 MREL 256-149
@n: MREL 256-66
.code
