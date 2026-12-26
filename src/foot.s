; ===== GTA VI / VICE CITY: parte a pie - escenas (calle, Malibu Club, almacen Malibu 04, faro), guardias, robo de coches. Protagonista: Lucia Caminos. =====
.bss
cash: .res 4
fn: .res 2
ftop: .res 6
fh: .res 6
fa: .res 6
fb: .res 6
.code
NCALLE=0
NPUERTO=1
NALM=2
NMIR=3
IDLE=8
JUMP=9
GUARD=16
FLARE=20
ftables: ldx #0        ; x/7 y x%7
 ldy #0
 stz t0
: tya
 sta d7r,x
 lda t0
 sta d7q,x
 iny
 cpy #7
 bne :+
 ldy #0
 inc t0
: inx
 bne :--
 lda #<$2000      ; direcciones lineales del fondo en auxiliar
 sta t0
 lda #>$2000
 sta t1
: lda t0
 sta alo,x
 lda t1
 sta ahi,x
 clc
 lda t0
 adc #40
 sta t0
 bcc :+
 inc t1
: inx
 cpx #160
 bne :--
 stz dp           ; tablas de desplazamiento
 lda #>sht
 sta dp+1
 stz t0           ; desplazamiento
@s: ldy #0
@v: tya
 sta t1
 stz t2
 ldx t0
 beq @z
: asl t1           ; t1 7 bits bajos, t2 acarreo
 lda t1
 asl
 rol t2
 lsr
 sta t1
 dex
 bne :-
@z: lda t1
 sta (dp),y
 phy
 tya
 ora #$80
 tay
 lda t2
 sta (dp),y
 ply
 iny
 bpl @v
 inc dp+1
 inc t0
 lda t0
 cmp #7
 bne @s
 stz t0           ; version espejo
@m: lda t0
 clc
 adc #>sht
 sta sp0+1
 stz sp0
 ldx #0
@w: txa
 ldy #7
 sta t1
 lda #0
: lsr t1
 rol
 dey
 bne :-
 tay              ; Y = bits invertidos
 lda (sp0),y
 pha
 tya
 ora #$80
 tay
 lda (sp0),y
 pha
 txa
 ora #$80
 tay
 pla
 sta (dp),y
 txa
 tay
 pla
 sta (dp),y
 inx
 bpl @w
 inc dp+1
 inc t0
 lda t0
 cmp #7
 bne @m
 rts
newgame: stz mis
 stz b0p
 stz gst
 stz busted
 stz btnp
 stz hits
 stz lastseg
 stz sig
 stz seg
 stz pos
 stz radcue
 stz rkey
 lda #$A7
 sta rnd
 ldx #3
: lda cash0,x
 sta cash,x
 dex
 bpl :-
 lda #60
 sta nx
 stz nx+1
 lda #NCALLE
 jmp footenter
cash0: .byte 0,3,5,0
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
hudline: lda pg
 pha
 lda #$20
 jsr @one
 lda #$40
 jsr @one
 pla
 sta pg
 rts
@one: sta pg
 lda #23
 sta hrow
 lda #1
 sta hcol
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
 lda #7
 sta hcol
 lda #<s_hud2
 ldy #>s_hud2
 jsr print
 lda #16
 sta hcol
 stz k0
: lda k0
 cmp sig
 lda #GBOX
 bcc :+
 lda #GLOW
: jsr putc
 inc k0
 lda k0
 cmp #5
 bne :--
 lda #22
 sta hcol
 lda fmode
 beq @ft
 lda #<s_kmh
 ldy #>s_kmh
 jmp print
@ft: lda #<s_ben
 ldy #>s_ben
 jsr print
 stz k0
: lda k0
 cmp ammo
 lda #GBOX
 bcc :+
 lda #GLOW
: jsr putc
 inc k0
 lda k0
 cmp #6
 bne :--
 rts
GEUR=63
GBOX=3
GLOW=54
showmsg: cmp curm
 beq @r
 sta curm
 tax
 lda msl,x
 sta k0
 lda msh,x
 sta td
 lda pg
 pha
 lda #$20
 jsr @one
 lda #$40
 jsr @one
 pla
 sta pg
@r: rts
@one: sta pg
 lda #21
 sta hrow
 lda #1
 sta hcol
 lda k0
 ldy td
 jmp print
; --- escena ---
footenter: stz radmode
 stz radcue
 stz rkey
 sta scn
 lda #148
 sta ny
 lda #1
 sta ngr
 stz vy
 stz prog
 stz kgas
 stz face
loadscene: stz fmode
 stz flife
 stz gst
 lda #3
 sta fam
 lda #6
 sta ammo
 stz strip
 ldx scn
 lda sclo,x
 sta mp
 lda schi,x
 sta mp+1
 jsr unlz
 lda #$20
 jsr @pg
 lda #$40
 jsr @pg
 stz fn
 stz fn+1
 ldx scn
 lda ggx,x
 sta gx
 stz gx+1
 sta gon
 lda #148
 sta gy
 stz gdir
 stz gmode
 cpx #NCALLE      ; en la calle solo hay policia si te buscan
 bne :+
 lda sig
 cmp #2
 bcs :+
 stz gon
: lda scn        ; avance de mision al llegar
 cmp #NPUERTO
 bne :+
 lda #3           ; stinger polifonico EoO al entrar en Malibu Club
 sta radcue
 lda mis
 cmp #1
 bne @k
 inc mis
: lda scn
 cmp #NALM
 bne :+
 lda mis
 cmp #2
 bne @k
 inc mis
: lda scn
 cmp #NMIR
 bne @k
 lda mis
 cmp #5
 bne @k
 inc mis
 inc cash
 inc cash
 stz sig
 lda #1           ; cierre polifonico Flower in a Hurricane en el Faro
 sta radcue
 jsr jingle
@k: lda #$FF
 sta curm
 lda #127
 sta jx
 sta jy
 lda #1
 sta pi
 lda #$40
 sta pg
 lda $C054
 jsr hudline
 jmp fmain
@pg: sta pg
 stz top
 lda #160
 sta t0
 stz ca
 lda #39
 sta cb
 jsr rrect
 jmp hudclr
fmain: jsr input
 jsr getact
 lda mis
 sta wantm
 jsr updnora
 jsr shoot
 jsr flare
 jsr updguard
 jsr actions
 lda wantm
 jsr showmsg
 jsr frestore
 jsr fdraw
: bit $C019
 bpl :-
: bit $C019
 bmi :-
 jsr swap
 jsr radiocheck
 lda busted
 beq fmain
caught: stz busted
 lda #10
 jsr showmsg
 ldx #40
: phx
 lda #20
 jsr beep
 lda #60
 jsr beep
 plx
 dex
 bne :-
 stz sig
 ldx mis
 lda misrev,x
 sta mis
 stz cash
 stz cash+1
 stz cash+2
 stz cash+3
 lda #40
 sta nx
 stz nx+1
 lda #NCALLE
 jmp footenter
misrev: .byte 0,0,0,0,4,4,7,7
beep: tay          ; A = periodo
 ldx #40
beepx: bit $C030
 tya
: dec
 bne :-
 dex
 bne beepx
 rts
jingle: ldx #5
: lda jtab,x
 phx
 jsr beep
 plx
 phx
 lda jtab,x
 jsr beep
 plx
 dex
 bpl :-
 rts
jtab: .byte 90,80,75,80,101,120
getact: lda $C061     ; b0: boton 0 o tecla Z
 and #$80
 sta b0
 lda $C062        ; boton 1, ESPACIO o RETURN
 and #$80
 sta t0
 lda $C010
 bpl @n
 lda $C000
 and #$7F
 cmp #$20
 beq @y
 cmp #$0D
 beq @y
 and #$5F
 cmp #'Z'
 bne @n
 lda #$80
 sta b0
 bra @n
@y: lda #$80
 sta t0
@n: lda t0
 tax
 eor btnp
 and t0
 sta act
 stx btnp
 rts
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
 ldx scn
 lda exl,x
 bmi :+
 pha
 lda #<262
 sta nx
 lda #>262
 sta nx+1
 bra @go
: lda #10
 sta nx
 bra @jump
@right: lda nx
 cmp #<270
 bcc @jump
 ldx scn
 lda exr,x
 bmi :+
 pha
 lda #18
 sta nx
 stz nx+1
@go: pla
 sta scn
 lda #148
 sta ny
 lda #1
 sta ngr
 stz vy
 stz prog
 plx              ; descarta el retorno a fmain
 plx
 jmp loadscene
: lda #<269
 sta nx
@jump: lda ngr
 beq @air
 lda jy
 cmp #70
 bcc @j
 lda kgas
 bmi @j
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
@j: stz kgas
 stz ngr
 lda #<-8
 sta vy
 bit $C030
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
 bit $C030
 bra @an
@up: inc vy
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
 bit $C030
: pla
@sf: sta nfr
 rts
findplat: lda nx+1 ; C=1 y A=altura si hay suelo entre prevy y ny
 lsr
 lda nx
 ror
 sta t0
 ldx scn
 lda pfirst+1,x
 sta t1
 lda pfirst,x
 tax
@l: lda t0
 cmp pl0,x
 bcc @n
 cmp pl1,x
 bcs @n
 lda ply_,x
 cmp prevy
 bcc @n
 cmp ny
 beq @y
 bcs @n
@y: sec
 rts
@n: inx
 cpx t1
 bne @l
 clc
 rts
pfirst: .byte 0,1,5,10,11
pl0: .byte 0, 42,70,101,0, 52,70,0,84,0, 0
pl1: .byte 140, 70,101,133,140, 67,84,52,140,140, 140
ply_: .byte 148, 120,92,64,148, 120,120,92,92,148, 148
exl: .byte $FF,NCALLE,NPUERTO,$FF
exr: .byte NPUERTO,NALM,$FF,$FF
ggx: .byte 130,200,235,0
gmin: .byte 20,96,146,0
gmaxt: .byte 150,250,245,0
carx: .byte 222,0,0,212
dancerx: .byte 64,53,42    ; posiciones de la bailarina en la tarima (strip 0,1,2)
sclo: .byte <sc_calle,<sc_puerto,<sc_almacen,<sc_mirador
schi: .byte >sc_calle,>sc_puerto,>sc_almacen,>sc_mirador
; --- pistola: boton 0 con balas; sin balas cae en la bengala (flare) ---
shoot: lda ammo
 beq @r
 lda b0
 jpl @r
 lda b0p
 jmi @r
 dec ammo
 jsr hudline
 lda #6
 jsr beep
 lda gon
 beq @r
 lda ny
 sec
 sbc gy
 cmp #46
 bcs @r
 sec
 lda nx
 sbc gx
 bpl :+
 eor #$FF
 inc
: cmp #12
 bcs @r
@h: lda #110
 sta gst
 stz gmode
 lda #70
 jsr beep
@r: rts
; --- VICE RADIO / motor polifonico 2 voces PWM + dembow en CODE ($C030) ---
; mflags: bit7=portada (flechas Lucia/Jason), bit6=permite 1/2/3, bit5=esperar suelta boton
radiocheck: lda radcue
 beq @chkkey
 dec
 sta mtrk
 stz radcue
 lda #8           ; 1 compas (8 corcheas, ~2.35-2.5s), saltable al instante
 sta mlim
 lda #$20         ; esperar suelta del boton inicial antes de saltar con boton
 sta mflags
 bra @run
@chkkey: lda rkey
 beq @ret
 stz rkey
 lda radmode      ; emisora por defecto segun zona: coche=Amanece, Malibu=EoO, resto=Flower
 bne @rk1
 lda scn
 cmp #NPUERTO
 beq @rk2
 stz mtrk
 bra @rgo
@rk1: lda #1
 sta mtrk
 bra @rgo
@rk2: lda #2
 sta mtrk
@rgo: stz mlim    ; bucle infinito hasta pulsar boton / R / Espacio / Return
 lda #$60         ; permite 1/2/3 + esperar suelta inicial
 sta mflags
@run: lda mtrk
 clc
 adc #17
 jsr showmsg
 jsr playtrack
 lda #$FF         ; restaurar mensaje normal de mision/zona en el siguiente fotograma
 sta curm
 stz rkey
 stz btnp
@ret: rts
playtitle: stz mtrk
 stz mlim
 lda #$C0         ; portada: flechas Lucia/Jason + 1/2/3 emisoras
 sta mflags
 jsr playtrack
 sta $C010
: lda $C061       ; esperar a que suelte el boton
 ora $C062
 bmi :-
 jmp newgame
mload: ldx mtrk
 lda trllo,x
 sta mlp
 lda trlhi,x
 sta mlp+1
 lda trblo,x
 sta mbp
 lda trbhi,x
 sta mbp+1
 lda trspd,x
 sta mspd
 stz mst
 stz last
 stz e1
 stz e2
 stz f1
 stz f1+1
 stz f2
 stz f2+1
 stz p1
 stz p1+1
 stz p2
 stz p2+1
 rts
playtrack: lda #$A7 ; semilla LFSR para snare limpio
 sta rnd
 sta $C010
 jsr mload
mstep: ldy mst
 lda (mlp),y
 beq @b
 tax
 lda nlo,x
 sta f1
 lda nhi,x
 sta f1+1
 stz e1
 lda f1
 ora f1+1
 bne @b           ; nota normal: el fasor sigue avanzando
 stz p1           ; '-' (incremento 0): fasor a cero -> silencio real
 stz p1+1
@b: lda (mbp),y
 beq @c
 tax
 lda nlo,x
 sta f2
 lda nhi,x
 sta f2+1
 stz e2
 lda f2
 ora f2+1
 bne @c
 stz p2
 stz p2+1
@c: stz sbk
mcont: ldx e1
 lda env1,x
 sta d1
 cpx #47
 bcs :+
 inc e1
: ldx e2
 lda env2,x
 sta d2
 cpx #47
 bcs :+
 inc e2
: ldx mtrk
 lda trdrm,x
 bne @dmb
 lda sbk          ; disco 4/4 (Flower): kick en mst&3==0, snare en ==2
 bne tone
 lda mst
 and #3
 bne :+
 jmp kick
: cmp #2
 bne tone
 jmp snare
@dmb: lda mst     ; dembow regueton (Amanece / EoO): 1, 1-a, 2, 2-&, 3, 3-a, 4, 4-&
 and #3
 beq @dk
 cmp #2
 beq @dk
 cmp #3
 beq @ds0
 lda sbk          ; corchea 1/5: snare en semicorchea sincopada (sbk==8)
 cmp #8
 bne tone
 jmp snare
@dk: lda sbk
 bne tone
 jmp kick
@ds0: lda sbk
 bne tone
 jmp snare
tone: ldx mspd    ; mspd x 80 ciclos/subdivision (189=126BPM, 237=102BPM, 255=95BPM)
@l: clc           ; 80 ciclos exactos por muestra
 lda p1
 adc f1
 sta p1
 lda p1+1
 adc f1+1
 sta p1+1
 cmp d1
 lda #0
 rol
 sta t0
 clc
 lda p2
 adc f2
 sta p2
 lda p2+1
 adc f2+1
 sta p2+1
 cmp d2
 lda #0
 rol
 eor t0
 cmp last
 beq @same
 sta last
 sta $C030
 bra @j
@same: nop
 nop
 bit t0           ; 80 ciclos tambien sin cambio de bit
@j: dex
 bne @l
mnext: lda $C061
 ora $C062
 bmi @btn
 lda mflags       ; botones sueltos: limpiar bit 5 de espera
 and #$DF
 sta mflags
 bra @kbd
@btn: lda mflags  ; si bit 5 activo, ignorar boton mantenido de la accion previa
 and #$20
 bne @kbd
 rts              ; boton nuevo: salir de playtrack
@kbd: lda $C000
 bpl @go
 sta $C010
 and #$7F
 bit mflags       ; portada (bit 7): flechas Lucia / Jason
 bpl @chk13
 cmp #$08
 beq @lucia
 cmp #$15
 beq @jason
@chk13: bit mflags ; bit 6: teclas 1/2/3 cambian emisora en vivo
 bvc @exit
 cmp #'1'
 bcc @exit
 cmp #'4'
 bcs @exit
 sec
 sbc #'1'
 sta mtrk
 jsr mload
 bit mflags       ; si estamos en VICE RADIO (no portada), actualizar banner
 bmi @swj
 lda mtrk
 clc
 adc #17
 jsr showmsg
@swj: jmp mstep
@lucia: stz hero
 lda #65
 jsr beep
 bra @go
@jason: lda #2
 sta hero
 lda #95
 jsr beep
@go: inc sbk
 lda sbk
 cmp #16
 bne mcj
 lda mlim         ; si hay limite de corcheas (stinger), descontar
 beq @nolim
 dec mlim
 beq @exit
@nolim: ldx mtrk
 lda mst
 inc
 cmp trlen,x
 bne :+
 lda #0
: sta mst
 jmp mstep
@exit: sta $C010
 rts
mcj: jmp mcont
kick: ldy #30
@a: bit $C030
 tya
 asl
 tax
: dex
 bne :-
 iny
 iny
 iny
 cpy #96
 bcc @a
 jmp mnext
snare: ldy #150
@a: jsr random
 bmi :+
 bit $C030
: ldx #14
: dex
 bne :-
 dey
 bne @a
 jmp mnext
; --- guardia ---
flare: lda flife      ; bengala: boton 0
 bne @mv
 lda b0
 jpl @r
 lda b0p
 jmi @r
 lda fam
 beq @r
 dec fam
 lda #18
 sta flife
 lda nx
 sta fx
 lda nx+1
 sta fx+1
 lda ny
 sec
 sbc #24
 sta fy
 lda face
 sta fdir
 jsr hudline
 lda #8
 jsr beep
 bra @r
@mv: dec flife
 bit $C030
 lda fdir
 bne @l
 clc
 lda fx
 adc #11
 sta fx
 bcc @h
 inc fx+1
 bra @h
@l: sec
 lda fx
 sbc #11
 sta fx
 bcs @h
 dec fx+1
 bmi @k
@h: lda fx+1
 beq :+
 lda fx
 cmp #16
 bcs @k
: lda gon          ; alcanza al guardia?
 beq @r
 lda fx+1
 bne @r
 lda fx
 sec
 sbc gx
 bpl :+
 eor #$FF
 inc
: cmp #12
 bcs @r
 lda gy
 sec
 sbc fy
 cmp #46
 bcs @r
 lda #110
 sta gst
 stz gmode
 lda #70
 jsr beep
@k: stz flife
@r: lda b0
 sta b0p
 rts
updguard: lda gon
 bne :+
 rts
: lda gst          ; aturdido
 beq :+
 dec gst
 rts
: inc gfr
 sec              ; gd = nx-gx
 lda nx
 sbc gx
 sta gd
 lda nx+1
 sbc gx+1
 sta gd+1
 sec
 lda gy
 sbc ny
 bcs :+
 eor #$FF
 inc
: cmp #22
 ror tm           ; bit7=1: distinta altura
 lda gmode
 bne @chase
 ldx scn          ; patrulla
 lda gdir
 bne @gl
 lda gx
 cmp gmaxt,x
 bcs @turn
 inc gx
 bra @see
@gl: lda gx
 cmp gmin,x
 bcc @turn
 dec gx
 bra @see
@turn: lda gdir
 eor #1
 sta gdir
@see: lda tm
 bmi @r
 lda gdir         ; mira hacia la protagonista?
 bne :+
 lda gd+1
 bne @r
 lda gd
 cmp #85
 bcs @r
 bra @spot
: lda gd+1
 cmp #$FF
 bne @r
 lda gd
 cmp #<-85
 bcc @r
@spot: lda #1
 sta gmode
 lda sig
 cmp #2
 bcs :+
 lda #2
 sta sig
 jsr hudline
: lda #30
 jsr beep
 lda #20
 jmp beep
@r: rts
@chase: ldx #0
 lda gd+1
 bpl :+
 inx
: stx gdir
 cpx #0
 bne @cl
 clc
 lda gx
 adc #4
 bcs @t           ; no sale del rango de 8 bits
 sta gx
 bra @t
@cl: sec
 lda gx
 sbc #4
 bcc @t
 sta gx
@t: lda tm
 bmi @lost
 lda gd+1
 beq :+
 lda gd
 eor #$FF
 inc
 bra :++
: lda gd
: cmp #11
 bcs @r
 lda #1
 sta busted
 rts
@lost: lda gfr
 and #$3F
 bne @r
 stz gmode
 rts
; --- acciones ---
actions: lda scn          ; baile en la tarima de Malibu (plataforma y=120)
 cmp #NPUERTO
 bne @car
 lda ny
 cmp #120
 bne @car
 lda nx+1
 bne @car
 lda nx
 cmp #42
 bcc @car
 cmp #71
 bcs @car
 lda act
 bpl @car
 lda strip
 cmp #2
 bne :+
 stz strip
 lda #60
 jsr beep
 bra @car
: inc strip
 lda #50
 jsr beep
 lda #16
 sta wantm
@car: lda ny
 cmp #148
 bne @term
 ldx scn
 lda carx,x
 beq @kn
 sta t0
 sec
 lda nx
 sbc t0
 tay
 lda nx+1
 sbc #0
 bpl :+
 tya
 eor #$FF
 inc
 tay
 bra @c
: bne @kn
@c: cpy #46
 bcs @kn
 lda mis
 cmp #6           ; deja leer el mensaje de mision cumplida
 bne :+
 lda act
 bpl @kn
: lda #8
 sta wantm
 lda act
 bpl @kn
 jmp steal
@term: lda scn
 cmp #NALM
 bne @kn
 lda mis
 cmp #3
 bne @kn
 lda ny
 cmp #92
 bne @kn
 lda nx+1
 bne @kn
 lda nx
 cmp #184
 bcc @kn
 cmp #242
 bcs @kn
 lda #9
 sta wantm
 lda btnp
 bpl @kn
 lda #14
 sta wantm
 lda prog
 lsr
 bcc :+
 bit $C030
: inc prog
 lda prog
 cmp #40
 bcc @kn
 lda #4
 sta mis
 sta sig
 jsr hudline
 jmp jingle
@kn: lda act      ; dejar fuera de juego al guardia por la espalda
 bpl @r
 lda gon
 beq @r
 lda gmode
 bne @r
 lda tm
 bmi @r
 lda gdir
 bne :+
 lda gd+1
 cmp #$FF
 bne @r
 lda gd
 cmp #<-34
 bcc @r
 bra @ko
: lda gd+1
 bne @r
 lda gd
 cmp #34
 bcs @r
@ko: stz gon
 lda #90
 jmp beep
@r: rts
steal: pla
 pla
 lda sig
 cmp #5
 bcs :+
 inc sig
: lda mis
 beq @n
 cmp #4
 beq @n
 cmp #6
 bne :+
@n: inc mis
: ldx #30         ; puerta y arranque
: phx
 txa
 asl
 clc
 adc #20
 jsr beep
 plx
 dex
 dex
 dex
 bpl :-
 jmp driveinit
; --- dibujo a pie ---
frestore: ldx pi
 lda fn,x
 beq @r
 stz fn,x
 txa
 beq :+
 lda #3
: sta de
 jsr @one
 inc de
 jsr @one
 inc de
@one: ldy de
 lda fh,y
 beq @r
 sta t0
 lda ftop,y
 sta top
 lda fa,y
 sta ca
 lda fb,y
 sta cb
 jmp rrect
@r: rts
fdraw: lda pi
 tax
 inc fn,x
 tax
 beq :+
 lda #3
: sta de
 tax
 stz fh,x
 stz fh+1,x
 lda flife
 beq @nofl
 lda fx
 sta dx0
 lda fx+1
 sta dx0+1
 lda fy
 sta dy8
 lda fdir
 sta dm
 lda #FLARE
 jsr drawspr
@nofl: lda scn          ; bailarina de Malibu: se desplaza por la tarima con el baile
 cmp #NPUERTO
 bne @nod
 ldx strip
 lda dancerx,x
 sta dx0
 stz dx0+1
 lda #120
 sta dy8
 stz dm
 lda #21
 jsr drawspr
@nod: inc de
 lda gon
 beq @nog
 lda gst          ; aturdido: parpadea
 and #4
 bne @nog
 lda gx
 sta dx0
 lda gx+1
 sta dx0+1
 lda gy
 sta dy8
 lda gdir
 sta dm
 lda gfr
 lsr
 ldx gmode
 beq :+
 lda gfr
: and #3
 clc
 adc #GUARD
 jsr drawspr
@nog: inc de
 lda nx
 sta dx0
 lda nx+1
 sta dx0+1
 lda ny
 sta dy8
 lda face
 sta dm
 lda nfr
 cmp #8
 bcc @runf
 clc
 adc hero
 bra drawspr
@runf: ldx hero
 beq drawspr
 lsr
 clc
 adc #12
drawspr: tax
 lda sprlo,x
 sta sp0
 lda sprhi,x
 sta sp0+1
 lda (sp0)
 sta sw
 ldy #1
 lda (sp0),y
 sta t0
 iny
 lda (sp0),y
 sta t1
 iny
 lda (sp0),y
 sta t2
 stz sy0
 lda #1
 sta step
 lda dm
 beq @nm
 lda sw           ; espejo: ax = w*7-1-ax
 asl
 asl
 asl
 sec
 sbc sw
 clc
 sbc t1
 sta t1
 lda sw
 dec
 asl
 sta sy0
 lda #<-3
 sta step
@nm: clc
 lda dx0
 adc #28
 sta dx0
 bcc :+
 inc dx0+1
: sec
 lda dx0
 sbc t1
 tax
 lda dx0+1
 sbc #0
 beq @lo
 lda d7q,x
 clc
 adc #36
 sta col
 lda d7r,x
 adc #4
 cmp #7
 bcc @sh
 sbc #7
 inc col
 bra @sh
@lo: lda d7q,x
 sta col
 lda d7r,x
@sh: ldx dm
 beq :+
 clc
 adc #7
: clc
 adc #>sht
 sta m1+2
 sta m2+2
 sta m3+2
 sta m4+2
 sec
 lda col
 sbc #4
 sta col
 sec
 lda dy8
 sbc t2
 sta top
 ldy de           ; rectangulo sucio
 sta ftop,y
 lda t0
 sta fh,y
 lda col
 bpl :+
 lda #0
: sta fa,y
 lda col
 clc
 adc sw
 cmp #40
 bcc :+
 lda #39
: sta fb,y
 clc
 lda sp0
 adc #4
 sta sp0
 bcc :+
 inc sp0+1
: lda col
 sta k0
row: ldx top
 lda hlo,x
 sta dp
 lda hhi,x
 ora pg
 sta dp+1
 stz cm
 stz cd
 lda k0
 sta col
 ldy sy0
 ldx sw
 stx td
rbyte: lda (sp0),y
 bne @full
 ora cm
 bne @full0
 iny              ; byte vacio: saltar
 bra rnx
@full0: lda #0
@full: tax
m1: lda sht,x
 ora cm
 eor #$FF
 sta tm
m2: lda sht+128,x
 sta cm
 iny
 lda (sp0),y
 tax
m3: lda sht,x
 ora cd
 sta t1
m4: lda sht+128,x
 sta cd
 sty sy
 ldy col
 cpy #40
 bcs :+
 lda (dp),y
 and tm
 ora t1
 sta (dp),y
: ldy sy
rnx: inc col
 tya
 clc
 adc step
 tay
 dec td
 bne rbyte
 lda cm           ; ultimo byte desbordado
 beq :+
 ldy col
 cpy #40
 bcs :+
 eor #$FF
 and (dp),y
 ora cd
 sta (dp),y
: lda sw
 asl
 clc
 adc sp0
 sta sp0
 bcc :+
 inc sp0+1
: inc top
 dec t0
 jne row
 rts
; --- logica al volante ---
drivelogic: lda pol
 beq @ns
 lda pos          ; sirena
 and #$10
 beq :+
 lda #12
 bra :++
: lda #18
: tay
 ldx #6
 jsr beepx
 lda hits
 cmp #6
 bcc @ns
 lda #1
 sta busted
@ns: lda seg
 cmp lastseg
 beq @m
 sta lastseg
 and #7
 bne @m
 lda sig          ; al alejarte pierden tu señal
 beq @m
 dec sig
 jsr hudline
@m: lda seg
 lsr
 lsr
 lsr
 and #3
 tax
 lda seg
 and #7
 cmp #3
 lda mis
 bcc :+
 lda zmsg,x
: phx
 jsr showmsg
 plx
 lda act
 bpl @r
 lda spd
 cmp #14
 bcs @r
 pla
 pla
 lda zx,x
 sta nx
 stz nx+1
 lda zscn,x
 jmp footenter
@r: rts
zmsg: .byte 11,12,13,12
zscn: .byte NCALLE,NPUERTO,NMIR,NPUERTO
zx: .byte 130,30,110,30
.bss
lastseg: .res 1
.code
.include "foot_assets.inc"
msl: .lobytes MSL
msh: .hibytes MSL
.segment "LC"
rrect: ldx top     ; fondo auxiliar -> pagina visible
 lda alo,x
 sta sp0
 lda ahi,x
 sta sp0+1
 lda hlo,x
 sta dp
 lda hhi,x
 ora pg
 sta dp+1
 ldy cb
 sta $C003
: lda (sp0),y
 sta (dp),y
 dey
 bmi :+
 cpy ca
 bcs :-
: sta $C002
 inc top
 dec t0
 bne rrect
 rts
unlz: lda #1       ; LZ4: (mp) principal -> $2000 auxiliar
 sta auxf
 lda #$39
 sta uend
 lda #$20
unlzto: sta dp+1
 stz dp
 ldx auxf
 sta $C004,x
@tok: jsr gb
 sta tm
 lsr
 lsr
 lsr
 lsr
 jsr len
 beq @nolit
@lit: jsr gb
 sta (dp)
 jsr incd
 jsr decl
 bne @lit
@nolit: lda dp+1
 cmp uend
 bcs @end
 jsr gb
 sta t2
 jsr gb
 sta t3
 sec
 lda dp
 sbc t2
 sta sp0
 lda dp+1
 sbc t3
 sta sp0+1
 lda tm
 and #15
 jsr len
 clc
 lda t0
 adc #4
 sta t0
 bcc :+
 inc t1
: ldx auxf
 sta $C002,x
@mt: lda (sp0)
 sta (dp)
 inc sp0
 bne :+
 inc sp0+1
: jsr incd
 jsr decl
 bne @mt
 sta $C002
 bra @tok
@end: sta $C004
 rts
len: sta t0
 stz t1
 cmp #15
 bne @z
: jsr gb
 pha
 clc
 adc t0
 sta t0
 bcc :+
 inc t1
: pla
 cmp #255
 beq :--
@z: lda t0
 ora t1
 rts
gb: lda (mp)
 inc mp
 bne :+
 inc mp+1
: rts
incd: inc dp
 bne :+
 inc dp+1
: rts
decl: lda t0
 bne :+
 dec t1
: dec t0
 lda t0
 ora t1
 rts
.include "lc_assets.inc"
.code
.segment "TITLE"
 jmp start          ; arranque desde cassette ($2000)
title: lda #<spic       ; pantalla de creditos G.RICH (~2,2 s, saltable)
 sta mp
 lda #>spic
 sta mp+1
 stz auxf
 lda #$60
 sta uend
 lda #$40
 jsr unlzto
 lda $C050
 lda $C052
 lda $C057
 lda $C055
 sta $C010
 ldx #110
@sw: bit $C019
 bmi @sw
@sw2: bit $C019
 bpl @sw2
 lda $C061
 ora $C062
 ora $C000
 bmi @sdone
 dex
 bne @sw
@sdone: sta $C010
: lda $C061         ; esperar a que suelte el boton del splash
 ora $C062
 bmi :-
 lda #<tpic         ; portada GTA VI / Vice City
 sta mp
 lda #>tpic
 sta mp+1
 stz auxf
 lda #$60
 sta uend
 lda #$40
 jsr unlzto
 sta $C010
 stz hero
 jmp playtitle
.include "title_assets.inc"
.code
