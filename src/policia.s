; ===== LA POLICIA EN LA CARRETERA =====
; Con una barra de busqueda o mas te sigue una patrulla DESDE ATRAS. pst dice que hace y persec a que distancia viene:
;   PNADA    no hay nadie. Si te buscan, a los ptm segundos sale otra
;   PDETRAS  viene detras (se ve en el retrovisor, espejo.s). persec crece si vas mas deprisa que ella y mengua si no
;   PJUNTO   se ha puesto a tu lado (ranura NCB); PEMBISTE: se te echa encima y te empuja hacia el arcen
;   PCORTA   te ha pasado y frena delante; PFUERA: estrellada
; Como librarse: correr mas que ella (a partir de 4 barras hace falta el turbo o un coche rapido), pasar rozando otro coche
; cuando la llevas cerca (viene con retraso y se lo come), sacarla de la carretera de un golpe cuando esta al lado, o a tiros.
; Tres segundos fuera de su vista: la pierdes y baja una barra. Todo lo lateral va en unidades de px.
; Con el coche destrozado ya no embisten: se ponen al lado y empieza la cuenta de la detencion (parada.s). La salida es robarles el
; coche (boton 1), saltar a otro o bajarse. Mientras hay un control avisado o puesto (control.s) nadie se pone a tu lado.
PNADA=0
PDETRAS=1
PJUNTO=2
PEMBISTE=3
PCORTA=4
PFUERA=5
.bss
pst: .res 1
persec: .res 1     ; distancia de la mas cercana: 0 encima .. 255 no la ves
psf: .res 1        ; fraccion
pcx: .res 1        ; por donde va
psd: .res 1        ; a que lado se pone (bit 7: a tu izquierda); en PCORTA, bit 7 = ya frena
pnh: .res 1        ; embestidas seguidas
ptm: .res 1        ; segundos (PNADA) o fotogramas (los demas) para lo siguiente
sigt: .res 1       ; segundos sin verte
emp: .res 1        ; empujon que te estan dando: fotogramas y hacia donde
empd: .res 1
bz: .res 1         ; coche que acabas de adelantar: distancia por detras + 1 (0 = ninguno), lateral y velocidad
bzf: .res 1
bx: .res 1
bvv: .res 1
tregua: .res 1     ; segundos que te dejan en paz (coche patrulla robado)
pfr: .res 1        ; 1 = acaba de salir y viene lanzada hasta tenerte cerca
visto: .res 1      ; fotogramas que hace que te ilumina el helicoptero
disf: .res 1       ; ya has bajado una barra cambiando de coche: hasta la siguiente patrulla no vale otra vez
.segment "COCHE"
kvp: .byte 0,39,42,46,47,48      ; velocidad por barras de busqueda
VLAN=56            ; y al salir, hasta estar a menos de PCER
PCER=40
PTIRO=70           ; a partir de aqui la alcanzan los tiros hacia atras
kdhp: .byte 2,2,3,4,5,5            ; tiros que aguanta, por barras
kpta: .byte 28,30,26,16,14,12      ; fotogramas a tu lado antes de embestir
polini: stz pst
 stz emp
 stz bz
 stz tregua
 stz visto
 lda #1            ; (hasta que salga la primera patrulla no hay de quien esconderse)
 sta disf
 stz pfr
 lda #$FF
 sta persec
 lda #3
 sta ptm
 rts
; una vez por fotograma, despues de mover los objetos
polpaso: lda visto
 beq :+
 dec visto
: lda emp
 beq :+
 dec emp
 lda px
 clc
 adc empd
 jsr ponpx
: lda pst
 beq @nada
 dec
 beq @det
 cmp #PFUERA-1
 bne @r
 lda ok+NCB        ; estrellada por detras: se la ve quedarse atras en el espejo
 bne @r            ; (las demas, en patrullero)
 lda persec
 clc
 adc #12
 bcs :+
 sta persec
: dec ptm
 bne @r
 stz pst
 lda #8
 sta ptm
 rts
@nada: lda tick
 beq @r
 lda tregua
 beq :+
 dec tregua
 rts
: lda sig
 beq @r
 dec ptm
 bne @r
 inc pst
 stz disf
 lda #180
 sta persec
 lda #1
 sta pfr
 lda px
 sta pcx
 stz sigt
 stz pnh
 stz bz
 stz psf
 jsr polhp0
 lda #MSIGUE
 jmp avisa
@r: rts
@det: ldy sig
 beq @fin
 lda kvp,y
 ldx pfr
 beq :+
 ldx persec
 cpx #PCER
 lda #VLAN
 bcs :+
 stz pfr
: sta t0
 lda spd           ; distancia
 sec
 sbc t0
 ldy visto         ; el helicoptero les canta por donde vas
 beq :+
 sbc #4
: jsr plejos
 sty persec
 cpy #255
 bne @cerca
 lda tick
 beq @lat
 inc sigt
 lda sigt
 cmp #3
 bcc @lat
 jmp polperd
@fin: stz pst
 rts
@cerca: stz sigt
 cpy #10
 bcs @lat
 lda ctl           ; con un control delante, se queda detras
 bne @lat
 lda ok+NCB        ; te alcanza: se pone al lado en cuanto hay sitio
 beq @al
 lda oz+NCB
 cmp #60
 bcc @lat
 lda otyp+NCB
 cmp #BARRERA
 bcs @lat
@al: jmp polal
@lat: lda px       ; copia tu trayectoria, con retraso
 sec
 sbc pcx
 beq @bz
 bmi :+
 inc pcx
 bra @bz
: dec pcx
@bz: lda bz        ; el coche que has adelantado le viene de frente
 beq @r
 lda spd
 sec
 sbc bvv
 ldy bz
 jsr lejosb
 sty bz
 cpy persec
 jcc @r
 stz bz
 lda bx
 sec
 sbc pcx
 bpl :+
 eor #$FF
 inc
: cmp #18
 jcs @r
 jmp polkod
; Y = distancia, A = diferencia de velocidades: distancia nueva en Y (0..255), con la fraccion en psf o bzf
lejosb: ldx #bzf-psf
 bra lej
plejos: ldy persec
 ldx #0
lej: sty t2s
 cmp #$80
 php
 bcc :+
 eor #$FF
 inc
: sta t0
 ldy campos
 lda kav,y
 jsr mul8
 sta t0
 plp
 bcs @me
 lda psf,x
 adc t1
 sta psf,x
 lda t2s
 adc t0
 bcc :+
 lda #255
: tay
 rts
@me: lda psf,x
 sbc t1
 sta psf,x
 lda t2s
 sbc t0
 bcs :+
 lda #0
: tay
 rts
; A = mensaje: sale durante un par de segundos
avisa: sta mmsg
 lda #35
 sta mtmr
 rts
; la has perdido: una barra menos
polperd: stz pst
 lda #10
 sta ptm
 lda #MPERDI
 jsr avisa
 bra polmen
; estrellada por detras (se ve en el retrovisor) o a la vista
polkod: lda #PFUERA
 sta pst
 lda #12
 sta ptm
 stz ok+NCB
 bra polko1
polko: lda #PFUERA
 sta pst
 lda #60
 sta ptm
polko1: jsr espini   ; en el retrovisor sale en negativo: que no espere al siguiente cambio de luces
 lda #MESTR
 jsr avisa
 jsr rchapa
 ldy #1            ; +$100
 jsr suma
polmen: phx
 jsr encpat
 lda sig
 beq :+
 dec sig
: jsr hudline
 plx
 rts
rchapa: phx         ; chapa
 lda #<efchapa
 ldy #>efchapa
 jsr efecto
 plx
 rts
efchapa: MEF RUI,3,36,8
 MEF RUI,6,64,8
 .byte 0
; se pone a tu lado: entra por abajo, por donde hay mas sitio
polal: ldx #NCB
 lda #PJUNTO
 sta pst
 lda #3
 sta ok,x
 lda #PATRULLA
 sta otyp,x
 stz oz,x
 stz ozf,x
 lda #BAJO-1
 sta pbaj,x
 ldy sig
 lda kpta,y
 sta ptm
 lda px
 eor #$80
 and #$80
 sta psd            ; tu a la derecha: ella, a la izquierda
 lda px
 bit psd
 bmi :+
 clc
 adc #38
 bra @s
: sec
 sbc #38
@s: sta pcx
polox: lda pcx
 jsr apx
 sta ox,x
 rts
; la patrulla que se ve en la carretera (X = NCB, desde ocoche)
patrullero: jsr polvel
 jsr rel
 bcc @in
 lda pst           ; se ha quedado atras
 stz ok,x
 cmp #PFUERA
 beq @nada
 lda #PDETRAS
 sta pst
 lda #12
 sta persec
 stz pnh
 stz sigt
 rts
@nada: lda #20      ; estrellada: sigue en el espejo (polpaso)
 sta persec
 lda #12
 sta ptm
 rts
@in: lda pst
 cmp #PFUERA
 beq @fue
 jsr polcivil      ; contra el trafico?
 bcs @r
 lda pst
 cmp #PCORTA
 jeq @cor
 cmp #PEMBISTE
 jeq @emb
; al lado: a la espera
 lda px
 bit psd
 bmi :+
 clc
 adc #35
 bra @m
: sec
 sbc #35
@m: ldy #2
 jsr polhacia
 jsr polcont        ; y si te echas tu encima?
 bcc @tu
 jsr quieto         ; parado o destrozado no te embiste: te detiene (parada.s)
 bcs @r
 lda oz,x
 cmp #9
 bcs @r
 lda pbaj,x
 cmp #9
 bcs @r
 dec ptm
 bne @r
 lda #PEMBISTE
 sta pst
 lda #16
 sta ptm
@r: rts
@fue: lda fct      ; dando tumbos
 and #4
 beq :+
 lda #4
: sbc #2
 clc
 adc ox,x
 sta ox,x
 dec ptm
 bne @r
 stz pst
 lda #8
 sta ptm
 rts
@tu: lda #9          ; golpe tuyo: se va hacia fuera
 jsr polfuera
 lda pcx
 bpl :+
 eor #$FF
 inc
: sec
 sbc #6
 bcc @r
 cmp pxl
 bcc @r
 jmp polko          ; a la cuneta
@emb: lda px
 ldy #4
 jsr polhacia
 jsr polcont
 bcc @zas
 dec ptm
 bne @r
@otra: lda #PJUNTO
 sta pst
 lda #22
 sta ptm
 rts
@zas: lda #6        ; te da: empujon hacia tu arcen
 ldy tipoc
 cpy #2            ; la furgoneta pesa mas
 bne :+
 lda #3
: sta emp
 lda #3
 bit psd
 bmi :+
 lda #<-3
: sta empd
 lda pcx            ; y rebota
 bit psd
 bmi :+
 clc
 adc #10
 bra @q
: sec
 sbc #10
@q: sta pcx
 jsr polox
 lda #4
 sta crash
 lda spd
 lsr
 lsr
 lsr
 eor #$FF
 sec
 adc spd
 sta spd
 jsr rchapa
 inc pnh
 lda sig            ; con 3 barras o mas, todas hacen dano; con 2, una de cada dos; con 1 solo empujan
 cmp #3
 bcs :+
 lsr
 and pnh
 beq :++
: jsr golpe
: lda pnh
 cmp #3
 bcc @otra
 lda #PCORTA
 sta pst
 stz psd
 stz pnh
 rts
@cor: lda oz,x
 cmp #20
 bcc :+
 lda px
 ldy #2
 jsr polhacia
 lda oz,x
 cmp #42
 bcc :+
 lda #$80
 sta psd            ; ya esta delante: a frenar
: jsr ochoca
 bcc @r2
 lda #PJUNTO       ; te la has comido: se queda al lado
 sta pst
 lda #40
 sta ptm
 lda pcx
 sec
 sbc px
 sta psd
@r2: rts
; un tiro a la patrulla que se ve (X = NCB): da un bandazo (la que va delante se aleja) y, si no aguanta mas, fuera de juego
poltiro: dec dhp
 jeq polko
 lda oz,x
 cmp #20
 bcc :+
 adc #19
 sta oz,x
: lda #5
; empujada A px hacia fuera
polfuera: bit psd
 bpl :+
 eor #$FF
 inc
: clc
 adc pcx
 sta pcx
 lda #60
 jsr beep
 jmp polox
; velocidad de la patrulla visible
polvel: lda pst
 cmp #PFUERA
 bne :+
 lda ov,x           ; estrellada: se para
 sbc #3
 bcs @s
 lda #0
@s: sta ov,x
 rts
: cmp #PCORTA
 beq @c
 lda pbaj,x         ; al lado: que quede a tu altura
 cmp #1
 lda oz,x
 bcs @mas
 cmp #2
 bcc @mas
 cmp #6
 bcc @ig
 lda spd
 sbc #5
 bcs @s
 lda #0
 bra @s
@ig: lda spd
 bra @tope
@c: bit psd
 bpl @mas
 lda spd
 sec
 sbc #12
 bcs @s
 lda #0
 bra @s
@mas: lda spd
 clc
 adc #7
@tope: sta t0        ; pero no corre mas que esto
 ldy sig
 lda kvp,y
 clc
 adc #7
 cmp t0
 bcc @s
 lda t0
 bra @s
; pcx hacia A, Y por fotograma como mucho; deja ox puesto
polhacia: sty t0
 sec
 sbc pcx
 beq @x
 bmi @n
 cmp t0
 bcc :+
 lda t0
: clc
 bra @a
@n: eor #$FF
 inc
 cmp t0
 bcc :+
 lda t0
: eor #$FF
 inc
 clc
@a: adc pcx
 sta pcx
@x: jmp polox
; C=0 si se tocan los dos coches
polcont: lda oz,x
 cmp #9
 bcs @r
 lda pbaj,x
 cmp #14
 bcs @r
 lda pcx
 sec
 sbc px
 bpl :+
 eor #$FF
 inc
: cmp #27
@r: rts
; contra el coche del trafico: C=1 si se estrella
polcivil: lda spd         ; (parado, el trafico os esquiva)
 cmp #8
 bcc @no
 lda ok+NCA
 beq @no
 lda oz+NCA
 sec
 sbc oz,x
 bcs :+
 eor #$FF
 adc #1
: cmp #8
 bcs @no
 lda pbaj+NCA
 ora pbaj,x
 cmp #14
 bcs @no
 lda ox+NCA
 sec
 sbc ox,x
 bpl :+
 eor #$FF
 inc
: cmp #24
 bcs @no
 jsr polko
 sec
 rts
@no: clc
 rts
; te quedas atras un coche (X): puede que se lo coma la patrulla
odetras: lda otyp,x
 cmp #BARRERA
 bcc @co
 beq :+
 stz ok,x          ; pancarta fallada: saldra otra
 rts
: jsr ctfin
 jmp nacoche
@co: jsr objmio
 bne :+
 stz obst          ; el coche marcado se ha quedado atras: vuelve a salir
: lda ov,x
 sta bvv
 lda ox,x
 jsr aancho
 sta bx
 lda #1
 sta bz
 stz bzf
 lda ok,x
 stz pbaj,x
 cpx #NCB          ; el segundo coche no sale siempre
 bne :+
 stz ok,x
 rts
: jmp nacoche
; impactos que aguanta
polhp0: ldy sig
 lda kdhp,y
 sta dhp
 rts
; C=1 si estas parado o con el coche destrozado: no hace falta embestirte
quieto: lda spd
 cmp #4
 bcc :+
roto: ldy tipoc
 lda hits
 cmp tagu,y
 rts
: sec
 rts
; la sirena: dos tonos por encima de la musica, mas a menudo cuanto mas cerca viene; a tu lado, casi una vez por segundo
sirena: lda efn     ; no tapa un tiro ni un golpe
 bne @r
 lda pst
 beq @r
 cmp #PFUERA
 beq @r
 ldx #15
 cmp #PDETRAS
 bne :+
 ldx #31
 lda persec
 cmp #90
 bcc :+
 ldx #63
: txa
 and fct
 bne @r
 lda #<efsir
 ldy #>efsir
 jmp efecto
@r: rts
efsir: MEF TON,4,39,0
 MEF TON,4,52,0
 .byte 0
; tiro hacia atras: si viene pegada (se la ve grande en el retrovisor), le das
polatr: lda pst     ; C=0: le has dado
 cmp #PDETRAS
 bne @no
 lda persec
 cmp #PTIRO
 bcs @r
 adc #20
 sta persec
 lda #45
 jsr beep
 dec dhp
 bne :+
 jsr polkod
: clc
@r: rts
@no: sec
 rts
