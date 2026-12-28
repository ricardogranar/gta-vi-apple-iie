; ===== PASO FIJO DE LOS FOTOGRAMAS AL VOLANTE =====
; Un fotograma dura 3 campos (60840 ciclos, 16,7 fps) o, si no da tiempo, 4 o mas: "campos" dice cuantos ha durado el
; anterior y la fisica avanza en proporcion, asi que la velocidad del juego no cambia. El cambio de pagina cae siempre en
; el borrado vertical. vfa cuenta los cambios de $C019 desde el ultimo (CAMPO o MRELOJ, al menos cada 4500 ciclos).
.segment "COCHE"
paso: CAMPO
 lda vfa
 cmp #6
 bcc @e
 lsr
 bcc @ya
 lda vfu           ; el borrado acaba de terminar? El haz va aun por el cielo: tambien vale (ver mira)
 lsr
 bcs @e
 lda vfu
 inc
 cmp vfa
 bne @e
 jsr swap
 jsr mcampo
 lda vfa
 lsr
 cmp #6            ; igual que en @ya: la tabla kav llega a 5, y un fotograma de 6 campos justos leia el byte de detras
 bcc :+
 lda #5
: sta campos
 lda #1            ; ya se ha contado el principio de este campo
 sta vfa
 stz mcv
 rts
@e: lda hpre_      ; mientras se espera, el horizonte del distrito siguiente (viaducto.s)
 beq @b
 lda #5
 jsr hpaso
 bcc :+
 stz hpre_
: lda #27
 jsr mreloj
 CAMPO
 jsr mcampo
 bra paso
@b: jsr mborde     ; hasta el siguiente cambio del borrado, con la musica bien afinada (musica.s)
 bra paso
@ya: jsr mcampo
 lda vfa
 lsr
 cmp #6
 bcc :+
 lda #5            ; tras una pausa o un mensaje largo no se da un salto
: sta campos
 stz vfa
 stz mcv
 jmp swap
; Si el dibujo termina cuando el haz va por las primeras 50 filas (cielo y tejados), cambiar de pagina alli no se nota y
; ahorra esperar un campo entero. vfu = como iba vfa unos 2800 ciclos (43 filas) antes de paso: se mira aqui antes del
; espejo y a mitad del coche propio; lo que tarda mas de la cuenta (letras, fogonazos) lo anula o vuelve a mirar.
.bss
vfu: .res 1
.segment "COCHE"
mira: CAMPO
 lda vfa
 sta vfu
 rts
remira: CAMPO
 lda vfu
 bne :+
 lda vfa
 sta vfu
: rts
