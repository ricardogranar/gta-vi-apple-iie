; ===== MOTOR DE DIBUJO DE LA CARRETERA =====
; La pantalla no se repinta entera: cada pagina recuerda lo que tiene (bordes, textura y linea central
; de cada pareja de lineas; rectangulos que ocuparon los objetos) y solo se escribe lo que cambia.
; Memoria de trabajo mientras se conduce. setup la rehace entera al subir al coche; a pie no hace falta:
;   principal: $0800-$19FF (a pie, tablas de desplazamiento: ponpie las rehace al bajar), $B800-$BFFF y pila $0100-$0193
;   tarjeta de lenguaje: $F900-$FEFF
; auxiliar:  $0200-$0BFF y $2000-$38FF (el fondo de las escenas a pie, que se rehace al bajar)
; El bucle de la carretera y el cielo comprimido estan siempre en la auxiliar (segmento AUXCOCHE).
; Quien pinte algo mas encima de la carretera o del cielo (filas 13-159) debe llamar a "mark".
TCO=$0800         ; 4,5 KB en la principal: 4 pintores de $230 bytes cada $300 y, en los huecos y detras, las tablas de tablas.s
TLC=$F900         ; 1,5 KB en la tarjeta de lenguaje: lo que tambien lee el bucle con RAMRD activo
VPB=TCO           ; pintores de columnas: 4 variantes (pagina, paridad), $300 bytes cada una
colT=TLC          ; columna y bit de cada posicion lateral (unidades de 2 pixeles con origen 58)
bitT=TLC+$100
STX_=TLC+$200     ; estado por pareja, indice X = j + 38*pagina: textura que hay en el arcen (0 = rehacer)
SDS=TLC+$24C      ; linea central: 0 no hay, $80 pintada, $40 dudosa
UCE=TLC+$298      ; centro (unidades de 2 pixeles)
LBI=TLC+$300      ; bit del borde izquierdo y derecho
RBI=TLC+$34C
BLC=TLC+$398      ; primera columna negra (0 = sin borde izquierdo)
BRC=TLC+$400      ; columna del borde derecho (40 = sin borde)
MBL=TLC+$44C      ; minimo de BLC y maximo de BRC desde el horizonte
MBR=TLC+$498
AXS=$2000         ; cielo descomprimido (auxiliar)
SKC=$0C00         ; auxiliar: copia del cielo por columnas, una pagina, y la otra $200 mas alla (debajo estan el guion de la mision y la ranura menuda: docs/MEMORIA.md)
WB0=$0100         ; dos columnas de tramado para las paredes: 72 bytes y direccion de vuelta
WB1=$014A
MAXZ=16
NJP=38
.segment "ZPCOCHE": zeropage
; (vec..t2s: en turnos.s, porque el descompresor las usa entre turno y turno)
cvv: .res 1       ; coche: posicion del que hay en la pagina: 0/1; negativo = no hay o no es de fiar
aje: .res 1       ; este fotograma tiene algo detras del coche
frz: .res 1       ; $FF = repintar todas las lineas centrales de la zona del coche
dv: .res 1
po4: .res 1
sni: .res 1       ; de paso (skcol, robmira)
tcu: .res 1
.bss
gpx: .res 2       ; geometria con la que se pinto cada pagina
gcv: .res 2
cpx_: .res 1
ccv: .res 1
ord: .res NOBJ    ; objetos de lejos a cerca
nk: .res NOBJ     ; plano de cada objeto: 0 no se ve, 1 edificio izquierdo, 2 derecho, 4 farola
nix: .res NOBJ
ntp: .res NOBJ
na: .res NOBJ
nb: .res NOBJ
nsn: .res NOBJ
ntx: .res NOBJ
obok: .res 2*NOBJ  ; lo que hay pintado en cada pagina
obtp: .res 2*NOBJ
obca: .res 2*NOBJ
obcb: .res 2*NOBJ
obsn: .res 2*NOBJ
mbj: .res 2       ; hasta que pareja estan calculados MBL y MBR
jfz: .res 2       ; parejas (desde el horizonte) con el arcen tapado
dn:               ; (driveinit pone a cero dn y dn+1)
zn: .res 2        ; rectangulos que hay que volver a poner en negro
.segment "BSSCOCHE"  ; lo que prepara el coche cada vez que se sube
zt: .res 2*MAXZ
zb: .res 2*MAXZ
za: .res 2*MAXZ
zc: .res 2*MAXZ
.bss
sn_: .res 2       ; rectangulos de cielo (ademas de los de los objetos)
.segment "BSSCOCHE"
st_: .res 2*MAXZ
sb_: .res 2*MAXZ
.bss
sa_: .res 2*MAXZ   ; (estas dos no caben con las demas: ahi delante estan los textos de las misiones)
sc_: .res 2*MAXZ
.segment "COCHE"
; --- preparacion: A = pagina ($20 y luego $40) ---
setup: sta pg
 cmp #$20
 bne :+
 jsr genlc
: lda pg
 sta dp+1
 stz dp
 ldx #$20
 ldy #0
 tya
: sta (dp),y
 iny
 bne :-
 inc dp+1
 dex
 bne :-
 ldy #0
 lda pg
 cmp #$40
 bne :+
 iny
: sty pi
 lda #<SKC        ; cielo completo, columna a columna
 sta vpp
 lda #>SKC
 clc
 adc skch,y
 sta vpp+1
 ldx #39
: jsr skgo
 dex
 bpl :-
 ldy pi
 lda #$80         ; estado de la pagina: carretera toda negra, sin nada pintado
 sta gpx,y
 sta cpx_
 lda #0
 sta zn,y
 sta sn_,y
 sta jfz,y
 sta cfl,y
 sta cpe,y
 sta zfl
 sta vfu
 dec
 sta cst,y
 ldx pj37,y
 ldy #37
: stz STX_,x
 stz SDS,x
 lda #$FF
 sta UCE,x
 stz BLC,x
 lda #40
 sta BRC,x
 dex
 dey
 bpl :-
 ldx #NOBJ-1
: txa
 sta ord,x
 stz obok,x
 stz obok+NOBJ,x
 dex
 bpl :-
 lda pg
 cmp #$40
 bne :+
 lda #<genax      ; al final: las rutinas de relleno aprovechan el sitio de las filas 0..12 del cielo
 sta vpp
 lda #>genax
 sta vpp+1
 jsr skgo
: jmp hudsep
pj37: .byte 37,75
pj0: .byte 0,38
skch: .byte 0,2
; todo lo que se calcula al subir al coche: tablas, rutinas generadas y cielo
genlc: jsr gencar
 jsr gentr
 jsr gentab
 jsr distini
 jsr hentero       ; horizonte del distrito en la copia del cielo
 sta $C005        ; copia del cielo: lda cielo+40*r,x / sta fila,x  (en auxiliar)
 lda #<AXS
 sta sp0
 lda #>AXS
 sta sp0+1
 lda #<SKC
 sta dp
 sta dp2
 lda #>SKC
 sta dp+1
 inc
 inc
 sta dp2+1
 ldx #0
 ldy #0
@c: lda #$BD
 jsr gen2
 lda sp0
 jsr gen2
 lda sp0+1
 jsr gen2
 lda #$9D
 jsr gen2
 lda hlo,x
 jsr gen2
 lda hhi,x
 ora #$20
 sta (dp),y
 eor #$60
 sta (dp2),y
 jsr geni
 clc
 lda sp0
 adc #40
 sta sp0
 bcc :+
 inc sp0+1
: inx
 cpx #HOR
 bne @c
 lda #$60
 jsr gen2
 sta $C004
 jsr genpin
 lda #$2A          ; tramado de las paredes: termina en $2A ($0148) o en $55 ($0192)
 ldy #72
: dey
 sta WB0,y
 eor #$7F
 sta WB1,y
 cpy #0
 bne :-
 lda #<(wret-1)
 sta WB0+72
 sta WB1+72
 lda #>(wret-1)
 sta WB0+73
 sta WB1+73
 rts
genpin: lda #>VPB  ; pintores: pla / sta fila,x / sta fila+1,x
 ldx #0            ; filas pares
 jsr @v
 lda #>VPB+3
 ldx #1            ; filas impares
@v: pha
 phx
 jsr gcampo
 plx
 pla
 stz dp
 stz dp2
 sta dp+1
 clc
 adc #6
 sta dp2+1
 ldy #0
@w: MRELOJ #12
 txa               ; (cada 16 filas)
 and #$1E
 bne :+
 phx
 phy
 jsr gcampo
 ply
 plx
: lda #$68
 jsr gen2
 jsr genf
 cpx #160
 bcs @e
 jsr genf
 cpx #160
 bcc @w
@e: lda #$60
gen2: sta (dp),y
 sta (dp2),y
geni: iny
 bne :+
 inc dp+1
 inc dp2+1
: rts
genf: lda #$9D
genfa: jsr gen2
 lda hlo,x
 jsr gen2
 lda hhi,x
 inx
 ora #$20
 sta (dp),y
 eor #$60
 sta (dp2),y
 bra geni
; --- principio del fotograma: mover, calcular y borrar lo viejo ---
restore: jsr objmov
 MRELOJ #8
 CAMPO
 jsr polpaso
 MRELOJ #11
 jsr ctpaso
 jsr helpaso
 CAMPO
 jsr robmira
 MRELOJ #21
 jsr viamov
 CAMPO
 MRELOJ #16
 ldy pi
 lda cst,y
 sta cvv
 jsr bordes
 jsr banda
 jsr mcampo
 jsr cochv
 CAMPO
 jsr borra
 jsr mcampo
 jsr plano
 CAMPO
 jmp cielo
; geometria: cen[] y los bordes de cada pareja. Al moverse la carretera, pone en negro lo que deja el arcen.
bordes: ldy pi
 lda px
 cmp gpx,y
 bne @si
 cmp cpx_
 bne @si
 lda curve
 cmp gcv,y
 bne @si
 cmp ccv
 bne @si
 rts
@si: lda #0
 sta mbj,y
 lda px
 sta gpx,y
 sta cpx_
 lda curve
 sta gcv,y
 sta ccv
 stz cl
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
: lda pj0,y       ; primera pareja de la zona del coche, si hay coche
 clc
 adc #19
 bit cvv
 bpl *+4
 lda #$FF
 sta t2s
 ldx pj37,y
 lda cva
 bne bor1
bor0: clc          ; recta: la pendiente no cambia
 lda cl
 adc sl
 sta cl
 lda ch
 adc sh
 sta ch
 ldy dosj,x       ; Y = 2j
 sta cen,y
 sta cen-1,y
 cmp UCE,x
 bne bcam
bsr0: dex
 tya
 beq borr
 and #6
 bne bor0
 MRELOJ #18       ; cada 4 parejas
 CAMPO
 bra bor0
borr: rts
bor1: clc
 lda cl
 adc sl
 sta cl
 lda ch
 adc sh
 sta ch
 ldy dosj,x
 sta cen,y
 sta cen-1,y
 cmp UCE,x
 bne bcam
bsig: clc
 lda sl
 adc cva
 sta sl
 lda sh
 adc cva+1
 sta sh
 dex
 tya
 beq borr
 and #6
 bne bor1
 MRELOJ #22
 CAMPO
 bra bor1
; (tambien para banda: con anf=$80 vuelve al acabar la pareja)
bcam: stz STX_,x
 lda SDS,x        ; borra la linea central vieja
 beq :+
 cpx t2s
 bcs @coc
 jsr punt
 ldy UCE,x
 lda colT,y
 tay
 lda #0
 sta (dp),y
 sta (dp2),y
 stz SDS,x
 ldy dosj,x
:
@uce: lda ch
 sta UCE,x
 sec
 sbc hw,y
 tay
 lda bitT,y
 sta LBI,x
 lda colT,y
 inc
 cmp BLC,x
 bcs @i1
 sta t0           ; negro nuevo a la izquierda: [t0..BLC-1]
 ldy BLC,x
 sta BLC,x
 jsr punt
 lda #0
: dey
 sta (dp),y
 sta (dp2),y
 cpy t0
 bne :-
 MRELOJ #7
 bra @i2
@coc: txa        ; en la zona del coche, componiendola con el
 sbc t2s
 ldy cvv
 beq *+4
 adc #18          ; C=1
 tay
 jsr rayoff
 ldy dosj,x
 bra @uce
@i1: sta BLC,x
@i2: ldy dosj,x
 lda ch
 clc
 adc hw,y
 tay
 lda bitT,y
 sta RBI,x
 lda colT,y
 cmp BRC,x
 beq @d0
 bcc @d1
 sta t0           ; negro nuevo a la derecha: [BRC..t0-1]
 ldy BRC,x
 sta BRC,x
 jsr punt
 lda #0
: sta (dp),y
 sta (dp2),y
 iny
 cpy t0
 bne :-
 MRELOJ #7
 bra @d0
@d1: sta BRC,x
@d0: MRELOJ #8
 bit anf
 bpl :+
 rts
: ldy dosj,x
 lda cva
 jeq bsr0
 jmp bsig
punt: PUNT
 rts
; vuelve a poner en negro los rectangulos anotados (el arcen que pisan se repinta entero)
borra: ldx pi
 ldy zn,x
 jeq @r
 stz zn,x
 sty vnn
 txa
 asl
 asl
 asl
 asl
 sta t3
@o: ldx t3
 lda zb,x
 jsr zvd
 sta pls
 sty pls+1
 lda zt,x
 jsr zvd
 sta vpp
 sty vpp+1
 lda zb,x
 sec
 sbc zt,x
 lsr
 lsr
 clc
 adc #5
 sta t0           ; unidades por columna
 MRELOJ #13
 lda za,x
 sta ca
 lda zc,x
 sta cb
 lda (pls)
 pha
 lda #$60
 sta (pls)
 ldx cb
@c: jsr @go
 MRELOJC t0
 dex
 bmi :+
 cpx ca
 bcs @c
: pla
 sta (pls)
 inc t3
 dec vnn
 bne @o
@r: rts
@go: jmp (vpp)
zvd: sec          ; A = fila 85..160 -> A/Y direccion en zv0 / zv1
 sbc #HOR
 sta t0
 asl
 adc t0
 ldy pi
 clc
 adc zvl,y
 pha
 lda zvh,y
 adc #0
 tay
 pla
 rts
zvl: .byte <zv0,<zv1
zvh: .byte >zv0,>zv1
; plano: que se ve de cada edificio y farola en este fotograma
plano: ldx #NOBJ-1
@l: MRELOJ #11
 stz nk,x
 ldy oz,x
 lda ytab,y
 sta nix,x
 tay
 lda ok,x
 jeq @nx
 cmp #3
 jeq @nx
 jcs @far
 cpy #8
 bcc @nx
 lsr
 bcc @ri
 lda cen,y        ; izquierda
 sec
 sbc bo,y
 bcc @nx
 tay
 lda colT,y
 bmi @nx
 sta nb,x
 ldy nix,x
 sec
 sbc bw,y
 bcs :+
 lda #0
: sta na,x
 cmp nb,x
 beq @nx
 lda #1
 bra @ed
@ri: lda cen,y
 clc
 adc bo,y
 bcs @nx
 tay
 lda colT,y
 cmp #40
 bcs @nx
 sta na,x
 ldy nix,x
 clc
 adc bw,y
 cmp #40
 bcc :+
 lda #39
: sta nb,x
 cmp na,x
 beq @nx
 lda #2
@ed: sta nk,x
 lda otyp,x
 tay
 lda msn,y        ; columnas de pared que admite este tipo
 sta t0
 lda mkh,y        ; alto en 1/32 de la altura a la que esta la camara
 ldy nix,x
 pha
 lda sdn,y
 cmp t0
 bcc :+
 lda t0
: sta nsn,x
 pla
@alt: jsr altura   ; fila superior: por debajo del retrovisor
 sta ntp,x
@nx: dex
 jpl @l
 rts
@far: cpy #9       ; postes: las ranuras impares a la izquierda, las pares a la derecha
 bcc @nx
 cpx #4            ; los de las ranuras de los edificios, mas afuera
 lda bo,y
 bcc :+
 lda hw,y
 clc
 adc #4
: sta t0
 txa
 lsr
 lda cen,y
 bcs @le
 adc t0
 bcs @nx
 bra @x
@le: sbc t0        ; C=1
 bcc @nx
@x: tay
 lda colT,y
 cmp #39
 bcs @nx
 sta na,x
 lda bitT,y
 tay
 lda DM,y
 sta ntx,x
 lda nix,x
 cmp #34
 bcc :+
 lda DW,y
 sta ntx,x
: lda #4
 sta nk,x
 ldy otyp,x
 lda #0
 cpy #PPILAR
 bcc :+
 lda nix,x
 cmp #22
 lda #0
 rol
: sta nsn,x
 lda pkh,y
 ldy nix,x
 bra @alt
.macro MULP
 lsr t1
 bcc *+5
 clc
 adc t0
 ror
.endmacro
; A = factor (1/32), Y = idx -> A = fila superior de un objeto de esa altura (22 como poco)
altura: sta t1
 tya
 asl
 sta t0
 lda #0
 MULP
 MULP
 MULP
 MULP
 MULP
 MULP
 sta t1
 tya
 clc
 adc #HOR
 sbc t1           ; C=0: una fila mas arriba
 cmp #HF0
 bcs :+
 lda #HF0
: rts
; cielo: devuelve el fondo solo donde el objeto viejo no queda tapado por su nueva posicion
; Un edificio tapa desde su fila superior; la columna d de su pared, desde 3, 5, 9 u 11 filas mas abajo.
pin: .byte 0,3,5,9,11
cielo: MRELOJ #33
 ldx #NOBJ-1
@o: stx obj
 txa
 ldy pi
 beq :+
 clc
 adc #NOBJ
: tay
 lda obok,y
 beq @nue
 lsr
 bcs @izq
 lsr
 jcs @der
 lda obtp,y        ; farola: mastil y brazo
 sta t0
 lda obca,y
 tax
 phy
 ldy t0
 lda #HOR
 jsr skcol
 inx
 pla               ; el brazo de la farola es una celda; los pilares, dos columnas enteras
 pha
 tay
 lda obsn,y
 lsr
 ldy t0
 lda #HOR
 bcs :+
 tya
 inc
: jsr skcol
 ply
 ldx obj
@nue: lda nk,x
 sta obok,y
 beq :+
 lda ntp,x
 sta obtp,y
 lda na,x
 sta obca,y
 lda nb,x
 sta obcb,y
 lda nsn,x
 sta obsn,y
: dex
 jpl @o
 jmp cieloz
@izq: jsr viejo
 stz bsd          ; bsd=0: la fachada nueva tapa todo lo que queda hacia dentro
 lda t0
 cmp sn
 bcc :+
 lda bot
 cmp ca
 bcs :++
: inc bsd
: lda obcb,y
 sta t1           ; borde de la fachada vieja
 clc
 adc obsn,y
 cmp #40
 bcc :+
 lda #39
: phy
 sta t2s          ; columna
@i1: MRELOJ #11
 lda t2s      ; donde empezaba el objeto viejo en esta columna
 sec
 sbc t1
 beq :+
 bcs :++
: lda #0
: tay
 lda pin,y
 clc
 adc t0
 sta tc           ; fila inicial vieja
 lda #HOR
 sta top          ; fila donde empieza el nuevo
 lda sw
 beq @i3
 lda t2s
 cmp ca
 bcc @i3
 sec
 sbc cb
 beq @i2
 bcc @i2
 cmp ss
 beq :+
 bcs @i3
: tay
 lda pin,y
 clc
 adc sn
 sta top
 bra @i3
@i2: lda bsd
 beq @iz          ; de aqui hacia dentro todo queda tapado
 lda sn
 sta top
@i3: ldy tc
 cpy top
 bcs :+
 ldx t2s
 lda top
 jsr skcol
: lda t2s
 dec t2s
 cmp bot
 bne @i1
@iz: jsr mcampq
 ply
 ldx obj
 jmp @nue
@der: jsr viejo
 stz bsd
 lda t0
 cmp sn
 bcc :+
 lda cb
 cmp ca2
 bcs :++
: inc bsd
: lda obca,y
 sta t1
 sec
 sbc obsn,y
 bcs :+
 lda #0
: phy
 sta t2s
@d1: MRELOJ #8
 lda t1
 sec
 sbc t2s
 beq :+
 bcs :++
: lda #0
: tay
 lda pin,y
 clc
 adc t0
 sta tc
 lda #HOR
 sta top
 lda sw
 beq @d3
 lda cb
 cmp t2s
 bcc @d3
 lda ca
 sec
 sbc t2s
 beq @d2
 bcc @d2
 cmp ss
 beq :+
 bcs @d3
: tay
 lda pin,y
 clc
 adc sn
 sta top
 bra @d3
@d2: lda bsd
 beq @iz
 lda sn
 sta top
@d3: ldy tc
 cpy top
 bcs :+
 ldx t2s
 lda top
 jsr skcol
: lda t2s
 inc t2s
 cmp ca2
 bne @d1
 jmp @iz
; datos comunes: t0 fila vieja, bot/ca2 fachada vieja; sw se ve el nuevo, sn/ca/cb/ss su fila, fachada y pared
viejo: lda obtp,y
 sta t0
 lda obca,y
 sta bot
 lda obcb,y
 sta ca2
 lda nk,x
 and #3           ; (un poste en la misma ranura no tapa nada)
 sta sw
 lda ntp,x
 sta sn
 lda na,x
 sta ca
 lda nb,x
 sta cb
 lda nsn,x
 sta ss
 rts
; copia la columna X del cielo, filas Y..A-1
skcol: cpy #HOR
 bcs @no
 sty sni          ; reloj (al acabar): medio por fila y lo que cuesta llegar aqui
 pha
 sec
 sbc sni
 lsr
 sta sni
 pla
 cmp #HOR
 bcs @fin
 phy
 tay
 lda s6l,y
 sta pls
 lda s6h,y
 ldy pi
 clc
 adc skch,y
 sta pls+1
 ply
 lda #$60
 sta $C005        ; la copia esta en la auxiliar
 sta (pls)
 sta $C004
 jsr @fin
 lda #$BD
 sta $C005
 sta (pls)
 sta $C004
@no: rts
@fin: lda s6l,y
 sta vpp
 lda s6h,y
 ldy pi
 clc
 adc skch,y
 sta vpp+1
 jsr skgo
 lda sni
 MRELOJD #11
 rts
; lo mismo en un rectangulo: columnas ca..X, filas t0..t1-1. La marca del final se pone una sola vez
skrec: ldy t1
 cpy #HOR
 bcs :+           ; (ahi ya acaba ella sola)
 lda s6l,y
 sta pls
 lda s6h,y
 ldy pi
 clc
 adc skch,y
 sta pls+1
 lda #$60
 jsr @pon
: ldy t0
 lda s6l,y
 sta vpp
 lda s6h,y
 ldy pi
 clc
 adc skch,y
 sta vpp+1
 lda t1           ; reloj: 9 ciclos por fila
 sec
 sbc t0
 lsr
 adc #4
 sta tcu
@c: jsr skgo
 MRELOJC tcu
 dex
 bmi :+
 cpx ca
 bcs @c
: lda #$BD
 ldy t1
 cpy #HOR
 bcs @r
@pon: sta $C005    ; la copia esta en la auxiliar
 sta (pls)
 sta $C004
@r: rts
cieloz: CAMPO
 ldx pi    ; rectangulos de cielo anotados con mark
 ldy sn_,x
 beq @r
 stz sn_,x
 sty vnn
 txa
 asl
 asl
 asl
 asl
 sta t3
@o: jsr mcampq
 MRELOJ #12
 ldx t3
 lda st_,x
 sta t0
 lda sb_,x
 sta t1
 lda sa_,x
 sta ca
 lda sc_,x
 tax
 jsr skrec
 inc t3
 dec vnn
 bne @o
@r: rts
; --- carretera ---
axgo: CAMPO
 txa          ; (tcu: donde le toca mirar el borrado)
 sec
 sbc #9
 sta tcu
 lda #<pista
 sta vpp
 lda #>pista
 sta vpp+1
 jmp skgo
road: jsr mcampo
 ldy pi
 ldx pj0,y
 lda jfz,y
 beq @s
 tay
 clc
 MRELOJA #0
: stz STX_,x
 inx
 dey
 bne :-
 ldy pi
 lda #0
 sta jfz,y
@s: lda pos
 asl
 asl
 sta po4
 lda pj0,y
 sta t1
 clc
 adc #13
 sta t2s          ; hasta aqui la linea central es fina
 adc #6
 sta t0           ; a partir de aqui esta el coche: de esas lineas centrales se encarga ccoche
 ldx pj37,y
 lda pte
 cmp #3
 bne @una
 lda t1           ; mas alla del viaducto, las texturas del distrito nuevo
 pha
 lda vix
 lsr
 and #$FE
 cmp #2
 bcs :+
 lda #2
: clc
 adc t1
 sta t1
 pha
 jsr axgo
 jsr txcam
 plx
 dex
 pla
 sta t1
 jsr axgo
 jsr txcam
 bra @coc
@una:
 jsr axgo
@coc: jsr mcampo
 jsr ccoche
 lda #15
 jmp mreloj
; Anota que en la pagina oculta se ha pintado algo encima del fondo: filas top..bot-1, columnas ca..cb
; (sin salirse de 0..39; filas 13..159). Se borrara solo la proxima vez. Destruye A, X, Y y t0..t2s.
mark: MRELOJ #9
 lda top
 cmp #HOR
 bcs @car
 sta t0           ; parte del cielo
 lda bot
 cmp #HOR+1
 bcc :+
 lda #HOR
: sta t1
 ldy pi
 ldx sn_,y
 cpx #MAXZ
 bcc :+
 dex              ; lista llena: el ultimo pasa a ser todo el cielo (las filas 0..12 no estan en auxiliar)
 lda #13
 sta t0
 lda #HOR
 sta t1
 stz ca
 lda #39
 sta cb
: txa
 inc
 sta sn_,y
 jsr zidx
 lda ca
 sta sa_,x
 lda cb
 sta sc_,x
 lda t0
 sta st_,x
 lda t1
 sta sb_,x
 lda bot
 cmp #HOR+1
 bcc @r
 lda #HOR
 bra @c2
@car: lda top
@c2: sta t0
 lda bot
 sta t1
 jsr zanot
 ldy t2s          ; el arcen de esas parejas se repinta
: stz STX_,x
 dex
 dey
 bne :-
@r: rts
zidx: tya         ; X = X + MAXZ*pagina
 beq :+
 txa
 ora #MAXZ
 tax
: rts
; anota el rectangulo t0..t1-1 / ca..cb en la lista de negro; deja X = pareja mas cercana, t2s = numero de parejas
zanot: ldy pi
 lda t1           ; toca el coche?
 cmp #CF0+1
 bcc :+
 lda cb
 cmp #15
 bcc :+
 lda ca
 cmp #25
 bcs :+
 lda #1
 sta cpe,y
: ldx zn,y
 cpx #MAXZ
 bcc :+
 lda #1           ; lista llena: el ultimo pasa a ser todo el suelo, y se repinta todo el arcen
 sta cpe,y
 lda #NJP
 sta jfz,y
 dex
 lda #HOR
 sta t0
 lda #160
 sta t1
 stz ca
 lda #39
 sta cb
: txa
 inc
 sta zn,y
 jsr zidx
 lda t0
 sta zt,x
 lda t1
 sta zb,x
 lda ca
 sta za,x
 lda cb
 sta zc,x
 lda t0           ; parejas afectadas: j = (fila-84)/2
 sec
 sbc #HOR-1
 lsr
 sta t2s
 lda t1
 sec
 sbc #HOR
 lsr
 pha
 sec
 sbc t2s
 inc
 sta t2s
 pla
 clc
 adc pj0,y
 tax
 phx
 bit zfl
 bpl @lin
 lda curve         ; en recta, los bordes tambien son rectas: basta con mirar las dos puntas
 ora pte
 bne @arc
 jsr @cabe
 bcs @arc
 txa
 sbc t2s           ; C=0: X-n-1
 inc
 inc
 tax
 jsr @cabe
 plx
 phx
 bcs @arc
@lin:
 ldy t2s
: lda SDS,x       ; la linea central puede haber quedado tapada
 beq *+7
 lda #$40
 sta SDS,x
 dex
 dey
 bne :-
 lda t2s          ; (unos 16 ciclos por pareja, y 33 con el arcen)
 clc
 MRELOJA #18
 plx
 rts
@cabe: lda ca         ; C=0: ca..cb no toca el arcen de la pareja X
 cmp BLC,x
 bcc :+
 lda BRC,x
 clc
 sbc cb
 bcc :+
 clc
 rts
: sec
 rts
@arc: ldy t2s        ; con anota, a la vez: manda repintar el arcen de las parejas donde lo pisa
@g: lda SDS,x
 beq :+
 lda #$40
 sta SDS,x
: lda BLC,x
 cmp ca
 beq :+
 bcs @z
: lda cb
 cmp BRC,x
 bcc :+
@z: stz STX_,x
: dex
 dey
 bne @g
 lda t2s
 asl
 MRELOJA #30
 plx
 rts
.include "coche.s"
.include "adornos.s"
.include "tablas.s"
; --- objetos ---
objects: ldx #1           ; ordenar de lejos a cerca (casi siempre ya lo estan); a igualdad, primero el de menor numero
@i: ldy ord,x        ; ya esta en su sitio?
 lda oz,y
 ldy ord-1,x
 cmp oz,y
 bcc @sig
 bne :+
 tya
 cmp ord,x
 bcc @sig
: lda ord,x
 sta t0
 tay
 lda oz,y
 sta t1
 phx
@k: ldy ord-1,x
 lda oz,y
 cmp t1
 bcc @mv
 bne @ok
 cpy t0
 bcc @ok
@mv: tya
 sta ord,x
 dex
 bne @k
@ok: lda t0
 sta ord,x
 plx
@sig: inx
 cpx #NOBJ
 bne @i
 MRELOJ #31
 ldx #0
@o: phx
 MRELOJ #5
 lda ord,x
 sta obj
 jsr drawobj
 plx
 inx
 cpx #NOBJ
 bne @o
 rts
drawobj: ldx obj
 lda nk,x         ; (los coches lo miran ellos)
 bne :+
 lda ok,x
 cmp #3
 bne @no
: jsr @dib
 jmp mcampq
@no: rts
@dib: ldx obj
 lda nix,x
 sta idx
 lda ok,x
 cmp #3
 jcc building
 jeq traffic
 jmp poste
; Anota lo que tapa un edificio o farola en la carretera: el arcen de sus parejas y, si se mete en el asfalto
; (curvas), el trozo negro. ca..cb con pared incluida. tapai: objeto a la izquierda; tapad: a la derecha.
tapai: jsr tapa
 lda MBL,x        ; la primera columna negra mas a la izquierda de esas parejas
 cmp cb
 beq :+
 bcs tapr
: sta ca
 bra tapz
tapad: jsr tapa
 lda ca
 cmp MBR,x
 bcs tapr
 lda MBR,x
 dec
 sta cb
tapz: lda #HOR
 sta t0
 lda bot
 sta t1
 jmp zanot
tapa: ldy pi
 lda idx
 lsr
 tax
 inc              ; parejas 0..idx/2
 cmp jfz,y
 bcc :+
 sta jfz,y
: cmp mbj,y
 beq tapy
 bcs tapm
tapy: txa
 clc
 adc pj0,y
 tax
tapr: rts
; extremos de los bordes desde el horizonte, segun van haciendo falta
tapm: phx
 pha
 sec
 sbc mbj,y
 sta t2s
 lda pj0,y
 sta tc
 clc
 adc mbj,y
 tax
 pla
 sta mbj,y
 CAMPO
tapl: lda BLC,x
 cpx tc            ; (la primera no tiene anterior)
 beq tapp
 cmp MBL-1,x
 bcc :+
 lda MBL-1,x
: sta MBL,x
 lda BRC,x
 cmp MBR-1,x
 bcs :+
 lda MBR-1,x
: sta MBR,x
taps: MRELOJC #4
 inx
 dec t2s
 bne tapl
 plx
 bra tapy
tapp: sta MBL,x
 lda BRC,x
 sta MBR,x
 bra taps
; --- edificio: por columnas. Cada pintor saca de la pila un byte por pareja de filas ---
building: lda nk,x
 bne :+
 rts
: lsr
 stz bsd
 rol bsd          ; 1 = izquierda: la pared lateral mira a la derecha
 lda na,x
 sta ca
 lda nb,x
 sta cb
 lda ntp,x
 sta top
 lda nsn,x
 sta sn
 lda otyp,x
 sta typ
 cmp #VALLA       ; las vallas acaban en el horizonte (y debajo, dos postes)
 lda #HOR
 bcs :+
 adc idx
: sta bot
 lda #4
 jsr toca
 ldx top          ; fila superior
 jsr laddr
 ldy cb
 lda dia          ; tejado blanco de noche y negro de dia
 eor #$7F
: sta (dp),y
 dey
 bmi :+
 cpy ca
 bcs :-
: ldy typ          ; patron = 3 por tipo + tamano
 ldx mpa,y
 lda idx
 cmp #18
 bcc :+
 inx
 cmp #40
 bcc :+
 inx
: lda bot          ; parejas de filas
 sec
 sbc top
 lsr
 sta t0
 lsr
 lsr
 lsr
 eor #$FF
 sec
 adc t0
 adc #3
 sta tcu
 MRELOJ #18
 lda t0
 ldy #0
 sec
: iny
 sbc wper,x
 beq :+
 bcs :-
 eor #$FF
 inc
: clc
 adc wrul,x       ; por donde se entra en el rellenador de la pila
 sta vec
 lda wruh,x
 adc #0
 sta vec+1
 sty lc
 txa
 clc
 adc #2*NPAT
 sta lb
 ldy pi           ; pintor segun pagina y paridad de la primera fila
 lda vph,y
 sta rc
 lda top
 inc
 and #1
 sta par
 beq :+
 lda #3
 clc
 adc rc
 sta rc
: lda bot
 jsr vpd
 sta pls
 sty pls+1
 lda (pls)
 sta rb
 lda #$60
 sta (pls)
 lda top
 inc
 jsr vpd
 sta vpp
 sty vpp+1
 lda cb
 sta t2s          ; columna en curso
 tsx
 stx psv
 MRELOJ #19
 lda #>(vret-1)
 pha
 lda #<(vret-1)
 pha
 tsx
 stx vbs
 lda #1
bdk: sta vnn
 ldx lb           ; valores de este tipo de columna: ventana en X, muro en A
 lda pvn,x
 sta t0
 lda pmu,x
 ldx t0
 ldy lc
 jmp (vec)
rulfin: tsx
 stx vss
 lda tcu           ; llenar la pila: segun el alto
 lsr
 lsr
 MRELOJA #5
 ldx t2s
 jmp (vpp)
vret: dec t2s
 dec vnn
 beq bdsig
 ldx vss
 txs
 MRELOJC tcu
 ldx t2s
 jmp (vpp)
bdsig: ldx vbs
 txs
 MRELOJC tcu
 lda lb
 sec
 sbc #NPAT
 sta lb
 bcc bdfin
 cmp #NPAT
 lda #1
 bcc bdk
 lda cb           ; centro
 clc
 sbc ca
 bne bdk
 bra bdsig
bdfin: ldx psv
 txs
 CAMPO
 lda rb
 sta (pls)
 stz ss           ; paredes: columna ss+1
 lda sn
 jeq bdtap
bdw: ldx ss
 inx
 stx ss
 lda pin,x
 clc
 adc top
 sta t0           ; fila inicial
 lda bot          ; fila final: el suelo sube 3 filas por columna (en numero par de filas desde la inicial)
 sec
 sbc p3-1,x
 sta thr
 eor t0
 lsr
 bcc :+
 inc thr
: lda thr
 cmp t0
 bcs :+
 lda t0           ; no llega
 sta thr
: jsr vpd
 sta pls
 sty pls+1
 lda t0
 jsr vpd
 sta vpp
 sty vpp+1
 lda thr
 sec
 sbc t0
 inc
 lsr
 sta t1           ; parejas
 dec
 asl
 adc t0
 and #2           ; tramado de la ultima pareja
 beq :+
 lda #<(WB1+71)
 bra :++
: lda #<(WB0+71)
: sec
 sbc t1
 tax
 lda bsd
 beq :+
 lda cb
 clc
 adc ss
 bra :++
: lda ca
 sec
 sbc ss
: sta t2s
 lda (pls)
 sta rb
 lda #$60
 sta (pls)
 txs
 ldx t2s
 jmp (vpp)
wret: ldx psv
 txs
 lda rb
 sta (pls)
 lda t1            ; parejas de filas de esta columna de la pared
 clc
 MRELOJA #16
 dec sn
 jne bdw
bdtap: jsr mcampq
 jsr madorno
 lda bsd
 beq bdtd
 lda cb
 clc
 adc ss
 sta cb
 jmp tapai
bdtd: lda ca
 sec
 sbc ss
 sta ca
 jmp tapad
p3: .byte 3,6,9,12
vph: .byte >VPB,>VPB+6
vpd: sec          ; A = fila -> A/Y direccion en el pintor rc (paridad par)
 sbc par
 lsr
 tax
 lda m7l,x
 bcc :+
 adc #3
: sta tc
 lda m7h,x
 adc rc
 tay
 lda tc
 rts
; llenan la pila de abajo arriba: muros (A) y ventanas (X), Y periodos
.macro RUL m,v
 .local l
l: .repeat m
 pha
 .endrepeat
 .repeat v
 phx
 .endrepeat
 dey
 bne l
 jmp rulfin
.endmacro
rul0: RUL 1,1
rul1: RUL 2,2
rul2: RUL 3,4
rul3: RUL 2,1
rul4: RUL 3,2
rul5: RUL 4,4
rul6: RUL 5,3
rul7: RUL 5,1
rul8: RUL 9,1
; anota t0..t1-1 / ca..cb y manda repintar el arcen de las parejas donde lo pisa
.bss
zfl: .res 1
.segment "COCHE"
anota: lda #$80
 sta zfl
 jsr zanot
 stz zfl
 rts
; ===== bucle de la carretera: se ejecuta en la memoria auxiliar con RAMRD activo (solo ve pagina cero, pila y
; tarjeta de lenguaje; escribe en la pantalla principal). X = pareja mas cercana, t1 = la mas lejana, t0 = zona del coche =====
PMODN .set 0
.macro PMOD        ; aqui detras hay una lectura de los bordes (xib o xdb) que atxcam cambia a la reserva (distritos.s)
.ident(.sprintf("pmod%d",PMODN)):
PMODN .set PMODN+1
.endmacro
.macro ARCEN tt,ti,td,mit,sal
 .local n,cta
 lda tt
 cmp STX_,x
 jeq sal
 sta STX_,x
 PDP
 lda xpg,x
 sta vec+1
 ldy LBI,x        ; borde izquierdo
 PMOD
 lda ti,y
 ldy BLC,x
 beq n
 dey
 sta (dp),y
 sta (dp2),y
 lda xel+1,y      ; arcen izquierdo
.if mit
 ora #mit
.endif
 sta vec
 ldy dp
 lda tt
 jsr axj
n: ldy RBI,x      ; borde y arcen derechos
 PMOD
 lda td,y
 ldy BRC,x
 cpy #40
 beq cta
 sta (dp),y
 sta (dp2),y
 lda xer,y
.if mit
 ora #mit
.endif
 sta vec
 tya
 sec
 adc dp
 tay
 lda tt
 jsr axj
cta: lda xcu,x      ; reloj de la musica: 10 ciclos por columna, segun el ancho de la carretera (anchl, en distritos.s)
 adc mclk
 sta mclk
 bcc *+5
 jsr mclic
.endmacro
.macro PDP         ; dp y dp2 = lineas de la pareja X
 lda xlo,x
 sta dp
 sta dp2
 lda xh1,x
 sta dp+1
 lda xh2,x
 sta dp2+1
.endmacro
.macro PAREJA ta,ia,da,tb,ib,db,mit
 .local b,ra,rs,no,ns,fin
 lda xz4,x        ; 4*(z+pos): bit 7 = textura, bit 6 = linea central
 clc
 adc po4
 sta t3
 bpl b
 ARCEN ta,ia,da,mit,rs
 bra ra
b: ARCEN tb,ib,db,mit,rs
ra: cpx t0        ; con el arcen recien pintado
 bcs fin
 bit t3
 bvc no
 lda SDS,x
 bmi fin
 jsr axr
 bra fin
no: lda SDS,x
 beq fin
 jsr axb
 bra fin
rs: MRELOJ #5
 cpx t0            ; el arcen no cambia (dp y dp2, sin poner)
 bcs fin
 bit t3
 bvc ns
 lda SDS,x
 bmi fin
 jsr axrp
 bra fin
ns: lda SDS,x
 beq fin
 jsr axbp
fin:
.endmacro
.segment "AUXCOCHE"
xcu: .res 2*NJP    ; lo que tarda cada pareja con el arcen, en unidades del reloj de la musica
ROT: .res 70       ; rotulo del distrito (viaducto.s)
pista:
pis1: PAREJA tx0,xib,xdb,tx2,xib+14,xdb+14,0
 dex
 PAREJA tx1,xib+7,xdb+7,tx3,xib+21,xdb+21,$80
 cpx tcu          ; cada 8 parejas, mirar el borrado vertical
 bne :+
 lda tcu
 sec
 sbc #8
 sta tcu
 CAMPO
: cpx t1
 beq pis2
 dex
 jmp pis1
; parejas lejanas con mas de ANCHO columnas de arcen: si las hay, son las primeras desde el horizonte
pis2: stz par
 txa
 lsr
 lda #0
 bcs :+
 lda #$80
: sta tc
 lda xpg,x
 sta vec+1
 ldy BLC,x
 cpy #ANCHO+2
 bcc :+
 lda xel-ANCHO,y
 ora tc
 sta vec
 sta par
 lda xlo,x
 clc
 adc #ANCHO
 tay
 lda STX_,x
 jsr axj
: ldy BRC,x
 cpy #39-ANCHO
 bcs :+
 lda xer+ANCHO,y
 ora tc
 sta vec
 tya
 clc
 adc xlo,x
 adc #ANCHO+1
 tay
 lda STX_,x
 jsr axj
 bra pis3
: lda par         ; hubo a la izquierda? (nunca son ANCHO columnas, asi que la entrada no es 0)
 beq :+
pis3: inx
 bra pis2
: rts
axj: jmp (vec)
axrp: PDP
axr: ldy UCE,x     ; pinta la linea central
 lda colT,y
 sta tc
 lda bitT,y
 tay
 cpx t2s
 bcc :+
 lda xdw,y
 bra :++
: lda xdm,y
: ldy tc
 sta (dp),y
 sta (dp2),y
 lda #$80
 sta SDS,x
 rts
axbp: PDP
axb: ldy UCE,x     ; la borra
 lda colT,y
 tay
 lda #0
 sta (dp),y
 sta (dp2),y
 stz SDS,x
 rts
; genera las rutinas de relleno: la de cada pareja va a la pagina xpg, mitad 0 (parejas impares) o $80 (pares);
; varias parejas comparten rutina. Se ejecuta con RAMRD activo
genax: sta $C005
 ldx #2*NJP-1
@r: txa            ; ya esta hecha? (misma pagina y paridad que una pareja anterior)
 tay
: dey
 dey
 bmi :+
 lda xpg,y
 cmp xpg,x
 beq @s
 bra :-
: lda xpg,x
 sta dp+1
 txa
 lsr
 lda #0
 bcs :+
 lda #$80
: sta dp
 lda xh1,x
 sta t0
 lda xh2,x
 sta t1
 ldy #0
 lda #ANCHO-1      ; sta fila1+k,y / sta fila2+k,y  (k = ANCHO-1 .. 0)
 sta t2
: lda #$99
 sta (dp),y
 iny
 lda t2
 sta (dp),y
 iny
 lda t0
 sta (dp),y
 iny
 lda #$99
 sta (dp),y
 iny
 lda t2
 sta (dp),y
 iny
 lda t1
 sta (dp),y
 iny
 dec t2
 bpl :-
 lda #$60
 sta (dp),y
@s: dex
 bpl @r
 sta $C004
 rts
.include "pista.inc"
.segment "COCHELC"
; Pasos al banco auxiliar: tienen que verse con RAMRD activo y con cualquier banco de $D000
skgo: sta $C003
 jsr :+
 sta $C002
 rts
: jmp (vpp)
vcam: inc vfa
 rts
mclicp: jsr mclic    ; el golpe (MRELOJC) y ver si la pantalla ha entrado o salido del borrado: pasa como mucho cada 5000 ciclos
 lda vfa
 lsr
 ror
 eor $C019
 bmi vcam
 rts
.assert skgo>=$E000&&*<=TLC,error,"el motor necesita sus pasos en la zona comun de la tarjeta de lenguaje"
.segment "COCHE"
