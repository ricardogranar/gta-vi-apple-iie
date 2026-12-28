; ===== CODIGO Y DATOS POR TURNOS, Y ALMACEN DE TROZOS COMPRIMIDOS (mapa y reglas en docs/MEMORIA.md) =====
; A pie y al volante no se usan nunca a la vez, asi que comparten sitio:
;   principal: PIE / COCHE, desde el final del nucleo (CODE) hasta $B7FF
;   auxiliar:  AUXPIE / AUXCOCHE, $3900-$5FFF
; El nucleo no puede nombrar nada de un turno (lo comprueba tools/turnos.py al construir), salvo desde aqui: el segmento
; PUERTAS trae primero el turno y luego salta a el.
.include "ranuras.inc"
.include "trozos.inc"      ; T_xxx, numero de cada trozo (tools/pack.py)
.zeropage
; 13 bytes seguidos que comparten el dibujo de la carretera (motor.s) y el descompresor (unp.inc, 11)
vec: .res 2
vpp: .res 2       ; punto de entrada de un pintor
pls: .res 2       ; donde va el RTS provisional
vbs: .res 1
vss: .res 1
psv: .res 1
vnn: .res 1
par: .res 1
tc: .res 1
t2s: .res 1
.assert vec>=$48,error,"el cargador de disco usa la pagina cero hasta $47"
ubl=vec+8          ; bloque del almacen que se esta leyendo; negativo = el origen es memoria auxiliar corriente
upg=vec+9          ; pagina de su ranura
ulc=vec+10         ; bit 7: la ranura esta en la tarjeta de lenguaje principal; bit 6: en el banco 1 de la suya
UBUF=$0B00         ; auxiliar: una pagina, para leer las ranuras de la tarjeta de lenguaje auxiliar
.bss
turno: .res 1      ; el que hay en memoria: 0 ninguno, TPIE, TCOCHE
jugado: .res 1     ; 0 = la portada es la lamina. Se pierde al empezar a jugar (portada.s)
puesto: .res 1     ; 1 = title ya ha llevado a su sitio lo que viene en el de los espejos
romb: .res 1       ; lo que hay en $04FB, que la ROM cambia con Ctrl-Reset
origen: .res 1     ; tarjeta de la que se ha cargado ($Cn), o de la que se podria: con ella se vuelve a leer la lamina. 0 = por cinta
.segment "LCALTA"
.include "unp.inc"
.assert unp>=$E000 && urel>=$E000,error,"el descompresor tiene que verse con cualquier banco de $D000"
.code
TPIE=1
TCOCHE=2
tzl: .res NTRO,0   ; donde empieza cada trozo: byte bajo, y (bloque*16 + pagina dentro de el). Los rellena tools/pack.py
tzh: .res NTRO,0
nucn: .res 1,0     ; bloques de disco del nucleo ($6000...), que se graban sin comprimir junto a los 3 de la tarjeta
nalm: .res 1,0     ; bloques del almacen
nucp: .res 1,0     ; primera pagina de los turnos
; Trae el trozo X del almacen a su sitio. Destruye A, X, Y y vec..vec+10; no necesita ningun bufer en la principal.
; Vale en cualquier momento entre dos fotogramas (a unos 36 ciclos por octeto).
trozo: stz ubk
 lda tzl,x
 sta us
 lda tzh,x
 pha
 lsr
 lsr
 lsr
 lsr
 sta ubl
 jsr ranu
 pla
 and #15
 ora upg
 sta upg
 jsr upon
 jsr unp
 bit $C083          ; la ultima ranura deja puesto el banco 1
 bit $C083
 rts
; Lo mismo con un trozo que ya esta en la memoria auxiliar, en A (bajo) y X (alto): "apreta" lo deja con su cabecera
trozoaux: sta us
 stx us+1
 lda #$FF
 sta ubl
 jmp unp
ranu: ldx ubl      ; ranura del bloque ubl -> upg y ulc
 lda ranp,x
 lsr
 ror ulc
 lsr
 ror ulc
 asl
 asl
 sta upg
 rts
; siguiente pagina del origen (la llama upag, en la tarjeta de lenguaje). Conserva A, X, Y
sigpag: inc us+1
 bit ubl
 bmi upr
 pha
 phx
 inc upg
 lda upg
 and #15
 bne :+
 inc ubl
 jsr ranu
: jsr upon
 plx
 pla
upr: rts
upon: lda upg      ; us+1 = pagina upg; si es de la tarjeta de lenguaje auxiliar, su copia en UBUF. Conserva Y
 cmp #$C0
 bcs @lc
@d: sta us+1
 rts
@pr: bit $C08B      ; en la principal se lee donde esta: ningun trozo va a $D000-$DFFF (tools/pack.py)
 bit $C08B
 bra @d
@lc: bit ulc
 bmi @pr
 phy
 sta $C005
 bvc :+
 bit $C08B
 bit $C08B
: sta $C009        ; la pagina cero y la pila tambien son otras mientras tanto
 sta PPLC+1
 stz PPLC
 ldy #0
: lda (PPLC),y
 sta UBUF,y
 iny
 bne :-
 sta $C008
 bit $C083
 bit $C083
 ldx ubk
 sta $C004,x       ; se sigue escribiendo donde se estaba
 lda #>UBUF
 sta us+1
 ply
 rts
.define RANP RANURAS
ranp: .byte RANP,PMINI
; el cargador de disco la llama con el nucleo y el almacen a medias
muestra: bit $C083
 bit $C083
 ldx #T_LOGO
 jsr trozo
 lda $C050
 lda $C052
 lda $C055
 lda $C057
 jsr credito
 bit $C082          ; ROM visible (la necesita el firmware de la tarjeta de disco)
 rts
.segment "LC"
; los creditos y el aviso legal, el tiempo de leerlos: 5 s o hasta que se pulse una tecla. Del Disk II no hace falta esperar ($0800 a 0): tarda 14 en
; cargar lo demas, y por cinta, 27; una tarjeta de bloques los quitaba al segundo
credito: lda $0800
 beq @r
 lda #7
@w: bit $C000
 bmi @r
 dex
 bne @w
 dey
 bne @w
 dec
 bne @w
@r: sta $C010
 rts
.code
.segment "PUERTAS"
; A = escena
footenter: pha
 jsr ponpie
 pla
 jmp pieentra
ponpie: lda turno
 cmp #TPIE
 beq :++
 cmp #TCOCHE
 bne :+
 jsr devuelc       ; (cochej.s) la parte de la tarjeta de lenguaje que ha usado el coche
 stz turno         ; la copia se pierde ahora: si llega un Ctrl-Reset a medias, que no se devuelva dos veces (tibio, foot.s)
:
traepie: ldx #T_PIE
 jsr trozo
 ldx #T_AUXPIE
 jsr trozo
 lda #TPIE
 sta turno
 jmp ftables       ; el coche trabaja encima de las tablas y de los espejos de a pie
: rts
driveinit: lda turno
 cmp #TCOCHE
 beq :+
 ldx #T_COCHE
 jsr trozo
 ldx #T_COCHELC
 jsr trozo
 ldx #T_AUXCOCHE
 jsr trozo
 stz txo           ; recien traido, lee la primera copia de los bordes (distritos.s)
 jsr guardlc
 lda #TCOCHE
 sta turno
: jmp cocheentra
