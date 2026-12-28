; ===== GTA VI / VICE CITY: parte a pie. Lo comun; la ciudad esta en mundo.s, las misiones en mision.s y el combate en lucha.s =====
.bss
gflag: .res 1
.code
IDLE=8
JUMP=9
GUARD=16
CHISPA=20
APUNTA=22
TOCADO=23
CAIDO=24
ARMA=25
PUNO=26
BALA=27
PERDI=28
.segment "TITLE"    ; se ejecuta en $2000-$3FFF, que no se pisa hasta dibujar la primera pantalla
newgame: ldx #$FF
 txs
 stx jugado          ; la lamina de la portada se pierde aqui
 stz b0p
 stz b0p+PLEN
 stz pis
 stz pis+PLEN
 lda #3
 sta navi
 stz busted
 stz btnp
 stz btnp+PLEN
 jsr vivos
 stz kc
 stz kev
 stz kdir
 stz kgap
 lda hero         ; el segundo jugador es el otro personaje
 eor #2
 sta hero2
 lda #IDLE
 sta nfr
 sta nfr2
 lda #127
 sta rjx
 sta rjy
 stz hits
 stz sig
 stz seg
 stz obj_t           ; ni objetivo en la carretera (objetivos.s)
 stz parada
 stz siguen
 stz pos
 jsr musini
 jsr hayjoy
 lda #MMANDO        ; los primeros segundos, los mandos
 sta mmsg
 lda #100
 sta mtmr
 jsr mnueva          ; mision.s: partida nueva, o la que se dejo al volver a la portada
 jmp mentra
; sin palanca conectada los dos ejes dan el maximo: se ignoran y se juega con el teclado
hayjoy: stz njoy
 jsr palanca
 lda rjx
 and rjy
 cmp #250
 bcc :+
 inc njoy
 lda #127
 sta rjx
 sta rjy
: rts
.segment "PIE"
; intercambia el jugador activo con el otro
swapp: ldx #PLEN-1
: ldy p1blk,x
 lda p2blk,x
 sta p1blk,x
 sty p2blk,x
 dex
 bpl :-
 rts
.code
vivos: ldx #0       ; los dos en pie, con la vida entera y al menos 12 balas
 jsr :+
 ldx #PLEN
: stz dwn,x
 stz arm,x
 stz bal,x
 stz cad,x
 stz bfl,x
 stz inv,x
 lda #NVIDA
 sta hp,x
 lda pis,x
 cmp #12
 bcs :+
 lda #12
 sta pis,x
: rts
; --- HUD ---
hudsep: ldx #160
 jsr laddr
 ldy #39
 lda #$7F
: sta (dp),y
 dey
 bpl :-
 rts
hudclr: ldx #160
@a: jsr laddr
 ldy #39
 lda #0
: sta (dp),y
 dey
 bpl :-
 inx
 cpx #192
 bne @a
 bra hudsep
; Al volante: una linea (fila 23). A pie: fila 22 = vida, arma y balas del jugador 1 y dinero; fila 23 = lo mismo del
; jugador 2 (o el recordatorio de los botones) y busqueda. hudline pinta dinero y busqueda; hudpie, todo; hudjug y hudbal, lo de un jugador.
hudon: lda pg
 sta pgs
 lda #$20
 sta pg
 lda #$60
 sta pgx
 rts
hudoff: stz pgx
 lda pgs
 sta pg
 rts
hudsig: jsr hudon    ; a pie: solo la busqueda
 lda #34
 jsr hudest
 bra hudoff
hudline: jsr hudon
 jsr @one
 lda #$FF          ; que el velocimetro vuelva a pintarse
 sta lastsp
 sta lastsp+1
 bra hudoff
@one: ldx #22
 ldy #34
 lda fmode
 beq :+
 inx
 ldy #1
: stx hrow
 sty hcol
 lda #GEUR
 jsr putc
 ldx #0
: lda cash,x
 clc
 adc #14
 phx
 jsr putc
 plx
 inx
 cpx #4
 bne :-
 jsr hpoll
 lda #34
 ldx fmode
 beq :+
 lda #7
 sta hcol
 lda #<s_hud2
 ldy #>s_hud2
 jsr print
 lda #16
: jsr hudest
 ldx fmode
 beq hudr
 lda #22
 sta hcol
 lda #<s_kmh
 ldy #>s_kmh
 jmp print
hudest: sta hcol      ; las cinco estrellas de la busqueda, desde la columna A
 lda #23
 sta hrow
 ldx sig
 lda #5
 ldy #GSTAR
 jsr tira
 jmp hpoll
; A simbolos Y, los X primeros llenos y el resto huecos (el hueco es el siguiente en la fuente)
tira: sta k0
 stx k1
 sty k2
@l: lda k2
 dec k1
 bpl :+
 inc
: jsr putc
 dec k0
 bne @l
hudr: rts
.segment "PIE"
hudpie: jsr hudline
 jsr hudon
 lda #23
 sta hrow
 lda #HBUS         ; (el rotulo acaba antes de la columna 33)
 sta hcol
 lda #<s_bus
 ldy #>s_bus
.if INGLES
 ldx np             ; "WANTED" no cabe detras de las balas del segundo jugador
 beq :+
 inc hcol
 lda #<s_bus2
 ldy #>s_bus2
:
.endif
 jsr print
 lda np
 bne :+
 lda #1
 sta hcol
 lda #<s_ayu
 ldy #>s_ayu
 jsr print
: jsr hudjs
 jmp hudoff
hudjs: ldx #0        ; lo de los dos jugadores
 jsr hudjug
 lda np
 beq hudr2
 ldx #PLEN
 bra hudjug
hudfil: lda #22    ; fila del jugador X
 cpx #1
 adc #0
 sta hrow
hudr2: rts
hudvid: cpx #1      ; solo los corazones (los del segundo, si juega)
 bcc :+
 lda np
 beq hudr2
: jsr hudfil
 lda #7
 sta hcol
 lda hp,x
 tax
 lda #NVIDA
 ldy #GCORA
 jmp tira
hudjug: jsr hudfil  ; nombre (o VIDA), corazones, arma y balas del jugador X
 phx
 lda #1
 sta hcol
 lda np
 beq :+
 lda hero,x
 lsr
 inc
: asl
 asl
 asl               ; cada rotulo ocupa 7 y su final
 clc
 adc #<s_rot
 ldy #>s_rot
 bcc :+
 iny
: jsr print
 plx
 phx
 jsr hudvid
 plx
hudarm: jsr hudnom  ; arma y balas: sigue en hudbal
hudbal: jsr hudfil  ; solo las balas
 lda #25
 sta hcol
 lda arm,x
 beq :+
 lda bal,x
 bra num2
: lda pis,x
 bne num2
 jsr :+            ; a punetazos: sin numero
: lda #0
 jmp putc
num2: jsr decim
 pha
 txa
 jsr putc
 pla
 jmp putc
hudnom: jsr hudfil  ; el nombre del arma
 phx
 lda #14
 sta hcol
 ldy arm,x
 bne :+
 lda pis,x
 bne :+
 ldy #3            ; punos
:
 lda arml,y
 tax
 lda armh,y
 tay
 txa
 jsr print
 jsr hpoll
 plx
 rts
.code
decim: ldx #0       ; A en dos simbolos, X y A, sin cero delante
: cmp #10
 bcc :+
 sbc #10
 inx
 bra :-
: clc
 adc #14
 pha
 txa
 beq :+
 clc
 adc #14
: tax
 pla
 rts
.segment "PIE"
; lo que ha pasado en lucha.s
efectos: lda sfx     ; el sonido que ha pedido lucha.s
 beq :+
 stz sfx
 jsr suena
: lda gnv     ; los de la cuadrilla que han caido, y si han visto a quien no debian (mision.s)
 beq :+
 dec gnv
 jsr mbaja
: lda gvi
 beq :+
 stz gvi
 jsr mvisto
: lda evm
 beq :+
 sta mmsg
 lda #50
 sta mtmr
 stz evm
: lda hudn          ; arma nueva: se repinta un jugador por fotograma, y despues del mensaje
 beq @ev
 jsr hudon
 ldx #0
 dec hudn
 beq @hj
 lda np
 and hudn
 beq @hn
 ldx #PLEN
@hj: jsr hudnom     ; el nombre ahora (unos 6000 ciclos) y lo demas en el fotograma siguiente
 cpx #1
 lda #0
 rol
 inc
 tsb ev
 jmp hudoff
@hn: jsr hudoff
@ev: lda ev
 beq @r
 ldy lpp          ; letras a medias: las balas esperan (son unos fotogramas), que el tiroteo ya va justo
 beq :+
 and #<~(EVB1*3)
 beq @r
 lda ev
: inc hudp         ; y el fotograma que pinta el marcador no pinta letras
 bit ev
 bpl :+
 lda np
 inc
 inc
 sta hudn
: jsr hudon
 ldx #0
 jsr @jug
 ldx #PLEN
 lsr ev
 jsr @jug
 asl ev
 jsr hudoff
 lda ev
 and #EVSIG
 beq :+
 jsr hudsig
: lda ev
 and #EVDIN
 beq :+
 ldy #1
 jsr suma
: lda ev
 stz ev
 rts
@jug: lda ev
 and #EVV1
 beq :+
 phx
 jsr hudvid
 plx
: lda ev            ; disparar y ser alcanzado a la vez: las dos cosas
 lsr
 jcs hudbal
@r: rts
.code
GEUR=63
GBOX=3
GLOW=54
; mensaje en la fila 21. Se pinta entero en la pagina que no se ve y, en el fotograma siguiente, en la otra: nunca se lee mitad y mitad.
; Hay que llamar en cada fotograma. Si el mundo esta parado y no hay cambio de pagina, la segunda se pinta durante el borrado. Unos 5000 ciclos por pagina.
msgya: jsr showmsg    ; para los que solo llaman una vez: las dos paginas ahora
 bra pinpen
showmsg: cmp #MMOTOR  ; las lineas del motor de misiones (mision.s)
 jcs mlinea
 cmp curm
 beq pinpen
 sta curm
 tay
 lda turno         ; cada turno trae sus textos en su memoria auxiliar
 asl
 tax
 jsr xaux
 MRELOJ #44
 ldx #1
 stx lpa
 ldx #39
 stx lpz
 lda #2
 sta lpp
pinpen: lda lpp       ; lo que falte por pintar: columnas lpa a lpz-1
 jeq @nada2
 dec lpp
 lsr
 lda pg
 bcc @pg
 cmp lpq            ; la segunda: ya es la que no se ve, si ha habido cambio de pagina
 beq @pg
: jsr @w
 bpl :-
: jsr @w
 bmi :-
 lda lpq
@pg: eor #$60
 sta lpq            ; la que queda para luego
 ldx lpa
@n: lda mbuf-1,x
 stz sp0+1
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
 bit lpq
 bvc @p2
.repeat 8,I         ; filas 163-170: separado de la linea de estado
 ldy #I
 lda (sp0),y
.if I<5
 sta $2250+(I+3)*$400,x
.else
 sta $22D0+(I-5)*$400,x
.endif
.endrepeat
 bra @s
@p2:
.repeat 8,I
 ldy #I
 lda (sp0),y
.if I<5
 sta $4250+(I+3)*$400,x
.else
 sta $42D0+(I-5)*$400,x
.endif
.endrepeat
@s: MRELOJ #11
 inx
 cpx lpz
 jne @n
@nada: rts
@nada2: rts
@w: jsr hpoll        ; sin que la musica pierda campos
 lda #5
 jsr mreloj
 bit $C019
 rts
.segment "PIE"
; --- escena ---
pieentra: sta scn     ; se llega por footenter (turnos.s), que trae antes este turno a la memoria
 lda #$FF
 sta vscn
loadscene: jsr mcalla
 jsr escpon   ; mundo.s: dibuja la pantalla, coloca a los jugadores y a los enemigos y avisa al motor
 lda #127
 sta jx
 sta jy
 lda #$FF
 sta curm
 stz lpp
 stz hudp
 ldx #0            ; la musica de este sitio
 lda scn
 cmp #SCLUB
 bne :+
 ldx #2
: txa
 jsr muslug
 jmp fmain
fmain: jsr input
 lda kev
 cmp #$1B
 bne :+
 jsr pausa
: jsr mtecla
 jsr motor         ; mundo.s: relojes, dialogos, premios y fallos; C=1: hay dialogo y el mundo esta parado
 jcs fdib
 lda #32
 jsr mreloj
 jsr ctl1
 lda #15           ; (reloj de la musica: lo que ha tardado cada tramo, en unidades de 16 ciclos; lo ajusta tools/calibra.py)
 jsr mreloj
 jsr pturn
 lda #23
 jsr mreloj
 jsr vpoll
 lda np
 beq @one
 jsr swapp
 jsr ctl2
 lda #34
 jsr mreloj
 jsr pturn
 lda #23
 jsr mreloj
 jsr swapp
 lda #23
 jsr mreloj
@one: lda chg
 bmi @nochg
 jmp chgscn
@nochg: cmp #$FF
 beq :+
 jmp driveinit
: jsr lucha
 lda #17
 jsr mreloj
 jsr efectos
 lda dwn
 ora dwn2
 beq @enpie
 lda np
 beq @fin
 lda dwn
 beq @her
 lda dwn2
 beq @her
@fin: lda #MCAIDO   ; no queda nadie
 bra :+
@her: lda #MDET
: sta wantm
@enpie:
 lda hudp          ; el fotograma que pinta el marcador no pinta letras (salvo que las tenga a medias)
 beq :+
 stz hudp
 lda lpp
 beq @sinletra
: lda fcnt         ; delante de una puerta o de un coche ya se turnan la oferta y el objetivo: el letrero de la radio espera
 sec
 sbc ofl
 cmp #3
 bcc :+
 stz oft
: lda wantm
 ldx oft
 cpx #6            ; (ofrece, en mundo.s: hasta el sexto fotograma no se escribe)
 bcc @rad
 ldx rmp            ; salvo que lo acabe de pedir con M o R
 beq :+
@rad: jsr radmsg
: jsr showmsg
@sinletra:
fdib: jsr frestore
 jsr fdraw         ; termina al empezar un borrado vertical
 jsr swap
 lda busted
 jeq fmain
 stz busted          ; no queda nadie en pie: fallo (mision.s) y a repetir desde el punto de control
 lda #0
 jsr mfallo
 jmp mrecar
; turno de un jugador (el activo en p1blk)
pturn: lda dwn
 bne @dn
 jsr updnora
 jsr rescate
 jmp actions
@dn: lda #127          ; en el suelo: cae hasta donde haya, y 10 s para que el companero lo levante
 sta jx
 sta jy
 stz jbuf
 jsr updnora
 lda ny            ; muerto en el aire encima de un hueco: al borde, como el que cae vivo. Si no, seguia cayendo por debajo del dibujo
 cmp #157
 bcc :+
 jsr caido
: lda pi
 bne @r
 dec dwn
 bne @r
 inc dwn           ; que el guardia no lo vea de pie
 inc busted
@r: rts
rescate: lda dwn2      ; tocar al companero caido lo levanta, pero no antes de 1,2 s: juntos no serian inmortales
 beq @r
 cmp #111
 bcs @r
 lda ny
 cmp ny2
 bne @r
 jsr dist2
 cmp #14
 bcs @r
 stz dwn2
 lda #3
 sta hp2
 lda #40
 sta inv2
 lda #EVV1*3
 tsb ev
 lda #30
 jsr beep
 lda #20
 jsr beep
@r: rts
dist2: sec             ; A = |nx-nx2| (tope 255)
 lda nx
 sbc nx2
 tay
 lda nx+1
 sbc nx2+1
 beq @p
 cmp #$FF
 bne @far
 tya
 beq @far
 eor #$FF
 inc
 rts
@far: lda #$FF
 rts
@p: tya
 rts
; cambio de escena pedido por updnora o por una puerta: A = pantalla; entm dice por donde se entra
chgscn: ldx scn
 stx vscn
 sta scn
 jmp loadscene
.segment "COCHE"
; detenido al volante
caught: stz busted
 jsr mcalla
 lda #1
 jsr mfallo
 jmp mrecar
.code
; ESC: pausa. Otra vez ESC (o un boton) sigue; Q vuelve a la portada
pausa: stz mson
 lda #MPAUSA
 jsr msgya
: lda $C010         ; ni la tecla ni el boton que ya estaban pulsados la quitan
 ora $C061
 ora $C062
 bmi :-
@s: sta $C010
@w: jsr botn
 bmi @o
 lda $C000
 bpl @w
 and #$5F
 cmp #'Q'
 beq @q
 cmp #$1B
 bne @s
@o: lda $C010       ; hasta que se suelte la tecla: con ESC todavia pulsada volvia a entrar en pausa
 ora $C061          ; que el boton de reanudar no dispare
 ora $C062
 bmi @o
 stz kev
 stz kc
 lda #$FF
 sta curm
 rts
@q: sta $C010
 jmp portada
botn: ldy #8           ; N=1 si hay un boton pulsado de verdad (8 lecturas seguidas)
@l: lda $C061
 ora $C062
 bpl @r
 dey
 bne @l
@r: tax
 rts
.segment "PIE"
; --- protagonista: Lucia Caminos (etiqueta updnora conservada por compatibilidad interna) ---
updnora: stz mov
 lda jx
 cmp #80
 bcs @nl
 lda #1
 sta face
 sta mov
 sec
 lda nx
 sbc #5
 sta nx
 bcs @nl
 dec nx+1
@nl: lda jx
 cmp #176
 bcc @nr
 stz face
 lda #1
 sta mov
 clc
 lda nx
 adc #5
 sta nx
 bcc @nr
 inc nx+1
@nr: lda nx+1
 bne @right
 lda nx
 cmp #10
 bcs @jump
 lda escd+1
 bmi :+
 ldy dwn2         ; con el companero en el suelo no se sale de la pantalla
 bne :+
 sta chg
 lda #1
 sta entm
: lda #10
 sta nx
 bra @jump
@right: lda nx
 cmp #<270
 bcc @jump
 lda escd+2
 bmi :+
 ldy dwn2
 bne :+
 sta chg
 stz entm
: lda #<269
 sta nx
@jump: lda jbuf        ; salto pedido por teclado: caduca en 5 fotogramas
 beq :+
 dec jbuf
: lda ngr
 beq @air
 lda jy
 cmp #70
 bcc @j
 lda jbuf
 bne @j
 lda jy
 cmp #200
 bcc @sup
 lda ny           ; abajo: descolgarse de la plataforma
 cmp #148
 beq @sup
 inc ny
 stz ngr
 lda #1
 sta vy
 bra @air
@j: stz jbuf
 stz ngr
 lda #<-8
 sta vy
 lda efn           ; no tapa a otro sonido
 bne @air
 lda #SSALTO
 jsr suena
@air: lda ny
 sta prevy
 clc
 adc vy
 sta ny
 lda vy
 bmi @up
 cmp #9
 bcs :+
 inc vy
: jsr findplat
 bcc @an
 sta ny
 lda #1
 sta ngr
 stz vy
 jsr tic
 bra @an
@up: inc vy
 lda ny            ; techo: por encima de y=42 el dibujo se saldria de la pantalla
 cmp #42
 bcs @an
 lda #42
 sta ny
 stz vy
 bra @an
@sup: lda ny       ; sigue habiendo suelo?
 sta prevy
 jsr findplat
 bcs @an
 stz ngr
 lda #1
 sta vy
@an: lda ngr
 bne :+
 lda #JUMP
 bra @sf
: lda mov
 bne :+
 lda #IDLE
 bra @sf
: lda nfr
 inc
 and #7
 pha
 and #3
 bne :+
 jsr tic
: pla
@sf: sta nfr
 rts
findplat: lda nx+1 ; C=1 y A=altura si hay suelo entre prevy y ny
 lsr
 lda nx
 ror
 sta t0
 ldx #0            ; las plataformas y los huecos los da la ficha de la pantalla (escd)
@l: lda escd+16,x
 beq @s
 jsr @c
 bcc @n
 lda t0
 cmp escd+17,x
 bcc @n
 cmp escd+18,x
 bcs @n
 lda escd+16,x
@y: sec
 rts
@n: inx
 inx
 inx
 cpx #18
 bne @l
@s: ldx #2          ; el suelo, menos donde haya hueco
: lda t0
 cmp escd+12,x
 bcc :+
 cmp escd+13,x
 bcc @no
: dex
 dex
 bpl :--
 lda #148
 jsr @c
 lda #148
 bcs @y
@no: clc
 rts
@c: cmp prevy       ; C=1 si la altura A queda entre prevy y ny
 bcc @r
 cmp ny
 beq @r            ; (C=1)
 bcs @no
 sec
@r: rts
.code
.segment "PIE"
; --- acciones: mundo.s ---
; --- dibujo a pie: frestore y fdraw ---
.include "render.s"
.include "musica.s"
.bss
lastseg: .res 1
.code
.include "foot_assets.inc"
.bss
mbuf: .res 40       ; mensaje en curso
vscn: .res 1        ; pantalla de la que se viene ($FF = de ninguna)
pgs: .res 1
hudp: .res 1        ; este fotograma ya ha pintado algo del marcador
hudn: .res 1
k1: .res 1
k2: .res 1
.segment "LC"
; llama a una rutina de la memoria auxiliar del turno puesto: X = 2 * numero; A e Y pasan tal cual
xaux: sta $C003
 jsr :+
 sta $C002
 rts
: jmp (xtab-2,x)
xtab: .addr amsg   ; turno:ok  la 1 y la 2 son la misma en cada turno (2*turno): textos
 .addr cmsg        ; turno:ok
 .addr acajad      ; turno:ok  cajas.s
 .addr asaca       ; turno:ok  mundo.s
XCAJD=6
XSACA=8
; VOLVER A LA PORTADA SIN CARGAR OTRA VEZ. Aqui llegan Ctrl-Reset, si el juego vino por cinta (otravez, main.s), y un BRK, que solo puede ser un fallo.
; El almacen, el nucleo y la tarjeta de lenguaje no se escriben jugando, asi que basta con traer otra vez el turno. La partida guardada se conserva.
tibio: sta $C002
 sta $C004
 sta $C008
 lda $C050          ; la ROM deja puesta la pantalla de texto
 lda $C052
 lda $C055
 lda $C057
 lda romb           ; lo unico nuestro que pisa la ROM, aparte de la pagina cero y la pila
 sta $04FB
 lda turno          ; el turno puede estar a medias. Si era el del coche, title tiene que devolver antes lo que tapa su dibujo (devuelc)
 cmp #TCOCHE
 beq :+
 stz turno
: jmp start
xrepon: sta $C003     ; reposicion del fondo (render.s): codigo de la memoria auxiliar
 jsr arepon         ; turno:ok
 sta $C002
 rts
; lee un octeto de los textos: por encima de MVENT, de la ventana del guion en la auxiliar. Conserva X e Y
mlee: lda mp+1
 cmp #>MVENT
 bcc :+
 sta $C003
: lda (mp)
 sta $C002
 inc mp
 bne :+
 inc mp+1
: rts
.segment "VECT"
 .word tibio,tibio,tibio
.code
.include "graba.s"
.code
.include "mision.s"
.include "lucha.s"
.include "cajas.s"
.include "mundo.s"
.include "servicios.s"
.include "mcoche.s"
.code
.segment "TITLE"
; menu de la portada: A = tecla. Devuelve C=1 empezar; C=0 seguir (t0<>0: ha cambiado la emisora)
tkey: cmp #$20
 beq @si
 cmp #$0D
 beq @si
 and #$5F
 cmp #$08
 beq @lu
 cmp #$15
 beq @ja
 cmp #$11          ; '1' y '2' tras el AND
 beq @j1
 cmp #$12
 beq @j2
 cmp #'R'
 beq @ra
 cmp #'M'
 beq @mu
 cmp #'G'
 beq @gr
 cmp #'N'          ; empezar otra vez desde el principio
 beq @nu
@no: stz t0
 clc
 rts
@gr: inc gflag
@si: sec
 rts
@nu: stz fval
 bra @si
@lu: stz hero
 bra @up
@ja: lda #2
 sta hero
 bra @up
@j1: stz np
 bra @up
@j2: lda #1
 sta np
@up: jsr tmenu
 jsr sinpal
 lda hero
 asl
 asl
 asl
 adc #65
 jsr beepb
 bra @no
@mu: stz mbuc        ; M: quita y pone la musica, y asi se queda al empezar a jugar (musini). Con ella se acaba el bucle, como en mtecla
 lda moff
 eor #1
 sta moff
 bra @sal
@rs: stz moff       ; R sin musica: la pone
@sal: lda $C010      ; al soltar la tecla: con la repeticion del teclado se quitaba y se ponia sola
 bmi @sal
 lda #$80          ; playtitle vuelve a empezar, con la misma emisora
 sta gflag
 sec
 rts
@ra: lda moff
 bne @rs
 lda mtrk
 inc
 cmp #3
 bne :+
 lda #0
: sta mtrk
 jsr mload
 lda #1
 sta t0
 clc
 rts
tmenu: lda #$40
 sta pg
 lda #22
 sta hrow
 stz hcol
 lda np             ; 0 Lucia, 1 Jason, 2 Lucia+Jason, 3 Jason+Lucia
 asl
 asl
 ora hero
 lsr
 tax
 lda tml,x
 ldy tmh,x
 jsr print
 lda #23
 sta hrow
 stz hcol
 ldx #5
 lda fval           ; con una partida a medias, el boton la sigue y N empieza otra
 cmp #$A5
 beq :+
 dex
 lda jugado         ; recien cargado por cinta: lo primero, grabarlo
 ora origen
 bne :+
 ldx #6
: lda tml,x
 ldy tmh,x
 jmp print
sinpal: lda np       ; C=1: dos jugadores y no hay palanca; lo dice en la linea de abajo del menu
 clc
 beq @r
 stz mson         ; (la palanca se lee con el reloj de la musica de fondo, que aqui no suena)
 jsr hayjoy
 lda njoy
 clc
 beq @r
 lda #$40
 sta pg
 lda #23
 sta hrow
 stz hcol
 lda #<s_tm7
 ldy #>s_tm7
 jsr print
 sec
@r: rts
.define TML s_tm0,s_tm1,s_tm2,s_tm3,s_tm4,s_tm5,s_tm6
tml: .lobytes TML
tmh: .hibytes TML
playtitle: stz mtrk
pltit: stz mlim
 lda #$80         ; portada: las teclas las atiende tkey
 sta mflags
 stz gflag
 stz mnz
 ldx #1            ; hasta que llegue la primera envolvente, un ancho de pulso cualquiera pero posible
 stx mvw+1
 stx mvw+3
 lda #$80
 sta mvw
 sta mvw+2
 lda moff
 beq @son
 jsr callada
 bra @f
@son: jsr playtrack
@f: lda gflag
 beq :+
 bmi pltit         ; M, o R sin musica
 jsr grabar        ; G: grabar el juego en disquete
 jsr tmenu
 bra playtitle
@avisa: lda #250   ; dos jugadores sin palanca: el primero no tendria mandos. No se empieza hasta que la conecten (o elijan 1)
 jsr beepb
@av: lda $C061
 ora $C062
 bmi @av
 sta $C010
 bra playtitle
: jsr sinpal
 bcs @avisa
 sta $C010
: lda $C061       ; esperar a que suelte el boton
 ora $C062
 bmi :-
 lda mvc          ; la semilla depende de cuanto se ha esperado en la portada
 eor mct
 eor mct+1
 eor rnd
 ora #1
 sta rnd
 jmp newgame
; la portada sin musica: lo mismo que playtrack, sin tocar el altavoz. Vuelve con un boton o con una tecla de las que acaban (tkey)
callada: inc mct    ; (la semilla del azar sale de lo que se espera aqui)
 bne :+
 inc mct+1
: stz t0            ; un parasito no es una pulsacion: 256 veces seguidas pulsado, unos 40 ms
: jsr botn
 bpl @k
 dec t0
 bne :-
 rts
@k: lda $C000
 bpl callada
 sta $C010
 and #$7F
 jsr tkey
 bcc callada
 rts
.include "title_assets.inc"
.include "portada.s"
.include "relee.s"
.include "portada_musica.s"
.code
