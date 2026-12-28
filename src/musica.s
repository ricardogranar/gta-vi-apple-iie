; ===== MUSICA DE FONDO Y EFECTOS: suenan mientras se juega, sin parar nada (docs/MUSICA.md) =====
; No hay interrupciones: el tiempo lo cuenta el propio programa. "mclk" sube 1 por cada 16 ciclos (cada tramo del
; dibujo suma lo que tarda, con MRELOJ o con mreloj) y al pasar de 255 toca mover el altavoz (mclic). "mclic" le suma
; "256 - semiperiodo de la nota", con su fraccion, asi que los retrasos no se acumulan y la nota queda afinada.
; La partitura y los efectos avanzan por campos de la pantalla (50 por segundo): vpoll llama a musfr en cada uno.
; Hay un solo altavoz: un efecto SUSTITUYE a la nota mientras dura y la partitura sigue contando por debajo.
; Cada turno tiene lo suyo y lo comun es del nucleo. INTERFAZ PARA UNA CARRETERA y calibrado: docs/MUSICA.md
;  - Tiempo: MRELOJC #n (n = ciclos/16) detras de cada tramo, o "lda #n / jsr mreloj". Conserva X e Y; destruye A; deja C=0.
;  - Si toca golpe hay un jsr (2 bytes de pila). Vale con RAMRD activo y con el banco 1: todo esta en pagina cero y en LC por
;    encima de $E000.
;  - Partitura: "jsr mcampo" cada 8000 ciclos o menos con la memoria principal a la vista. Destruye A, X, Y y nada mas.
;  - Tono: musfr deja en mpi:mpf "256 - semiperiodo" (unidades de 16 ciclos y fraccion) y en mson que suena: $80 nota,
;    $C0 ruido, 1-4 bajo o motor del coche, 0 nada. Nadie mas los toca ni mueve el altavoz por su cuenta.
;  - Efectos: "lda #<lista / ldy #>lista / jsr efecto" (formato: MEF) o "lda #periodo / jsr beep".
.bss
moff: .res 1       ; 1 = el jugador ha quitado la musica (M)
mbuc: .res 1       ; 1 = en bucle (R). 0, lo normal: al llegar a cada sitio suena una frase de su cancion y se calla
mfr: .res 1        ; pasos de esa frase que ya han sonado
mcal: .res 1       ; 1 = la frase ha acabado: silencio (al volante, el motor) hasta el sitio siguiente
emis: .res 3       ; emisora de cada sitio: 0 a pie, 1 coche, 2 Malibu
mlug: .res 1       ; sitio en el que se esta
mnsg: .res 1       ; lo que sonaba (mns) al empezar una carga, mas 1, para seguir por la misma nota; 0 = nada guardado
mcnt: .res 1       ; campos que le quedan al paso de la partitura
mcnf: .res 1       ; y su fraccion
mvue: .res 1       ; vueltas dadas
mpau: .res 1       ; 1 = suena el bajo solo (entre vueltas)
mni: .res 1        ; nota de la partitura (mpi, mpf y mson cuando no hay efecto)
mnf: .res 1
mns: .res 1
mmo: .res 1        ; al volante y con la musica quitada: tono del motor (0 = callado). Lo pone mmotor
mcv: .res 1        ; al volante: campos ya atendidos (de vfa/2)
rmt: .res 1        ; fotogramas que le quedan al letrero de la radio
rmp: .res 1        ; 1 = lo ha pedido el jugador con M o R: sale tambien delante de una puerta, de un coche o en una parada
mvis: .res 1       ; emisoras (bits) que ya han salido en el letrero: al llegar a un sitio solo sale la primera vez de cada una
mmem: .res 24      ; por donde iba cada emisora: mcnt a mnf (6), mns + 1 (0 = no ha sonado) y mst
efn: .res 1        ; campos que le quedan al paso del efecto en curso (0 = ninguno)
efd: .res 1        ; lo que cambia su tono en cada campo
efw: .res 1        ; tonos apuntados en efb (0 = no suena de alli)
efb: .res 22       ; tonos seguidos de beep, con el mismo formato que una lista
; un paso de un efecto: tipo ($80 tono, $C0 ruido, 0 silencio), campos (1-63), semiperiodo en unidades de 16 ciclos y lo que
; sube o baja en cada campo (positivo: mas grave). La lista acaba en 0
.macro MEF tipo,campos,semi,cae
 .byte tipo|campos,<(259-(semi)),<(-(cae))
.endmacro
.segment "LC"      ; por encima de $E000: se ve tambien con RAMRD activo y con el banco 1
mreloj: clc         ; lo mismo, como subrutina: suma A
 adc mclk
 sta mclk
 bcs mclic
 rts
mclic: bit mson     ; conserva X e Y; C=0 al salir. Solo gasta los 2 bytes de pila del jsr
 bpl mclicm
 bvs mclicx
mclics: bit $C030
mclicc: clc
 lda mclf
 adc mpf
 sta mclf
 lda mclk
 adc mpi
 sta mclk
 bcs mclic        ; mas de medio periodo tarde (un tramo largo sin reloj): recupera el golpe y no pierde la fase
mclicr: rts
mclicm: lda mson    ; bajo y motor del coche: un golpe de cada msd
 beq mclicc
 dec mson
 bne mclicc
 lda msd
 sta mson
 bra mclics
mclicx: lda rnd     ; ruido: se mueve o no, al azar
 asl
 bcc :+
 eor #$1D
: sta rnd
 bpl :+
 bit $C030
: clc              ; (el ruido no lleva fraccion: 12 ciclos menos por golpe, y son muchos)
 lda mclk
 adc mpi
 sta mclk
 bcs mclicx
 rts
mclicz:             ; (tools/calibra.py: de mclicp a aqui es el golpe, que no cuenta como tiempo)
.assert mreloj>=$E000,error,"el reloj de la musica tiene que verse con el banco 1"
; cada emisora recuerda por donde iba mientras suena otra: al bajar del coche sigue la de la calle, y al volver a subir, la del coche
MEMI=mns-mcnt
.assert MEMI=6,error,"mcnt, mcnf, mvue, mpau, mni, mnf y mns van seguidas"
mguar: ldx mtrk      ; guarda la que sonaba (se acaba de pasar por mcalla). Destruye A, X e Y
 bmi @r
 lda moff           ; quitada, lo que hay es el motor del coche
 bne @r
 ldy mbem,x
 ldx #0
: lda mcnt,x
 sta mmem,y
 iny
 inx
 cpx #MEMI
 bne :-
 lda mnsg
 sta mmem,y
 lda mst
 sta mmem+1,y
@r: rts
mrecu: ldx mtrk       ; sigue por donde iba, si ya habia sonado
 ldy mbem,x
 lda mmem+MEMI,y
 beq @r
 sta mnsg
 lda mmem+MEMI+1,y
 sta mst
 ldx #0
: lda mmem,y
 sta mcnt,x
 iny
 inx
 cpx #MEMI
 bne :-
 jmp mrsig
@r: rts
mbem: .byte 0,8,16
mtecla: lda kev      ; R: la cancion de este sitio, en bucle; otra vez R, otra cancion. M: silencio; otra vez M, como al principio. Sin parar el juego
 cmp #'M'
 beq @m
 cmp #'R'
 bne @r
 stz moff
 lda mbuc
 bne @otra
 inc mbuc
 lda mtrk
 bra @av
@otra: ldx mlug
 lda emis,x
 inc
 cmp #3
 bcc :+
 lda #0
: sta emis,x
 bra @av
@m: stz mbuc
 lda moff
 eor #1
 sta moff
 lda mtrk
@av: jsr muscam
 inc rmp
 stz mtmr
@r: rts
.code
; --- un campo de pantalla mas (50 por segundo) ---
musfr: jsr mpart    ; la partitura avanza siempre, aunque un efecto la tape
 lda efn
 beq efnota
 dec efn
 beq efsig
 clc
 lda mpi
 adc efd
 sta mpi
 rts
efsig: lda (efp)    ; siguiente paso del efecto, o la nota si se ha acabado
 beq :+
 tax
 and #$3F
 sta efn
 txa
 and #$C0
 sta mson
 ldy #1
 lda (efp),y
 sta mpi
 iny
 lda (efp),y
 sta efd
 stz mpf
 clc
 lda efp
 adc #3
 sta efp
 bcc @r
 inc efp+1
@r: rts
: stz efw
efnota: lda mni      ; sin efectos: la nota
 sta mpi
 lda mnf
 sta mpf
 lda mns
 beq @p
 bmi @p
 sta msd
 ldx mson           ; bajo o motor: que siga por donde iba
 beq @p
 bpl @r
@p: sta mson
@r: rts
; A (bajo) e Y (alto) = lista de pasos: empieza ya, en lugar del que hubiera. No detiene el juego.
efecto: sta efp
 sty efp+1
 stz efw
 stz efn
 bra efsig
; A = periodo: un tono de 4 campos (80 ms). Varios seguidos suenan uno detras de otro (hasta 7). No detiene el juego.
; Conserva X: al volante es la ranura del coche del que se trata (si se pierde, polox escribe en el tipo de otra ranura)
beep:
 lsr                ; semiperiodo = 16+A*3/4 unidades
 sta t0
 lsr
 adc t0
 eor #$FF
 sec
 sbc #12
 phx
 ldx efw
 cpx #19
 bcs @r             ; no caben mas
 sta efb+1,x
 lda #$84
 sta efb,x
 stz efb+2,x
 stz efb+3,x
 txa
 clc
 adc #3
 sta efw
 cpx #0
 bne @r             ; ya estaban sonando otros: detras
 lda #<efb
 sta efp
 lda #>efb
 sta efp+1
 stz efn
 jsr efsig
@r: plx
 rts
beepb: tay          ; A = periodo. Este si detiene el juego (portada, detencion y arranque del coche)
 ldx #40
beepx: bit $C030
 tya
: dec
 bne :-
 dex
 bne beepx
 rts
jingle: ldx #5
: phx
 lda jtab,x
 jsr beep
 plx
 dex
 bpl :-
 rts
jtab: .byte 78,63,40,43,40,52
tic: ldx #30        ; paso, caida, zumbido: un pulso corto (dos cambios, para no dar la vuelta a la nota que suena)
 bit $C030
: dex
 bne :-
 bit $C030
 lda #11
 jmp mreloj
mpart: lda moff
 ora mcal
 bne @mot
 dec mcnt
 beq @paso
 lda mcnt           ; ultimo campo: se corta si lo siguiente es otra nota
 dec
 bne @r
 jsr mtok
 beq @r
@call: stz mns
@r: rts
@mot: lda mmo        ; sin musica: callado o, al volante, el motor
 beq @call
 sta mni
 lda #4
 sta mns
 rts
@paso: ldx mtrk
 bmi @call          ; recien empezada la partida aun no hay emisora ($FF, musini): se leerian las tablas fuera de sitio
 clc
 lda mcnf
 adc tfcf,x
 sta mcnf
 lda tfci,x
 adc #0
 sta mcnt
 lda mbuc           ; sin bucle, la frase acaba en el primer silencio de la melodia despues de tmin pasos: es donde respira el que canta.
 bne @buc           ; mst se queda ahi, y en el sitio siguiente suena la frase que viene detras
 inc mfr
 lda mfr
 cmp tmin,x
 bcc @buc
 ldy mst
 lda (mlp),y
 dec
 bne @buc
 inc mcal
 bra @call
@buc: jsr mtok
 beq @sig           ; sigue la misma
 tay
 lda nti,y
 sta mni
 lda ntf,y
 sta mnf
 lda #0
 cpy #1             ; silencio
 beq :+
 lda #$80
 cpy #NMEL
 bcs :+
 lda #2             ; bajo: un golpe de cada dos
: sta mns
@sig: ldy mst
 iny
 tya
 cmp flen,x
 bcc @w
 lda mpau
 stz mpau           ; fin del bajo solo: otra vez la melodia
 bne @z
 lda mbuc
 beq @z
 inc mvue           ; fin de la vuelta: en bucle, cada varias, unos compases con el bajo solo, para que no canse
 lda mvue
 cmp tvue,x
 bcc @z
 stz mvue
 inc mpau
 ldy tini,x
 bra @w
@z: ldy #0
@w: sty mst
 rts
mtok: ldy mst        ; A = lo que toca en este paso (0 = sigue igual, 1 = silencio). La melodia, y en sus silencios el bajo
 lda mpau
 bne @b
 lda (mlp),y
 cmp #1
 bne @t
@b: lda (mbp),y
 bne @t
 lda mns            ; el bajo sigue, si es lo que sonaba
 eor #2
 beq @t
 lda #1
@t: tay
 rts
; --- radio ---
musini: stz mmem+MEMI
 stz mmem+MEMI+8
 stz mmem+MEMI+16
 stz mvis
 lda fval           ; si se sigue la partida de antes, el bucle y la emisora de cada sitio quedan como estaban. moff no se toca nunca: la portada
 cmp #$A5          ; tambien tiene su M
 beq :+
 stz mbuc           ; nueva: una frase en cada sitio, y a cada sitio su emisora
 stz emis
 ldx #1
 stx emis+1
 inx
 stx emis+2
: lda #$FF
 sta mtrk
mcalla: stz efn       ; nada de efectos pendientes y callado
 stz efw
 stz mson
 lda mcal
 beq :+
 stz mns           ; acabada la frase, lo que habia era silencio o el motor del coche, no una nota
: lda mnsg          ; puede haber dos seguidas (salir y entrar): vale la primera
 bne :+
 lda mns
 inc
 sta mnsg
: stz mns
 stz mmo
 rts
RADT=60             ; fotogramas (al volante, la mitad) que se ve el letrero, y los que espera al llegar a un sitio
RADE=64
muslug: sta mlug     ; A = sitio: pone su emisora, que sigue por donde iba (sin bucle, con la frase siguiente)
 stz mfr
 stz mcal
 tax
 lda emis,x
 cmp mtrk
 beq mrsig
 pha
 jsr mguar
 pla
 jsr muscam
 jsr mrecu
 lda mbuc
 bne :+
 stz mpau           ; se quedo a medias del bajo solo, que es cosa del bucle: la frase es de la melodia
: stz rmt
 ldx mtrk
 lda mbit,x
 and mvis           ; el letrero, solo la primera vez que suena cada una: tapaba la orden de la mision en cada cambio
 bne mrr
 lda #RADT+RADE     ; espera a que se haya podido leer la mision. Si esta quitada, dice como ponerla
 sta rmt
 rts
muscam: sta mtrk     ; A = emisora, desde el principio
 tax
 stz mnsg
 lda flml,x
 sta mlp
 lda flmh,x
 sta mlp+1
 lda flbl,x
 sta mbp
 lda flbh,x
 sta mbp+1
 stz mst
 stz mcnf
 stz mvue
 stz mpau
 stz mns
 stz mfr
 stz mcal
 lda #1
 sta mcnt
 lda #RADT          ; letrero con el nombre de la emisora
 sta rmt
 stz rmp
mrr: rts
mrsig: lda mnsg      ; la misma: la carga ha sido una pausa, sin perder ni un campo de la nota que sonaba
 beq mrr
 dec
 sta mns
 stz mnsg
 rts
radmsg: ldx rmt      ; A = linea que toca; si es la de la mision y hay letrero de la radio pendiente, el letrero
 beq @r
 cmp #MMOTOR
 beq :+             ; (un aviso, "pulsa el boton...", "detenido": eso va primero)
 cmp #MPUERTA
 bne @r
 ldx rmp
 beq @r
: ldx mavt           ; un aviso o una charla de la mision: tambien
 bne @r
 ldx chs
 bne @r
 dec rmt
 ldx rmt
 cpx #RADT
 bcs @r
 ldx mtrk
 lda mbit,x
 tsb mvis
 lda #MRADIO
 ldx moff
 bne @r
 sec
 adc mtrk
 ldx mbuc
 beq @r
 adc #3             ; C=0
@r: rts
; Al volante el fotograma no va al paso de la pantalla: vfa cuenta los cambios del borrado vertical (CAMPO, MRELOJC y mcampo) y
; aqui se ponen al dia la partitura y los efectos. Llamar varias veces por fotograma, con la memoria principal a la vista. Destruye
; A, X e Y. mcampq, para los bucles: si en ese momento no hay cambio vuelve enseguida (25 ciclos), aunque haya campos contados
; por otros sin atender. mcampa: solo atiende.
mcampq: lda vfa
 lsr
 ror
 eor $C019
 bpl mcampr
 inc vfa
 bra mcampa
mcampo: lda vfa
 lsr
 ror
 eor $C019
 bpl mcampa
 inc vfa
mcampa: lda vfa
 lsr
 cmp mcv
 beq mcampr
 lda mcv
 inc
 and #$7F
 sta mcv
 jsr musfr
 bra mcampa
mcampr: rts
hpoll: lda fmode     ; que la musica no pierda campos mientras se escribe en el marcador
 beq :+
 jmp mcampo
: jmp vpoll
; --- lo del volante ---
.segment "COCHE"
muscoche: lda vfa      ; al subir al coche, ya con la carretera preparada
 lsr
 sta mcv
 lda #1
 jmp muslug
mmotor: lda spd      ; en cada fotograma: el tono del motor segun la velocidad (solo se oye con la musica quitada)
 beq :+
 asl
 adc spd
 adc #7
: sta mmo
 rts
; Para una carretera que espere a la pantalla: vuelve en el siguiente cambio del borrado vertical, con vfa ya al dia (par: acaba
; de empezar el borrado) y la musica bien afinada (16 ciclos por vuelta). Destruye A, X e Y.
 .align 32
mborde: lda vfa
 lsr
 bcs @vis
@bor: bit $C019
 bmi @a
 nop
 inc mclk
 bne @bor
 jsr mclic
 bra @bor
@a: inc vfa
 rts
@vis: bit $C019
 bpl @b
 nop
 inc mclk
 bne @vis
 jsr mclic
 bra @vis
@b: inc vfa
 jmp mcampa
; --- final del fotograma a pie: espera al borrado vertical con la musica bien afinada (16 ciclos por vuelta) ---
; Nunca dura menos de 2 campos (25 por segundo). Si el dibujo se ha pasado un poco y el borrado ya ha empezado, vale ese.
.segment "PIE"
espera: jsr vpoll
 lda #17
 jsr mreloj
 lda vfa
 lsr
 bcs @vis
 cmp #2
 bcc @bor
@ya: stz vfa
 rts
 .align 32          ; los dos bucles caben justos: si cruzaran una pagina, cada vuelta duraria un ciclo mas y desafinaria
@bor: bit $C019     ; en el borrado, hasta que empiece la imagen
 bmi @a
 nop
 inc mclk
 bne @bor
 jsr mclic
 bra @bor
@a: inc vfa
@vis: bit $C019     ; en la imagen, hasta el borrado
 bpl @b
 nop
 inc mclk
 bne @vis
 jsr mclic
 bra @vis
@b: inc vfa
 jsr musfr
 lda #7
 jsr mreloj
 lda vfa
 cmp #4
 bcc @bor
 bra @ya
; --- efectos de a pie: los pide lucha.s con su numero en sfx (y efectos, en foot.s, los pone en marcha) ---
SPIST=1            ; pistola: seco y corto
SMETR=2            ; metralleta: mas corto y agudo
SESCO=3            ; escopeta: largo y cada vez mas grave
SPUNO=4            ; punetazo: sordo
STOCA=5            ; la bala da en alguien
SMUERE=6           ; cae: tono que se hunde
SDANO=7            ; te han dado
SAVISO=8           ; el guardia levanta el arma: tres pitidos cada vez mas agudos
SCOGE=9            ; recogida: do mi sol do
SLLEGA=10          ; llega otro: sirena de dos tonos
SSALTO=11          ; salto: solo si no suena otra cosa
SVE=12             ; un guardia ha oido o visto algo
SAGUA=13           ; al agua
TON=$80
RUI=$C0
; (ningun ruido por debajo de 28 unidades: el dibujo mira el reloj cada 100-400 ciclos, asi que no suena mas agudo y cada
; golpe de mas cuesta 40 ciclos: con 13-18, la metralleta se llevaba un campo entero en los fotogramas mas cargados)
efs1: MEF RUI,2,32,8
 MEF RUI,2,54,14
 .byte 0
efs2: MEF RUI,1,32,0
 MEF RUI,2,46,14
 .byte 0
efs3: MEF RUI,3,32,4
 MEF RUI,3,46,12
 MEF RUI,4,90,16
 .byte 0
efs4: MEF RUI,2,72,30
 .byte 0
efs5: MEF TON,2,50,0
 MEF TON,2,66,6
 .byte 0
efs6: MEF TON,10,28,5
 MEF RUI,3,90,10
 .byte 0
efs7: MEF TON,2,70,0
 MEF RUI,3,32,6
 MEF TON,4,80,5
 .byte 0
efs8: MEF TON,4,56,0
 MEF 0,1,56,0
 MEF TON,4,42,0
 MEF 0,1,42,0
 MEF TON,7,28,0
 .byte 0
efs9: MEF TON,2,61,0
 MEF TON,2,48,0
 MEF TON,2,41,0
 MEF TON,3,30,0
 .byte 0
efs10: MEF TON,3,58,0
 MEF TON,3,39,0
 MEF TON,3,58,0
 MEF TON,3,39,0
 MEF TON,3,58,0
 MEF TON,3,39,0
 .byte 0
efs11: MEF TON,4,110,-24
 .byte 0
efs12: MEF TON,3,40,0
 MEF 0,1,40,0
 MEF TON,4,31,0
 .byte 0
efs13: MEF RUI,4,34,3
 MEF RUI,4,50,6
 MEF RUI,5,80,12
 .byte 0
.define EFS efs1,efs2,efs3,efs4,efs5,efs6,efs7,efs8,efs9,efs10,efs11,efs12,efs13
efsl: .lobytes EFS
efsh: .hibytes EFS
suena: tax           ; A = numero de efecto
 lda efsl-1,x
 ldy efsh-1,x
 jmp efecto
.code
