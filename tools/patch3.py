import re
s=open('src/main.s').read(); f=open('src/foot.s').read()
def R(t,a,b,n=1):
    assert t.count(a)==n,(t.count(a),a[:80]); return t.replace(a,b)
def cut(t,a,b,new):
    i=t.index(a); j=t.index(b,i); return t[:i]+new+t[j:]
# ---------- carretera: dos lineas por pasada ----------
s=cut(s,' jsr dline\n ldx idx\n dex\n bmi @r','fill: jmp (filltab,x)',''' lda hlo+HOR,x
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
''')
s=R(s,'dp: .res 2\n','dp: .res 2\ndp2: .res 2\n')
# ---------- fisica: turbo ----------
s=cut(s,'physics: lda $C061','@coast: lda spd','''physics: stz turb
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
''')
s=R(s,'NOBJ=5\n','NOBJ=7\n'); s=R(s,'ox: .res NOBJ\n','ox: .res NOBJ\notyp: .res NOBJ\n')
s=R(s,'iz: .byte 250,200,140,90,180\nik: .byte 1,2,1,2,3','iz: .byte 250,200,140,90,180,110,235\nik: .byte 1,2,1,2,3,4,4')
s=R(s,' stz ox,x\n dex\n bpl :-\n stz px\n',''' lda it,x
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
 beq :+
 inc pol
:
''')
s=R(s,'ik: .byte 1,2,1,2,3,4,4','ik: .byte 1,2,1,2,3,4,4\nit: .byte 0,1,2,0,0,0,0')
# ---------- mover objetos ----------
s=cut(s,'objects: ldx #NOBJ-1   ; mover',' lda #255         ; pintar de lejos a cerca','''objects: ldx #NOBJ-1   ; mover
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
 bcc @sv
 lda #255
 bra @sv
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
 beq @rn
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
''')
s=R(s,' lda ok,x\n cmp #3\n bne building\n jmp traffic\n',''' lda ok,x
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
''')
# ---------- edificios con volumen ----------
s=cut(s,'building: ldy idx','.bss\nobdone','''building: ldy idx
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
 sta stp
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
 beq @o1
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
 txa
 lsr
 lda #$2A
 bcc :+
 lda #$55
: sta dth
 dec scnt         ; perspectiva de la pared lateral
 bne @s1
 lda stp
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
 jsr fill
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
 dey
 pla
 jsr fill
 ora #1
 sta (dp),y
 lda bsd
 bne @nx
 lda ss
 beq @nx
 dey
 asl
 tax
 lda dth
 jsr fill
@nx: inc t2s
 lda t2s
 cmp t1
 bcc :+
 stz t2s
: inc top
 jmp @row
wper: .byte 4,8,14, 5,9,15, 5,10,16
won: .byte 2,4,8, 2,4,7, 2,4,6
wpa: .byte $22,$1C,$3E, $5D,$63,$41, $7F,$7F,$7F
wbk: .byte $00,$00,$00, $7F,$7F,$7F, $00,$00,$00
''')
# ---------- trafico / policia ----------
s=cut(s,' lda hw,y         ; carril: +-hw/2',' lda sw\n lsr\n eor #$FF\n sec\n adc ca',''' lda hw,y         ; posicion lateral = ox/8 * hw/8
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
''')
s=cut(s,' lda idx          ; choque con el jugador','@r: rts\nplayer:',''' lda idx          ; choque con el jugador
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
 stz spd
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
''')
s=R(s,'@go: jmp pcdraw\n','''@go: jsr pcdraw
 lda turb         ; llamas del turbo
 beq @nf
 ldx #156
: jsr laddr
 ldy #18
 lda pos
 and #4
 beq :+
 lda #$3E
: sta (dp),y
 ldy #21
 sta (dp),y
 inx
 cpx #160
 bne :--
@nf: rts
''')
s=R(s,' jsr speedo\n',' jsr speedo\n jsr turbohud\n')
s=R(s,'speedo: ldx pi','''turbohud: lda nit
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
speedo: ldx pi''')
s=R(s,'lastsp: .res 2\n','lastsp: .res 2\nlastnit: .res 2\n'); s=R(s,' sta lastsp+1\n sta curm\n',' sta lastsp+1\n sta lastnit\n sta lastnit+1\n sta curm\n')
s=R(s,' jmp newgame\ndriveinit',' jmp title\ndriveinit')
s=R(s,' lda $C050\n lda $C052\n lda $C057\n lda $C054\n jmp title',' jmp title')
# ---------- boton 0 y teclado ----------
f=cut(f,'getact: lda $C062','; --- protagonista ---','''getact: lda $C061     ; b0: boton 0 o tecla Z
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
''')
s=R(s,'main: jsr input\n','main: jsr input\n jsr getact\n'); f=R(f,'drivelogic: jsr getact\n lda sig\n beq @ns','drivelogic: lda pol\n beq @ns')
f=R(f,' lda jy\n cmp #70\n bcc @j\n lda $C061\n bmi @j\n',' lda jy\n cmp #70\n bcc @j\n')
f=R(f,' cmp #4\n bcc @ns\n lda #1\n sta busted\n',' cmp #4\n bcc @ns\n lda #1\n sta busted\n')
# HUD segun modo
f=R(f,''' lda #22
 sta hcol
 lda #<s_kmh
 ldy #>s_kmh
 jmp print
''',''' lda #22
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
 cmp fam
 lda #GBOX
 bcc :+
 lda #GLOW
: jsr putc
 inc k0
 lda k0
 cmp #3
 bne :--
 rts
''')
f=R(f,'loadscene: ldx scn\n','''loadscene: stz fmode
 stz flife
 stz gst
 lda #3
 sta fam
 ldx scn
''')
f=R(f,' jsr updguard\n',' jsr flare\n jsr updguard\n')
f=R(f,'updguard: lda gon\n bne :+\n rts\n: inc gfr\n','''flare: lda flife      ; bengala: boton 0
 bne @mv
 lda b0
 bpl @r
 lda b0p
 bmi @r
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
''')
# tres rectangulos sucios por pagina
f=R(f,'ftop: .res 4\nfh: .res 4\nfa: .res 4\nfb: .res 4\n','ftop: .res 6\nfh: .res 6\nfa: .res 6\nfb: .res 6\n')
f=R(f,''' txa
 asl
 sta de
 jsr @one
 inc de
@one:''',''' txa
 beq :+
 lda #3
: sta de
 jsr @one
 inc de
 jsr @one
 inc de
@one:''')
f=R(f,''' inc fn,x
 asl
 sta de
 tax
 stz fh,x
 lda gon
 beq @nog
''',''' inc fn,x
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
@nofl: inc de
 lda gon
 beq @nog
 lda gst          ; aturdido: parpadea
 and #4
 bne @nog
''')
f=R(f,'GUARD=10\n','GUARD=10\nFLARE=14\n')
f=R(f,'newgame: stz mis\n','newgame: stz mis\n stz b0p\n stz gst\n')
# LZ parametrizado
f=R(f,' jmp start         ; arranque desde cassette ($4000)\n','')
f=R(f,'unlz: stz dp       ; LZ4: (mp) principal -> $2000 auxiliar\n lda #$20\n sta dp+1\n sta $C005\n','''unlz: lda #1       ; LZ4: (mp) principal -> $2000 auxiliar
 sta auxf
 lda #$39
 sta uend
 lda #$20
unlzto: sta dp+1
 stz dp
 ldx auxf
 sta $C004,x
''')
f=R(f,' cmp #$39\n bcs @end',' cmp uend\n bcs @end'); f=R(f,': sta $C003\n@mt',': ldx auxf\n sta $C002,x\n@mt')
f+='''.segment "TITLE"
 jmp start          ; arranque desde cassette ($2000)
title: lda #<tpic
 sta mp
 lda #>tpic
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
 stz mst
 stz last
 stz e1
 stz e2
 stz f1
 stz f1+1
 stz f2
 stz f2+1
mstep: ldx mst
 lda mlead,x
 beq @b
 tay
 lda nlo,y
 sta f1
 lda nhi,y
 sta f1+1
 stz e1
@b: lda mbass,x
 beq @c
 tay
 lda nlo,y
 sta f2
 lda nhi,y
 sta f2+1
 stz e2
@c: stz sbk
@s: ldx e1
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
: lda sbk
 bne @tone
 lda mst          ; percusion en la primera fraccion
 and #3
 beq kick
 cmp #2
 beq snare
@tone: ldx #229
@l: clc              ; 80 ciclos exactos por muestra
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
 nop
 bit t0
@j: dex
 bne @l
mnext: lda $C061
 ora $C062
 ora $C000
 bmi tdone
 inc sbk
 lda sbk
 cmp #16
 bne @s2
 lda mst
 inc
 and #127
 sta mst
 jmp mstep
@s2: jmp mcont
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
 bra mnext
snare: ldy #150
@a: jsr random
 bmi :+
 bit $C030
: ldx #14
: dex
 bne :-
 dey
 bne @a
 bra mnext
tdone: sta $C010
: lda $C061         ; esperar a que suelte el boton
 ora $C062
 bmi :-
 jmp newgame
.include "title_assets.inc"
.code
'''
f=f.replace('@c: stz sbk\n@s: ldx e1','@c: stz sbk\nmcont: ldx e1').replace(' bne @tone\n lda mst          ; perc',' bne tone\n lda mst          ; perc').replace('@tone: ldx #229','tone: ldx #229').replace(' bne @s2\n lda mst\n',' bne mcj\n lda mst\n').replace('@s2: jmp mcont','mcj: jmp mcont')
open('src/main.s','w').write(s); open('src/foot.s','w').write(f)
z=open('src/foot_zp.inc').read()
z+=''.join(f'{n}: .res {k}\n' for n,k in dict(turb=1,cap=1,b0=1,b0p=1,nit=1,pol=1,fmode=1,bsd=1,sn=1,ss=1,stp=1,scnt=1,sbt=1,thr=1,dth=1,typ=1,flife=1,fx=2,fy=1,fdir=1,fam=1,gst=1,auxf=1,uend=1,mst=1,last=1,e1=1,e2=1,f1=2,f2=2,p1=2,p2=2,d1=1,d2=1,sbk=1).items())
open('src/foot_zp.inc','w').write(z)
# ---------- recursos ----------
t=open('tools/assets.py').read()
t=re.sub(r"by\('texA'.*\n","by('texA',[(0x22,0x08)[(i>>1)&1] for i in range(N)]); by('texB',[(0x55,0x2A)[(i>>1)&1] for i in range(N)])\n",t)
t=R(t,"# coches (vista trasera)","""BO=[min(120,(4+i*.8)*1.28+1) for i in range(N)]; BH=[min(150,round(i*1.9)+4) for i in range(N)]
by('sdn',[0 if i<8 else min(4,1+i//14) for i in range(N)]); by('sds',[max(1,round((BH[i]-i)*7/(2*BO[i]))) for i in range(N)]); by('sdb',[max(1,round(i*7/(2*BO[i]))) for i in range(N)])
by('lh',[round(i*1.35) for i in range(N)])
# coches (vista trasera)""")
t=R(t,"st('s_kmh','KM/H');","st('s_kmh','KM/H     '); st('s_ben','BENGALAS ');")
t+='''
# ---- portada y musica (composicion original) ----
import music
o=open('build/title_assets.inc','w')
b=scenes.enc(scenes.s_title()); m=bytearray(8192)
for y in range(192):
    a=((y&7)<<10)+(((y>>3)&7)<<7)+(y>>6)*40; m[a:a+40]=b[y*40:y*40+40]
by('tpic',world.lz4(bytes(m))); music.emit(by); o.close()
'''
open('tools/assets.py','w').write(t)
p=open('tools/sprites.py').read()
p=R(p,"def person(ph,mode='run',guard=False):\n    Kk=4","def person(ph,mode='run',guard=False,Kk=4,zoom=1):\n    ")
p=R(p,"resize((44,50),Image.BOX)","resize((round(44*zoom),round(50*zoom)),Image.BOX)")
p=R(p,"def pack(a):","""_f=np.zeros((50,44),int)
for y,r in enumerate(('0010100','0111110','1111111','0111110','0010100')):
    for x,c in enumerate(r): _f[y+20,18+x]=int(c)
FR.append(_f)
def pack(a):"""); open('tools/sprites.py','w').write(p)
c=open('src/game.cfg').read()
c=c.replace(' LCM:',' TTL: start=$2000,size=$2000,type=ro,file="build/title.bin"; LCM:').replace(' LC: load=LCM,type=ro;',' LC: load=LCM,type=ro; TITLE: load=TTL,type=ro;'); open('src/game.cfg','w').write(c)
b=open('tools/build.sh').read()
b=R(b,"g=l.ljust(0x2000,b'\\0')+m","q=open('build/title.bin','rb').read(); print('portada+musica',len(q),'de 8192'); g=q.ljust(0x2000,b'\\0')+l.ljust(0x2000,b'\\0')+m")
b=R(b,"b[4096+0x2000:4096+0x2000+len(g)]=g","b[4096:4096+len(g)]=g"); open('tools/build.sh','w').write(b)
r=open('tools/release.sh').read().replace('build/golpe,4000','build/golpe,2000'); open('tools/release.sh','w').write(r)
