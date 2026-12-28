; ===== TEXTOS DE LA LINEA DE MENSAJES AL VOLANTE =====
; showmsg (nucleo) pide el texto Y a la memoria auxiliar del turno puesto: amsg a pie (lucha.s) y cmsg en el coche.
; Se ejecuta en auxiliar con RAMRD activo y deja en mbuf (principal) 38 letras, completadas con blancos.
.segment "AUXCOCHE"
cmsg: lda cmsl,y
 sta mp
 lda cmsh,y
 sta mp+1
 ldy #0
: lda (mp),y
 bmi :+
 sta mbuf,y
 iny
 cpy #38           ; nunca mas de una linea
 bcc :-
: lda #0
: cpy #38
 bcs :+
 sta mbuf,y
 iny
 bra :-
: rts
.include "cmsg_assets.inc"
.code
