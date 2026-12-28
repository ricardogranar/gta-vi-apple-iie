; ===== Dibujo a pie: hasta 8 entidades con su propio rectangulo sucio en cada pagina =====
; Orden de atras adelante: 0 y 1 enemigos, 2 segundo jugador, 3 primer jugador, 4 y 5 brazo o bala de los
; jugadores 1 y 2, 6 y 7 balas de los enemigos. Las cajas van pintadas en el fondo (lucha.s) y se reponen con el cuando cambian.
; frestore decide que ha cambiado en la pagina oculta y repone el fondo; fdraw dibuja y marca el paso a 25 fps.
; Una entidad que no ha cambiado solo se vuelve a dibujar si algo de detras o el fondo repuesto la ha pisado.
; Los personajes se dibujan con pantalla=(pantalla|mascara)^borde usando tablas desplazadas (formato: tools/sprites.py).
NENT=8
TIRA=2*NENT+1     ; la ranura de mas es el rectangulo de la caja que cambia
MAXFIL=160
.segment "ZPPIE": zeropage
rr: .res 1        ; fila que se esta dibujando (de abajo arriba)
pb: .res 1        ; 0 / NENT: primera ranura de la pagina oculta
plim: .res 1
cur: .res 1       ; ranura en curso
col=rr            ; graba.s toma 4 bytes seguidos desde aqui (en la portada no se dibujan personajes)
ncl: .res 1       ; entidades visibles que no han cambiado
fcnt: .res 1      ; contador de fotogramas propio (parpadeo del detenido)
.zeropage
vfa: .res 1       ; cambios de estado del borrado vertical desde el ultimo cambio de pagina
.segment "ZPPIE": zeropage
rt0: .res 1
rt1: .res 1
rt2: .res 1
ys: .res 1        ; solo para el dibujo recortado por los lados
nys: .res 1
ht: .res 2        ; filas vacias de cada columna del dibujo (tabla ahue)
.bss
; estado de cada ranura (NENT por pagina); hlo y hhi ocupan 192 bytes de su pagina y esto aprovecha el resto
nimg=rbuf1        ; imagen que toca (fotograma*2+sentido); $FF = no se ve
nxl=rbuf1+TIRA
nxh=rbuf1+2*TIRA
oimg=rbuf2        ; lo que hay dibujado en esa pagina
oyy=rbuf2+TIRA    ; fila inferior
otop=rbuf2+2*TIRA ; fila superior visible
.segment "BSSPIE"
nyy: .res TIRA
oca: .res TIRA    ; columnas
ocb: .res TIRA
oxl: .res 2*NENT
oxh: .res 2*NENT
osh: .res 2*NENT  ; desplazamiento 0..6
oq: .res 2*NENT   ; columna de la primera celda + 4
osl: .res 2*NENT  ; 1: recortada por la izquierda, 2: por la derecha
fl: .res 2*NENT   ; 0 igual, 1 redibujar, 2 ha cambiado, $80 no hay nada
.segment "TABLAS"
tabm: .res 18*256
.segment "TABLC"
tabl: .res 6*256
; Codigo de reposicion del fondo, en la AUXILIAR: por cada pagina, 160 veces "lda fondo,y / sta pagina,y" y un RTS (lo escribe hazfon).
; El de la pagina 1 comparte sitio con la memoria de trabajo del compositor (escenas.s): se rehace en cada pantalla (fscene).
afon=$0200        ; $0200-$05C0: pagina $2000
afon2=$0C00       ; $0C00-$0FC0: pagina $4000. La rehace ftables al volver a ir a pie: al volante esta libre
arl=$0600         ; $0600-$06A0 y $0700-$07A0: donde empieza en afon el codigo de cada fila (161)
arh=$0700
HFI=$0100         ; principal, fondo de la pila (se ve con RAMRD activo): por columna de pantalla, primera fila que hay que reponer
.assert <afon=0 && <afon2=0 && afon2>afon,error,"las dos copias solo se diferencian en la pagina, y sumarla no puede dar acarreo"
.assert IMB+IMLEN<=$BE00,error,"los dibujos del combate pisan las variables de a pie (BSSPIE, game.cfg)"
.assert 3*TIRA<=64,error,"rbuf1 y rbuf2 no dan para tantas ranuras"
.segment "PIE"
; paginas de las tablas: parte baja (mascara, borde) y parte que pasa al byte siguiente (mascara, borde)
.define TBAJA $00,tabm,tabm+$400,tabm+$800,tabm+$C00,tabm+$1000,tabl+$200
.define TALTA $00,tabm+$200,tabm+$600,tabm+$A00,tabm+$E00,tabl,tabl+$400
pgb: .hibytes TBAJA
pga: .hibytes TALTA
; --- preparativos: los llama ponpie cada vez que trae este turno, porque el motor de la carretera pisa las tablas ---
; Cada una se saca directamente de la de partida, que solo tiene 7 bits: 55 ms
.macro PTAB k,t    ; tabla k = 2*(desfase-1) + 1 si es la parte que pasa al byte siguiente, en el orden de TBAJA y TALTA
.if (k)<9
 sta tabm+(k)*$200+(t)*$100,y
.else
 sta tabl+((k)-9)*$200+(t)*$100,y
.endif
.endmacro
mastab: ldy #0
.repeat 2,T        ; mascaras y bordes
: lda tM0+T*$100,y
.repeat 6,I
 lsr
 PTAB 11-2*I,T
.endrepeat
 lda tM0+T*$100,y
.repeat 6,I
 asl
 and #$7F
 PTAB 2*I,T
.endrepeat
 iny
 bne :-
.endrepeat
 rts
.segment "PIE"
ftables: jsr mastab
 ldy #2*GUARD+6   ; las cabezas del policia, en su sitio: los espejos salen de estas, y las del combate llegan ahora con la suya
: phy
 lda #0
 jsr cabpon
 ply
 dey
 dey
 cpy #2*GUARD
 bcs :-
 ldx #T_COMBATE   ; los dibujos del combate
 jsr trozo
 jsr espejos
 lda #>afon2
 ldx #$40
; codigo de reposicion en la pagina A de la auxiliar para la pagina de pantalla X. Unos 16 ms. arl y arh son los de la ultima llamada, que
; siempre es la de afon (fscene)
hazfon: sta dp+1
 stx t2
 stz dp
 stz sp0          ; fondo lineal de 40 bytes por fila
 lda #$20
 sta sp0+1
 sta $C005
 ldx #0
@r: lda dp
 sta arl,x
 lda dp+1
 sta arh,x
 cpx #MAXFIL
 beq @t
 lda #$B9         ; lda fondo,y
 sta (dp)
 ldy #1
 lda sp0
 sta (dp),y
 iny
 lda sp0+1
 sta (dp),y
 iny
 lda #$99         ; sta pagina,y
 sta (dp),y
 iny
 lda hlo,x
 sta (dp),y
 iny
 lda hhi,x
 ora t2
 sta (dp),y
 clc
 lda sp0
 adc #40
 sta sp0
 bcc :+
 inc sp0+1
 clc
: lda dp
 adc #6
 sta dp
 bcc :+
 inc dp+1
: inx
 bra @r
@t: lda #$60
 sta (dp)
 sta $C004
 rts
; las imagenes de espejo (impares) a partir de las otras: cada fila al reves, y cada pareja por la suya, que es la de al lado en el
; diccionario. Se crean cada vez que se vuelve a ir a pie: su sitio en la tarjeta es codigo del coche (COCHELC) mientras se conduce. Unos 0,13 s
ef=t0
ew=t1
en=t2
ep=t3
edc=dp
espejos: ldx #NIM-2
e_e: lda imdl,x       ; de X: desfases, clases y celdas, seguidos
 sta ed1+1
 lda imdh,x
 sta ed1+2
 lda imh1,x
 sta ef             ; fila (de la ultima, donde empiezan los datos, a la primera)
 sec
 adc ed1+1
 sta ec1+1
 lda ed1+2
 adc #0
 sta ec1+2
 lda ec1+1
 sec
 adc ef
 sta ex1+1
 lda ec1+2
 adc #0
 sta ex1+2
 lda imcel,x
 sta ew             ; ancho en celdas
 lda imdl+1,x       ; a X+1
 sta ed2+1
 lda imdh+1,x
 sta ed2+2
 lda ed2+1
 sec
 adc ef
 sta ec2+1
 lda ed2+2
 adc #0
 sta ec2+2
 lda ec2+1
 sec
 adc ef
 sta ex2+1
 lda ec2+2
 adc #0
 sta ex2+2
 phx
 stz ep             ; celdas hechas
 lda #2*KY
e_f: sta edc          ; 2*(KY + celdas hechas)
 ldy ef
ec1: ldx $FFFF,y     ; clase de la fila
 lda clsn+1,x       ; la de su espejo
ec2: sta $FFFF,y
 lda clsn,x
 sta en             ; celdas de la fila
 clc                ; desfase' = ancho - (desfase + KY + hechas) - celdas - (KY + hechas)
ed1: adc $FFFF,y
 clc
 adc edc
 eor #$FF
 sec
 adc ew
ed2: sta $FFFF,y
 lda ep
 tay
 clc
 adc en
 sta ep
 tax
e_c: dex
ex1: lda $FFFF,x
 eor #1
ex2: sta $FFFF,y
 iny
 cpy ep
 bne e_c
 tya
 asl
 clc
 adc #2*KY
 dec ef
 bpl e_f
 plx
 dex
 dex
 jpl e_e
 rts
; fondo recien descomprimido (lineal en auxiliar) -> las dos paginas, y todas las ranuras vacias
fscene: stz fcnt
 lda #>afon       ; el compositor ha usado su sitio
 ldx #$20
 jsr hazfon
 jsr @p             ; primero la pagina oculta; se ensena ya terminada y luego se copia en la otra: sin parpadeo
 jsr hudpie
 ldx pi
 lda $C054,x
 txa
 eor #1
 sta pi
 jsr @p
 jsr hudpie
 lda #$FF
 ldx #2*NENT-1
: sta oimg,x
 dex
 bpl :-
 stz vfa
 rts
@p: stz top
 lda #MAXFIL-1
 sta bot
 stz ca
 lda #39
 sta cb
 ldx pi
 jsr repon
 lda #$20
 ldy pi
 beq :+
 asl
: sta pg
 jmp hudclr
.code
; cuenta los cambios de borrado vertical; hay que llamarla al menos cada 7000 ciclos
vpoll: lda vfa
 lsr
 ror
 eor $C019        ; bit 7: 0 en el borrado, 1 en la zona visible
 bpl :+
 inc vfa
 lda vfa
 lsr
 bcs :+
 jmp musfr        ; ha empezado otro campo: la musica avanza
: rts
.segment "PIE"
frestore: jsr vpoll
 inc fcnt
 ldx pi
 beq :+
 ldx #NENT
: stx pb
 txa
 clc
 adc #NENT
 sta plim
 lda #$FF
 sta nimg,x
 sta nimg+1,x
 sta nimg+2,x
 sta nimg+3,x
 sta nimg+4,x
 sta nimg+5,x
 sta nimg+6,x
 sta nimg+7,x
 jsr enemi          ; 0 y 1: los enemigos
 lda #14
 jsr mreloj
@p2: lda np        ; 2: segundo jugador
 beq @p1
 ldy #PLEN
 inx
 inx
 jsr jug
 MRELOJ #12
 dex
 dex
@p1: ldy #0         ; 3: primer jugador
 inx
 inx
 inx
 jsr jug
 inx               ; 4 y 5: brazo extendido de cada jugador
 ldy #0
 jsr brazo
 inx
 ldy #PLEN
 jsr brazo
 dex               ; y si no, su bala; 6: la del guardia
 ldy #0
@b: lda blf,y
 beq @nb
 lda nimg,x
 cmp #$FF
 bne @nb
 lda bxl,y
 sta nxl,x
 lda bxh,y
 sta nxh,x
 lda byy,y
 sta nyy,x
 lda bdr,y
 cmp #1
 phx
 ldx bwp,y
 lda aimg,x
 plx
 rol
 sta nimg,x
@nb: inx
 iny
 cpy #4
 bne @b
 lda #17
 jsr mreloj
 stz ncl          ; que ha cambiado en esta pagina?
 ldx pb
@c: ldy #$80
 lda nimg,x
 cmp oimg,x
 bne @ch
 cmp #$FF
 beq @sf
 lda nxl,x
 cmp oxl,x
 bne @ch
 lda nyy,x
 cmp oyy,x
 bne @ch
 lda nxh,x
 cmp oxh,x
 bne @ch
 inc ncl
 ldy #0
 bra @sf
@ch: ldy #2
@sf: tya
 sta fl,x
 inx
 cpx plim
 bne @c
 lda #18
 jsr mreloj
 ldy pi           ; cajas que han aparecido o se han cogido
 lda cpend,y
 beq @nc
 asl
 asl
 asl
 asl
 sta ys
 lda #0
 sta cpend,y
 lda #3
 sta tk
@k2: asl ys
 bcc @k3
 jsr acrect
 ldx #2*NENT
 lda top
 sta otop,x
 lda bot
 sta oyy,x
 lda ca
 sta oca,x
 lda cb
 sta ocb,x
 jsr marca
 ldx pi
 jsr repon
@k3: dec tk
 bpl @k2
@nc: ldx pb           ; reponer el fondo de lo que ha cambiado
@r: lda fl,x
 cmp #2
 bne @rn
 lda oimg,x
 cmp #$FF
 beq @rn
 stx cur
 lda ncl
 beq :+
 jsr marca
: lda #6
 jsr mreloj
 lda otop,x
 sta top
 lda oyy,x
 sta bot
 lda oca,x
 sta ca
 lda ocb,x
 sta cb
 lda oq,x
 sta rt1
 ldy oimg,x
 lda osh,x
 asl
 asl
 asl
 ldx pi
 jsr reponh
 jsr vpoll
 ldx cur
@rn: inx
 cpx plim
 bne @r
 rts
; un enemigo (su bloque de datos) en la ranura X+n
.macro ENEM blk,n
.local pat,caido,toc,pon,no,anda
 lda blk+(gon-gblk)
 beq no
 lda blk+(gx-gblk)
 sta nxl+n,x
 lda blk+(gx-gblk)+1
 sta nxh+n,x
 lda blk+(gy-gblk)
 sta nyy+n,x
 ldy blk+(gmode-gblk)
 lda blk+(gst-gblk)
 cpy #GTOC
 beq toc
 cpy #GCAE
 beq caido
 cmp #1
 bcc anda
 lda blk+(gcl-gblk)
 dec
 beq :+             ; el maton no tiene pistola: plantado, con el puno preparado
 lda #APUNTA-GUARD-2       ; cuenta en marcha: con el arma levantada, o cayendo a su plataforma
: clc
 adc #GUARD+2
 bra pon
anda: lda blk+(gdir-gblk) ; la zancada sale de la posicion (un dibujo cada 8 puntos): el pie apoyado no patina a ninguna velocidad
 lsr
 lda blk+(gx-gblk)
 bcc pat
 eor #$FF          ; hacia la izquierda
pat: lsr
 lsr
 lsr
 and #3
 ora #GUARD
 bra pon
caido: cmp #TCAE-5  ; cae, queda en el suelo y se desvanece
 bcs toc
 cmp #16
 bcs :+
 and #2
 bne no
: lda #CAIDO
 bra pon
toc: lda #TOCADO
pon: ldy blk+(gdir-gblk)
 cpy #1
 rol
 sta nimg+n,x
no:
.endmacro
enemi: ENEM g2blk,0
 ENEM gblk,1
 rts
; brazo del jugador Y (0 / PLEN) mientras dispara o pega
brazo: lda bfl,y
 beq @r
 lda nx,y
 sta nxl,x
 lda nx+1,y
 sta nxh,x
 lda ny,y
 sec
 sbc #22
 bcs :+
 lda #0
: sta nyy,x
 lda bfl,y
 cmp #8
 lda #ARMA
 bcc :+
 lda #PUNO
: pha
 lda face,y
 cmp #1
 pla
 rol
 sta nimg,x
@r: rts
aimg: .byte BALA,BALA,PERDI,0,CHISPA,CHISPA,CHISPA,PERDI    ; dibujo de cada proyectil
; jugador Y (0 / PLEN) en la ranura X
jug: lda dwn,y     ; caido: parpadea de los 3 s a los 2 s finales; si ya no queda nadie en pie se le ve siempre
 beq @v
 cmp #38
 bcs :+
 cmp #NADIE+1
 bcc :+
 lda fcnt
 and #8
 bne @r
: lda #CAIDO
 bra @s
@v: lda inv,y      ; recien herido: parpadea
 and #2
 bne @r
 lda nfr,y
 cmp #IDLE
 bcc @c
@q: clc            ; quieto o salto (hero = 0 Lucia, 2 Jason)
 adc hero,y
 bra @s
@c: pha
 lda hero,y
 cmp #1
 pla
 bcc @s           ; carrera de Lucia 0-7
 lsr              ; carrera de Jason 12-15
 clc
 adc #12
@s: pha
 lda face,y
 cmp #1
 pla
 rol
 sta nimg,x
 lda nx,y
 sta nxl,x
 lda nx+1,y
 sta nxh,x
 lda ny,y
 sta nyy,x
@r: rts
; repone el fondo de la imagen Y con desplazamiento A/8 y columna rt1 en la pagina X, sin las filas vacias que tiene por arriba en cada columna
reponh: cpy #NIMLC   ; los dibujos del combate, enteros
 bcs repon
 stx rt2
 ldx top            ; cortada por arriba: rectangulo entero
 beq reponx
 sta ht+1
 lda cb
 sec
 sbc ca
 sta ht             ; columnas menos una
 tya
 lsr
 tax                ; X = imagen sin espejo
 bcs repes
 lda ht+1           ; en la tabla: desplazamiento*8 + ca - (rt1-4)
 adc ca
 sec
 sbc rt1
 clc
 adc #4
 clc
 adc ahtl,x
 pha
 lda ahth,x
 adc #0
 ldy ht
 sta ht+1
 pla
 sta ht
 lda ca
 clc
 adc #<HFI
 sta rephf+1
replp: lda (ht),y
 adc top            ; C=0 siempre: no pasa de 160
rephf: sta HFI,y
 dey
 bpl replp
 bra repony
repes: lda ht+1       ; al reves: (56 - desplazamiento*8) + ancho - (cb - (rt1-4)), y si no hay desplazamiento, ancho-1-(...)
 bne :+
 lda #56+1          ; C=1
: eor #$FF
 adc #56            ; C=1: 56 - A
 clc
 adc imcel,y
 sec
 sbc cb
 clc
 adc rt1
 sec
 sbc #4
 clc
 adc ahtl,x
 pha
 lda ahth,x
 adc #0
 sta ht+1
 ldy ht
 pla
 sta ht
 ldx ca
@m: lda (ht),y
 adc top
 sta HFI,x
 inx
 dey
 bpl @m
repony: ldx rt2
 jmp xrepon
reponx: ldx rt2
repon: ldy cb       ; repone el rectangulo top..bot, ca..cb en la pagina X (0/1)
 lda top
: sta HFI,y
 dey
 bmi repong
 cpy ca
 bcs :-
repong: jmp xrepon    ; foot.s: en la tarjeta de lenguaje
; marca para redibujar las entidades sin cambios que toca el rectangulo de la ranura X
marca: ldy pb
@l: lda fl,y
 bne @n
 lda oyy,y
 cmp otop,x
 bcc @n
 lda oyy,x
 cmp otop,y
 bcc @n
 lda ocb,y
 cmp oca,x
 bcc @n
 lda ocb,x
 cmp oca,y
 bcc @n
 lda #1
 sta fl,y
 dec ncl
@n: iny
 cpy plim
 bne @l
 lda #10
 jmp mreloj
fdraw: lda pg
 dec
 sta fw4+1
 ldx pb
@l: lda fl,x
 beq @n
 bmi @n
 stx cur
 lsr
 bcs @d           ; 1: solo volver a dibujar
 jsr geom
 bcs @n           ; ya no se ve
@d: lda ncl
 beq :+
 jsr marca
: jsr dib
 jsr vpoll
 ldx cur
@n: inx
 cpx plim
 bne @l
fdend: jmp espera     ; paso fijo: ningun fotograma dura menos de 2 campos (25 fps)
; posicion nueva de la ranura X: rectangulo, desplazamiento y columna. C=1 si no se ve
geom: ldy nimg,x
 tya
 sta oimg,x
 cmp #$FF
 bne :+
 rts
: lda nxl,x
 sta oxl,x
 lda nxh,x
 sta oxh,x
 lda nyy,x
 sta oyy,x
 sec
 sbc imh1,y
 bcs :+
 lda #0           ; asoma por arriba
: sta otop,x
 stz osl,x
 clc              ; v = x+desfase = 7*columna+desplazamiento
 lda nxl,x
 adc imxo,y
 sta rt0
 lda nxh,x
 adc #0
 bmi nove         ; tan a la izquierda que, como mucho, le asomarian 8 puntos: no se dibuja
 lsr
 lda rt0
 ror
 lsr
 tay
 lda rt0
 and #3
 clc
 adc r4t,y
 cmp #7
 bcc :+
 sbc #7
: sta osh,x
 lda q4t,y
 adc #0
 sta oq,x
 ldy oimg,x
 lda imal,y       ; columna izquierda
 adc osh,x
 cmp #7
 lda oq,x
 adc #<-4
 bpl :+
 lda #0
: sta oca,x
 lda imwt,y       ; columna derecha
 clc
 adc osh,x
 phy
 tay
 lda dv7,y
 ply
 clc
 adc oq,x
 sec
 sbc #4
 bcc nove         ; entero a la izquierda de la pantalla: no se dibuja (ni se repone despues)
 cmp #40
 bcc :+
 lda #39
: sta ocb,x
 cmp oca,x
 bcc nove         ; o a la derecha
 lda oq,x         ; alguna celda, aunque vaya vacia, cae fuera de 0..39?
 cmp #4
 bcc @iz
 lda imcel,y      ; (o asoma por la derecha)
 adc oq,x         ; C=1
 cmp #45
 bcc :+
 inc osl,x
@iz: inc osl,x
: lda #35
 jmp mreloj        ; C=0
nove: lda #$FF
 sta oimg,x
 sec
 rts
q4t: .repeat 84,I
 .byte (I*4)/7
 .endrepeat
r4t: .repeat 84,I
 .byte (I*4) .mod 7
 .endrepeat
dv7: .repeat 54,I
 .byte I/7
 .endrepeat
; Policias, matones y Regina tienen el mismo cuerpo. Las celdas de la cabeza son las ultimas de cada imagen, y caen igual en todas las del
; policia (tools/sprites.py, CABS): antes de dibujar la imagen Y se le pone la que toca, si no la lleva ya (unos 700 ciclos).
; A = 0: g2blk; 1: gblk.
cabeza: lsr
 lda g2blk+(gcl-gblk)
 bcc :+
 lda gcl
: tax
 lda aspe,x
 cmp cabe-2*GUARD,y
 beq cabr
 sta cabe-2*GUARD,y
cabpon: tax          ; A = cabeza: 0 policia, 1 maton, 2 Regina. Imagen Y
 lda cabi,x
 sta rt0
 lda cabl-2*GUARD,y
 sta dp
 lda cabh-2*GUARD,y
 sta dp+1
 tya
 and #1           ; las impares son las de espejo: las dos celdas de cada fila cambiadas de sitio, y cada una con su pareja
 sta rt1
 ldy #0
: tya
 eor rt1
 clc
 adc rt0
 tax
 lda cabt,x
 eor rt1
 sta (dp),y
 iny
 cpy #NCAB
 bne :-
 lda #44
 jmp mreloj
cabr: rts
aspe: .byte 0,1,1,0,2    ; segun la clase (gcl): guardia, maton, metralleta, blindado, jefe
cabe: .res 2*(APUNTA-GUARD)+2,0    ; la que lleva cada imagen. Va en el turno: al volver a pie esta otra vez a 0, y ftables deja las imagenes de acuerdo
; dibuja la ranura X: ajusta los operandos del bucle de la tarjeta de lenguaje y lo lanza
dib: ldy oimg,x
 txa              ; un enemigo de pie: que lleve su cabeza
 and #NENT-1
 cmp #2
 bcs :+
 cpy #2*APUNTA+2
 bcs :+
 jsr cabeza
 ldx cur
 ldy oimg,x
:
 lda otop,x
 sta fw1+1
 sta fw3+1
 lda oyy,x
 sec
 sbc otop,x
 sta rr
 lda imh1,y       ; filas que quedan por encima de la pantalla
 sec
 sbc rr
 clc
 adc imdl,y
 sta fw2+1
 lda imdh,y
 adc #0
 sta fw2+2
 lda fw2+1         ; las clases van detras de los desfases
 sec
 adc imh1,y
 sta fw5+1
 lda fw2+2
 adc #0
 sta fw5+2
 lda imh1,y        ; las celdas estan en im+2h (columnas y clases, delante) y se leen con la misma Y que la pantalla
 asl
 adc imdl,y
 sta rt0
 lda imdh,y
 adc #0
 sta rt1
 lda rt0
 sec
 sbc oq,x
 sta rt0
 bcs :+
 dec rt1
:
.assert KY=6,error,"im+2h+4-KY tiene que ser im+2*imh1"
 lda imn,y
 sta rt2
 lda osh,x
 bne dibsh
 lda rt0           ; sin desplazamiento: 25 ciclos por byte
 ldy rt1
 .repeat 5,I
 sta .ident(.sprintf("c0_%d",I+1))+1
 sty .ident(.sprintf("c0_%d",I+1))+2
 .endrepeat
 lda #<cst3
 sta fw7+1
 lda #>cst3
 sta fw7+2
 lda #<jt
 sta fw6+1
 lda #>jt
 sta fw6+2
 stz rt2           ; (para el reloj: lo que cuesta preparar la figura depende del ancho)
 jmp dibgo
dibsh: tay
 lda cstl-1,y
 sta fw7+1
 lda csth-1,y
 sta fw7+2
 lda jsl,y
 sta fw6+1
 lda jsh,y
 sta fw6+2
 lda pga,y
 pha
 lda pgb,y
 ldx rt2
 tay              ; Y = mascara, A = borde
 inc
 jmp (tb,x)
tb: .addr tb1,tb2,tb3,tb4,tb5
.macro TB n
 sty .ident(.sprintf("l0_%d",n))+5
 sty .ident(.sprintf("l1_%d",n))+5
 sta .ident(.sprintf("l0_%d",n))+8
 sta .ident(.sprintf("l1_%d",n))+8
.endmacro
tb5: TB 5
tb4: TB 4
tb3: TB 3
tb2: TB 2
tb1: TB 1
 pla
 tay
 inc
 jmp (ta,x)
ta: .addr ta1,ta2,ta3,ta4,ta5
.macro TA n
 sty .ident(.sprintf("h0_%d",n))+2
 sty .ident(.sprintf("h1_%d",n))+2
 sta .ident(.sprintf("h0_%d",n))+5
 sta .ident(.sprintf("h1_%d",n))+5
.endmacro
ta5: TA 4
ta4: TA 3
ta3: TA 2
ta2: TA 1
ta1: sty h1_0+2
 sta h1_0+5
 lda rt0
 ldy rt1
 jmp (ts,x)
ts: .addr ts1,ts2,ts3,ts4,ts5
.macro TS n
 sta .ident(.sprintf("l0_%d",n))+1
 sty .ident(.sprintf("l0_%d",n))+2
 sta .ident(.sprintf("l1_%d",n))+1
 sty .ident(.sprintf("l1_%d",n))+2
 sta .ident(.sprintf("f1_%d",n))+1
 sty .ident(.sprintf("f1_%d",n))+2
.if n>1
 sta .ident(.sprintf("f0_%d",n))+1
 sty .ident(.sprintf("f0_%d",n))+2
.endif
.endmacro
ts5: TS 5
ts4: TS 4
ts3: TS 3
ts2: TS 2
ts1: TS 1
dibgo: lda rt2         ; 64 ciclos mas por byte de ancho (rt2 = 2*ancho-2)
 asl
 adc #6
 jsr mreloj
 ldx cur
 lda oq,x
 clc
 adc #KY-4
 tay
 lda osl,x
 bne diblad
 jmp fila
diblad: lsr         ; se sale por un lado: "ldx rr" pasa a ser "bra salto"
 bcc @d
 lda fw2+1
 sta fi1+1
 sta fi3+1
 lda fw2+2
 sta fi1+2
 sta fi3+2
 lda fw1+1
 sta fi2+1
 sta fi4+1
 lda fw5+1
 sta fi6+1
 lda fw5+2
 sta fi6+2
 lda osh,x        ; sin desplazamiento la celda cortada no asoma: se salta una mas y se usan las variantes c0
 cmp #1
 lda #1
 ldx #<vI0
 bcc :+
 lda #0
 ldx #<vI
: sta fi5+1
 stx fi7+1
 lda #<filai
 ldx #>filai
 bra @x
@d: sty nys
 lda fw5+1
 sta fd1+1
 lda fw5+2
 sta fd1+2
 lda fw2+1
 sta fd2+1
 sta fd4+1
 sta fd6+1
 lda fw2+2
 sta fd2+2
 sta fd4+2
 sta fd6+2
 lda fw1+1
 sta fd3+1
 sta fd5+1
 lda osh,x
 cmp #1
 ldy #<(vD-70)
 lda #>(vD-70)
 bcs :+
 ldy #<(vD0-70)
 lda #>(vD0-70)
: sty fd7+1
 sta fd7+2
 lda #<filad
 ldx #>filad
@x: sta salto+1
 stx salto+2
 lda #$80
 sta fila
 lda #<(salto-fila-2)
 sta fila+1
 clc
 jsr fila
 lda #$A6
 sta fila
 lda #<rr
 sta fila+1
 rts
jsl: .repeat 7,I
 .byte <(jt+I*2*NCL)
 .endrepeat
jsh: .repeat 7,I
 .byte >(jt+I*2*NCL)
 .endrepeat
.include "spr_assets.inc"
cstl: .lobytes cst0,cst0+1,cst1,cst1+1,cst2,cst2+1
csth: .hibytes cst0,cst0+1,cst1,cst1+1,cst2,cst2+1
.include "hue_assets.inc"
; ---------------------------------------------------------------
.segment "SPRLC"
.include "par_assets.inc"
lcini:
.assert <tM0=0,error,"tM0 debe empezar pagina"
.assert <lcini=0,error,"el nucleo cuenta con empezar en pagina"
.assert <hlo=0 && <hhi=0,error,"hlo y hhi deben empezar pagina"
; variantes: lL_n = la primera celda toca su byte; fL_n = la primera celda solo asoma en el siguiente.
; n celdas; L=1: la ultima celda pasa a un byte mas. c0_n = sin desplazamiento.
f1_1: ldx $FFFF,y
 iny
 lda (dp),y
 jmp h1_0
.repeat 4,I
.ident(.sprintf("f1_%d",I+2)): ldx $FFFF,y
 iny
 lda (dp),y
 jmp .ident(.sprintf("h1_%d",I+1))
.ident(.sprintf("f0_%d",I+2)): ldx $FFFF,y
 iny
 lda (dp),y
 jmp .ident(.sprintf("h0_%d",I+1))
.endrepeat
; filas recortadas: a que variante saltar
vI: .addr filan,filan,filan,filan,filan,filan,f1_1,f1_2,f1_3,f1_4,f1_5   ; celdas visibles -5..5; la primera solo asoma
vI0: .addr filan,filan,filan,filan,filan,filan,c0_1,c0_2,c0_3,c0_4,c0_5
vD: .addr l0_5,l0_4,l0_3,l0_2,l0_1,frec,frec,frec,frec,frec,frec,frec,frec ; columna de la primera celda 35..47
vD0: .addr c0_5,c0_4,c0_3,c0_2,c0_1,frec,frec,frec,frec,frec,frec,frec,frec
.assert (>vI)=(>vI0),error,"vI y vI0 en la misma pagina"
; el bucle y sus tres saltos de vuelta caen en la misma pagina
.res $B8-(*-lcini)
.repeat 5,I
.ident(.sprintf("c0_%d",5-I)): ldx $FFFF,y
 ora tM0,x
 eor tE0,x
 sta (dp),y
 iny
.if I<4
 lda (dp),y
.endif
.endrepeat
 dec rr
 bpl fila
 rts
.macro CADENA L
.repeat 5,I
.if I>0
.ident(.sprintf("h%d_%d",L,5-I)): ora $FF00,x
 eor $FF00,x
.endif
.ident(.sprintf("l%d_%d",L,5-I)): ldx $FFFF,y
 ora $FF00,x
 eor $FF00,x
 sta (dp),y
 iny
.if I<4 || L=1
 lda (dp),y
.endif
.endrepeat
.endmacro
 CADENA 1
h1_0: ora $FF00,x
 eor $FF00,x
 sta (dp),y
frec: dec rr
 bpl fila
 rts
salto: jmp $FFFF
fila: ldx rr       ; 50 ciclos por fila + 33 por byte interior
fw1: lda hlo,x
fw2: adc $FFFF,x    ; C=0 siempre al empezar una fila
 sta dp
fw3: lda hhi,x
fw4: adc #$1F
 sta dp+1
fw5: lda $FFFF,x
 tax
 lda mclk         ; reloj de la musica: lo que tarda esta fila
fw7: adc $FFFF,x
 sta mclk
 bcs fclic
fila2: lda (dp),y
fw6: jmp ($FFFF,x)
 CADENA 0
 dec rr
 jpl fila
 rts
fclic: jsr mclic     ; y de paso el borrado: una figura grande tarda mas que un borrado entero y se perderia un campo
 lda vfa
 lsr
 ror
 eor $C019
 bpl :+
 phx
 phy
 jsr vpoll
 MRELOJ #9
 ply
 plx
: clc
 jmp fila2
.assert (>(c0_5+72))=(>(*-1)),warning,"el bucle de dibujo cruza de pagina"
; filas de un personaje que se sale por un lado: aqui se decide que celdas de cada fila se ven.
; Y es la posicion de la fila en los datos e Y+desfase la columna de pantalla de su primera celda. C=0 al entrar y al salir.
filai: ldx rr       ; por la izquierda: +19 ciclos por fila entera, +50 por fila cortada
 tya
fi1: adc $FFFF,x
 bcc @f
 clc
 jmp fw1          ; esta fila cabe
@f: eor #$FF
fi5: adc #0
 sta rt0           ; celdas que se saltan
 MRELOJ #15
fi2: lda hlo,x
fi3: adc $FFFF,x
 sta dp
fi4: lda hhi,x
 adc fw4+1
 sta dp+1
 tya
 adc rt0
 sta ys
fi6: ldy $FFFF,x
 lda clsn,y
 sec
 sbc rt0
 clc
 adc #5
 asl
 tax
 ldy ys
 lda (dp),y
fi7: jmp (vI,x)
filan: txa         ; no se ve nada: Y = principio de la fila siguiente
 lsr
 clc
 adc ys
 sec
 sbc #5
 tay
 clc
 jmp frec
filad: ldx rr       ; por la derecha: +34 ciclos por fila entera, +40 por fila cortada
fd1: ldy $FFFF,x
 lda clsn,y
 ldy nys
 adc nys
 sta nys
fd2: adc $FFFF,x    ; columna siguiente a la ultima celda
 cmp #40
 bcs @f
 jmp fw1
@f: MRELOJ #11       ; C=0
fd3: lda hlo,x
fd4: adc $FFFF,x
 sta dp
fd5: lda hhi,x
 adc fw4+1
 sta dp+1
 tya
fd6: adc $FFFF,x
 asl
 tax
 lda (dp),y
fd7: jmp ($FFFF,x)
.segment "SPRLC"
; imagenes: su sitio lo elige tools/sprites.py para que casi ninguna lectura cruce de pagina
.res IMORG-NIM-$200-(*-lcini)
.include "lc_assets.inc"
.assert imcel+NIM=tM0+IMORG,error,"las imagenes no empiezan donde supone tools/sprites.py"
; ---------------------------------------------------------------
.segment "AUXPIE"
; con RAMRD activo la CPU ejecuta y lee de la auxiliar y escribe en la principal: 9 ciclos por byte repuesto.
; El codigo de cada pagina tiene 160 filas (lo escribe hazfon): en cada columna se entra por la fila que dice HFI y se sale
; con un RTS puesto provisionalmente detras de la de abajo.
arepon: lda apg,x
 sta rt0
 ldx bot
 clc
 lda arl+1,x
 sta mp
 lda rt0
 adc arh+1,x
 sta mp+1
 lda #$60
 sta $C005
 sta (mp)
 sta $C004
 MRELOJ #17
 ldy cb
@c: ldx HFI,y
 lda arl,x
 sta sp0
 lda arh,x
 clc
 adc rt0
 sta sp0+1
 jsr @go
 txa              ; reloj de la musica: 9 ciclos por fila (aqui, media unidad) y una parte fija
 eor #$FF
 sec
 adc bot
 inc
 lsr
 adc #8
 adc mclk
 sta mclk
 bcc :+
 jsr mclic
: dey
 bmi @f
 cpy ca
 bcs @c
@f: lda #$B9        ; otra vez "lda fondo,y" (y tras la fila 159, donde no habia nada, da igual: siempre se pone antes el RTS)
 sta $C005
 sta (mp)
 sta $C004
 rts
@go: jmp (sp0)
apg: .byte 0,>afon2->afon
.segment "PIE"
