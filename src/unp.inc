; Descompresor. El formato esta descrito en tools/apreta.c, que es el compresor.
; Un trozo es una lista de registros {banco 0/1, destino (2 octetos), flujo comprimido} acabada en $FF.
; Dos versiones del mismo codigo:
;   juego (segmento LC): el origen es siempre RAM auxiliar y el destino, el banco que diga el registro. Se ejecuta en la
;     tarjeta de lenguaje, que se ve igual con RAMRD activo.
;   CINTA definido (tape.s): todo en la memoria principal y en paginas seguidas.
; Durante la copia, Y es el octeto bajo del destino (ud = pagina justa) y um = ud - distancia: repetir la distancia es gratis.
us=vec             ; origen
ud=vec+2           ; destino
um=vec+4           ; origen de las copias
ubb=vec+6          ; bits que quedan por leer, con un 1 de centinela
ubk=vec+7          ; banco de destino
.macro UBIT        ; siguiente bit (de los pares) -> C. Conserva A, X, Y
 .local ok
 asl ubb
 bne ok
 jsr urel
ok:
.endmacro
.macro UGAM dentro  ; numero gamma -> A. "dentro": A=1 puesto y el primer bit de control ya leido (era 0)
 .local otro,fin
.if .not dentro
 lda #1
 asl ubb           ; los bits de control son impares: aqui no se puede haber acabado el octeto
 bcs fin
.endif
otro: UBIT
 rol
 asl ubb
 bcc otro
fin:
.endmacro
; us = registros -> memoria. Destruye A, X, Y
unp:
.ifndef CINTA
 sta $C003
.endif
@rec: jsr uoct
 cmp #$FF
 beq @hecho
.ifndef CINTA
 sta ubk
 tax
 sta $C004,x
 ora #$02
 sta ubd+1
.endif
 jsr uoct
 tay
 jsr uoct
 sta ud+1
 jsr utro
 bra @rec
@hecho:
.ifndef CINTA
 sta $C002
 sta $C004
 lda #$02          ; como estaba: la tarjeta de lenguaje tiene que poder grabarse en disquete tal cual
 sta ubd+1
.endif
 rts
; (las macros llevan etiquetas propias, que cortarian el ambito de las @: por eso aqui tienen nombre)
u_lp: jsr upag
 bra u_l1
u_ly: inc ud+1
 inc um+1
 bra u_l2
utro: stz ud
 lda #$FF          ; distancia de partida: 1
 sta um
 lda ud+1
 dec
 sta um+1
 jsr urel          ; primer octeto de bits; el [0] del primer tramo sobra
u_lit: UGAM 0
 tax
u_l: lda (us)
 inc us
 beq u_lp
u_l1: sta (ud),y
 iny
 beq u_ly
u_l2: dex
 bne u_l
 UBIT
 bcs u_nue
 UGAM 0            ; otra vez la misma distancia
 tax
u_cop:
.ifndef CINTA
ubd: sta $C002     ; las copias se leen del banco de destino (operando automodificado)
.endif
u_c: lda (um),y
 sta (ud),y
 iny
 beq u_cy
u_c1: dex
 bne u_c
.ifndef CINTA
 sta $C003
.endif
 UBIT
 bcc u_lit
u_nue: UGAM 0
 eor #$FF
 inc
 beq u_fin          ; 256: fin
 sec
 ror
 tax               ; pagina de -distancia; C = su bit 7
 lda (us)
 inc us
 beq u_np
u_n1: ror
 sta um
 txa
 bcs u_dos
 adc ud+1
 sta um+1
 lda #1
 UGAM 1
 inc
 tax
 bra u_cop
u_dos: clc
 adc ud+1
 sta um+1
 ldx #2
 bra u_cop
u_cy: inc ud+1
 inc um+1
 bra u_c1
u_np: php
 jsr upag
 plp
 bra u_n1
u_fin: rts
.ifndef CINTA
.segment "LC"      ; en la ultima pagina no cabe entero
.endif
urel: tax          ; octeto de bits nuevo. Conserva A e Y; solo se llama cuando X no guarda nada
 lda (us)
 inc us
 bne :+
 jsr upag
: sec
 rol
 sta ubb
 txa
 rts
uoct: lda (us)
 inc us
 bne :+
; pagina siguiente del origen. Conserva A, X, Y
upag:
.ifdef CINTA
 inc us+1
.else
 sta $C002
 jsr sigpag        ; en la principal (turnos.s): sabe de bloques y de ranuras
 sta $C003
.endif
: rts
