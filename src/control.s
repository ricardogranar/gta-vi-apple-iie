; ===== CONTROLES DE CARRETERA (3 barras) Y HELICOPTERO (4 barras) =====
; Control: se avisa por radio (mensaje y pitidos) dos segundos antes. Dos vallas tapan media carretera o el centro (ranura NCA)
; y, con 4 barras y sitio, hay ademas una patrulla cruzada (NCB). Siempre queda un hueco de mas de un coche: desde el aviso el
; otro coche del trafico (NCB) frena y no sale ninguno mas, y la valla espera a que se haya quedado atras; si no, en 1 de cada
; 10 controles iba justo por el hueco.
; Helicoptero: el foco barre la carretera por delante del coche; si te coge, la patrulla corre mas (visto) y no se te pierde.
.bss
ctl: .res 1        ; 0 nada, 1 avisado, 2 puesto, 3 te lo has llevado por delante
ctm: .res 1        ; segundos hasta el siguiente o hasta que sale
ctq: .res 1        ; 0 tapada la derecha, 1 la izquierda, 2 el centro
hel: .res 1        ; 1 = hay helicoptero
hcol_: .res 1      ; su columna (con signo)
hfx: .res 1        ; el foco: posicion lateral (px) y hacia donde va
hfd: .res 1
.segment "COCHELC"
ctini: stz ctl
 stz hel
 lda #6
 sta ctm
 rts
kbox: .byte 32,<-32,0        ; vallas
kbop: .byte <-48,48,48       ; patrulla cruzada
; en cada fotograma, despues de mover los objetos
ctpaso: lda ctl
 cmp #2
 jcs @r
 lda obj_t         ; ocupan la misma ranura que el coche marcado, y taparian las pancartas
 dec
 cmp #OPUERT
 jcc @r
 lda sig
 cmp #3
 bcs :+
 stz ctl
 rts
: lda pte
 ora tregua
 jne @r
 lda tick
 beq @sale
 lda ctm
 beq @sale
 dec ctm
 jne @r
 lda ctl
 jne @r            ; (avisado: sale en cuanto haya sitio)
 lda pst           ; con la patrulla al lado no: te empujaria contra las vallas
 cmp #PJUNTO
 bcc :+
 cmp #PFUERA
 bcs :+
 inc ctm
 rts
: inc ctl
 lda #2
 sta ctm
 jsr random
 and #3
 cmp #3
 bne :+
 lda #0
: cmp #2            ; en el centro solo si por los lados cabe el coche
 bne :+
 ldy pxl
 cpy #46
 bcs :+
 lda ctm           ; (vale 2)
 lsr
: sta ctq
 jsr ctdice
 jsr avisa
 lda #18
 jsr beep
 lda #12
 jmp beep
@sale: lda ctl
 beq @r
 lda ok+NCB        ; el hueco, libre
 beq :+
 lda pst
 cmp #PJUNTO
 bcs :+
 lda #1
 sta avr+NCB
@r1: rts
: lda ctm
 bne @r1
 lda ok+NCA        ; hay sitio?
 beq :+
 lda oz+NCA
 cmp #100
 bcc @r1
: lda ctq           ; avisado antes de un viaducto y puesto despues, en calle estrecha: en el centro no dejaria paso
 cmp #2
 bne :+
 lda pxl
 cmp #46
 bcs :+
 stz ctq
: ldx #NCA
 lda #BARRERA
 jsr @pon
 lda kbox,y
 sta ox,x
 sta oxt,x
 inc ctl
 lda sig
 cmp #4
 bcc @r
 lda hw+74         ; en las calles estrechas no cabe
 cmp #58
 bcc @r
 lda pst
 cmp #PJUNTO
 bcs @r
 ldx #NCB
 lda #PATRULLA
 jsr @pon
 lda kbop,y
 sta ox,x
 sta oxt,x
@r: rts
@pon: sta otyp,x
 lda #3
 sta ok,x
 lda #240
 sta oz,x
 stz ozf,x
 stz ov,x
 stz pbaj,x
 lda #1
 sta avr,x
 ldy ctq
 rts
.segment "COCHELC"
; A = el mensaje de por donde se pasa (con la valla puesta manda sobre los demas: parada.s)
ctdice: lda ctq
 cmp #2
 bne :+
 ldy sig           ; en el centro y con una patrulla cruzada a la derecha: por la izquierda
 cpy #4
 bcc :+
 lda #0
: clc
 adc #MCONI
 rts
.segment "COCHELC"
; el control ha quedado atras (lo llama odetras)
ctfin: stz ctl
 jsr random
 and #7
 adc #9
 sbc sig
 sta ctm
 rts
; --- helicoptero: mover ---
helpaso: lda sig
 cmp #4
 bcc @no
 lda pte
 ora tregua
 bne @no
 lda hel
 bne @ya
 inc hel
 lda #<-7
 sta hcol_
 lda #<-50
 sta hfx
 lda #2
 sta hfd
 lda #MHELI
 jmp avisa
@no: stz hel
@r: rts
@ya: lda fct
 and #3
 bne @f
 lda px            ; se va colocando encima de ti
 cmp #$80
 ror
 cmp #$80
 ror
 cmp #$80
 ror
 clc
 adc #17
 cmp hcol_
 beq @f
 bmi :+
 inc hcol_
 bra @f
: dec hcol_
@f: lda hfx         ; el foco va y viene
 clc
 adc hfd
 sta hfx
 ldy #<-2
 cmp #45
 beq :+
 bpl @g
: ldy #2
 cmp #<-45
 bmi @g
 bra @t
@g: sty hfd
@t: lda hfx
 sec
 sbc px
 bpl :+
 eor #$FF
 inc
: cmp #13
 bcs @r
 lda visto
 cmp #20
 bcs :+
 lda #10
 jsr beep
: lda #30
 sta visto
 rts
; dibujar: aparato y cono de luz (rayas cada vez mas anchas), encima de todo; la mancha en el asfalto (helman), debajo de los coches
KFOC=99            ; primera fila de la mancha
helcol: lda hfx     ; typ = columna de la mancha
 jsr apx
 ldy #KFOC+8-HOR
 sty idx
 jsr collat
 sec
 sbc #2
 sta tc
 sta typ
 rts
heldib: lda hel
 bne :+
 jmp mira          ; (ritmo.s)
: lda #25
 sta top
 lda hcol_
 sta ca
 ldx #<helis
 ldy #>helis
 lda fct
 and #2
 beq :+
 ldx #<(helis+HELW*HELH)
 ldy #>(helis+HELW*HELH)
: stx sp0
 sty sp0+1
 lda #HELW
 sta sw
 lda #HELH
 sta t0
 lda dia           ; de dia, en negro
 sta em
 jsr blit
 bcs :+
 jsr mark
: stz em
 jsr helcol
 jsr mira
 ldx #0            ; cono
@c: phx
 MRELOJ #11
 lda kcf,x
 sta top
 inc
 sta bot
 cpx #3            ; la mitad de arriba, bajo el aparato
 bcs :+
 lda hcol_
 inc
 bra :++
: lda typ
: clc
 adc kcc,x
 ldy kcw,x
 jsr helfi
 plx
 inx
 cpx #6
 bne @c
 rts
helman: lda hel
 beq @r
 jsr helcol
 sta ca
 lda #KFOC
 sta top
 lda #KFOC+11
 sta bot
 ldy #5
 lda typ
 jsr helcl
 bcs @r
 ldx top
@m: MRELOJ #10
 lda hlo,x
 sta dp
 lda hhi,x
 ora pg
 sta dp+1
 lda kfm-KFOC,x    ; el foco es redondo: las filas de arriba y de abajo, mas estrechas
 sta t2
 adc ca            ; C=0
 tay
 lda t2
 eor #$FF
 sec
 adc cb
 sta t1
 txa
 and #1
 beq :+
 lda #$55-$2A
: clc
 adc #$2A
@m1: sta (dp),y
 cpy t1
 iny
 bcc @m1
 inx
 cpx bot
 bne @m
 jsr mark
@r: rts
; raya de Y columnas desde la A en la fila top
helfi: jsr helcl
 bcs @r
 ldx top
 jsr laddr
 lda #$7F
 cpx #HOR
 bcs :+
 eor dia
: ldy ca
: sta (dp),y
 cpy cb
 iny
 bcc :-
 jmp mark
@r: rts
helcl: sty t0       ; A = columna, Y = cuantas -> ca, cb; C=1 si no se ve
 sta ca
 clc
 adc t0
 dec
 bmi @no
 cmp #40
 bcc :+
 lda #39
: sta cb
 lda ca
 bpl :+
 lda #0
 sta ca
: cmp #40
 bcs @no
 rts
@no: sec
 rts
kfm: .byte 2,1,1,0,0,0,0,0,1,1,2
kcf: .byte 39,48,57,68,79,90
kcc: .byte 2,2,1,1,0,0
kcw: .byte 1,1,2,3,4,5
