; GTA VI / VICE CITY (Leonida) - motor de conduccion en tercera persona (65C02). Protagonista: Lucia Caminos; aliado: Jason Duval.
.setcpu "65C02"
.macpack longbranch
HOR=85
NL=75
; Pagina cero por turnos, como el codigo: ZPPIE y ZPCOCHE comparten sitio detras de lo comun (docs/MEMORIA.md). Lo que hay en
; ellas se pierde al cambiar de turno: lo ponen a punto loadscene y cocheentra.
.zeropage
dp: .res 2
dp2: .res 2
sp0: .res 2
mp: .res 2
pg: .res 1      ; $20 / $40 pagina oculta
pq: .res 2      ; putc: la otra pagina
pb0: .res 2     ; botones al empezar el fotograma
pgx: .res 1     ; $60 = las letras salen en las dos paginas (con pg=$20); 0 = solo en pg
pi: .res 1      ; 0/1
.segment "ZPCOCHE": zeropage
idx: .res 1
cl: .res 1
ch: .res 1
sl: .res 1
sh: .res 1
.zeropage
cva: .res 2
cvs: .res 2
lc: .res 1       ; lc, lb, rc, rb, tex: trabajo del motor de dibujo
lb: .res 1
rc: .res 1
rb: .res 1
tex: .res 1
pos: .res 1
.segment "ZPCOCHE": zeropage
px: .res 1      ; desplazamiento lateral (con signo)
spd: .res 1
curve: .res 1
ctgt: .res 1
.zeropage
seg: .res 1
t0: .res 1
t1: .res 1
t2: .res 1
t3: .res 1
ca: .res 1
cb: .res 1
top: .res 1
bot: .res 1
jx: .res 1
jy: .res 1
.segment "ZPCOCHE": zeropage
obj: .res 1
.zeropage
rnd: .res 1
.segment "ZPCOCHE": zeropage
sw: .res 1
.zeropage
hcol: .res 1
hrow: .res 1
.segment "ZPCOCHE": zeropage
crash: .res 1
.zeropage
ca2: .res 1
kgas: .res 1
.segment "ZPCOCHE": zeropage
aim: .res 1      ; punteria lateral (con signo, como ox)
aimu: .res 1     ; la misma, sin signo, para el segundo jugador
gunt: .res 1     ; recarga
dhp: .res 1      ; impactos que aguanta la patrulla
.zeropage
mmsg: .res 1     ; aviso temporal al volante y fotogramas que le quedan
mtmr: .res 1
njoy: .res 1     ; 1 = no hay palanca
.include "idioma.inc"
.include "foot_zp.inc"
.include "coche_zp.inc"
.bss
hlo: .res 192   ; hlo y hhi empiezan pagina: indexarlas nunca cuesta un ciclo mas
rbuf1: .res 64  ; estado del dibujo a pie (ver render.s)
hhi: .res 192
rbuf2: .res 64
 .res 1            ; el motor escribe tambien en cen-1
cen: .res NL
NOBJ=8
oz: .res NOBJ   ; distancia
ok: .res NOBJ   ; 0 nada, 1 edificio izq, 2 edificio dcha, 3 coche
ox: .res NOBJ
otyp: .res NOBJ
.code
 jmp frio           ; $6000: por aqui entran los cargadores
 jmp muestra        ; $6003: la llama el cargador de disco (boot.s)
otravez: bit $C083   ; Ctrl-Reset con el juego cargado por cinta: la ROM viene aqui, con la tarjeta de lenguaje quitada
 bit $C083
 jmp tibio
frio: ldx #2          ; un Apple recien encendido trae cualquier cosa en la memoria: variables a cero (tambien turno y listas)
: stz $00,x
 inx
 bne :-
:
.repeat 6,I
 stz $1A00+I*$100,x
.endrepeat
 inx
 bne :-
 sta origen        ; de donde se ha cargado: lo dicen en A los cargadores
 stz $03F4         ; de momento, Ctrl-Reset arranca de cero (la pagina 0 del BASIC ya no vale); despues lo decide la portada
start: sei
 cld
 stz pgx
 ldx #$FF
 txs
 sta $C000
 sta $C002
 sta $C004
 sta $C008
 sta $C00C
 lda $C083        ; RAM de 16K: lectura y escritura
 lda $C083
 ldx #T_TITULO    ; codigo de la portada (portada.s), en la pagina 1
 jsr trozo
 jmp title
portada: lda $C055  ; Q en la pausa: en la pagina 2 siempre hay un fotograma entero, y ahi se queda mientras tanto
 bra start
.segment "COCHE"
cocheentra: jsr mcalla       ; se llega por driveinit (turnos.s), que trae antes este turno a la memoria
 stz csg
 stz fct
 stz vfa
 lda seg
 lsr
 lsr
 lsr
 sta dis
 sta dsig
 lda #$20
 jsr setup
 lda #$40
 jsr setup
 lda $C054
 stz px
 lda #50
 sta nit
 lda #1
 sta fmode
 stz spd
 stz curve
 stz ctgt
 stz dn
 stz dn+1
 stz crash
 stz kgas
 stz hits
 stz busted
 stz gunt
 stz pte
 stz hpre_
 stz vfin
 stz anf
 stz spf
 stz pxf
 stz nif
 stz avf
 lda #3
 sta campos
 stz mtmr
 stz kturb
 lda #128
 sta aimu
 jsr polini
 jsr ctini
 jsr bonini
 jsr vivini
 stz obj_t
 stz obst
 jsr hud22i
 jsr espini
 stz robable
 stz rob
 stz inmune
 stz tdet
 stz ctu
 stz medad
 stz tlad
 lda #$FF
 sta lastsp
 sta lastsp+1
 sta lastnit
 sta lastnit+1
 sta curm
 stz lpp
 lda #127
 sta jx
 sta jy
 lda #1
 sta pi
 lda #$40
 sta pg
 ldx #NOBJ-1
: stz ok,x
 cpx #NCA
 beq @c
 cpx #NCB
 beq :+
 jsr nacer
 bra :+
@c: jsr nacoche
: lda iz,x
 sta oz,x
 dex
 bpl :--
 jsr hudline
 jsr mcentra        ; mcoche.s
 jsr muscoche       ; la musica del coche
main: MRELOJ #12      ; lo que va de la carretera a la palanca (la cuenta de "palanca" es la de a pie)
 jsr input
 CAMPO
 lda kev
 cmp #$1B
 bne :+
 jsr pausa
:
 jsr mtecla
 jsr dctl
 CAMPO
 jsr tiro
 jsr physics
 jsr mmotor
 MRELOJ #26
 jsr mcampo
 jsr restore
 CAMPO
 jsr road
 CAMPO
 jsr helman        ; mancha del foco
 jsr cvivos         ; avion y haz del faro
 CAMPO
 jsr objects
 jsr mcampo
 jsr viad
 jsr heldib       ; (aqui se mira tambien el borrado: mira, en ritmo.s)
 jsr espejo
 CAMPO
 MRELOJ #27
 jsr player
 jsr mcampo
 jsr cefec
 jsr speedo
 jsr turbohud
 jsr remira
 jsr drivelogic
 jsr hud22
 MRELOJ #36
 jsr paso         ; espera al borrado vertical y cambia de pagina (ritmo.s)
 lda busted
 jeq main
 jmp caught
.code
swap: ldx pi
 lda $C054,x
 txa
 eor #1
 sta pi
 lda pg
 eor #$60
 sta pg
 rts
.segment "COCHE"
iz: .byte 250,200,140,90,120,110,235,255
; ---------------------------------------------------------------
.segment "TITLE"
tables: ldx #0
: txa
 and #$C0
 lsr
 lsr
 lsr
 sta t0         ; (y>>6)*8
 asl
 asl
 adc t0         ; *40
 sta t0
 txa
 and #$08
 beq @a
 lda #$80
@a: ora t0
 sta hlo,x
 txa
 and #7
 asl
 asl
 sta t0
 txa
 lsr
 lsr
 lsr
 lsr
 and #3
 ora t0
 sta hhi,x
 inx
 cpx #192
 bne :-
 rts
.code
print: sta mp
 sty mp+1
@n: lda (mp)
 cmp #$FF
 beq @r
 jsr putc
 inc mp
 bne @n
 inc mp+1
 bra @n
@r: rts
putc: stz sp0+1  ; A=glifo, en hcol/hrow de la pagina pg
 asl
 asl
 rol sp0+1
 asl
 rol sp0+1
 clc
 adc #<fontd
 sta sp0
 lda sp0+1
 adc #>fontd
 sta sp0+1
 lda hrow
 asl
 asl
 asl
 tax
 lda hlo,x
 clc
 adc hcol
 sta dp
 sta pq
 lda hhi,x
 ora pg
 sta dp+1
 ldy #0
: eor pgx
 sta pq+1
 lda (sp0),y
 sta (dp)
 sta (pq)
 lda dp+1
 clc
 adc #4
 sta dp+1
 iny
 cpy #8
 bne :-
 MRELOJ #29
 stz vfu           ; (al volante) una letra tarda: lo mirado para el cambio de pagina ya no vale
 inc hcol
 rts
laddr: lda hlo,x
 sta dp
 lda hhi,x
 ora pg
 sta dp+1
 rts
; ---------------------------------------------------------------
input: lda $C061
 sta pb0
 lda $C062
 sta pb0+1
 lda njoy
 bne kbd
 jsr palanca
; Teclado del IIe: $C000 da la ULTIMA tecla y $C010 bit 7 si queda alguna pulsada.
; Al soltar la segunda tecla no vuelve la primera: por eso la direccion (kdir) se conserva
; mientras quede algo pulsado y las acciones van por pulsacion nueva (kev).
kbd: stz kev
 lda kgap
 cmp #$FF
 beq :+
 inc kgap
: ldx $C000
 lda $C010
 stx t0
 ora t0
 bmi @on
 stz kc            ; nada pulsado
 stz kdir
 rts
@on: txa
 and #$7F
 cmp #$60
 bcc :+
 and #$5F
: cmp kc
 bne @new
 cpx #$80          ; misma tecla: solo cuenta si es otro toque rapido, no la autorrepeticion
 bcc @r
 ldy kgap
 stz kgap
 cpy #4
 bcc @r
 cpy #12
 bcs @r
 sta kev
 bra @dir
@new: sta kc
 sta kev
 stz kgap
@dir: cmp #$08
 bne :+
 lda #1
 sta kdir
 rts
: cmp #$15
 bne @r
 lda #2
 sta kdir
@r: rts
; Reparte palanca y teclado. Un jugador: valen los dos a la vez. Dos: palanca = 1, teclado = 2.
ctl1: lda rjx
 sta jx
 lda rjy
 sta jy
 lda pb0           ; pulsado al empezar y al acabar de leer la palanca (2,7 ms): un parasito no cuenta
 and $C061
 and $C061
 and #$80
 sta b0
 lda pb0+1
 and $C062
 and $C062
 and #$80
 sta t0
 lda np
 bne ctle
kover: ldx kdir        ; superponer el teclado
 beq @nd
 stz jx
 dex
 beq @nd
 lda #$FF
 sta jx
@nd: lda kc
 cmp #$0A
 bne :+
 lda #$FF
 sta jy
: cmp #'Z'
 beq @z
 cmp #$20
 beq @s
 cmp #$0D
 bne @ev
@s: lda #$80
 sta t0
 bra @ev
@z: lda #$80
 sta b0
@ev: lda kev
 beq ctle
 cmp #$0B
 bne :+
 lda #5
 sta jbuf
 bra ctle
: cmp #'Z'
 bne :+
 stz b0p
 bra ctle
: cmp #$20
 beq :+
 cmp #$0D
 bne ctle
: stz btnp
ctle: lda t0          ; flanco del boton 1
 tax
 eor btnp
 and t0
 sta act
 stx btnp
 rts
ctl2: lda #127        ; segundo jugador: solo teclado
 sta jx
 sta jy
 stz b0
 stz t0
 bra kover
.segment "COCHE"
; --- mandos al volante: el jugador 1 conduce; el 2 (teclado) apunta y dispara ---
dctl: jsr ctl1
 lda np
 bne @two
 lda kc
 cmp #$0B          ; flecha arriba: acelerador fijo
 bne :+
 lda #$80
 sta kgas
: lda kev
 cmp #'Z'          ; cada toque de Z da un golpe de turbo
 bne :+
 lda #18
 sta kturb
: lda kturb
 beq :+
 dec kturb
 lda #$80
 sta b0
: lda px           ; un jugador: dispara recto
 jsr apx
 sta aim
 bra @frn
@two: lda aimu     ; 88..168, centro 128
 ldx kdir
 beq @st
 dex
 beq @iz
 clc
 adc #5
 cmp #169
 bcc @st
 lda #168
 bra @st
@iz: sec
 sbc #5
 cmp #88
 bcs @st
 lda #88
@st: sta aimu
 eor #$80
 sta aim
@frn: lda jy
 cmp #200
 bcc @r
 stz kgas
@r: rts
; disparo desde el coche. Un jugador: boton 1 en marcha. Dos: ESPACIO o Z del teclado
tiro: lda act         ; el boton 1, con un coche al lado, es para saltar a el (robo.s)
 bpl :+
 lda robable
 jne robar
 jsr tirolado      ; y con la patrulla encima, para dispararle
 bcs @r1
: lda gunt
 beq :+
 dec gunt
@r1: rts
: lda np
 bne @k
 lda act
 bpl @r
 lda spd
 cmp #14
 bcs @fire
@r: rts
@k: lda kev
 cmp #$20
 beq @fire
 cmp #'Z'
 bne @r
@fire: lda #6
 sta gunt
 stz tlad
 lda #5
 jsr beep
 ldx #NOBJ-1
@l: lda ok,x
 cmp #3
 bne @n
 lda otyp,x
 cmp #BARRERA
 bcc :+
 ldy np            ; vallas y pancartas: solo el que va de pasajero
 beq @n
: lda oz,x         ; fuera de alcance
 cmp #150
 bcs @n
 sec
 lda ox,x
 sbc aim
 bpl :+
 eor #$FF
 inc
: cmp #13
 bcc @hit
@n: dex
 bpl @l
 jmp polatr
@hit: lda otyp,x
 cmp #BARRERA
 bcc @gen
 bne @dia
 lda #60            ; la valla, por los aires: control abierto
 sta ov,x
 lda #3
 sta ctl
 jmp rchapa
@dia: lda #0        ; diana: como pasar por debajo
 jmp objpuerta
@gen: cpx #NCB
 bne @civ
 lda pst
 cmp #PJUNTO
 bcc @civ
 cmp #PFUERA
 beq @n
@pol: jmp poltiro
@toc: lda oz,x     ; tocada: pierde terreno
 clc
 adc #20
 sta oz,x
 lda #45
 jmp beep
@civ: jsr objdado
 bcs @toc
 lda sig      ; disparar a un civil sube la busqueda (hasta dos barras: es un descuido, no una mision)
 cmp #2
 bcs :+
 inc sig
: lda #MCIVIL
 jsr avisa
 stz ov,x         ; y lo deja clavado en la carretera
 lda #1
 sta avr,x
 lda #70
 jsr beep
 lda #110
 jsr beep
 jmp hudline
.code
; suma 1 al digito Y del dinero (0 = miles) con acarreo; tope $9999
suma: lda cash,y
 inc
 cmp #10
 bcc @s
 lda #0
 sta cash,y
 dey
 bpl suma
 ldy #3
 lda #9
: sta cash,y
 dey
 bpl :-
 jmp hudline
@s: sta cash,y
 jmp hudline
palanca: lda $C070      ; lee los dos ejes a la vez: hasta 78 vueltas de unos 34 ciclos, por 3,25 (0-253)
 lda #17            ; (reloj de la musica: desde el final del fotograma a pie; al volante lo que falta lo pone "main")
 jsr mreloj
 ldx #0
 ldy #0
 lda #78
 sta t0
@l: bit $C064
 bpl @x
 inx
 bit $C065
 bpl @c
 iny
@c: lda mclk       ; la musica sigue sonando mientras
 adc #2
 sta mclk
 bcs @k
@m: dec t0
 bne @l
@f: txa
 jsr @e
 sta rjx
 tya
 jsr @e
 sta rjy
 rts
@e: cmp #79
 bcc :+
 lda #78
: sta t0
 lsr
 lsr
 adc t0
 adc t0
 adc t0
 rts
@k: jsr mclic       ; mover el altavoz dura como dos vueltas: si no se cuentan, un disparo hace leer la palanca mas corta
 bit $C064
 bpl :+
 inx
 inx
: bit $C065
 bpl @m
 iny
 iny
 bra @m
@x: bit $C065
 bpl @f           ; los dos agotados: ya esta
 iny
 bra @c
random: lda rnd
 asl
 bcc :+
 eor #$1D
: sta rnd
 rts
; ---------------------------------------------------------------
.bss
lastsp: .res 2
lastnit: .res 2
.segment "COCHE"
turbohud: lda nit
 lsr
 lsr
 lsr
 ldx pi
 cmp lastnit,x
 beq @r
 sta lastnit,x
 sta k0
 lda #23
 sta hrow
 lda #32
 sta hcol
 lda #1
 sta td
: lda k0
 cmp td
 lda #GBOX
 bcs :+
 lda #GLOW
: jsr putc
 inc td
 lda td
 cmp #7
 bne :--
@r: rts
speedo: ldx pi
 lda spd
 cmp lastsp,x
 bne :+
 rts
: sta lastsp,x
 lda #27
 sta hcol
 lda #23
 sta hrow
 lda spd          ; km/h = spd*4
 asl
 asl
 ldx #0
: cmp #100
 bcc :+
 sbc #100
 inx
 bra :-
: jsr dig
 ldx #0
: cmp #10
 bcc :+
 sbc #10
 inx
 bra :-
: jsr dig
 tax
dig: pha
 txa
 clc
 adc #14          ; indice del '0' en la fuente
 jsr putc
 pla
 rts
.code
.include "turnos.s"
.code
.include "foot.s"
.include "motor.s"
.include "textos.s"
.include "ritmo.s"
.include "fisica.s"
.include "horizonte.s"
.include "distritos.s"
.include "cochej.s"
.include "trafico.s"
.include "viaducto.s"
.include "policia.s"
.include "espejo.s"
.include "parada.s"
.include "robo.s"
.include "control.s"
.include "vivos.s"
.include "objetivos.s"
.include "hud22.s"
.code
.include "assets.inc"
