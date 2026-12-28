; Cargador por cassette. La ROM lo trae con LOAD (cinta Applesoft con autoarranque, 1333 bps) a $0801 y el
; recibe del mismo audio los bloques de build/bloques.bin en sectores de 256 octetos. La senal, el formato
; del sector y las pausas estan descritos en tools/cinta.py, que es quien genera los WAV.
; - Mide el periodo completo entre dos flancos iguales de $C060, no medio ciclo: el nivel de continua, el
;   retardo desigual del comparador y la polaridad del cable se anulan. El flanco bueno se averigua solo.
; - Reconoce la velocidad por el tono de espera: 2 kHz = rapido (12/6 kHz), 770 Hz = seguro (2/1 kHz). Se
;   puede empezar con un audio y completar con el otro.
; - NALM bloques son el almacen del juego (docs/MEMORIA.md): cada sector va directo a su ranura (src/ranuras.inc) y ahi se
;   queda. Los otros NRES esperan en la principal desde $8000: la lamina de la portada (NLAM bloques, que suenan detras de los KLAM
;   primeros del almacen) y, al final, el nucleo y la tarjeta de lenguaje, comprimidos. Por el camino se descomprimen el
;   logotipo, al acabar el primer bloque, y la lamina, en cuanto esta entera; lo demas, cuando esta todo. Asi los bloques a
;   medias se completan en otra pasada y en cualquier orden.
; Memoria: $0801-$0EFF programa, $1100 y $0200 tablas CRC, $0F00 y $1200 variables, $0FFA-$10FF sector, $2000-$3FFF bloque del logotipo.
.setcpu "65C02"
.include "nblk.inc"
.include "cinta.inc"       ; IDEN: residuo del CRC, distinto en cada version del juego (tools/cinta.py)
.include "idioma.inc"
NBLK=NALM+NRES
NBAR=NBLK
.include "barra.inc"
.include "ranuras.inc"
TAPE=$C060
COUT=$FDED
CRCH=$1100
CRCL=$0200
hecho=$0F00        ; por bloque: 1 = completo
quedan=$0F10       ; por bloque: sectores que faltan (0 = aun no ha llegado ninguno)
tengo=$1200        ; por bloque*16+sector: 1 = recibido. Pagina entera: a partir de $0F20 se montaba en el sector con 14 bloques
.assert NALM<=NRAN && NRES<=4 && NBLK<=16 && NLAM>=1 && NLAM<=NRES && KLAM>=1,error,"no caben tantos bloques"
RESID=$80          ; pagina de los bloques del nucleo y la tarjeta de lenguaje
sec0=$0FFA         ; sector: suma, CRC (2), bloque, ultimo*16+sector, total, 256 datos
hcrc=sec0+1
hblk=sec0+3
hsec=sec0+4
htot=sec0+5
dat=$1000
MARCA=$A7          ; octeto que sigue a los ceros de sincronia
TONOL=102          ; umbrales de caza en vueltas de 11 ciclos: 770 Hz / 2 kHz / mas corto
TONOR=32
; pagina cero
vec=$50            ; 8 octetos de unp.inc
CINTA=1
p=$06
sum=$60
crc=$61            ; bajo, alto
tb=$63             ; umbral entre 0 y 1
ti=$64             ; a partir de aqui no es un bit: tono de espera
cls=$65            ; 0 rapido, 1 seguro
cnt=$66            ; tiempo sin senal util
avis=$68           ; 1 = aviso ya puesto
modo=$69           ; >0 = se queda en la pantalla de texto
falta=$6A          ; bloques que faltan
is=$6B             ; bloque*16
lam=$6C            ; 1 = la lamina ya se ha descomprimido
.segment "CODE"
.org $0801
 .word fbas,1      ; 1 CALL 2060
 .byte $8C,"2060",0
fbas: .byte 0
.assert *=2060,error,"el CALL 2060 no apunta al codigo"
; ---- hasta comprobar la maquina, solo instrucciones de 6502 ----
; La ROM ejecuta el programa aunque lo haya leido mal ("ERR"): lo primero y mas corto es comprobarlo.
ini: cld
 ldy #0
 sty sum
 sty crc
 sty $D6           ; sin esto, BASIC tomaria cualquier orden como RUN (cinta con autoarranque)
 sty p
 lda #>ini
 sta p+1
 ldy #<ini
@s: lda (p),y
 clc
 adc sum
 sta sum
 adc crc
 sta crc
 iny
 bne :+
 inc p+1
: cpy #<finp
 lda p+1
 sbc #>finp
 bcc @s
 lda sum
 ora crc
 beq vid
 ldx #0
: lda @t,x
 ora #$80
 jsr COUT
 inx
 cpx #vid-@t
 bne :-
 jmp $E003         ; a BASIC, sin haber tocado nada mas
@t:
.if INGLES
 .byte 13,"LOADING ERROR. TYPE LOAD AGAIN."
.else
 .byte 13,"ERROR DE CARGA. ESCRIBE LOAD OTRA VEZ."
.endif
vid: sei
 sta $C000         ; sin 80STORE ni 80 columnas
 sta $C00C
 jsr $FE84         ; SETNORM, INIT (texto, pagina 1), SETVID, HOME
 jsr $FB2F
 jsr $FE93
 jsr $FC58
 jmp maq
; texto que sigue al JSR, acabado en 0
pr: pla
 sta p
 pla
 sta p+1
 ldy #0
@l: inc p
 bne :+
 inc p+1
: lda (p),y
 beq @r
 ora #$80
 jsr COUT
 jmp @l
@r: lda p+1
 pha
 lda p
 pha
 rts
maq: lda $FBB3     ; IIe Enhanced (65C02)
 cmp #$06
 bne @no
 lda $FBC0
 cmp #$E0
 bne @no
 lda $C083         ; 128 KB: dos celdas de la auxiliar que en la tarjeta de 1 KB son la misma
 lda $C083
 lda #0
 sta $D000
 sta $C009
 lda #$5A
 sta $D000
 lda #$A5
 sta $00
 eor $D000         ; $FF si son dos y guardan
 tax
 lda $00
 sta $C008
 eor #$A5
 ora $D000         ; y la principal sigue a 0
 ldy $C082
 inx
 bne @no
 tax
 bne @no
 jmp ok
@no: jsr pr
.if INGLES
 .byte "THIS GAME NEEDS AN APPLE IIE ENHANCED",13,"WITH 128 KB OF MEMORY.",0
.else
 .byte "HACE FALTA UN APPLE IIE ENHANCED",13,"CON 128 KB DE MEMORIA.",0
.endif
 jmp $E003
; ---- 65C02 ----
.include "unp.inc"
ok: ldx #$FF
 txs
 stz $03F2         ; CTRL-RESET vuelve a BASIC en limpio, igual que recien encendido
 lda #$E0
 sta $03F3
 lda #$45
 sta $03F4
 ldx #0            ; tablas CRC-16 (polinomio $1021)
@t: stz crc
 txa
 ldy #8
@b: asl crc
 rol
 bcc :+
 eor #$10
 pha
 lda crc
 eor #$21
 sta crc
 pla
: dey
 bne @b
 sta CRCH,x
 lda crc
 sta CRCL,x
 stz dat,x
 stz hecho,x       ; borra las paginas de variables
 stz tengo,x
 inx
 bne @t
 ldx #NBLK-1       ; ranuras a cero: el final de un bloque corto no llega por la cinta
@r: lda #15
 sta hsec
: phx
 jsr guarda
 plx
 dec hsec
 bpl :-
 dex
 bpl @r
 stz modo
 stz lam
 stz cls
 jsr cero
 lda #NBLK
 sta falta
 jsr pr
.if INGLES
 .byte "VICE CITY - RICARDOSTUDIO.COM",13,13,"LOADING. DO NOT STOP THE AUDIO.",13,"ESC: QUIT",13,13,0
.else
 .byte "VICE CITY - RICARDOSTUDIO.COM",13,13,"CARGANDO. NO PARES EL AUDIO.",13,"ESC: SALIR",13,13,0
.endif
; ---- busca el tono de espera; X = periodos de tono que faltan para darlo por bueno ----
caza: ldx #4
@p: jsr per
 tya
 beq @sil
 lda #0
 cpy #TONOL
 rol               ; 1 = tono de 770 Hz
 cmp cls
 bne @cam
 lsr
 bcs @to
 cpy #TONOR
 bcc @co
@to: txa
 beq @k
 dex
@k: lda $C000
 cmp #$9B
 bne @p
 sta $C010         ; ESC: a BASIC en limpio
 jmp ($FFFC)
@cam: sta crc      ; cambia la clase de tono...
 txa
 ora crc
 beq sinc          ; ...o acaba el de 770 Hz y empiezan los datos
 lda crc
 sta cls
 bra @n
@co: txa           ; periodo corto: tras el tono, datos; si no, ruido
 beq sinc
 lda #1
 bra @ti
@sil: lda #64
@ti: clc           ; tiempo sin senal: 2,9 s de silencio (o varios de ruido) = fin del audio
 adc cnt
 sta cnt
 bcc @n
 inc cnt+1
 bne @n
 jmp fin
@n: ldx #4
 bra @k
; ---- Y = primer periodo tras el tono: si es largo, el flanco bueno es el otro ----
sinc: ldx cls
 lda tabb,x
 sta tb
 lda tabi,x
 sta ti
 cpy tb
 bcc @m0
 ldx #3
: ldy sent,x
 lda per,y
 eor #$20          ; BMI <-> BPL
 sta per,y
 dex
 bpl :-
@m0: lda #>sec0
 sta rst+2
 stz sum
 stz htot
 lda #0
 ldx #64
@m: jsr per        ; ceros y MARCA
 cpy ti
 bcs czj
 nop
 nop
 cpy tb
 rol
 cmp #MARCA
 beq rx
 dex
 bne @m
 bra czj
; ---- periodo suelto: Y = vueltas de 11 ciclos, 0 = nada en 2,8 ms ----
per: ldy #2
pl: iny
 beq pf
 bit TAPE
s1: bmi pl
ph: iny
 beq pf
 bit TAPE
s2: bpl ph
pf: rts
; ---- cada vuelta es un bit; la primera lectura cae 25 ciclos despues del flanco (46 tras un octeto) ----
rx: ldx #<sec0
 lda #1            ; este 1 sale por el acarreo con el octavo bit
 ldy #1
rlo: iny
 beq mal
 bit TAPE
s3: bmi rlo
rhi: iny
 beq mal
 bit TAPE
s4: bpl rhi
 cpy ti
 bcs mal
 cpy tb
 ldy #0
 rol
 bcc rlo
rst: sta sec0&$FF00,x
 adc sum           ; C=1
 sta sum
 lda #1
 iny
 iny
 inx
 bne rlo
 inc rst+2         ; fin de la cabecera o del sector
 lda rst+2
 cmp #>dat+1
 beq proc
 jsr per           ; un bit de relleno da tiempo a cambiar de pagina
 nop
 lda #1
 ldy #0
rfn: bra rlo
.assert >per=>rfn,error,"per y rx deben caber en una pagina"
sent: .byte s1-per,s2-per,s3-per,s4-per
tabb: .byte 11,68
tabi: .byte 35,105
mal: lda htot
 cmp #NBLK
 bne czj           ; no era un sector (la entrada a 1333 bps, por ejemplo)
 lda #'?'+$80
 jmp pon
czj: jmp caza
; ---- sector completo: suma de 8 bits y CRC de 16 ----
proc: lda sum
 bne mal
 lda hcrc
 sta crc+1
 lda hcrc+1
 sta crc
 ldx #<hblk
 lda #>sec0
 sta @c+2
@c: lda sec0&$FF00,x
 eor crc+1
 tay
 lda crc
 eor CRCH,y
 sta crc+1
 lda CRCL,y
 sta crc
 inx
 bne @c
 inc @c+2
 lda @c+2
 cmp #>dat+1
 bne @c
 lda crc           ; dos versiones del juego no se mezclan: el resto del CRC es el identificador
 eor #<IDEN
 bne mal
 lda crc+1
 eor #>IDEN
 bne mal
 ldy hblk          ; bloque NBLK = aviso de fin de cinta
 cpy htot
 bne :+
 jmp fin
: jsr cero
 lda hecho,y
 bne ya
 lda quedan,y
 bne :+
 lda hsec          ; primer sector de este bloque
 lsr
 lsr
 lsr
 lsr
 inc
 sta quedan,y
: tya
 asl
 asl
 asl
 asl
 sta is
 lda hsec
 and #15
 ora is
 tax
 lda tengo,x
 bne ya
 inc tengo,x
 tya
 tax
 jsr guarda
 ldx hblk
 dec quedan,x
 beq bloq
ya: lda #'.'+$80
pon: ldx modo       ; con el dibujo a la vista no se escribe nada debajo: si el audio se reinicia varias veces seguidas, el texto llegaria
 bne :+            ; al final de la pantalla, y subirla entera cuesta mas que la pausa entre dos sectores
 ldx hecho
 bne :++
: jsr COUT
: jmp caza
; ---- bloque completo ----
bloq: inc hecho,x
 txa
 ora lam           ; (el logotipo que llega tarde, en otra pasada, no tapa la lamina)
 bne @u
 jsr ranura        ; el primero empieza por el logotipo: se trae a $2000 y se descomprime en $4000
.assert .mid(0,1,{RANURAS})=$E0,error,"el primer bloque tiene que ir a la tarjeta de lenguaje auxiliar"
 sta @o+2
 lda #$20
 sta @w+2
 sta us+1
 stz us
 ldx #16
 ldy #0
 sta $C009         ; sin pila ni pagina cero mientras tanto
@o: lda $D000,y
@w: sta $2000,y
 iny
 bne @o
 inc @o+2
 inc @w+2
 dex
 bne @o
 sta $C008
 lda $C082
 jsr unp
@u: lda lam
 bne @y
 lda hecho+KLAM    ; estan todos los bloques de la lamina?
.repeat NLAM-1,I
 and hecho+KLAM+I+1
.endrepeat
 beq @y
 inc lam
 lda #RESID        ; empieza en el primero de los que esperan
 sta us+1
 stz us
 jsr unp
@y: dec falta
 beq @b
 lda modo          ; la pantalla del logo llega en el bloque 0
 bne ya
 lda hecho
 beq ya
@b: lda #NBLK
 sta is
@d: ldy is
 lda hecho-1,y
 beq @e          ; con nombre: BARRA lleva etiquetas anonimas
 tya
 BARRA
@e: dec is
 bne @d
 lda falta
 beq @x
 jmp ya
@x: sta $C010
 lda $C083         ; todo aqui: el nucleo y la tarjeta de lenguaje a su sitio
 lda $C083
 lda #>ZNUC
 sta us+1
 lda #<ZNUC
 sta us
 jsr unp
 lda #0            ; por cinta (origen, en turnos.s)
 jmp $6000
; ---- fin del audio y faltan bloques ----
fin: lda avis
 beq @a
 jmp caza
@a: inc avis
 inc modo
 lda $C051
 lda $C054
 jsr $FC58
 jsr pr
.if INGLES
 .byte "MISSING PARTS:",0
.else
 .byte "FALTAN PARTES:",0
.endif
 ldx #0
@l: inx
 lda hecho-1,x
 bne @s
 lda #' '+$80
 jsr COUT
 cpx #10            ; se numeran desde el 1
 bcc :+
 lda #'1'+$80
 jsr COUT
: txa
 cmp #10
 bcc :+
 sbc #10
: ora #'0'+$80
 jsr COUT
@s: cpx #NBLK
 bcc @l
 jsr pr
.if INGLES
 .byte 13,13,"PLAY THE AUDIO AGAIN FROM THE START.",13,"NO NEED TO TYPE LOAD.",13,13
 .byte "IF IT KEEPS FAILING, TURN UP THE VOLUME",13,"OR USE THE SAFE AUDIO.",13,13,0
.else
 .byte 13,13,"REPRODUCE OTRA VEZ EL AUDIO DESDE EL",13,"PRINCIPIO, SIN ESCRIBIR LOAD.",13,13
 .byte "SI NO MEJORA, SUBE EL VOLUMEN O USA",13,"EL AUDIO SEGURO.",13,13,0
.endif
 jmp caza
cero: stz cnt
 stz cnt+1
 stz avis
 rts
; pagina de la ranura del bloque X (C=0; crc+1 negativo = en la principal), con su banco de la tarjeta de lenguaje listo para leer y escribir
ranura: ldy #$83
 lda rans,x
 lsr
 bcc :+
 ldy #$8B
: lsr
 ror crc+1         ; bit 7: en la principal
 asl
 asl
 sta crc
 lda $C000,y
 lda $C000,y
 lda crc
 rts
; sector hsec del bloque X: de dat a su sitio
guarda: jsr ranura
 lda hsec
 and #15
 adc crc
 sta @d+2
 ldx #$0E          ; $C00E/F: el juego de caracteres, que aqui da igual: escribir en la principal
 bit crc+1
 bmi @p
 ldx #4            ; $C004/5: escribir en la auxiliar
 cmp #$C0
 bcc @p
 ldx #8            ; $C008/9: tarjeta de lenguaje auxiliar
@p: ldy #0
 sta $C001,x
@s: lda dat,y
@d: sta $6000,y
 iny
 bne @s
 sta $C000,x
 lda $C082         ; ROM visible
 rts
rans:
.repeat KLAM,I
 .byte .mid(I*2,1,{RANURAS})
.endrepeat
.repeat NLAM,I
 .byte RESID+I*16+2
.endrepeat
.repeat NALM-KLAM,I
 .byte .mid((I+KLAM)*2,1,{RANURAS})
.endrepeat
.repeat NRES-NLAM,I
 .byte RESID+(I+NLAM)*16+2
.endrepeat
suma: .res 3       ; tools/cinta.py los elige para que la comprobacion de 0
finp:
.assert *<=hecho,error,"el cargador de cassette no cabe por debajo de $0F00"
.out .sprintf("cassette: %d bytes",*-$0801)
