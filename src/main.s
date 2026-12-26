; GTA VI / VICE CITY (Leonida) - motor de conduccion en tercera persona (65C02). Protagonista: Lucia Caminos; aliado: Jason Duval.
.setcpu "65C02"
.macpack longbranch
HOR=85
NL=75
.zeropage
dp: .res 2
dp2: .res 2
sp0: .res 2
mp: .res 2
pg: .res 1      ; $20 / $40 pagina oculta
pi: .res 1      ; 0/1
idx: .res 1
cl: .res 1
ch: .res 1
sl: .res 1
sh: .res 1
cva: .res 2
cvs: .res 2
lc: .res 1
lb: .res 1
rc: .res 1
rb: .res 1
tex: .res 1
pos: .res 1
px: .res 1      ; desplazamiento lateral (con signo)
spd: .res 1
curve: .res 1
ctgt: .res 1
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
obj: .res 1
rnd: .res 1
sw: .res 1
hcol: .res 1
hrow: .res 1
snd: .res 1
crash: .res 1
ca2: .res 1
kgas: .res 1
.include "foot_zp.inc"
.bss
sht: .res 14*256   ; desplazamientos (normal y espejo)
d7q: .res 256
d7r: .res 256
alo: .res 160
ahi: .res 160
hlo: .res 192
hhi: .res 192
cen: .res NL
slo: .res HOR
shi: .res HOR
NOBJ=7
oz: .res NOBJ   ; distancia
ok: .res NOBJ   ; 0 nada, 1 edificio izq, 2 edificio dcha, 3 coche
ox: .res NOBJ
otyp: .res NOBJ
dn: .res 2      ; sucios por pagina
dtop: .res 16
dca: .res 16
dcb: .res 16
.code
start: sei
 cld
 ldx #$FF
 txs
 sta $C000
 sta $C002
 sta $C004
 sta $C00C
 lda $C083        ; RAM de 16K: lectura y escritura
 lda $C083
 stz dp
 stz sp0
 lda #$40
 sta sp0+1
 lda #$E0
 sta dp+1
 ldy #0
: lda (sp0),y
 sta (dp),y
 iny
 bne :-
 inc sp0+1
 inc dp+1
 bne :-
 jsr tables
 jsr ftables
 jmp title
driveinit: lda #1
 sta radmode
 lda #2           ; stinger polifonico Amanece tras pintar la carretera
 sta radcue
 stz rkey
 lda #$20
 jsr setup
 lda #$40
 jsr setup
 lda $C054
 ldx #NOBJ-1
: lda iz,x
 sta oz,x
 lda ik,x
 sta ok,x
 lda it,x
 sta otyp,x
 lda #32
 sta ox,x
 dex
 bpl :-
 stz px
 stz pol
 lda #50
 sta nit
 lda #1
 sta fmode
 lda sig
 cmp #2
 bcc :+
 inc pol
:
 stz spd
 stz curve
 stz ctgt
 stz dn
 stz dn+1
 stz crash
 stz kgas
 stz hits
 stz busted
 lda #$FF
 sta lastsp
 sta lastsp+1
 sta lastnit
 sta lastnit+1
 sta curm
 lda #127
 sta jx
 sta jy
 lda #1
 sta pi
 lda #$40
 sta pg
 jsr hudline
main: jsr input
 jsr getact
 jsr physics
 jsr restore
 jsr road
 jsr objects
 jsr player
 jsr speedo
 jsr turbohud
 jsr drivelogic
 jsr swap
 jsr radiocheck
 lda busted
 beq main
 jmp caught
swap: ldx pi
 lda $C054,x
 txa
 eor #1
 sta pi
 lda pg
 eor #$60
 sta pg
 rts
iz: .byte 250,200,140,90,180,110,235
ik: .byte 1,2,1,2,3,4,4
it: .byte 0,1,2,0,0,0,0
; ---------------------------------------------------------------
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
 lda #<sky
 sta sp0
 lda #>sky
 sta sp0+1
 ldx #0
: lda sp0
 sta slo,x
 lda sp0+1
 sta shi,x
 clc
 lda sp0
 adc #40
 sta sp0
 bcc @b
 inc sp0+1
@b: inx
 cpx #HOR
 bne :-
 rts
setup: sta pg
 stz dp
 sta dp+1
 ldx #$20
 ldy #0
 tya
: sta (dp),y
 iny
 bne :-
 inc dp+1
 dex
 bne :-
 ldx #0
@s: jsr laddr
 lda slo,x
 sta sp0
 lda shi,x
 sta sp0+1
 ldy #39
: lda (sp0),y
 sta (dp),y
 dey
 bpl :-
 inx
 cpx #HOR
 bne @s
 jmp hudsep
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
 ldy #0
: jsr laddr
 lda (sp0),y
 phy
 ldy hcol
 sta (dp),y
 ply
 inx
 iny
 cpy #8
 bne :-
 inc hcol
 rts
laddr: lda hlo,x
 sta dp
 lda hhi,x
 ora pg
 sta dp+1
 rts
; ---------------------------------------------------------------
input: lda pi          ; un eje por fotograma: el otro ya se ha agotado
 beq :+
 lda #1
: tax
 jsr pread
 sty jx,x
 lda $C000      ; tecla R: abrir VICE RADIO (detecta pulsacion rapida antes de limpiar $C010)
 bpl @nok
 and #$5F
 cmp #'R'
 bne @nok
 sta $C010
 lda #1
 sta rkey
 rts
@nok: lda $C010 ; teclado: bit 7 = tecla mantenida
 bpl @r
 lda $C000
 and #$7F
 cmp #$08       ; izquierda
 bne :+
 stz jx
 rts
: cmp #$15       ; derecha
 bne :+
 lda #255
 sta jx
 rts
: cmp #$0B       ; arriba: acelerar (se queda puesto)
 bne :+
 lda #$80
 sta kgas
 rts
: cmp #$0A       ; abajo: soltar y frenar
 bne @r
 stz kgas
 lda #255
 sta jy
@r: rts
pread: lda $C070
 ldy #0
 nop
 nop
: lda $C064,x
 bpl @r
 iny
 bne :-
 dey
@r: rts
random: lda rnd
 asl
 bcc :+
 eor #$1D
: sta rnd
 rts
physics: stz turb
 lda #48
 sta cap
 lda b0
 bpl @nt
 lda nit
 beq @gas
 inc turb
 lda #62
 sta cap
 lda pos
 lsr
 bcs @gas
 dec nit
 bra @gas
@nt: lda nit
 cmp #50
 bcs :+
 lda pi
 beq :+
 inc nit
: lda kgas
 bmi @gas
 lda jy
 cmp #60
 bcs @coast
@gas: lda spd
 cmp cap
 beq @st
 bcs @over
 inc spd
 lda turb
 beq @st
 inc spd
 lda spd
 cmp cap
 bcc @st
 lda cap
 sta spd
 bra @st
@over: dec spd
 bra @st
@coast: lda spd
 beq @st
 dec spd
@st: lda jy
 cmp #200
 bcc @nb
 lda spd
 sec
 sbc #3
 bcs :+
 lda #0
: sta spd
@nb: lda spd
 beq @mv
 lsr
 lsr
 lsr
 sta t0
 inc t0
 lda jx
 cmp #90
 bcs :+
 sec
 lda px
 sbc t0
 sta px
: lda jx
 cmp #166
 bcc :+
 clc
 lda px
 adc t0
 sta px
: lda spd        ; la curva empuja hacia fuera
 cmp #24
 bcc @lim
 lda curve
 cmp #$80
 ror
 sta t1
 sec
 lda px
 sbc t1
 sta px
@lim: lda px
 bmi @neg
 cmp #46
 bcc @mv
 lda #46
 bra @edge
@neg: cmp #$D2
 bcs @mv
 lda #$D2
@edge: sta px     ; arcen: frena
 lda spd
 cmp #14
 bcc @mv
 dec spd
 dec spd
@mv: lda spd
 lsr
 lsr
 sta t2         ; avance por fotograma
 clc
 adc pos
 sta pos
 bcc @cv
 inc seg        ; cada 256 unidades puede cambiar la curva
 lda seg
 and #3
 bne @cv
 jsr random
 and #7
 sec
 sbc #3
 sta ctgt
@cv: lda curve
 cmp ctgt
 beq @r
 sec
 sbc ctgt
 bmi :+
 dec curve
 rts
: inc curve
@r: rts
; ---------------------------------------------------------------
restore: ldx pi
 lda dn,x
 beq @r
 sta t0
 stz dn,x
 txa
 asl
 asl
 asl
 sta t1
@o: ldy t1
 lda dtop,y
 tax
 lda dca,y
 sta ca
 lda dcb,y
 sta cb
 sec
 sbc ca
 inc
 asl
 sta ca2
@l: cpx #HOR
 bcs @nx
 lda hlo,x
 sta dp
 lda hhi,x
 ora pg
 sta dp+1
 lda slo,x
 sta sp0
 lda shi,x
 sta sp0+1
 ldy cb
 phx
 ldx ca2
 jsr copy
 plx
 inx
 bra @l
@nx: inc t1
 dec t0
 bne @o
@r: rts
; ---------------------------------------------------------------
road: stz cl
 lda #128
 sec
 sbc px
 sta ch
 lda px         ; pendiente = px*3.5/256 por linea
 sta sl
 stz sh
 asl
 bcc :+
 dec sh
: lda sh
 sta t1
 lda sl
 asl
 rol t1         ; *2
 clc
 adc sl
 sta t0
 lda t1
 adc sh
 sta t1         ; *3
 lda sh
 cmp #$80
 ror
 lda sl
 ror
 clc
 adc t0
 sta sl
 lda t1
 adc sh
 sta sh
 asl sl          ; S = 2*pendiente (dos lineas por paso)
 rol sh
 stz cva+1
 lda curve
 asl
 sta cva
 bcc :+
 dec cva+1
: ldx #NL-1
rl: stx idx
 clc
 lda cl
 adc sl
 sta cl
 lda ch
 adc sh
 sta ch
 clc
 lda sl
 adc cva
 sta sl
 lda sh
 adc cva+1
 sta sh
 lda ch
 sta cen,x
 sec
 sbc hw,x
 bcs :+
 lda #0
: tay
 lda colT,y
 sta lc
 lda bitT,y
 sta lb
 lda ch
 clc
 adc hw,x
 bcc :+
 lda #255
: tay
 lda colT,y
 sta rc
 lda bitT,y
 sta rb
 lda zt,x
 clc
 adc pos
 sta t3
 lda hlo+HOR,x
 sta dp
 lda hhi+HOR,x
 ora pg
 sta dp+1
 txa
 bne :+
 lda dp
 sta dp2
 lda dp+1
 sta dp2+1
 bra :++
: lda ch
 sta cen-1,x
 lda hlo+HOR-1,x
 sta dp2
 lda hhi+HOR-1,x
 ora pg
 sta dp2+1
: lda t3
 and #$20
 beq :+
 lda texA,x
 bra @t
: lda texB,x
@t: sta tex
 ldy #39
 lda rc
 cmp #40
 bcs @nr
 eor #$FF
 adc #40
 asl
 tax
 lda tex
 jsr fill2
 ldx rb
 lda tex
 and RM,x
 ora EW,x
 sta (dp),y
 sta (dp2),y
 dey
@nr: tya
 sec
 sbc lc
 asl
 tax
 lda #0
 jsr fill2
 lda lc
 bmi @nl
 asl
 pha
 ldx lb
 lda tex
 and LM,x
 ora EW,x
 sta (dp),y
 sta (dp2),y
 dey
 plx
 lda tex
 jsr fill2
@nl: lda t3
 and #$10
 beq @nd
 ldy ch
 ldx bitT,y
 lda colT,y
 tay
 lda idx
 cmp #26
 lda DM,x
 bcc :+
 lda DW,x
: sta (dp),y
 sta (dp2),y
@nd: dec snd
 bne :+
 lda #21
 sec
 sbc t2
 sta snd
 lda spd
 beq :+
 bit $C030
: ldx idx
 dex
 dex
 jpl rl
 rts
fill2: jmp (f2tab,x)
f2blk: .repeat 40
 sta (dp),y
 sta (dp2),y
 dey
 .endrepeat
 rts
f2tab: .repeat 41,I
 .word f2blk+(40-I)*5
 .endrepeat
copy: jmp (cptab,x)
cpblk: .repeat 40
 lda (sp0),y
 sta (dp),y
 dey
 .endrepeat
 rts
cptab: .repeat 41,I
 .word cpblk+(40-I)*5
 .endrepeat
fill: jmp (filltab,x)
fblk: .repeat 40
 sta (dp),y
 dey
 .endrepeat
 rts
filltab: .repeat 41,I
 .word fblk+(40-I)*3
 .endrepeat
; ---------------------------------------------------------------
objects: ldx #NOBJ-1   ; mover
@m: lda ok,x
 cmp #3
 bne @bl
 lda pol
 bne @pol
 lda t2          ; el trafico tambien avanza
 sec
 sbc #5
 bcs @sub
@away: eor #$FF
 inc
 clc
 adc oz,x
 jcc @sv
 lda #255
 jmp @sv
@pol: lda ox,x     ; la policia busca tu carril...
 cmp px
 beq @p2
 sec
 sbc px
 bmi :+
 dec ox,x
 bra @p2
: inc ox,x
@p2: lda spd
 cmp #50
 bcs @p3         ; ...el turbo la adelanta
 lda oz,x
 cmp #18
 bcs @p4
 lda pos
 and #$C0        ; de vez en cuando frena delante de ti
 beq @p4
 lda oz,x
 cmp #11
 bcs @p5
 lda #<-2
 bra @away
@p5: lda #0
 bra @sub
@p3: lda #4
 bra @sub
@p4: lda #2
 bra @sub
@bl: lda t2
@sub: sta t0
 lda oz,x
 sec
 sbc t0
 bcs @sv
 phx             ; reaparece al fondo
 lda ok,x
 cmp #3
 bne @rn
 lda pol
 beq :+
 lda sig          ; la has dejado atras: menos senal
 beq :+
 dec sig
 jsr hudline
: stz pol
 lda sig
 cmp #2
 bcc @rn
 inc pol
@rn: jsr random
 plx
 lda rnd
 lsr
 lsr
 and #3
 cmp #3
 bne :+
 lda #0
: sta otyp,x
 lda ok,x
 cmp #3
 bne :+
 lda rnd
 lsr
 lda #32
 bcc @l2
 lda #<-32
@l2: sta ox,x
: lda rnd
 and #15
 eor #$FF
@sv: sta oz,x
 dex
 jpl @m
 lda #255         ; pintar de lejos a cerca
 sta t3
 ldx #NOBJ-1
: stz obdone,x
 dex
 bpl :-
 lda #NOBJ
 sta t3
@far: ldx #NOBJ-1
 ldy #$FF
 stz t0
@f: lda obdone,x
 bne @fn
 lda oz,x
 cmp t0
 bcc @fn
 sta t0
 txa
 tay
@fn: dex
 bpl @f
 lda #1
 sta obdone,y
 sty obj
 jsr drawobj
 dec t3
 bne @far
 rts
drawobj: ldx obj
 ldy oz,x
 lda ytab,y
 sta idx
 lda ok,x
 cmp #3
 jcc building
 jeq traffic
; --- farola ---
lamp: ldy idx
 cpy #12
 bcs :+
@o: rts
: lda hw,y
 clc
 adc #4
 sta t0
 lda obj
 lsr
 bcs @le          ; ranura 5 izquierda, 6 derecha
 lda cen,y
 adc t0
 bcs @o
 bra @x
@le: lda cen,y
 sec
 sbc t0
 bcc @o
@x: tax
 lda colT,x
 cmp #39
 bcs @o
 sta ca
 inc
 sta cb
 lda bitT,x
 tax
 lda DM,x
 cpy #34
 bcc :+
 lda DW,x
: sta tex
 tya
 clc
 adc #HOR
 sta bot
 sec
 sbc lh,y
 sta top
 cmp #HOR
 bcs :+
 jsr dirty
: ldx top
 jsr laddr
 lda obj
 lsr
 ldy ca
 lda #$7F
 sta (dp),y
 bcc :+
 iny
 sta (dp),y
 bra :++
: lda tex
 sta (dp),y
: inc top
@row: ldx top
 cpx bot
 bcs @o
 lda hlo,x
 sta dp
 lda hhi,x
 ora pg
 sta dp+1
 ldy ca
 lda (dp),y
 ora tex
 sta (dp),y
 inc top
 bra @row
dirty: ldx pi         ; anotar top/ca/cb para restaurar el cielo
 lda dn,x
 inc dn,x
 cpx #0
 beq :+
 ora #8
: tax
 lda top
 sta dtop,x
 lda ca
 sta dca,x
 lda cb
 sta dcb,x
 rts
building: ldy idx
 stz bsd
 lsr
 bcc @ri
 inc bsd          ; izquierda: la pared lateral mira a la derecha
 lda cen,y
 sec
 sbc bo,y
 bcs :+
@o1: rts
: tax
 lda colT,x
 bmi @o1
 sta cb
 sec
 sbc bw,y
 bcs :+
 lda #0
: sta ca
 bra @dr
@ri: lda cen,y
 clc
 adc bo,y
 bcs @o1
 tax
 lda colT,x
 cmp #40
 bcs @o1
 sta ca
 clc
 adc bw,y
 cmp #40
 bcc :+
 lda #39
: sta cb
@dr: tya
 clc
 adc #HOR
 sta bot
 ldx obj
 lda otyp,x
 sta typ
 lsr              ; el tipo 1 es mas bajo
 lda bh,y
 bcc :+
 lsr
 adc idx
 ror
 clc
 adc #3
: sta t0
 lda bot
 sec
 sbc t0
 bcs :+
 lda #0
: sta top
 lda sdn,y
 sta sn
 lda sds,y
 sta stpv
 sta scnt
 lda sdb,y
 sta sbt
 stz ss
 stz thr
 lda top
 cmp #HOR
 bcs @nod
 lda ca           ; incluye la pared lateral
 pha
 lda cb
 pha
 lda bsd
 beq :+
 lda cb
 clc
 adc sn
 sta cb
 bra :++
: lda ca
 sec
 sbc sn
 sta ca
: jsr dirty
 pla
 sta cb
 pla
 sta ca
@nod: lda cb
 sec
 sbc ca
 jeq @o1
 asl
 sta t0
 ldx top
 jsr laddr
 ldx t0
 inx
 inx
 ldy cb
 lda #$7F
 jsr fill
 lda typ          ; patron = tipo*3 + tamano
 asl
 adc typ
 tax
 lda idx
 cmp #18
 bcc :+
 inx
 cmp #40
 bcc :+
 inx
: lda wper,x
 sta t1
 lda won,x
 sta lb
 lda wpa,x
 sta lc
 lda wbk,x
 sta rc
 stz t2s
 inc top
 dec t0
 dec t0
@row: ldx top
 cpx bot
 bcc :+
 rts
: lda hlo,x
 sta dp
 lda hhi,x
 ora pg
 sta dp+1
 inx
 cpx bot
 bcc :+
 dex
: lda hlo,x        ; segunda fila de la pareja
 sta dp2
 lda hhi,x
 ora pg
 sta dp2+1
 lda top
 and #2
 cmp #2
 lda #$2A
 bcc :+
 lda #$55
: sta dth
 lda scnt         ; perspectiva de la pared lateral
 sec
 sbc #2
 sta scnt
 beq :+
 bpl @s1
: clc
 adc stpv
 sta scnt
 lda ss
 cmp sn
 bcs @s1
 inc ss
 lda thr
 clc
 adc sbt
 sta thr
@s1: lda bot
 sec
 sbc top
 cmp thr
 bcs @s2
 lda ss
 beq @s2
 dec ss
 lda thr
 sec
 sbc sbt
 sta thr
@s2: ldy cb
 lda bsd
 beq @fr
 lda ss
 beq @fr
 asl
 tax
 tya
 clc
 adc ss
 tay
 lda dth
 jsr fill2
@fr: ldx t0
 lda t2s
 cmp lb
 lda lc
 bcc :+
 lda rc
: pha
 lsr
 ora #$40
 sta (dp),y
 sta (dp2),y
 dey
 pla
 jsr fill2
 ora #1
 sta (dp),y
 sta (dp2),y
 lda bsd
 bne @nx
 lda ss
 beq @nx
 dey
 asl
 tax
 lda dth
 jsr fill2
@nx: lda t2s
 clc
 adc #2
 sta t2s
 cmp t1
 bcc :+
 stz t2s
: inc top
 inc top
 jmp @row
wper: .byte 4,8,14, 6,10,16, 6,10,16
won: .byte 2,4,8, 2,4,8, 2,4,6
wpa: .byte $22,$1C,$3E, $5D,$63,$41, $7F,$7F,$7F
wbk: .byte $00,$00,$00, $7F,$7F,$7F, $00,$00,$00
.bss
obdone: .res NOBJ
lastsp: .res 2
lastnit: .res 2
t2s: .res 1
.code
; sprites enmascarados: sp0 datos, mp mascara, sw ancho, t0 alto, top, ca columna
traffic: ldy idx
 lda ox,x
 sta t0
 lda tcsel,y
 tax
 lda spl,x
 sta sp0
 lda sph,x
 sta sp0+1
 lda sml,x
 sta mp
 lda smh,x
 sta mp+1
 lda scw,x
 sta sw
 lda sch,x
 sta t1
 lda hw,y         ; posicion lateral = ox/8 * hw/8
 lsr
 lsr
 lsr
 sta tex
 lda t0
 bpl :+
 eor #$FF
 inc
: lsr
 lsr
 lsr
 tax
 lda #0
: dex
 bmi :+
 clc
 adc tex
 bra :-
: bit t0
 bpl :+
 eor #$FF
 inc
: clc
 adc cen,y
 tax
 lda colT,x
 sta ca
 lda sw
 lsr
 eor #$FF
 sec
 adc ca
 jmi @r
 sta ca
 clc
 adc sw
 cmp #41
 jcs @r
 tya
 clc
 adc #HOR
 sec
 sbc t1
 sta top
 lda t1
 sta t0
 lda idx          ; choque con el jugador
 cmp #60
 bcc @bl
 ldx obj
 lda ox,x
 sec
 sbc px
 bpl :+
 eor #$FF
 inc
: cmp #22
 bcs @bl
 lda #6
 sta crash
 inc hits
 lsr spd
 lda #60
 sta oz,x
 rts
@bl: jsr blit
 lda pol          ; luces de la policia
 beq @r
 lda idx
 cmp #20
 bcc @r
 ldy obj
 lda idx
 lsr
 lsr
 lsr
 lsr
 inc
 sta t0           ; alto de las luces
 lda t1
 sta tex
 lda idx
 clc
 adc #HOR
 sec
 sbc t1
 sta top
 lda sw
 lsr
 clc
 adc ca
 tay
 beq @r
 dey
: ldx top
 jsr laddr
 lda pos
 and #8
 beq :+
 lda #$7F
 sta (dp),y
 iny
 lda #0
 bra :++
: lda #0
 sta (dp),y
 iny
 lda #$7F
: sta (dp),y
 dey
 inc top
 dec t0
 bne :---
@r: rts
player: lda #158-pc_h
 sta top
 lda crash
 beq :+
 dec crash
 and #1
 clc
 adc top
 sta top
 bit $C030
: lda spd         ; vibracion con la velocidad
 beq @go
 lda pos
 lsr
 lsr
 lsr
 and #1
 clc
 adc top
 sta top
@go: jsr pcdraw
 lda turb         ; llamas del turbo (doble escape, sin borrar asfalto)
 beq @nf
 ldx #156
: jsr laddr
 lda #$1C
 bit pos
 beq :+
 lda #$3E
: sta t0
 ldy #18
 lda (dp),y
 ora t0
 sta (dp),y
 ldy #21
 lda (dp),y
 ora t0
 sta (dp),y
 inx
 cpx #160
 bne :--
@nf: rts
pcline: ldx top       ; siguiente linea del sprite compilado
 inc top
 lda hlo,x
 clc
 adc #15
 sta dp
 lda hhi,x
 ora pg
 sta dp+1
 ldy #0
 rts
blit: ldx top
 cpx #160
 bcs @r
 lda hlo,x
 clc
 adc ca
 sta dp
 lda hhi,x
 ora pg
 sta dp+1
 ldy sw
 dey
: lda (dp),y
 and (mp),y
 ora (sp0),y
 sta (dp),y
 dey
 bpl :-
 clc
 lda sp0
 adc sw
 sta sp0
 bcc :+
 inc sp0+1
 clc
: lda mp
 adc sw
 sta mp
 bcc :+
 inc mp+1
: inc top
 dec t0
 bne blit
@r: rts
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
.include "foot.s"
.include "assets.inc"
spl: .lobytes SPL
sph: .hibytes SPL
sml: .lobytes SPM
smh: .hibytes SPM
scw: .byte tc0_w,tc1_w,tc2_w,tc3_w,tc4_w
sch: .byte tc0_h,tc1_h,tc2_h,tc3_h,tc4_h

