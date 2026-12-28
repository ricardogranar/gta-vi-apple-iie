; ===== LA CIUDAD A PIE: pantallas, puertas, azoteas, huecos, coches aparcados y el motor de misiones en cada fotograma =====
; Lo que hay en cada pantalla lo dice su ficha escd (docs/DISENO.md), que deja el compositor (escenas.s) al dibujarla.
; foot.s llama a: escpon (al entrar en una pantalla), motor (una vez por fotograma) y actions (por cada jugador en pie).
; Los guiones de las pantallas (tools/escenas/*.py) son seis trozos del almacen, uno por distrito: pasan por el fondo y se copia el que toca
; detras de los datos del compositor (asaca).
SCEN1=0
SCEN4=3
SCEN5=4
SCLUB=11
GUIMAX=256         ; sitio que se reserva para un guion (numero, largo, bytes y el coche que se le anade)
; servicios de las puertas (destino $80+n)
SARMAS=0
STALLER=1
SBAILE=2
.bss
escd: .res 48      ; ficha de la pantalla
ctuy: .res 1       ; pantalla donde dejaste tu coche ($FF = en ninguna) y tipo
ctut: .res 1
ofv: .res 1        ; accion que se ofrecio en el fotograma anterior
ofs: .res 1
ofl: .res 1        ; fcnt de la ultima vez, y fotogramas que lleva: la oferta y el objetivo se turnan en la linea
oft: .res 1
muc: .res 1        ; cuartos de segundo manteniendo el boton
must: .res 1       ; 1 = este fotograma ya cuenta
mgua: .res 1       ; fotogramas tras un dialogo en los que el boton 1 aun no hace nada: el toque que lo pasa no abre puertas ni coches
mlib: .res 1       ; dialogos: 1 = los botones han estado sueltos
mdir2: .res 1      ; decision: fotogramas con la palanca a un lado, y a cual
mcen: .res 1
mpv: .res 1        ; pista: por fotogramas
sper: .res 1       ; lo que ha pedido un jugador en este fotograma, y se hace al empezar el siguiente: 1-4 servicios.s, 5 al coche
muq: .res 1        ; 1 = un cuarto de segundo mas en el puesto
.segment "PIE"
.include "ciudad.inc"
; --- entrar en una pantalla ---
escpon: lda #$FF
 sta chg
 sta ofv
 stz fmode
 stz hudn
 stz muc
 stz mlib
 stz mgua
 stz mpv
 stz mflc
 stz sper
 stz muq
 stz ofl            ; (fscene pone fcnt a 0) al entrar, primero el objetivo y luego la oferta de puerta o coche
 lda #60
 sta oft
 stz jbuf
 stz jbuf+PLEN
 stz vy
 stz vy+PLEN
 stz dwn
 stz dwn2
 stz ev
 stz evm
 stz sfx
 stz blf
 stz blf+1
 stz blf+2
 stz blf+3
 lda entm
 cmp #4
 bne :+
 lda scn            ; se acaba de aparcar aqui
 sta ctuy
 lda tipoc
 sta ctut
: jsr escdib
 lda scn
 jsr mpant          ; al motor: puede cumplir el paso y cambiar lo que tiene que haber
 jsr coloca
 jsr cajini
 jsr enemini
 stz vengo
 jmp fscene
escdib: ldx #5      ; guiones del distrito -> auxiliar $2000
: lda scn
 cmp dlim,x
 bcs :+
 dex
 bra :-
: txa
 clc
 adc #T_GUI0
 tax
 jsr trozo
 ldx scn
 lda #$FF
 sta t1
 lda cocho,x
 sta t2
 lda cochx,x
 sta t3
 beq :+             ; la pantalla ya trae uno: es el que se queda (puede que lo pida la mision)
 cpx ctuy
 bne :+
 lda ctut           ; tu coche
 sta t1
:  txa
 ldx #XSACA
 jsr xaux
 lda scn
 ldx hora
 jsr escena
 lda scn            ; el que hay no es como el tuyo: ya no lo es
 cmp ctuy
 bne :+
 lda escd+11
 cmp ctut
 beq :+
 lda #$FF
 sta ctuy
: rts
.segment "AUXD"
.include "escenas.s"
 .res GUIMAX-1,$FF  ; detras de ESC::guiones: sitio para el guion de la pantalla
.segment "AUXPIE"
; el guion de la pantalla A, de la lista que hay en $2000 a ESC::guiones; t1 = tipo del coche ($FF: como venga), t2 = donde va su orden, t3 = x/2 si hay que ponersela
asaca: sta t0
 stz mp
 lda #$20
 sta mp+1
 sta $C005
@l: lda (mp)
 cmp t0
 beq @si
 ldy #1
 lda (mp),y
 clc
 adc #2
 bcc :+
 inc mp+1
 clc
: adc mp
 sta mp
 bcc @l
 inc mp+1
 bra @l
@si: ldy #1
 lda (mp),y
 tay
 iny
: lda (mp),y
 sta ESC::guiones,y
 dey
 bne :-
 lda t0
 sta ESC::guiones
 lda t1
 bmi @r
 ldy t2
 beq @r
 clc
 adc #$F4           ; orden "coche": F4 + tipo, x/2
 sta ESC::guiones,y
 lda t3
 beq @r
 sta ESC::guiones+1,y
 lda #0
 sta ESC::guiones+2,y
@r: sta $C004
 rts
.segment "PIE"
; --- donde aparecen los jugadores, segun por donde entran (entm) ---
coloca: lda #148
 sta ny
 lda #1
 sta ngr
 sta ngr+PLEN
 stz nx+1
 ldx entm
 beq @iz
 dex
 beq @de
 dex
 beq @pu
 dex
 beq @es
 dex
 bne @cu
 lda escd+10        ; del coche
 bne @x2
 lda #30
 bra @x2
@cu: lda escd        ; donde estuviera (se repite desde el punto de control)
 lsr
 bcs @pu
 lda #30
 bra @x2
@iz: lda #9
 bra @x2
@de: lda vscn        ; de la azotea se vuelve por la escalera
 cmp escd+3
 beq @es
 lda #131
 bra @x2
@pu: lda escd+6      ; por la puerta que da a donde estaba, y si no, por la primera
 cmp #$FF
 beq @iz
 ldx #0
 lda vscn
 bmi :+
 cmp escd+9
 bne :+
 ldx #3
: lda escd+5,x
 sta ny
 lda escd+4,x
 bra @x2
@es: ldx #0          ; en lo alto de la escalera
: lda escd+16,x
 beq @iz
 cmp #64
 beq :+
 inx
 inx
 inx
 cpx #18
 bne :-
 bra @iz
: sta ny
 lda escd+17,x
 clc
 adc escd+18,x
 ror                 ; el centro, en x/2
@x2: asl
 sta nx
 rol nx+1
 lda ny
 sta ny2
 lda nx              ; el segundo, a un lado, si alli hay suelo
 ldx nx+1
 bne @men
 cmp #230
 bcs @men
 clc
 adc #16
 bra :+
@men: sec
 sbc #16
 bcs :+
 dex
: sta nx2
 stx nx2+1
 jsr swapp
 lda ny
 sta prevy
 jsr findplat
 bcs :+
 lda nx2
 sta nx
 lda nx2+1
 sta nx+1
: jmp swapp
; --- el motor de misiones, una vez por fotograma. C=1: hay un dialogo y el mundo esta parado ---
motor: lda sper
 beq :++
 cmp #5
 bne :+
 jmp sube
: jsr atiende
: lda muq
 beq :+
 stz muq
 jsr mboton
: lda #2             ; a pie, dos campos por fotograma
 jsr mpaso
 lda mrec
 beq :+
 jmp mrecar
: lda mhud
 beq :+
 stz mhud
 jsr hudpie
: lda mjin
 beq :+
 stz mjin
 jsr enpie
 jsr jingle
: lda mcred
 beq :+
 lda mavt            ; despues del aviso de mision cumplida
 bne :+
 stz mcred
 jmp creditos
: stz must
 lda #MMOTOR
 sta wantm
 lda mavt
 bne @si             ; hay un aviso: el dialogo espera
 lda mop
 cmp #OTITULO
 bcc :+
 cmp #OIR
 bcs :+
 jmp modal
: lda #$FF
 sta mlib
 lda mgua
 beq :+
 dec mgua
: ldx mtmr
 beq @si
 dec mtmr
 lda mmsg
 sta wantm
@si: jsr mpista
 clc
 rts
; el que caiga a la vez que se cumple el paso, se levanta: la mision ya esta ganada
enpie: ldx #0
 jsr :+
 ldx #PLEN
: lda dwn,x
 beq :+
 stz dwn,x
 lda #2
 sta hp,x
 lda #1
 tsb mhud
: rts
; dialogo, titulo o decision: solo se atienden los botones y la palanca, de cualquiera de los dos
modal: lda mlib
 bpl :++
 stz mlib            ; acaba de empezar
 stz mcen
 stz mdir2
 stz inv             ; nadie parpadeando ni con el brazo en alto, ni balas en el aire
 stz inv+PLEN
 stz bfl
 stz bfl+PLEN
 jsr enpie
 lda hudn            ; mientras tanto no se atiende a "efectos": si el ultimo tiro ha cambiado de arma, que se repinte ya
 beq @hn
 stz hudn
 lda #1
 tsb mhud
@hn: ldx #3
: stz blf,x
 dex
 bpl :-
: lda #MMOTOR
 jsr showmsg
 jsr ctl1
 jsr @mira
 lda np
 beq :+
 jsr swapp
 jsr ctl2
 jsr @mira
 jsr swapp
: lda mop
 cmp #OELIGE
 beq @el
 lda must            ; TITULO y HABLA: un boton lo pasa, si lleva 0,4 s a la vista y antes estaban sueltos
 bne @pul
 lda #1
 sta mlib
 bra @fin
@pul: lda mlib
 beq @fin
 lda mmv
 cmp #20
 bcc @fin
 stz mlib
 jsr mseguir
 bra @fin
@el: lda mdir2       ; decision: a un lado, medio segundo, y antes por el centro
 beq @cen
 ldx mcen
 beq @fin
 inc mcen
 cpx #13
 bcs @ya
 txa
 and #3
 bne @fin
 lda #60             ; se oye como se va decidiendo
 jsr beep
 bra @fin
@ya: dec
 pha
 stz mcen
 lda #30
 jsr beep
 pla
 jsr melegir
 bra @fin
@cen: lda #1
 sta mcen
@fin: stz mdir2
 lda fcnt            ; al acabar, primero el objetivo nuevo
 sta ofl
 lda #60
 sta oft
 lda #10
 sta mgua
 lda #$80            ; el boton que pasa el dialogo no dispara
 sta b0p
 sta b0p+PLEN
 sec
 rts
@mira: lda b0        ; must: algun boton; mdir2: 1 izquierda, 2 derecha
 ora btnp
 bpl :+
 inc must
: lda jx
 cmp #60
 bcs :+
 lda #1
 sta mdir2
: lda jx
 cmp #196
 bcc :+
 lda #2
 sta mdir2
: rts
; --- la flecha de la pista, en la pantalla del paso: hacia donde esta lo que hay que coger o tocar ---
mpista: inc mpv
 lda mpv
 and #7
 bne @r
 jsr ensit
 bne @no
 jsr pdonde          ; C=1: t0 = x/2, t1 = y; C=0, nada
 bcc @no
 lda nx+1
 lsr
 lda nx
 ror
 sec
 sbc t0
 ldx #1              ; X = hacia donde, A = distancia (en mitades)
 bcs :+
 eor #$FF
 inc
 inx
: tay
 lda t1
 cmp ny
 beq @mis
 bcs @baja
 cpy #28             ; mas arriba, y ya casi debajo
 bcs @pon
 ldx #3
 bra @pon
@baja: cpy #28
 bcs @pon
 ldx #4
 bra @pon
@mis: cpy #8
 bcs @pon
 ldx #5
 lda mop
 cmp #OCOGER
 beq @no
 bra @pon
@no: ldx #0
@pon: cpx mflc
 beq @r
 stx mflc
 lda #2
 tsb mdir
@r: rts
pdonde: lda mop
 cmp #OCOGER
 beq @co
 cmp #OUSAR
 beq @us
 cmp #OSERVICIO
 beq :+
 cmp #OPERDER
 bne @no
: ldx scn             ; el servicio (o donde te quitan la busqueda): su puerta, o la pista de baile
 cpx #SCLUB
 beq @ba
 ldx #0
 lda escd+6
 bmi :+
 ldx #3
: lda escd+4,x
 sta t0
 lda escd+5,x
 sta t1
 sec
 rts
@ba: lda #BAILX/2
 sta t0
 lda #148
 sta t1
 sec
 rts
@co: ldx #0          ; la primera caja que falte
: lda mbit,x
 and mcaj
 bne @k
 inx
 cpx #3
 bne :-
@no: clc
 rts
@us: lda marg
 asl
 rol
 rol
 and #3
 cmp #3
 beq @cn
 tax
@k: txa
 asl
 tax
 lda escd+40,x
 sta t0
 lda escd+41,x
 sta t1
 sec
 rts
@cn: lda escd+46
 sta t0
 lda #148
 sta t1
 sec
 rts
; --- lo que puede hacer el jugador activo ---
BAILX=196            ; centro de la pista de baile del club
actions: lda mgua
 beq :+
 stz act
: lda ny
 cmp #157
 jcs caido
 cmp #43             ; un salto desde lo mas alto de la escalera: a la azotea
 bcs :+
 lda escd+3
 bmi :+
 lda dwn2
 bne :+
 jmp @sub
: lda ngr
 bne :+
@r: rts
: MRELOJ #19         ; (en el aire no se mira nada de esto)
 jsr usar
 bcs @r
 ldx #0              ; puertas
 jsr @pue
 bcs @r
 ldx #3
 jsr @pue
 bcs @r
 lda escd+3          ; escalera
 bmi @co
 lda ny
 cmp #64
 bne @co
 lda #VBSUBIR
 ldx escd+3
 jsr ofrece
 bpl @r
@sub: lda escd+3
 ldx #0
 jmp irse
@co: jmp coche_
@pue: lda escd+6,x   ; C=1: esta en la puerta X/3
 cmp #$FF
 beq @no
 lda escd+5,x
 cmp ny
 bne @no
 phx
 lda escd+4,x
 jsr cerca
 plx
 cmp #8
 bcs @no
 lda escd+6,x
 bmi @ser
 pha
 tax
 lda mord,x          ; entrar en un interior, o salir
 ldy #VBENTRAR
 asl
 bcs :+
 ldy #VBSALIR
: lda mord,x         ; de interior a interior (del despacho al club): salir, si el otro esta mas cerca de la calle
 and #63
 cmp scn
 beq :+
 ldy #VBSALIR
: tya
 ldy mord,x
 bmi :+
 lda #VBCALLE       ; el sitio de fuera tiene nombre de barrio: "a la calle" se entiende mejor
 ldx #$FF
: jsr ofrece
 pla
 ldy act
 bpl @si
 ldx dwn2            ; no se abandona al companero
 bne @si
 ldx #2
 jsr irse
@si: sec
 rts
@ser: and #$7F
 pha
 tax
 lda @vb,x
 ldx #$FF
 jsr ofrece
 pla
 ldy act
 bpl @si
 inc
 sta sper
 bra @si
@no: clc
 rts
@vb: .byte VBARMAS,VBPINTAR,VBBAILAR,VBHABLAR
irse: sta chg        ; a la pantalla A, entrando por X
 stx entm
 lda #40
 jsr beep
 lda #60
 jmp beep
; distancia del jugador a A (x/2), en mitades
cerca: sta t0
 lda nx+1
 lsr
 lda nx
 ror
 sec
 sbc t0
 bcs :+
 eor #$FF
 inc
: rts
; ofrece la accion A sobre el sitio X ($FF, ninguno). Devuelve act en A y N. Hasta el sexto fotograma no se escribe: al pasar
; corriendo por delante de una puerta la linea no parpadea (ni se gasta el tiempo en pintarla)
ofrece: ldy fcnt      ; el companero ya esta delante de algo: manda lo suyo
 cpy ofl
 beq @o
 sta mla
 stx mlb
 tya                ; acaba de ponerse delante: primero, la oferta
 sec
 sbc ofl
 cmp #3
 bcc :+
 stz oft
: lda fcnt
 sta ofl
 lda mla
 cmp ofv
 bne :+
 cpx ofs
 beq :++
 stz oft
: sta ofv
 stx ofs
 lda curm
 cmp #MPUERTA
 bne :+
 lda #$FF
 sta curm
: lda mtmr           ; los avisos cortos, antes
 bne @o
 lda mavt
 bne @o
 inc oft
 lda oft
 cmp #100           ; 2,4 s la oferta y 1,6 s el objetivo
 bcc @c
 stz oft
@c: cmp #60
 bcs @o
 cmp #6
 bcc @o
 lda #MPUERTA
 sta wantm
@o: lda act
 rts
; mantener el boton en el puesto de la mision. C=1: esta en el
usar: lda mop
 cmp #OUSAR
 bne @no
 jsr ensit
 bne @no
 jsr pdonde
 lda t1
 cmp ny
 bne @no
 lda t0
 jsr cerca
 cmp #8
 bcs @no
 lda btnp
 bpl @si
 lda must            ; los dos a la vez no van mas deprisa
 bne @si
 inc must
 inc muc
 lda muc
 cmp #6
 bcc @si
 stz muc
 lda #20
 jsr beep
 inc muq
@si: sec
 rts
@no: clc
 rts
; coche aparcado, pista de baile y contacto
coche_: lda ny
 cmp #148
 bne @r
 lda escd+10
 beq @b
 jsr cerca
 cmp #22
 bcs @b
 lda mop             ; aguantar es no irse: ni se ofrece el coche ni se sube uno sin querer al pegar
 cmp #OAGUANTAR
 bne :+
 lda msit
 cmp scn
 beq @b
: lda #VBROBAR
 ldx scn
 cpx ctuy
 bne :+
 lda #VBTUYO
: ldx #$FF
 jsr ofrece
 bpl @r
 lda dwn2
 bne @r
 lda #5
 sta sper
@r: rts
@b: lda scn
 cmp #SCLUB
 bne @c
 lda #BAILX/2
 jsr cerca
 cmp #30
 bcs @c
 lda #VBBAILAR
 ldx #$FF
 jsr ofrece
 bpl @r
 lda gon             ; con pelea no se baila
 ora g2on
 bne @r
 lda #SBAILE+1
 bra @pi
@c: lda gon             ; en plena pelea, ni donde espera la cuadrilla, tampoco se habla
 ora g2on
 bne @r
 lda mgl
 cmp scn
 beq @r
 lda escd+46
 beq @r
 jsr cerca
 cmp #14
 bcs @r
 lda #VBHABLAR
 ldx #$FF
 jsr ofrece
 bpl @r
 lda #4
@pi: sta sper
 rts
sube: pla            ; (viene de motor, que no vuelve)
 pla
 ldx scn         ; al volante
 cpx ctuy
 beq :+
 lda sig            ; robar un coche: alguien avisa a la policia
 bne :+
 inc sig
: lda #$FF
 sta ctuy
 lda escd+11
 jsr mvol
 jsr mcalla
 ldx #30         ; puerta y arranque: la musica espera
: phx
 txa
 asl
 clc
 adc #20
 jsr beepb
 plx
 dex
 dex
 dex
 bpl :-
 jmp driveinit
; ha caido por un hueco: al agua o al vacio. Un punto de vida y vuelta al borde del que salio
caido: lda #SAGUA
 sta sfx
 lda escd
 and #2
 beq :+
 jsr magua           ; con la regla del agua se pierde la ultima caja
: ldx #0
 lda escd+15         ; el hueco en el que esta: si hay dos, el del lado que caiga desde la mitad de lo que los separa (cayendo se
 beq @h              ; puede pasar del borde: 12 puntos)
 lda escd+13
 clc
 adc escd+14
 ror
 sta t0
 lda nx+1
 lsr
 lda nx
 ror
 cmp t0
 bcc @h
 ldx #2
@h: lda escd+13,x
 clc
 adc #6
 ldy face            ; iba hacia la izquierda: salio del borde derecho
 bne @x
 lda escd+12,x
 sec
 sbc #6
@x: asl
 sta nx
 lda #0
 rol
 sta nx+1
 lda #148
 sta ny
 stz vy
 lda #1
 sta ngr
 stz inv
 ldx #0
 lda hp
 beq :+
 dec hp
 lda #24
 sta inv
 lda #EVV1*3         ; (no se sabe cual de los dos es)
 tsb ev
 jsr dano2
: rts
.code
