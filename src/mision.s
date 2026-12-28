; ===== MOTOR DE MISIONES: lee los pasos de docs/MISIONES.md (build/mundo.inc y mguion.inc, que hace tools/mundo.py) =====
; Es el mismo que la clase Motor de tools/mundo.py, que es la referencia: tools/duelo_motor.py los compara suceso a suceso.
; Reside siempre (se usa a pie y al volante) y no dibuja nada, salvo la linea de texto (al final). El juego le cuenta lo que pasa:
;   mpaso (A = campos de 1/50 s)   una vez por fotograma: relojes, dialogos y pasos que se cumplen solos
;   mpant (A = pantalla)           acaba de cargarse una pantalla a pie
;   mvol  (A = tipo de coche)      ha subido a un coche (o ha robado otro en marcha)
;   mbajar                         C=1 si se puede bajar aqui; C=0 y aviso si el paso no deja. Con mcambia, lo mismo para cambiar de coche
;   mcaja (A = 0-2)  magua  mbaja  mboton (1/4 s manteniendo el boton 1 en el puesto)  mvisto
;   musa  (A = servicio)  mcompra (A = articulo; C=1 si no llega el dinero)  mpinta
;   mgolpe  mpuerta  mpatr  mdist (C=1 dentro de la franja, una vez por segundo)       en la carretera
;   mseguir (dialogo pasado con el boton)   melegir (A = 0 izquierda, 1 derecha)   mfallo (A = 0 muerte, 1 detencion...)
; y mira despues: mrec<>0 hay que saltar a mrecar (se repite desde el punto de control); mhud<>0 repintar el marcador; mjin<>0 musiquilla.
; Gastan A, X, Y y t0-t3 y mp. Con dos jugadores hay que llamar con el primero en p1blk.
; MEMORIA: las tablas y los textos cortos van en la principal, $0200-$03EF y $0400-$07FF (segmentos MUNDO1 y MUNDO2, que newgame trae del
; almacen). El guion va en 16 trozos del almacen, uno por mision y otro con los encargos; el que toca esta siempre en la auxiliar,
; $0800-$08FF (mventana), y empieza por los dos bytes que hay que sumar a un desplazamiento para tener su direccion. mpc y compania
; son desplazamientos en el guion entero.
MSEPARA=1
MVENT=$0800
MNADA=63
; clases de linea de texto (valores de curm; por debajo, los mensajes de siempre)
MMOTOR=$F0         ; lo que diga el motor: objetivo, dialogo, charla o aviso
LMOD=$F1
LCHA=$F2
LAVI=$F3
MPUERTA=$F4        ; accion que se ofrece: verbo mla y sitio mlb ($FF = ninguno)
; avisos (mavq): 0-4, los fallos
AVFIN=5
AVCARO=6
AVNO=7
AVFRENA=8
AVLLENO=9
NFZ=10
.segment "MUNDO1"
.include "mundo.inc"
.bss
estado:            ; lo que se guarda en cada punto de control, con las variables de fzp
mpc: .res 2        ; paso en curso
mreg: .res 1       ; regla: 1 sigilo, 2 agua
hora: .res 1       ; 0 noche, 1 atardecer, 2 dia
mmar: .res 1       ; marcas: decisiones tomadas
mgl: .res 1        ; cuadrilla: pantalla (MNADA = no hay) y clase*16 + cuantos
mgt: .res 1
mgv: .res 1        ; y cuantos a la vez, como mucho
mhec: .res 1       ; misiones cumplidas
mron: .res 1       ; ronda de encargos
mga: .res 1        ; sitios sorteados
mgb: .res 1
tipoc: .res 1      ; coche que se conduce: 0 deportivo, 1 taxi, 2 furgoneta, 3 patrulla
cash: .res 4       ; dinero, una cifra por byte
NESTA=*-estado
fval: .res 1       ; $A5 = hay partida guardada en la foto
fotoa: .res NESTA
fotoz: .res NFZ
mop: .res 1        ; paso en curso, ya leido
morden: .res 1
marg: .res 2
mrel: .res 1
mprop: .res 1      ; 1 = lleva texto propio, en mtp
mtp: .res 2
msig: .res 2       ; paso siguiente
mdel: .res 2       ; lo que hay que sumar a un desplazamiento para tener su direccion en la ventana
msit: .res 1       ; pantalla del paso; $FF, ninguna
mt: .res 1         ; reloj; 0 = no hay
mn: .res 1         ; cuantos faltan
mprg: .res 1       ; cuartos de segundo de USAR
mfue: .res 1
mrep: .res 1       ; intentos fallidos
mrepi: .res 1
mcaj: .res 1       ; cajas que quedan (bits)
mult: .res 1       ; la ultima cogida (bit; 0 = ninguna)
mrec: .res 1
mhud: .res 1
mjin: .res 1
mcred: .res 1      ; 1 = toca ensenar los creditos
mcam: .res 1
mscam: .res 1      ; campos del segundo en curso
mavq: .res 1       ; aviso en pantalla, su numero y campos que le quedan
mavn: .res 1
mavt: .res 1
mmt: .res 1        ; campos que le quedan al dialogo
mmv: .res 1        ; y los que lleva a la vista
chs: .res 1        ; charla de fondo: 0 nada, 1 en pantalla, 2 pausa entre dos lineas
chi: .res 2
chn: .res 2
chz: .res 2
cht: .res 1
mdir: .res 1       ; por rehacer en la linea: 1 todo, 2 pista, 4 numero
lpa: .res 1        ; linea de texto (showmsg): columnas por pintar, en cuantas paginas y en cual
lpz: .res 1
lpp: .res 1
lpq: .res 1
mla: .res 1
mlb: .res 1
mflc: .res 1       ; a pie, en el sitio: 1 <, 2 >, 3 SUBE, 4 BAJA, 5 BOTON 1 (lo pone mundo.s)
mco: .res 1
mtn: .res 1        ; mtexto.s
mtc: .res 1
mtk: .res 1
mtq: .res 1
mpg: .res 2
entm: .res 1       ; por donde se entra en la pantalla: 0 izquierda, 1 derecha, 2 puerta, 3 escalera, 4 del coche, 5 donde convenga
.code
fzp: .byte <sig,<arm,<bal,<pis,<(arm+PLEN),<(bal+PLEN),<(pis+PLEN),<fmode,<scn,<seg
.assert *-fzp=NFZ,error,"fzp"
; --- punto de control ---
mfoto: ldx #NESTA-1
: lda estado,x
 sta fotoa,x
 dex
 bpl :-
 ldx #NFZ-1
: ldy fzp,x
 lda $00,y
 sta fotoz,x
 dex
 bpl :-
 lda #$A5
 sta fval
 rts
mrest: ldx #NESTA-1
: lda fotoa,x
 sta estado,x
 dex
 bpl :-
 ldx #NFZ-1
 bra mresz
marmas: ldx #6      ; solo las armas y las balas
mresz: ldy fzp,x
 lda fotoz,x
 sta $00,y
 dex
 bpl mresz
 rts
; --- direcciones ---
mventana: lda mhec    ; trae el guion de la mision en curso a la ventana
 cmp #NMIS
 bcc :+
 lda #NMIS
: clc
 adc #T_MIS0
 tax
 jsr trozo
 stz mp
 lda #>MVENT
 sta mp+1
 jsr mlee
 sta mdel
 jsr mlee
 sta mdel+1
 rts
mptr: clc            ; desplazamiento A (bajo), X -> mp
 adc mdel
 sta mp
 txa
 adc mdel+1
 sta mp+1
 rts
mdonde: sec          ; mp -> desplazamiento A (bajo), X
 lda mp
 sbc mdel
 pha
 lda mp+1
 sbc mdel+1
 tax
 pla
 rts
; --- dinero, en cientos ---
mcien: lda cash
 asl
 sta t0
 asl
 asl
 adc t0
 adc cash+1
 rts
mpaga: sta t1        ; suma A cientos; tope $9999
 jsr mcien
 clc
 adc t1
 cmp #100
 bcs mtope
mponc: ldx #0
: cmp #10
 bcc :+
 sbc #10
 inx
 bra :-
: sta cash+1
 stx cash
mhud1: lda #1
 tsb mhud
 rts
mtope: ldx #3
 lda #9
: sta cash,x
 dex
 bpl :-
 bra mhud1
mcobra: sta t1       ; resta A cientos; si no llega, a cero
 jsr mcien
 sec
 sbc t1
 bcs mponc
 ldx #3
: stz cash,x
 dex
 bpl :-
 bra mhud1
; --- mapa ---
mraiz: lda mord,x    ; X = pantalla -> la de la calle por la que se entra
 bpl :+
 and #63
 tax
 bra mraiz
: rts
msitio: lda mop      ; pantalla a la que manda el paso, o $FF
 cmp #OSERVICIO
 beq msi_s
 cmp #OIR
 bcc msi_no
 cmp #OPERDER+1
 bcs msi_no
 lda marg
 and #63
mlugar: cmp #62
 beq msi_a
 cmp #61
 beq msi_b
 cmp #MNADA
 bne msi_r
msi_no: lda #$FF
msi_r: rts
msi_a: lda mga
 rts
msi_b: lda mgb
 rts
msi_s: ldx marg
 lda mserv,x
 rts
mserv: .byte 22,20,11      ; armeria, taller y club
mdt: ldx msit        ; tramos hasta la parada del paso, contando desde A
 sta t0
 lda mpar,x
 and #31
 asl
 sec
 sbc t0
 bcs :+
 adc #48
: rts
mviaje: ldx msit     ; segundos que se calculan para llegar
 bpl :+
 lda #0
 rts
: lda fmode
 bne @co
 jsr mraiz
 lda mord,x
 and #$F0
 sta t0
 ldx scn
 jsr mraiz
 lda mord,x
 and #$F0
 cmp t0
 bne :+
 lda #16
 rts
: ldx scn
 lda mpar,x
 and #31
 asl
 jsr mdt
 jsr @t
 adc #12
 rts
@co: lda seg
 jsr mdt
@t: sta t0           ; 2,5 por tramo
 lsr
 clc
 adc t0
 clc
 adc t0
 rts
msort: lda fmode     ; dos paradas al azar para los encargos
 beq :+
 lda seg
 lsr
 bra :++
: ldx scn
 lda mpar,x
 and #31
: clc
 adc #3
 jsr @z
 lda mparl,x
 sta mga
 txa
 clc
 adc #4
 jsr @z
 lda mparl,x
 sta mgb
 rts
@z: sta t0
 jsr random
 and #7
 clc
 adc t0
 cmp #24
 bcc :+
 sbc #24
: tax
 rts
; --- lectura de pasos ---
; Empieza el paso mpc. C=1: se repite tras un fallo (no es un punto de control nuevo)
mpasar: ror mrepi
mp_b: lda mpc
 ldx mpc+1
 jsr mptr
 jsr mlee
 sta morden
 and #31
 sta mop
 tax
 ldy mnarg,x
 ldx #0
: dey
 bmi :+
 jsr mlee
 sta marg,x
 inx
 bra :-
: bit morden
 bvc :+
 jsr mlee
 sta mrel
: stz mprop
 lda morden
 and #FTEXTO
 bne @si
 lda mop
 cmp #OCHARLA
 beq @si
 cmp #OTITULO
 bcc @no
 cmp #OIR
 bcs @no
@si: inc mprop
 jsr mdonde
 sta mtp
 stx mtp+1
 jsr msalta
@no: jsr mdonde
 sta msig
 stx msig+1
 lda morden
 bpl :+
 bit mrepi
 bmi :+
 stz mrep
 jsr mfoto
: stz mrepi
 lda mop
 cmp #OESPERA
 jcs mempi
 asl
 tax
 jmp (@t,x)
@t: .addr i_fin,i_hora,i_busca,i_regla,i_guard,i_marca,i_si,i_salta,i_dar,i_charla,i_repite
i_fin: lda marg
 and #$7F
 clc
 adc mron
 sta mavn
 jsr mpaga
 lda marg
 bpl :+
 inc mcred
: inc mhec
 bne :+
 dec mhec
: jsr mventana       ; el guion de la siguiente
 stz mreg
 lda #MNADA
 sta mgl
 stz chs
 inc mjin
 lda #AVFIN
 ldx #150
 jsr maviso
i_sig: lda msig
 ldx msig+1
i_ve: sta mpc
 stx mpc+1
 jmp mp_b
i_hora: lda marg
 sta hora
 bra i_sig
i_busca: lda marg
 sta sig
 jsr mhud1
 bra i_sig
i_regla: lda marg
 sta mreg
 bra i_sig
i_guard: lda marg
 and #63
 jsr mlugar
 sta mgl
 jsr mtropa
 bra i_sig
i_marca: ldx marg
 lda mbit,x
 tsb mmar
 bra i_sig
i_si: ldx marg
 lda mbit,x
 and mmar
 bne i_sig
 lda #2             ; no esta puesta: salta
 clc
 adc marg+1
 bra i_mas
i_salta: lda #1
 clc
 adc marg
i_mas: ldx mpc+1     ; mpc + A (menos de 257)
 clc
 adc mpc
 bcc i_ve
 inx
 bra i_ve
i_dar: lda marg
 jsr mda
 bra i_sig
i_charla: lda chs    ; varias seguidas hacen cola; si no sigue a la anterior, empieza otra
 beq @n
 lda chz
 cmp mpc
 bne @n
 lda chz+1
 cmp mpc+1
 beq @f
@n: lda mpc
 sta chi
 lda mpc+1
 sta chi+1
 jsr mchar
@f: lda msig
 sta chz
 lda msig+1
 sta chz+1
 jmp i_sig
i_repite: lda mron
 cmp #9
 bcs :+
 inc mron
: lda #<MENC1
 ldx #>MENC1
 jmp i_ve
mbit: .byte 1,2,4,8,16,32,64,128
mchar: lda #1        ; la linea chi, a la pantalla
 sta chs
 stz cht
 tsb mdir
 rts
maviso: sta mavq     ; aviso A durante X campos
 stx mavt
 lda #1
 tsb mdir
 rts
; DAR A: dinero, balas, armas o botiquin, a los dos jugadores
mda: bit #$80
 beq :+
 and #$7F
 jmp mpaga
: ldx #0
 jsr :+
 ldx #PLEN
: cmp #1
 beq @met
 bcc @bal
 cmp #3
 beq @bot
 sta arm,x         ; escopeta
 ldy #20
 bra :+
@met: sta arm,x
 ldy #50
: sty bal,x
 bra @h
@bal: pha
 lda pis,x
 clc
 adc #24
 cmp #100
 bcc :+
 lda #99
: sta pis,x
 pla
 bra @h
@bot: ldy #NVIDA
 sty hp,x
@h: ldy #3
 sty mhud
 rts
; cuadrilla marg+1 -> mgt, y A = cuantos
mtropa: lda marg
 asl
 rol
 rol
 and #3
 inc
 sta mgv
 lda marg+1
 and #15
 cmp #15
 bne :+
 jsr mrond
: sta t0
 lda marg+1
 and #$F0
 sta t1
 cmp #$40            ; el jefe no se multiplica
 beq :+
 lda np
 beq :+
 lda t0             ; con dos jugadores, la mitad mas
 lsr
 clc
 adc t0
 sta t0
: lda t0
 cmp #15
 bcc :+
 lda #14
: sta t0
 ora t1
 sta mgt
 lda t0
 rts
mrond: lda mron      ; segun la ronda
 lsr
 clc
 adc #2
 rts
mmen: ldx mrep       ; AGUANTAR y SEGUIR: 3 s menos por cada intento fallido, 8 como poco
 beq @r
: sec
 sbc #3
 dex
 bne :-
 cmp #8
 bcs @r
 lda #8
@r: rts
; --- un paso que dura ---
mempi: jsr msitio
 sta msit
 lda #1
 tsb mdir
 stz mscam
 bit morden
 bvc @sin
 lda mrel
 beq @prep          ; sigue corriendo el del paso anterior
 bpl @fij
 and #$7F           ; viaje + margen - 2 por ronda (6 como poco)
 sec
 sbc mron
 bcc @min
 sbc mron
 bcc @min
 cmp #6
 bcs :+
@min: lda #6
: sta t2
 jsr mviaje
 clc
 adc t2
@fij: ldx mop
 cpx #OAGUANTAR
 bne :+
 jsr mmen
 bra @p
: ldx mrep       ; y 10 s mas por cada intento fallido
 beq @p
: clc
 adc #10
 bcs @top
 dex
 bne :-
 cmp #251
 bcc @p
@top: lda #250
@p: sta mt
 bra @prep
@sin: lda mop
 cmp #OIR
 bcc @prep
 stz mt
@prep: stz mprg
 stz mfue
 lda mop
 cmp #OCOGER
 bcc @m
 bne :+
 lda marg            ; COGER
 asl
 rol
 rol
 and #3
 tax
 inx
 stx mn
 lda mbit,x
 dec
 sta mcaj
 stz mult
 bra @mi
: cmp #OUSAR
 bcs :+
 lda msit            ; ELIMINAR y AGUANTAR
 sta mgl
 jsr mtropa
 bra @n
: cmp #OEMBESTIR
 bcc @mi
 bne :+
@quin: lda marg      ; EMBESTIR y META
 and #15
 bra @r
: cmp #OMETA
 beq @quin
 lda marg            ; SEGUIR y DERRIBAR
 ldx mop
 cpx #OSEGUIR
 bne @r
 jsr mmen
 bra @n
@r: cmp #15
 bne :+
 jsr mrond
: ldx mop            ; DERRIBAR: una patrulla menos por cada intento fallido (queda una)
 cpx #ODERRIBAR
 bne @n
 sec
 sbc mrep
 beq :+
 bcs @n
: lda #1
@n: sta mn
@mi: jmp mmira
@m: cmp #OTITULO
 bne @d
 stz mreg            ; TITULO: mision nueva
 lda #MNADA
 sta mgl
 stz chs
 stz mrep
 jsr msort
 jsr mfoto
 inc mjin
 lda #125
 sta mmt
 stz mmv
 rts
@d: cmp #OIR
 bcs @mi
 stz mmt             ; HABLA y ELIGE: el tiempo cuenta desde que se ve (mc_mod)
 stz mmv
 rts
; --- pasos que se cumplen por estado; una vez por fotograma ---
mmira: lda mop
 cmp #OCOGER
 bcs @2
 cmp #OIR
 bcc @r
 beq @ir
 cmp #OROBAR
 bne @ir
 lda fmode           ; ROBAR
 beq @r
 lda marg
 and #63
 cmp #MNADA
 beq mhecho
@tip: lda marg
 asl
 rol
 rol
 and #3
 cmp tipoc
 beq mhecho
@r: rts
@ir: lda fmode       ; IR y LLEVAR: a pie en el sitio
 bne @r
 lda scn
 cmp msit
 bne @r
 lda mop
 cmp #OLLEVAR
 beq @tip
 bra mhecho
@2: cmp #OAGUANTAR
 beq @r
 cmp #OUSAR
 beq @r
 cmp #OSERVICIO
 beq @r
 cmp #OPERDER
 bne @n
 lda marg            ; PERDER
 asl
 rol
 rol
 and #3
 cmp sig
 bcs mhecho
 rts
@n: lda mn
 bne @r
mhecho: lda mop
 cmp #OELIMINAR
 beq :+
 cmp #OAGUANTAR
 bne :++
: lda #MNADA
 sta mgl
: lda msig
 sta mpc
 lda msig+1
 sta mpc+1
 clc
 jmp mpasar
mfallo: pha
 stz mtmr           ; los avisos de antes de caer ("te apunta") no valen al repetir
 jsr mrest
 lda mreg            ; en las de sigilo, al repetir hay un guardia menos (queda uno)
 lsr
 bcc :+
 lda mgt
 and #15
 cmp #2
 bcc :+
 dec mgt
:
 plx
 phx
 lda mmul,x
 jsr mcobra
 plx
 txa
 ldx #150
 jsr maviso
 lda pis
 jsr @doce
 sta pis
 sta fotoz+3
 lda pis+PLEN
 jsr @doce
 sta pis+PLEN
 sta fotoz+6
 ldx #3
: lda cash,x
 sta fotoa+cash-estado,x
 dex
 bpl :-
 lda mrep
 cmp #4
 bcs :+
 inc mrep
: stz chs
 stz mt
 inc mrec
 sec
 jmp mpasar
@doce: cmp #12
 bcs :+
 lda #12
: rts
; --- tiempo: A = campos que ha durado el fotograma ---
mpaso: sta mcam
 clc
 adc mscam
 cmp #50
 bcc :+
 sbc #50
 sta mscam
 jsr msegun
 bra :++
: sta mscam
: lda mavt
 beq @sa
 sec                 ; con un aviso en pantalla, el dialogo y la charla esperan
 sbc mcam
 bcs :+
 lda #0
: sta mavt
 jmp mmira
@sa: lda mop
 cmp #OTITULO
 bcc @ch
 cmp #OIR
 bcs @ch
 lda mmt
 beq @r              ; aun no se ha pintado, o ELIGE
 lda mmv
 clc
 adc mcam
 bcs :+
 sta mmv
: lda mmt
 sec
 sbc mcam
 beq mseguir
 bcc mseguir
 sta mmt
@r: rts
@ch: lda chs
 beq @m
 lda cht
 beq @m              ; aun no se ha pintado
 sec
 sbc mcam
 beq @f
 bcc @f
 sta cht
@m: jmp mmira
@f: lda chs
 lsr
 bcc @otra           ; fin de la pausa
 lda chn             ; fin de la linea: queda otra?
 cmp chz
 bne :+
 lda chn+1
 cmp chz+1
 bne :+
 stz chs
 bra @m
: inc chs
 lda #75
 sta cht
 bra @m
@otra: lda chn
 sta chi
 lda chn+1
 sta chi+1
 jsr mchar
 bra @m
mseguir: lda mop     ; TITULO y HABLA: visto
 cmp #OTITULO
 beq :+
 cmp #OHABLA
 bne :++
: jmp mhecho
: rts
msegun: lda mop      ; un segundo de juego
 cmp #OIR
 bcc @r
 lda mt
 beq @r
 lda mop
 cmp #OAGUANTAR
 bne :+
 lda fmode           ; solo corre en el sitio
 bne @r
 lda scn
 cmp msit
 bne @r
: lda #4
 tsb mdir
 dec mt
 bne @r
 lda mop
 cmp #OAGUANTAR
 beq @h
 lda #2
 jmp mfallo
@h: jmp mhecho
@r: rts
; --- sucesos ---
mpant: stz fmode
 sta scn
 stz mprg
 lda #6
 tsb mdir
 jmp mmira
mvol: ldx fmode
 bne :+
 inc fmode
 pha
 ldx scn
 lda mpar,x
 and #31
 asl
 sta seg
 pla
: sta tipoc
 lda #6
 tsb mdir
 jmp mmira
mbajar: lda mop
 cmp #OLLEVAR
 bne msi
 jsr mllega
 bcs msi
mno: lda #AVNO
 ldx #100
 jsr maviso
 clc
 rts
mcambia: lda mop
 cmp #OLLEVAR
 beq mno
msi: sec
mr: rts
mllega: ldx msit     ; C=1: es la parada del paso, o se ha pasado sin salir del distrito (al bajar se vuelve atras: mcoche.s)
 lda mpar,x
 and #31
 sta t0
 lda seg
 lsr
 cmp t0
 bcc mr
 eor t0
 lsr
 lsr
 beq msi
 clc
 rts
ensit: lda fmode     ; Z=1: a pie y en el sitio del paso
 bne :+
 lda scn
 cmp msit
: rts
mfalta: lda #1       ; uno menos
 tsb mdir
 dec mn
 jmp mmira
mcaja: tax
 lda mop
 cmp #OCOGER
 bne mr
 jsr ensit
 bne mr
 lda mbit,x
 bit mcaj
 beq mr
 trb mcaj
 sta mult
 bra mfalta
magua: lda mreg
 and #2
 beq mr
 lda mop
 cmp #OCOGER
 bne mr
 lda mult
 beq mr
 tsb mcaj
 stz mult
 inc mn
 lda #1
 tsb mdir
 rts
mbaja: lda mgt       ; uno de la cuadrilla, fuera
 and #15
 beq mr
 lda fmode
 bne mr
 lda scn
 cmp mgl
 bne mr
 lda mop
 cmp #OAGUANTAR
 jeq mr
 dec mgt
 cmp #OELIMINAR
 beq mfalta
 rts
mboton: lda mop
 cmp #OUSAR
 jne mr
 jsr ensit
 jne mr
 lda #4
 tsb mdir
 inc mprg
 lda mprg
 cmp marg+1
 jcc mr
 jmp mhecho
mvisto: lda mreg
 lsr
 jcc mr
 lda #3
 jmp mfallo
musa: ldx mop
 cpx #OSERVICIO
 jne mr
 cmp marg
 jne mr
 jmp mhecho
mpinta: lda #MPINTAR
 jsr mcobra
 lda #1
 jsr musa
 stz sig
 jsr mhud1
 jmp mmira
mcompra: asl
 tay
 jsr mcien
 cmp mtpr,y
 bcc @no
 lda mtpr,y
 phy
 jsr mcobra
 ply
 lda mtpr+1,y
 jsr mda
 ldx #3              ; lo comprado no se pierde al fallar
: lda cash,x
 sta fotoa+cash-estado,x
 dex
 bpl :-
 ldx #6
: ldy fzp,x
 lda $00,y
 sta fotoz,x
 dex
 bne :-
 clc
 rts
@no: lda #AVCARO
 ldx #100
 jsr maviso
 sec
 rts
melegir: ldx mop
 cpx #OELIGE
 bne @r
 tax
 bne @b
 jsr mcien
 cmp marg
 bcc @no
 lda marg
 jsr mcobra
 jmp mhecho
@no: lda #AVCARO
 ldx #100
 jmp maviso
@b: lda #2
 clc
 adc marg+1
 ldx mpc+1
 clc
 adc mpc
 bcc :+
 inx
: sta mpc
 stx mpc+1
 clc
 jmp mpasar
@r: rts
mruta: lda fmode     ; Z=1 si el paso en curso es A y va al volante
 beq :+
 cpx mop
 rts
: inc
 rts
mgolpe: ldx #OEMBESTIR
 jsr mruta
 bne mr2
 bra mfalt2
mpuerta: ldx #OMETA
 jsr mruta
 bne mr2
 lda marg
 lsr
 lsr
 lsr
 lsr
 clc
 adc mt
 sta mt
mfalt2: jmp mfalta
mpatr: lda mop
 cmp #ODERRIBAR
 beq mfalt2
mr2: rts
mdist: ror mcam      ; bit 7: dentro de la franja
 ldx #OSEGUIR
 jsr mruta
 bne mr2
 bit mcam
 bpl :+
 stz mfue
 bra mfalt2
: inc mfue
 lda mrep            ; 6 s seguidos fuera, y 2 mas por cada intento fallido
 asl
 adc #5
 cmp mfue
 bcs mr2
 lda #4
 jmp mfallo
; --- se repite desde el punto de control: el juego salta aqui cuando mrec<>0 ---
mrecar: ldx #$FF
 txs
 stz mrec
 stz siguen
 jsr mcalla
 lda #90
: ldx #14
 pha
 jsr beepx1
 pla
 clc
 adc #40
 cmp #230
 bcc :-
 lda #70             ; que de tiempo a leer el aviso
: pha
 lda #MMOTOR
 jsr showmsg
: bit $C019
 bpl :-
: bit $C019
 bmi :-
 pla
 dec
 bne :---
 stz mavt
 jsr vivos
 jsr marmas
mentra: lda #5       ; a pie o al volante, donde estuviera
 sta entm
 lda #1
 tsb mdir
 lda fmode
 beq :+
 jmp driveinit
: lda scn
 jmp footenter
beepx1: tay
 jmp beepx
; --- partida: nueva, o la que se dejo al volver a la portada ---
mnueva: stz mrec
 stz mhud
 stz mjin
 stz mcred
 stz chs
 stz mavt
 stz mt
 stz mrep
 stz mdir
 stz lpp
 stz mflc
 lda fval
 cmp #$A5
 bne @n
 jsr mrest
 jsr mventana
 jsr marmas
 sec
 jmp mpasar
@n: ldx #NESTA-1
: stz estado,x
 dex
 bpl :-
 lda #3
 sta cash+1
 lda #5
 sta cash+2
 stz seg
 stz fmode
 stz scn
 jsr mventana
 clc
 jmp mpasar
; ===== LA LINEA DE TEXTO DEL MOTOR (fila 21) =====
; showmsg viene aqui con A = MMOTOR o MPUERTA, una vez por fotograma. Se rehace en un fotograma y se pinta en los dos siguientes (pinpen).
mlinea: cmp #MPUERTA
 beq @k
 ldx mavt
 beq :+
 lda #LAVI
 bra @k
: ldx mop
 cpx #OTITULO
 bcc :+
 cpx #OIR
 bcs :+
 lda #LMOD
 bra @k
: ldx chs
 dex
 bne @k
 lda #LCHA
@k: cmp curm
 beq :+
 sta curm
 lda #1
 tsb mdir
: lda lpp
 bne @pin
 lda mdir
 beq @r
 lsr
 bcc @par
 stz mdir            ; entera
 jsr mcompon
 lda #1
 sta lpa
 lda #39
 sta lpz
@l2: lda #2
 sta lpp
@r: rts
@par: lda curm        ; solo la pista o el numero
 cmp #MMOTOR
 bne @r0
 lda mdir
 and #2
 beq @num
 ldx #27
 ldy #35
 jsr mborra
 lda #2
 trb mdir
 jsr mc_pis
 bra @dos
@r0: stz mdir
 rts
@num: stz mdir
 ldx #35
 ldy #38
 jsr mborra
 jsr mc_num
@dos: inc lpa
 inc lpz
 jsr @l2
@pin: jmp pinpen
mborra: stx lpa       ; mbuf, columnas X a Y-1
 sty lpz
: stz mbuf,x
 inx
 cpx lpz
 bne :-
 rts
.segment "MUNDO2"
.include "mtexto.s"
.include "mision_textos.inc"
.code
; el texto Y del grupo A (bajo), X, a mbuf desde la columna mco
mnest: sta mp
 stx mp+1
: dey
 bmi mpon
 jsr msaltd
 bra :-
mpon: ldy mco        ; el texto mp
 jsr mtx
 lda #0
 sta mbuf,y
 sty mco
 rts
mcifras: stz t1       ; A en mbuf desde Y, sin ceros delante; Y avanza
 ldx #100
 jsr @d
 ldx #10
 jsr @d
 clc
 adc #MTCERO
 sta mbuf,y
 iny
 rts
@d: stx t2
 ldx #0
: cmp t2
 bcc :+
 sbc t2
 inx
 bra :-
: pha
 txa
 bne :+
 lda t1
 beq @n
: inc t1
 txa
 clc
 adc #MTCERO
 sta mbuf,y
 iny
@n: pla
 rts
mcompon: ldx #0
 ldy #40
 sty lpz
: stz mbuf,x
 inx
 cpx lpz
 bne :-
 stz mco
 lda curm
 and #7
 asl
 tax
 jmp (@t,x)
@t: .addr mc_obj,mc_mod,mc_cha,mc_avi,mc_pue
mc_obj: lda msit
 sta mtn
 lda mn
 sta mtc
 lda mop               ; tipo de coche
 cmp #OEMBESTIR
 bne :+
 lda marg
 lsr
 lsr
 lsr
 lsr
 bra @k
: lda marg
 cmp #MNADA
 bne :+
 lda #4
 bra @k
: asl
 rol
 rol
 and #3
@k: sta mtk
 lda mprop
 beq :+
 jsr mc_pro
 bra @p
: lda mop
 sec
 sbc #OIR
 tay
 lda #<mobj
 ldx #>mobj
 jsr mnest
@p: jsr mc_num
; por donde se va (docs/MISIONES.md, apartado 5)
mc_pis: ldy #27
 sty mco
 lda fmode
 beq @pie
 ldx msit
 bmi @lej
 jsr mllega
 bcs @aq
 lda seg
 jsr mdt
 ldy #27
 jsr mcifras
 iny
 sty mco
 ldy #8
 bra @tx
@lej: lda mflc         ; SEGUIR: 1 cerca (frena), 2 lejos (corre); mcoche.s
 beq @r
 clc
 adc #8
 tay
 bra @tx
@aq: ldy #7
@tx: lda #<mpis
 ldx #>mpis
 jmp mnest
@r: rts
@pie: ldx msit
 bmi @cal
 cpx scn
 beq @en
@su: lda mord,x
 bpl @ca               ; X: pantalla de la calle por la que se llega
 and #63
 cmp scn
 beq @pu
 tax
 bra @su
@pu: ldy #3            ; la puerta (o la escalera) esta aqui
 cpx #4
 bne @tx
 dey
 bra @tx
@en: lda mop
 cmp #OROBAR
 beq @co
 ldx mflc
 beq @r
 cpx #3
 bcs :+
 lda mfle-1,x
 sta mbuf+30
 rts
: beq @sb
 cpx #5
 beq @bt
 ldy #1
 bra @tx
@sb: ldy #2
 bra @tx
@bt: ldx #NBOT-3
: lda mbot,x
 sta mbuf+27,x
 dex
 bpl :-
 rts
@co: ldy #4
 bra @tx
@cal: ldx #0           ; da igual a donde: solo salir y buscar coche
@ca: stx t3
 ldx scn
 lda mord,x
 bmi @sal
 sta t0
 ldx msit
 bmi @aco
 ldx t3
 lda mord,x
 eor t0
 and #$F0
 bne @aco
 lda mord,x
 sec
 sbc t0
 bcc @izq
 ldy #27
 jsr mcifras
 lda #MTDER
 sta mbuf+1,y
 rts
@izq: eor #$FF
 inc
 ldx #MTIZQ
 stx mbuf+27
 ldy #29
 jmp mcifras
@sal: ldy #0
 cpx #4
 jne @tx
 iny
 jmp @tx
@aco: ldx scn
 lda mpar,x
 bmi @co
 stz t2
@d: inc t2             ; el coche mas cercano de la calle, primero a la izquierda
 ldy #5
 lda t0
 sec
 sbc t2
 jsr @bus
 iny
 lda t0
 clc
 adc t2
 jsr @bus
 bra @d
@bus: ldx #32
: cmp mord,x
 beq :+
 dex
 bpl :-
 rts
: lda mpar,x
 bpl :+
 plx
 pla
 jmp @tx
: rts
mfle: .byte MTIZQ,MTDER
mc_num: lda mt          ; el reloj o, sin el, lo que queda de mantener el boton
 bne @p
 lda mop
 cmp #OUSAR
 bne @r
 lda mprg
 beq @r
 lda marg+1
 sec
 sbc mprg
 clc
 adc #3
 lsr
 lsr
@p: ldy #37
 cmp #10
 bcc :+
 dey
 cmp #100
 bcc :+
 dey
: jmp mcifras
@r: rts
mc_pro: lda mtp
 ldx mtp+1
 jsr mptr
 jmp mpon
mc_mod: lda mop         ; dialogo, decision o titulo
 cmp #OTITULO
 beq @t
 jsr mc_pro
 lda mop
 cmp #OHABLA
 bne :+
 tya
 asl
 asl
 adc #50
 sta mmt
: rts
@t: lda mhec
 cmp #NMIS
 bcs @e
 inc                    ; "n. TITULO"
 ldy #0
 jsr mcifras
 lda #MTPUNTO
 sta mbuf,y
 iny
 bra @u
@e: ldy #0
: lda menc,y
 beq @u
 sta mbuf,y
 iny
 bra :-
@u: iny
 sty mco
 jsr mc_pro
 tya                    ; centrado
 eor #$FF
 sec
 adc #38
 lsr
 sta t0
@c: dey
 tya
 clc
 adc t0
 tax
 lda mbuf,y
 sta mbuf,x
 cpy #0
 bne @c
 ldx t0
 beq :++
: stz mbuf-1,x
 dex
 bne :-
: rts
mc_cha: lda chi         ; la orden CHARLA ocupa un byte
 ldx chi+1
 clc
 adc #1
 bcc :+
 inx
: jsr mptr
 jsr mpon
 lda cht                ; (si se rehace la linea a medias, no vuelve a empezar la cuenta)
 bne :+
 tya
 asl
 asl
 adc #50
 sta cht
: jsr mdonde
 sta chn
 stx chn+1
 rts
mc_avi: lda mavq
 cmp #AVFIN
 bcs :+
 tay
 lda #<mfal
 ldx #>mfal
 jmp mnest
: sbc #AVFIN
 pha
 tay
 lda #<mavi
 ldx #>mavi
 jsr mnest
 pla
 bne :+
 lda mavn
 jsr mcifras
 lda #MTCERO
 sta mbuf,y
 sta mbuf+1,y
: rts
mc_pue: ldx mla         ; "BOTON 1: " + verbo + sitio
 ldy #0
: lda mbot,y
 sta mbuf,y
 iny
 cpy #NBOT
 bne :-
: lda mverb,x
 beq :+
 bmi @f
 sta mbuf,y
 iny
@s: inx
 bra :-
: iny                   ; un blanco
 bra @s
@f: sty mco
 ldy mlb
 bmi :+
 lda #<mnom
 ldx #>mnom
 jmp mnest
: rts
