; ===== COMBATE A PIE: disparos, enemigos, vida y sonidos (las cajas, en cajas.s) =====
; Va en el turno de a pie, en la memoria principal. Lo que tenga que repintar o contar el resto sale por ev (que repintar), evm (mensaje),
; gnv (bajas de la cuadrilla, que efectos le pasa a mbaja) y gvi (te ha visto un guardia al que habia que esquivar).
; Un jugador se indica con X = 0 o PLEN; sus balas son la 0 y la 1. Hay hasta dos enemigos: el que toca esta siempre en gblk (pagina
; cero) y el otro en g2blk; swapg los intercambia. Su bala es la gq (2 o 3).
; Clases (gcl): 0 guardia (pistola), 1 maton (punos, corre), 2 metralleta (rafagas), 3 blindado (escopeta y chaleco), 4 jefe.
; Quien llega lo decide gpuede: la cuadrilla de la mision (mgl, mgt, mgv de mision.s), los policias que te seguian al bajar del coche
; (siguen, llegan, blado) o la policia, si te buscan.
; Un tiro a alguien que esta un piso mas arriba o mas abajo sale inclinado: apunta (los del jugador) y gapn (los suyos) dejan en bty la
; altura a la que va la bala.
NVIDA=6
MOV=3              ; cajas: la que suelta el guardia
; armas: 0 pistola, 1 metralleta, 2 escopeta, 3 punos, 4 guardia, 5 chispa del impacto
APUNO=3
AGUARD=4
ACHISPA=5
AMETRA=6           ; y las de los otros enemigos
AESCO=7
; estados del guardia (gmode); gst es la cuenta atras del estado
GPATR=0
GPERS=1
GAPUN=2
GTOC=3
GCAE=4
GSALTA=5           ; baja de un salto a su plataforma
TCAE=45            ; fotogramas en el suelo antes de desaparecer
NADIE=22           ; no queda nadie en pie: 1,8 s para verlo y leerlo antes de repetir la escena
; ev: que ha cambiado
EVB1=1             ; balas del jugador 1 (2: del 2)
EVV1=4             ; vida del jugador 1 (8: del 2)
EVSIG=16
EVDIN=32           ; +$100
EVKO=64
EVARM=128          ; ha cambiado un arma
.bss
g2blk: .res GLEN
g2on=g2blk+(gon-gblk)
bty: .res 4        ; altura a la que va cada bala
bste: .res 2        ; y lo que sube o baja en cada fotograma: las de los jugadores (las de los enemigos, 4 puntos)
gnv: .res 1
gvi: .res 1
gsit: .res 1       ; ultimo puesto usado
blado: .res 1      ; borde por el que llegan los que te seguian en el coche: 0 izquierda, 1 derecha
.segment "PIE"
lucha: ldx #0
 jsr tirador
 MRELOJ #0        ; (reloj de la musica: cada tramo de mas de unos 400 ciclos lleva el suyo; lo ajusta tools/calibra.py)
 lda np
 beq :+
 ldx #PLEN
 jsr tirador
 MRELOJ #16
: jsr balas
 MRELOJ #3
 jsr sigue
 lda #2
 sta gq
 jsr guardia
 MRELOJ #11
 jsr swapg
 MRELOJ #14
 inc gq
 jsr guardia
 MRELOJ #15
 jsr swapg
 MRELOJ #14
 jmp cajas
swapg: ldx #GLEN-1  ; cambia el enemigo de turno por el otro
: ldy gblk,x
 lda g2blk,x
 sta gblk,x
 tya
 sta g2blk,x
 dex
 bpl :-
 rts
; --- disparo ---
tirador: lda inv,x
 beq :+
 dec inv,x
: lda cad,x
 beq :+
 dec cad,x
: lda bfl,x        ; brazo extendido: 3..1 pistola, 11..9 puno
 beq :+
 dec bfl,x
 lda bfl,x
 and #7
 bne :+
 stz bfl,x
: lda dwn,x
 bne @r
 lda act,x         ; por la espalda y sin que se entere: fuera de combate
 bpl :+
 jsr espalda
: lda b0,x         ; bit 7 de b0p: pulsado antes; bit 6: disparo pendiente de la cadencia
 bmi @pul
 lda b0p,x
 and #$40
 sta b0p,x
 bra @c
@pul: lda b0p,x
 bmi @c
 lda #$C0
 sta b0p,x
@c: lda cad,x
 bne @r
 bit b0p,x
 bvs @fuego
 lda b0,x          ; la metralleta sigue mientras se mantiene
 bpl @r
 lda arm,x
 cmp #1
 beq @fuego
@r: rts
@fuego: lda b0p,x
 and #$80
 sta b0p,x
 jsr hudb
 lda arm,x
 tay
 bne @esp
 lda pis,x
 beq @puno
 dec pis,x
 bne @go
 lda #MSIN         ; era la ultima
 sta evm
 lda #EVARM
 tsb ev
 bra @go
@puno: ldy #APUNO
 lda #11
 bra @br
@esp: dec bal,x
 bne @go
 stz arm,x         ; vuelve a la pistola
 lda #EVARM
 tsb ev
@go: lda #3
@br: sta bfl,x
 cpy #APUNO         ; un tiro se oye en toda la pantalla
 beq :+
 jsr ruido
: lda acad,y
 sta cad,x
 lda asnd,y
 sta sfx
 sty t2
 cpx #1            ; su bala: 0 o 1
 lda #0
 rol
 tay
 lda t2
 sta bwp,y
 lda nx,x
 sta bxl,y
 lda nx+1,x
 sta bxh,y
 lda ny,x
 sec
 sbc #22
 sta byy,y
 lda face,x
 sta bdr,y
 lda byy,y
 sta bty,y
 phx
 ldx t2
 lda avid,x
 sta blf,y
 plx
 cmp #2             ; (los punos, no)
 bcc :+
 jsr apunta
 bcs :+
 lda g2on
 beq :+
 phy
 jsr gotro
 ply
 jsr apunta
 jmp gotro
: rts
; el tiro Y que acaba de hacer el jugador X, con el enemigo de gblk un piso mas arriba o mas abajo y delante: que vaya hacia el. C=1 si hay
; uno a su altura (recto)
apunta: lda gon
 beq @r
 lda gmode
 cmp #GCAE
 beq @r
 phx
 jsr dist
 plx
 lda gds           ; que lo tenga delante
 eor face,x
 beq @r
 lda galt
 beq @re           ; hay uno a su altura: recto
 dec
 bne @r
 lda gda           ; ni encima ni lejos
 cmp #24
 bcc @r
 cmp #224
 bcs @r
 lsr
 lsr
 lsr
 lsr
 lsr
 phx
 tax
 lda apas,x
 sta bste,y
 plx
 lda gy
 cmp ny,x
 lda byy,y
 bcs :+
 sbc #27            ; C=0
 bra :++
: adc #27           ; C=1
: sta bty,y
@r: clc
 rts
@re: lda byy,y
 sta bty,y
 sec
 rts
apas: .byte 16,16,14,10,8,6,5     ; segun la distancia (de 32 en 32 puntos), para llegar a su altura antes que a el
acad: .byte 6,4,15,9
asnd: .byte SPIST,SMETR,SESCO,SPUNO
avid: .byte 6,4,4,1
avel: .byte 28,36,24,22,9,0,15,13
admg: .byte 1,1,2,1
ruido: phx
 phy
 jsr @u
 lda g2on
 beq @f
 jsr swapg
 jsr @u
 jsr swapg
@f: ply
 plx
 rts
@u: lda gon         ; el que estaba tranquilo se entera
 beq :+
 lda gmode
 bne :+
 jmp galerta
: rts
; marcas de lo que hay que repintar del jugador X
hudb: lda #EVB1
 bra hudx
hudv: lda #EVV1
hudx: cpx #1
 bcc :+
 asl
: tsb ev
 rts
espalda: jsr @u
 bcs @r
 lda g2on
 beq @r
 jsr gotro          ; el otro, con su bala y en su sitio
 jsr @u
 jsr gotro
@r: rts
@u: lda gon         ; C=1: fuera de combate
 beq @no
 lda gmode
 bne @no
 phx
 jsr dist
 plx
 lda galt
 bne @no
 lda gda
 cmp #34
 bcs @no
 lda gds           ; mira hacia el jugador: no vale
 cmp gdir
 beq @no
 phx
 jsr gcaer
 plx
 sec
 rts
@no: clc
 rts
gotro: phx          ; swapg conservando X
 jsr swapg
 plx
 rts
; --- proyectiles ---
balas: ldx #3
@b: lda blf,x
 jeq @n
 dec blf,x
 lda bwp,x
 tay
 lda avel,y
 beq @n
 cpx #2
 bcs @enem
 sta t0
 lda bste,x
 jsr sube4
 lda gon           ; a los enemigos
 beq :+
 jsr bgua
 bcc @n
: lda g2on
 beq @mv
 jsr gotro
 jsr bgua
 php
 jsr gotro
 plp
 bcs @mv
 bra @n
@enem: cpy #AGUARD  ; la de la pistola: mas rapida cuanto mas te buscan
 bne :+
 jsr nivel
 lda gvb,y
: sta t0
 lda #4
 jsr sube4
 ldy #0
 jsr @jug
 bcc @n
 lda np
 beq @mv
 ldy #PLEN
 jsr @jug
 bcc @n
@mv: lda bdr,x
 bne @iz
 clc
 lda bxl,x
 adc t0
 sta bxl,x
 bcc @bo
 inc bxh,x
 bra @bo
@iz: sec
 lda bxl,x
 sbc t0
 sta bxl,x
 bcs @bo
 dec bxh,x
@bo: lda bxh,x     ; fuera de la pantalla
 beq @n
 bmi @fu
 lda bxl,x
 cmp #16
 bcc @n
@fu: stz blf,x
@n: dex
 jpl @b
 rts
@jug: lda dwn,y     ; C=0: ha dado al jugador Y
 bne @no
 lda ny,y           ; pasa por debajo si saltas o estas subido
 sec
 sbc byy,x
 sbc #8
 cmp #40
 bcs @no
 lda nx,y
 sta t1
 lda nx+1,y
 jsr alcanza
 bcs @no
 stz blf,x
 lda bdr,x
 sta t2
 lda bwp,x
 phx
 pha
 tya
 tax
 jsr dano
 pla
 cmp #AESCO         ; la escopeta quita dos
 bne :+
 lda inv,x
 cmp #16            ; (si le ha dado de verdad)
 bne :+
 jsr dano1
: plx
 clc
 rts
@no: sec
 rts
sube4: sta t1        ; la bala X sube o baja hasta A puntos hacia donde apuntaba
 lda byy,x
 cmp bty,x
 beq @r
 bcc @ba
 sbc t1
 bcc @ya
 cmp bty,x
 bcs @po
@ya: lda bty,x
@po: sta byy,x
@r: rts
@ba: adc t1
 cmp bty,x
 bcc @po
 bra @ya
bgua: lda gmode     ; la bala X de un jugador contra el enemigo de gblk; C=0: le ha dado
 cmp #GCAE
 bcs alno
 lda gy
 sec
 sbc byy,x
 cmp #52           ; alcanza tambien a los que estan un piso por debajo
 bcs alno
 lda t0
 pha
 lda gx
 sta t1
 lda gx+1
 jsr alcanza
 pla
 sta t0
 bcs alno
 jsr ghiere
 clc
 rts
alno: sec
 rts
nivel: ldy sig      ; Y = dureza: la senal de busqueda o, si es mas, lo avanzada que va la historia
 phx
 ldx mhec
 cpx #16
 bcc :+
 ldx #15
: tya
 cmp gdur,x
 bcs :+
 ldy gdur,x
: tya                ; y un nivel menos por cada intento fallido
 sec
 sbc mrep
 bcs :+
 lda #0
: tay
 plx
 rts
gdur: .byte 0,1,1,1,2,2,2,3,3,3,3,4,4,4,5,4
; C=0 si la bala X, que avanza t0, toca lo que esta en t1 (bajo), A (alto)
alcanza: sta t2
 sec
 lda t1
 sbc bxl,x
 sta t1
 lda t2
 sbc bxh,x
 sta t2
 lda bdr,x
 beq :+
 sec
 lda #0
 sbc t1
 sta t1
 lda #0
 sbc t2
 sta t2
: clc
 lda t1
 adc #8
 sta t1
 lda t2
 adc #0
 bne @no
 lda t0
 adc #17           ; C=0
 cmp t1
 bcc @no
 clc
 rts
@no: sec
 rts
; --- guardia ---
; distancia del guardia al jugador X: gda (tope 255; si esta en el suelo, 255), gds (1 = a su izquierda), galt (otra altura)
dist: sec
 lda nx,x
 sbc gx
 sta t1
 lda nx+1,x
 sbc gx+1
 stz gds
 bpl :+
 inc gds
 eor #$FF
 pha
 lda t1
 eor #$FF
 inc
 sta t1
 pla
: beq :+
 lda #$FF
 sta t1
: stz galt         ; 0 a la misma altura, 1 un piso mas arriba o mas abajo, 2 mas lejos
 sec
 lda gy
 sbc ny,x
 bcs :+
 eor #$FF
 inc
: cmp #18
 bcc :+
 inc galt
 cmp #37
 bcc :+
 inc galt
: lda dwn,x
 beq :+
 lda #$FF
 sta t1
: lda t1
 sta gda
 rts
guardia: lda gon
 jeq gnadie
 inc gfr
 lda gcad
 beq :+
 dec gcad
: ldx #0           ; a por el jugador en pie mas cercano
 stx tgt
 lda np
 beq @uno
 jsr dist
 sta t3
 ldx #PLEN
 jsr dist
 cmp t3
 bcs @uno
 stx tgt
@uno: ldx tgt
 jsr dist
 MRELOJ #38
 lda gmode
 asl
 tax
 jmp (gtab,x)
gtab: .addr gpat,gper,gapn,gtoc,gcae,gsal
; por clase
cvida: .byte 2,3,2,5,5
crang: .byte 120,0,150,76,130     ; desde donde dispara
cvel: .byte 0,2,0,<-1,1           ; se suma a la carrera
crafa: .byte 0,0,2,0,1            ; tiros de mas en cada rafaga
carm: .byte AGUARD,APUNO,AMETRA,AESCO,AMETRA
cvbal: .byte 40,1,16,8,18         ; lo que dura su bala
csue: .byte 0,0,1,2,2             ; lo que suelta: 0 lo que haga falta, 1 metralleta, 2 escopeta
; por nivel (0-5)
gvel: .byte 3,3,3,4,4,5       ; carrera
gapu: .byte 14,14,13,12,11,11  ; aviso antes de disparar
gesp: .byte 30,30,27,23,19,15 ; descanso entre disparos
gvb: .byte 8,8,9,10,11,12     ; velocidad de la bala de pistola
gvid: .byte 0,0,1,1,2,2       ; vida de mas
gresp: .byte 150,150,125,100,75,50 ; hasta que llega otro policia (4 fotogramas)
; --- quien llega ---
gnadie: lda fcnt
 and #3
 bne @r
 lda scn             ; donde espera la cuadrilla, dos segundos como mucho: la calma que se gana al bajar del coche sin nadie detras (40 s) es para
 cmp mgl            ; la policia; si no, los asedios que empiezan nada mas llegar se quedaban sin nadie
 bne :+
 lda grsp
 cmp #13
 bcc :+
 lda #12
 sta grsp
: lda grsp
 beq :++
 lda gq             ; si faltan los dos, la cuenta la lleva uno solo
 lsr
 bcc :+
 lda g2on
 beq @r
: dec grsp
 rts
: jsr gpuede
 bcc @r
 jsr gentra
 lda gtr
 bne @s
 lda #MLLEGA
 sta evm
@s: lda #SLLEGA
 sta sfx
@r: rts
; C=1 si le toca venir a alguien en este hueco (gq): deja su clase y de quien es
gpuede: lda scn
 cmp mgl
 bne @pol
 lda mgt            ; la cuadrilla: que quede alguno que no este ya aqui
 and #15
 sta t0
 lda mop
 cmp #OAGUANTAR
 beq :+
 lda g2on
 beq @q
 lda g2blk+(gtr-gblk)
 beq @q
 lda g2blk+(gmode-gblk)
 cmp #GCAE          ; el que esta cayendo ya se ha descontado (mbaja)
 beq @q
 dec t0
 bmi @no
@q: lda t0
 beq @no
: lda gq
 sec
 sbc #2
 cmp mgv
 bcs @no
 lda mgt
 lsr
 lsr
 lsr
 lsr
 sta gcl
 lda #1
 sta gtr
 sec
 rts
@pol: lda sig        ; la policia: con 2 barras uno; con 4, dos
 cmp #2
 bcc @no
 ldx gq
 cpx #2
 beq :+
 cmp #4
 bcc @no
: stz gtr
 stz gcl
 cmp #5
 bne :+
 cpx #3
 bne :+
 lda #3             ; con 5, uno de ellos con escudo y escopeta
 sta gcl
: sec
 rts
@no: clc
 rts
; entra uno: por un borde de la pantalla, por la puerta, o saltando a su plataforma si no hay otro camino
gentra: jsr gnuevo
 lda gtr
 beq @suelo
 jsr gpuesto        ; los de la mision, a uno de sus puestos
 beq @suelo
 cmp #148
 beq @suelo
 sta gy
 jsr gsuelo
 lda gli            ; su plataforma llega a un borde: entra andando por el
 cmp #3
 bcc geniz
 lda gld
 cmp #138
 bcs gende
 lda gy             ; si no, cae desde arriba
 sec
 sbc #36
 sta gy
 lda #GSALTA
 sta gmode
 lda #9
 sta gst
 rts
@suelo: jsr glejos   ; por el borde mas lejano al jugador
gentpor: lda #148     ; por el borde derecho (C=1) o el izquierdo
 sta gy
 php
 lda escd           ; en un interior, por la puerta
 lsr
 bcc @bo
 lda escd+5
 cmp #148
 bne @bo
 plp
 lda escd+4
 asl
 sta gx
 lda #0
 rol
 sta gx+1
 bra genl
@bo: plp
 bcs gende
geniz: lda #<-8
 sta gx
 lda #$FF
 sta gx+1
 bra genl
gende: lda #<288
 sta gx
 lda #>288
 sta gx+1
genl: jsr gsuelo
 lda #GPERS
 sta gmode
 rts
glejos: lda nx+1    ; C=1: el borde mas lejano es el derecho
 bne :+
 lda #139
 cmp nx
 rts
: clc
 rts
gnuevo: inc gon
 stz gst
 stz gve
 stz gfr
 stz gdir
 jsr nivel
 ldx gcl
 lda cvida,x
 cmp #5              ; (el blindado y el jefe ya aguantan bastante)
 bcs :+
 adc gvid,y
: sta ghp
 lda #15
 sta gcad
 lda #GPERS
 sta gmode
 rts
; un puesto de la ficha: el siguiente, si no hay un jugador al lado. Deja gx, y A = su altura (0, no hay)
gpuesto: ldy #3
@o: ldx gsit
 inx
 cpx #3
 bcc :+
 ldx #0
: stx gsit
 dey
 bmi @no
 txa
 asl
 tax
 lda escd+34,x
 beq @o
 asl
 sta gx
 lda #0
 rol
 sta gx+1
 phy
 phx
 lda escd+35,x
 sta gy
 ldx #0
 jsr dist
 plx
 ply
 lda gda
 cmp #56
 bcs :+
 cpy #0
 bne @o
: lda escd+35,x
 rts
@no: lda #0
 rts
; gli y gld: por donde puede andar el que esta en gx, gy
gsuelo: lda gx+1
 bmi @f
 lsr
 lda gx
 ror
 cmp #140
 bcc :+
 lda #139
: bra @x
@f: lda #0
@x: sta t0
 lda gy
 cmp #148
 bne @pla
 stz gli
 lda #140
 sta gld
 ldx #2
@h: lda escd+13,x   ; el suelo, hasta el primer hueco por cada lado
 beq @s
 lda t0
 cmp escd+12,x
 bcc @d
 lda escd+13,x
 cmp gli
 bcc @s
 sta gli
 bra @s
@d: lda escd+12,x
 cmp gld
 bcs @s
 sta gld
@s: dex
 dex
 bpl @h
 rts
@pla: ldx #0
@l: lda escd+16,x
 beq @r
 cmp gy
 bne @n
 lda t0
 cmp escd+17,x
 bcc @n
 cmp escd+18,x
 bcs @n
 lda escd+17,x
 sta gli
 lda escd+18,x
 sta gld
@r: rts
@n: inx
 inx
 inx
 cpx #18
 bne @l
 rts
; los que ya estan al entrar en la pantalla: la cuadrilla, en sus puestos; en las que tienen ronda, un policia
enemini: jsr sigini
 ldx #GLEN-1
: stz gblk,x
 stz g2blk,x
 dex
 bpl :-
 lda #$FF
 sta gsit
 stz gnv
 stz gvi
 lda #2
 sta gq
 jsr @u
 jsr swapg
 inc gq
 jsr @u
 lda vengo          ; se baja del coche sin nadie detras: los has perdido, y tardan 40 s en volver a encontrarte
 beq :+
 lda scn
 cmp mgl
 beq :+
 lda siguen
 bne :+
 dec
 sta grsp
: jmp swapg
@u: lda gresp        ; la policia tarda en enterarse
 lsr
 lsr
 sta grsp
 lda scn
 cmp mgl
 bne @ro
 stz grsp
 jsr gpuede
 bcc @ro
 jsr gnuevo
 jsr gpuesto
 beq @fu
 bra @po
@ro: lda gq
 cmp #2
 bne @r
 lda escd
 and #4
 beq @r
 stz gcl
 stz gtr
 jsr gnuevo
 jsr gpuesto
 beq @fu
@po: sta gy
 jsr gsuelo
 lda mreg            ; hay que pasar sin que te vean: tranquilos y de ronda
 lsr
 bcc :+
 jsr gronda
 bra :++
: lda gtr
 bne @r
: stz gmode
@r: rts
@fu: stz gon
 rts
; la ronda no llega a donde se entra (82 puntos: lo que ve y el segundo jugador), para que alli se pueda esperar
gronda: lda gy
 cmp ny
 bne @r
 lda gx+1
 lsr
 lda gx
 ror
 sta t0
 lda nx+1
 lsr
 lda nx
 ror
 cmp #70
 bcs @d
 adc #41
 cmp t0
 bcs @r
 cmp gli
 bcc @r
 sta gli
@r: rts
@d: sbc #41
 cmp t0
 bcc @r
 cmp gld
 bcs @r
 sta gld
 rts
; los que siguen al llegar a una pantalla: si se baja del coche, por el borde mas lejano; si se viene andando, por donde se ha entrado
sigini: lda vengo
 beq :+
 jsr glejos
 lda #0
 rol
 sta blado
 rts
: lda entm
 cmp #1
 beq :+
 lda #0
: sta blado
 lda llegan
 cmp #LLEGMIN
 bcs :+
 lda #LLEGMIN
 sta llegan
: rts
; los policias que venian detras del coche
sigue: lda siguen
 beq @r
 lda #20             ; mientras vengan estos, no se manda a otros
 sta grsp
 lda llegan
 beq :+
 dec llegan
@r: rts
: lda gon
 bne @r
 dec siguen
 lda #40
 sta llegan
 stz gcl
 stz gtr
 jsr gnuevo
 lda blado
 lsr
 jsr gentpor
 lda #MLLEGA
 sta evm
 lda #SLLEGA
 sta sfx
 rts
; --- estados ---
gsal: lda gy         ; cae sobre su plataforma
 clc
 adc #4
 sta gy
 dec gst
 bne grts
 lda #GPERS
 sta gmode
 rts
gpat: jsr gfuera
 bcs @en
 sta gdir            ; fuera por un lado: hacia dentro
 bra @and
@en: jsr gmira       ; te ve?
 bcs @ve
 lda gve
 beq @and
 dec gve
 bra @q
@ve: lda gve
 bne :+
 lda #SVE            ; se para un momento: aun te puedes quitar de en medio
 sta sfx
: inc gve
 lda mreg            ; en sigilo, donde que te vea es fallar, da mas tiempo a quitarse; y mas cada vez que se repite
 lsr
 lda #11
 bcc :+
 lda mrep
 asl
 asl
 adc #17
: sec
 sbc gve
 beq galerta
 bcc galerta
@q: stz gfr
 rts
@and: lda #1
 jsr ganda
 bcc grts
 lda gdir
 eor #1
 sta gdir
grts: rts
gmira: lda galt      ; C=1: tiene al jugador delante, a su altura y a menos de 90 puntos (62 si hay que pasar sin que te vea: en la entrada no molesta)
 bne @no
 lda mreg
 lsr
 lda gda
 bcc :+
 cmp #62
 bcs @no
: cmp #90
 bcs @no
 lda gds
 cmp gdir
 bne @no
 lda gtr             ; a la policia le da igual si no te buscan
 ora sig
 beq @no
 sec
 rts
@no: clc
 rts
galerta: lda #GPERS
 sta gmode
 stz gst
 stz gve
 lda gtr
 bne @mi
 lda sig
 cmp #2
 bcs @r
 lda #2
 sta sig
 lda #EVSIG
 tsb ev
@r: rts
@mi: sta gvi         ; si habia que pasar sin que te vieran, lo dice mision.s
 rts
gfuera: lda gx+1     ; C=0: aun no se le ve entero, y A = hacia donde tiene que andar
 bmi @i
 beq :+
 lda gx
 cmp #16
 bcc @si
 lda #1
 clc
 rts
: lda gx
 cmp #8
 bcs @si
@i: lda #0
 clc
 rts
@si: sec
 rts
gper: lda gst      ; acaba de disparar: sigue un momento con el arma levantada
 beq :+
 dec gst
 rts
: ldx tgt
 lda dwn,x         ; ya no queda nadie en pie
 beq :+
@pierde: stz gmode
 rts
: jsr gfuera         ; mientras no se le ve entero no apunta: primero entra
 bcs :+
 sta gdir
 bra @co
: lda gds
 sta gdir
 ldx gcl
 lda galt
 beq @m
 cmp #2
 bcs @lejos
 cpx #1             ; un piso de diferencia: dispara en diagonal, si no esta demasiado cerca
 beq @lejos
 lda gda
 cmp #56
 bcc @r
 bra @ran
@lejos: lda gtr     ; a otra altura: se pone debajo, y la policia acaba perdiendote
 bne :+
 lda gfr
 and #$3F
 beq @pierde
: lda gda
 cmp #12
 bcs @co
@r: rts
@co: jsr nivel
 ldx gcl
 lda gvel,y
 clc
 adc cvel,x
 jsr ganda
 bcc @r
 lda gcl            ; no puede acercarse mas: si alcanza, dispara desde aqui
 cmp #1
 beq @r
 lda galt
 cmp #2
 bcs @r
 lda gda
 cmp #200
 bcs @r
 lda gcad
 beq @ap
 rts
@m: lda gda
 cmp #24
 bcc @cerca
@ran: lda gda
 cmp crang,x
 bcs @co
 ldy gcad
 beq @ap
 cmp #50
 bcs @co
 rts
@cerca: lda gcad
 bne @r
@ap: lda #GAPUN
 sta gmode
 ldx gcl
 lda crafa,x
 sta grf
 jsr nivel
 lda mrep
 asl
 adc gapu,y         ; C=0
 cpx #1             ; el puno avisa menos
 bne :+
 sec
 sbc #4
: sta gst
 cpx #1
 beq :+
 lda navi          ; el consejo, solo las primeras veces
 beq :+
 dec navi
 lda #MAPUN
 sta evm
: lda #SAVISO
 cpx #1
 bne :+
 lda #SVE
: sta sfx
 rts
gapn: dec gst
 beq :+
 rts
: lda #GPERS
 sta gmode
 lda #6
 sta gst
 jsr nivel
 lda mrep           ; a cada intento fallido, un poco mas de respiro (0-4)
 asl
 asl
 asl
 adc gesp,y         ; C=0
 sta gcad
 ldx gcl
 lda galt
 bne @tiro
 lda gda
 cmp #28
 bcs @tiro
 lda gds
 cmp gdir
 bne @tiro
 sta t2            ; de cerca, golpea
 lda #SPUNO
 sta sfx
 lda #18
 sta gcad
 ldx tgt
 jmp dano
@tiro: cpx #1      ; el maton no tiene pistola: ha fallado
 bne :+
 lda #12
 sta gcad
 lda #SPUNO
 sta sfx
 rts
: ldy gq
 lda carm,x
 sta bwp,y
 lda cvbal,x
 sta blf,y
 lda gdir
 sta bdr,y
 lda gy
 sec
 sbc #26
 sta byy,y
 sta bty,y
 lda galt           ; a otra altura: la bala sube o baja 28 puntos
 beq @h
 phx
 ldx tgt
 lda ny,x
 plx
 cmp gy
 lda byy,y
 bcs :+
 sbc #27            ; C=0
 bra :++
: adc #27           ; C=1
: sta bty,y
@h: lda gx
 sta bxl,y
 lda gx+1
 sta bxh,y
 lda csnd,x
 sta sfx
 lda grf            ; rafaga: sigue apuntando y dispara otra vez
 beq @r
 dec grf
 lda #GAPUN
 sta gmode
 lda #8
 sta gst
@r: rts
csnd: .byte SPIST,SPUNO,SMETR,SESCO,SMETR
gtoc: dec gst
 beq :+
 lda gst
 cmp #5
 bcs gretro
 rts
: lda #GPERS
 sta gmode
 lda #5
 sta gcad
 rts
gcae: dec gst
 bne :++
 lda gcl            ; el jefe se levanta las veces que diga la mision
 cmp #4
 bne :+
 lda mgt
 and #15
 beq :+
 lda cvida+4
 sta ghp
 lda #GPERS
 sta gmode
 lda #20
 sta gcad
 lda #SLLEGA
 sta sfx
 rts
: stz gon
 lda gresp
 lsr
 lsr
 lsr
 lsr
 ldx gtr            ; los de la mision llegan enseguida; otro policia tarda segun la busqueda
 bne @g
 ldy sig
 lda gresp,y
@g: sta grsp
gr2: rts
: lda gst
 cmp #TCAE-3
 bcs gretro
 cmp #TCAE-6
 bne :+
 jmp suelta
: cmp #TCAE-4       ; antes se va lo que solto el anterior, con 2 fotogramas para borrarlo de las dos paginas
 bne gr2
 lda cest+MOV
 bpl gr2
 lda #MOV
 sta tk
 jmp cfuera
gretro: lda gdir    ; retrocede, sin caerse de donde esta
 eor #1
 sta gdir
 lda #5
 jsr ganda
 lda gdir
 eor #1
 sta gdir
 rts
; mueve A puntos hacia donde mira, sin salirse de su suelo. C=1 si no ha podido
ganda: ldy gdir
 bne @iz
 clc
 adc gx
 sta gx
 bcc :+
 inc gx+1
: lda gx+1
 bmi @si
 lsr
 lda gx
 ror
 inc
 inc
 cmp gld
 bcc @si
 lda gld
 sbc #2
 bra @pon
@iz: eor #$FF
 sec
 adc gx
 sta gx
 bcs :+
 dec gx+1
: lda gx+1
 bmi @tope          ; un golpe no lo echa de la pantalla
 lsr
 lda gx
 ror
 cmp #2
 bcc :+
 dec
 dec
: cmp gli
 bcs @si
 lda gli
 inc
 inc
 bra @pon
@tope: lda #0
@pon: asl
 sta gx
 lda #0
 rol
 sta gx+1
 sec
 rts
@si: clc
 rts
; la bala X le da: 1 de vida; la escopeta quita 2, y de cerca (menos de 60 puntos) 3
ghiere: ldy bwp,x
 lda bdr,x
 eor #1
 sta gdir
 lda #ACHISPA
 sta bwp,x
 lda admg,y
 cpy #2
 bne :+
 ldy blf,x          ; recien disparada
 cpy #2
 bcc :+
 inc
: sta t1
 lda #3
 sta blf,x
 lda ghp
 sec
 sbc t1
 sta ghp
 beq gmuere
 bcc gmuere
 phx
 lda gmode
 bne :+
 jsr galerta
: plx
 lda #STOCA
 sta sfx
 lda gmode           ; desde el nivel 2, al que ya apunta no se le corta el tiro: hay que tumbarlo antes o saltar la bala
 cmp #GAPUN
 bne :+
 jsr nivel
 cpy #2
 bcs @r
: lda #GTOC
 sta gmode
 lda #8
 sta gst
@r: rts
gmuere: lda gtr    ; tumbar a un policia a tiros o a golpes sube la busqueda; por la espalda, no
 bne gcaer
 lda sig
 cmp #5
 bcs gcaer
 inc sig
 lda #EVSIG
 tsb ev
gcaer: lda #GCAE
 sta gmode
 lda #TCAE
 sta gst
 lda #SMUERE
 sta sfx
 lda #EVKO
 tsb ev
 lda gtr
 bne :+
 lda #MFUERA
 sta evm
 rts
: inc gnv
 rts
; --- vida de los jugadores ---
; quita un punto de vida al jugador X; t2 = sentido del golpe
dano: lda inv,x
 bne danor
 dec hp,x
 lda #16
 sta inv,x
 jsr hudv
 lda #SDANO
 sta sfx
 lda t2            ; empujon
 bne @iz
 lda nx+1,x
 bne :+
 lda nx,x
 clc
 adc #7
 sta nx,x
 bcc :+
 inc nx+1,x
 bra :+
@iz: lda nx+1,x
 bne @i2
 lda nx,x
 cmp #20
 bcc :+
@i2: lda nx,x
 sec
 sbc #7
 sta nx,x
 bcs :+
 dec nx+1,x
: 
dano2: lda hp,x
 bne danor
 lda #125          ; 10 s para que lo levanten
 sta dwn,x
 lda np
 beq @fin
 lda dwn
 beq danor
 lda dwn2
 beq danor
 lda #NADIE
 sta dwn2
@fin: lda #NADIE    ; no queda nadie
 sta dwn
danor: rts
dano1: lda hp,x      ; un punto mas del mismo golpe
 beq danor
 dec hp,x
 jsr hudv
 bra dano2
.code
